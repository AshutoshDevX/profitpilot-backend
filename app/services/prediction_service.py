import os
import pickle
import pandas as pd
import numpy as np

from app.models.predictions import Prediction
from app.models.budget_constraint import BudgetConstraint
from app.extensions import db
from app.services.alert_service import create_alert
from app.services.roi_service import calculate_and_store_roi

# ---------- PATH SETUP ----------
BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)
MODEL_DIR = os.path.join(BASE_DIR, "models")

MODEL_FILES = {
    "Linear Regression": "ridge_model.pkl",  # Updated to Ridge
    "Random Forest": "random_forest_model.pkl",
    "XGBoost": "xgboost_model.pkl",
    "LightGBM": "lightgbm_model.pkl",
    "CatBoost": "catboost_model.pkl",
    "Stacking Ensemble": "stacking_ensemble.pkl",
    "Voting Ensemble": "voting_ensemble.pkl"
}

_loaded_models = {}
_scaler = None
_feature_columns = None

# ---------- LOAD SCALER AND FEATURE COLUMNS ONCE ----------
SCALER_PATH = os.path.join(MODEL_DIR, "scaler.pkl")
FEATURE_COLUMNS_PATH = os.path.join(MODEL_DIR, "feature_columns.pkl")

with open(SCALER_PATH, "rb") as f:
    _scaler = pickle.load(f)

with open(FEATURE_COLUMNS_PATH, "rb") as f:
    _feature_columns = pickle.load(f)

print(f"✅ Loaded scaler and {len(_feature_columns)} feature columns")


# ---------- LOAD MODEL ----------
def get_model(model_name):
    if model_name not in MODEL_FILES:
        raise ValueError("Invalid model selected")

    if model_name not in _loaded_models:
        model_path = os.path.join(MODEL_DIR, MODEL_FILES[model_name])
        with open(model_path, "rb") as f:
            _loaded_models[model_name] = pickle.load(f)
        print(f"✅ Loaded model: {model_name}")

    return _loaded_models[model_name]


# ---------- FEATURE ENGINEERING FUNCTION ----------
def engineer_features(rd_spend, administration, marketing_spend, state):
    """
    Apply the same feature engineering as in training
    """
    # Base features
    data = {
        'R&D Spend': rd_spend,
        'Administration': administration,
        'Marketing Spend': marketing_spend
    }
    
    # Total spending
    total_spend = rd_spend + administration + marketing_spend
    data['Total_Spend'] = total_spend
    
    # Spending ratios
    data['RD_Ratio'] = rd_spend / total_spend if total_spend > 0 else 0
    data['Marketing_Ratio'] = marketing_spend / total_spend if total_spend > 0 else 0
    data['Admin_Ratio'] = administration / total_spend if total_spend > 0 else 0
    
    # Interaction features
    data['RD_Marketing_Interaction'] = rd_spend * marketing_spend
    data['RD_Admin_Interaction'] = rd_spend * administration
    
    # Polynomial features
    data['RD_Squared'] = rd_spend ** 2
    data['Marketing_Squared'] = marketing_spend ** 2
    
    # Efficiency metrics
    data['Profit_Efficiency'] = rd_spend / (total_spend + 1)
    
    # One-hot encoding for state
    # Get all state columns from feature_columns
    state_features = [col for col in _feature_columns if col.startswith('State_')]
    
    # Initialize all state columns to 0
    for state_col in state_features:
        data[state_col] = 0
    
    # Set the appropriate state column to 1
    state_column_name = f'State_{state}'
    if state_column_name in data:
        data[state_column_name] = 1
    # If state is not in training data, all State_XXX remain 0 (represents the dropped first category)
    
    return data


# ---------- MAIN PREDICTION LOGIC ----------
def predict_profit(user_id, data):
    model_name = data["model"]
    model = get_model(model_name)

    # 🔹 Extract input values
    rd_spend = float(data["rd_spend"])
    administration = float(data["administration"])
    marketing_spend = float(data["marketing_spend"])
    state = data["state"]

    # 🔹 Engineer features
    feature_dict = engineer_features(rd_spend, administration, marketing_spend, state)
    
    # 🔹 Prepare input dataframe with all required features
    input_df = pd.DataFrame([feature_dict])
    
    # Ensure all required features are present in correct order
    for col in _feature_columns:
        if col not in input_df.columns:
            input_df[col] = 0
    
    input_df = input_df[_feature_columns]

    # 🔹 Predict (scale only for Linear Regression/Ridge)
    if "Linear Regression" in model_name or "ridge" in MODEL_FILES[model_name].lower():
        input_scaled = _scaler.transform(input_df)
        predicted_profit = float(model.predict(input_scaled)[0])
    else:
        # Tree-based models don't need scaling
        # Convert to numpy array to avoid XGBoost feature name validation issues
        # This ensures compatibility across different systems/XGBoost versions
        input_values = input_df.values
        predicted_profit = float(model.predict(input_values)[0])

    # 🔹 Save prediction
    prediction = Prediction(
        user_id=user_id,
        rd_spend=rd_spend,
        administration=administration,
        marketing_spend=marketing_spend,
        state=state,
        model_name=model_name,
        predicted_profit=predicted_profit
    )

    db.session.add(prediction)
    db.session.commit()

    # 🔔 Budget alerts
    budget = BudgetConstraint.query.filter_by(user_id=user_id).first()

    if budget:
        if budget.max_rd_spend is not None and prediction.rd_spend > budget.max_rd_spend:
            create_alert(
                user_id,
                prediction.id,
                "budget",
                "R&D spend exceeds your defined budget",
                "warning"
            )

        if budget.max_marketing_spend is not None and prediction.marketing_spend > budget.max_marketing_spend:
            create_alert(
                user_id,
                prediction.id,
                "budget",
                "Marketing spend exceeds your defined budget",
                "warning"
            )

        if budget.max_administration_cost is not None and prediction.administration > budget.max_administration_cost:
            create_alert(
                user_id,
                prediction.id,
                "budget",
                "Administration cost exceeds your defined budget",
                "warning"
            )

    # 🔹 ROI calculation + ROI alert
    print("userId", user_id)
    print("prediction", prediction)
    roi = calculate_and_store_roi(user_id, prediction)

    # 🔹 Return domain objects (NOT dict data)
    return {
        "prediction": prediction,
        "roi": roi
    }