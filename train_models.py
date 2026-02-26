import pandas as pd
import pickle
import os
import numpy as np
from scipy import stats

from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error

from xgboost import XGBRegressor

print("="*70)
print("🚀 STARTUP PROFIT PREDICTION - OPTIMAL MODEL TRAINING")
print("="*70)

# ================= LOAD DATA =================
print("\n📂 Step 1: Loading dataset...")
df = pd.read_csv("dataset/1000_Startups.csv")

print(f"✓ Dataset loaded successfully")
print(f"  - Total records: {len(df)}")
print(f"  - Features: {list(df.columns)}")
print(f"  - Missing values: {df.isnull().sum().sum()}")

# ================= DATA EXPLORATION =================
print("\n📊 Step 2: Data exploration...")
print(f"\nProfit Statistics:")
print(f"  - Minimum: ₹ {df['Profit'].min():,.2f}")
print(f"  - Maximum: ₹ {df['Profit'].max():,.2f}")
print(f"  - Mean: ₹ {df['Profit'].mean():,.2f}")
print(f"  - Median: ₹ {df['Profit'].median():,.2f}")

print(f"\nState Distribution:")
print(df['State'].value_counts())

# ================= OUTLIER DETECTION =================
print("\n🔍 Step 3: Outlier detection and removal...")
numeric_cols = ['R&D Spend', 'Administration', 'Marketing Spend', 'Profit']

# Calculate z-scores
z_scores = np.abs(stats.zscore(df[numeric_cols]))
outliers_mask = (z_scores < 3).all(axis=1)
df_clean = df[outliers_mask].copy()

outliers_removed = len(df) - len(df_clean)
print(f"✓ Removed {outliers_removed} outliers ({outliers_removed/len(df)*100:.1f}%)")
print(f"  - Clean dataset: {len(df_clean)} records")

# ================= FEATURE ENGINEERING =================
print("\n🛠️  Step 4: Feature engineering...")

# Total investment
df_clean['Total_Spend'] = (df_clean['R&D Spend'] + 
                           df_clean['Administration'] + 
                           df_clean['Marketing Spend'])

# Investment ratios (where money is allocated)
df_clean['RD_Ratio'] = df_clean['R&D Spend'] / df_clean['Total_Spend']
df_clean['Marketing_Ratio'] = df_clean['Marketing Spend'] / df_clean['Total_Spend']
df_clean['Admin_Ratio'] = df_clean['Administration'] / df_clean['Total_Spend']

# Synergy features (R&D + Marketing work together)
df_clean['RD_Marketing_Interaction'] = df_clean['R&D Spend'] * df_clean['Marketing Spend']

# Polynomial features (non-linear relationships)
df_clean['RD_Squared'] = df_clean['R&D Spend'] ** 2

print(f"✓ Created 7 engineered features")
print(f"  - Total Spend")
print(f"  - Spending Ratios (R&D, Marketing, Admin)")
print(f"  - Interaction Terms")
print(f"  - Polynomial Features")

# ================= STATE ENCODING =================
print("\n🗺️  Step 5: Encoding categorical variables...")
df_encoded = pd.get_dummies(df_clean, columns=['State'], prefix='State', drop_first=True)

state_features = [col for col in df_encoded.columns if col.startswith('State_')]
print(f"✓ One-hot encoded State into {len(state_features)} binary features")

# ================= PREPARE FEATURES & TARGET =================
feature_columns = [col for col in df_encoded.columns if col != 'Profit']
X = df_encoded[feature_columns]
y = df_encoded['Profit']

print(f"\n📋 Final Feature Set:")
print(f"  - Total features: {len(feature_columns)}")
for i, col in enumerate(feature_columns, 1):
    print(f"    {i:2d}. {col}")

# ================= TRAIN-TEST SPLIT =================
print("\n✂️  Step 6: Splitting data...")
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

print(f"✓ Data split complete")
print(f"  - Training set: {len(X_train)} samples ({len(X_train)/len(X)*100:.1f}%)")
print(f"  - Test set: {len(X_test)} samples ({len(X_test)/len(X)*100:.1f}%)")

# ================= CREATE MODELS FOLDER =================
os.makedirs("models", exist_ok=True)

# Save metadata
with open("models/feature_columns.pkl", "wb") as f:
    pickle.dump(feature_columns, f)

# ================= SCALING =================
print("\n📏 Step 7: Feature scaling...")
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

with open("models/scaler.pkl", "wb") as f:
    pickle.dump(scaler, f)

print(f"✓ Features scaled using StandardScaler")

# ================= MODEL 1: RIDGE REGRESSION =================
print("\n" + "="*70)
print("📊 MODEL 1: RIDGE REGRESSION (Regularized Linear Model)")
print("="*70)

print("\n⚙️  Hyperparameter tuning with GridSearchCV...")
ridge_params = {'alpha': [0.1, 1.0, 10.0, 50.0, 100.0]}
ridge_grid = GridSearchCV(Ridge(), ridge_params, cv=5, scoring='r2', n_jobs=-1)
ridge_grid.fit(X_train_scaled, y_train)

ridge_model = ridge_grid.best_estimator_
print(f"✓ Best alpha: {ridge_grid.best_params_['alpha']}")

# Predictions
y_pred_ridge = ridge_model.predict(X_test_scaled)

# Metrics
ridge_r2 = r2_score(y_test, y_pred_ridge)
ridge_rmse = np.sqrt(mean_squared_error(y_test, y_pred_ridge))
ridge_mae = mean_absolute_error(y_test, y_pred_ridge)
ridge_cv = cross_val_score(ridge_model, X_train_scaled, y_train, cv=5, scoring='r2').mean()

with open("models/ridge_model.pkl", "wb") as f:
    pickle.dump(ridge_model, f)

print(f"\n📈 Performance Metrics:")
print(f"  - R² Score (Test):        {ridge_r2:.4f}")
print(f"  - R² Score (CV 5-fold):   {ridge_cv:.4f}")
print(f"  - RMSE:                   ₹ {ridge_rmse:,.2f}")
print(f"  - MAE:                    ₹ {ridge_mae:,.2f}")

# ================= MODEL 2: RANDOM FOREST =================
print("\n" + "="*70)
print("🌲 MODEL 2: RANDOM FOREST (Ensemble Decision Trees)")
print("="*70)

print("\n⚙️  Hyperparameter tuning with GridSearchCV...")
rf_params = {
    'n_estimators': [100, 200],
    'max_depth': [10, 15, 20],
    'min_samples_split': [5, 10],
    'min_samples_leaf': [2, 4]
}
rf_grid = GridSearchCV(
    RandomForestRegressor(random_state=42, n_jobs=-1),
    rf_params, cv=5, scoring='r2', n_jobs=-1, verbose=0
)
rf_grid.fit(X_train, y_train)

rf_model = rf_grid.best_estimator_
print(f"✓ Best parameters:")
for param, value in rf_grid.best_params_.items():
    print(f"    - {param}: {value}")

# Predictions
y_pred_rf = rf_model.predict(X_test)

# Metrics
rf_r2 = r2_score(y_test, y_pred_rf)
rf_rmse = np.sqrt(mean_squared_error(y_test, y_pred_rf))
rf_mae = mean_absolute_error(y_test, y_pred_rf)
rf_cv = cross_val_score(rf_model, X_train, y_train, cv=5, scoring='r2').mean()

with open("models/random_forest_model.pkl", "wb") as f:
    pickle.dump(rf_model, f)

print(f"\n📈 Performance Metrics:")
print(f"  - R² Score (Test):        {rf_r2:.4f}")
print(f"  - R² Score (CV 5-fold):   {rf_cv:.4f}")
print(f"  - RMSE:                   ₹ {rf_rmse:,.2f}")
print(f"  - MAE:                    ₹ {rf_mae:,.2f}")

# ================= MODEL 3: XGBOOST =================
print("\n" + "="*70)
print("🚀 MODEL 3: XGBOOST (Gradient Boosting)")
print("="*70)

print("\n⚙️  Hyperparameter tuning with GridSearchCV...")
xgb_params = {
    'n_estimators': [100, 200],
    'learning_rate': [0.05, 0.1],
    'max_depth': [5, 7],
    'min_child_weight': [3, 5],
    'subsample': [0.8, 0.9],
    'colsample_bytree': [0.8, 0.9]
}
xgb_grid = GridSearchCV(
    XGBRegressor(random_state=42, reg_alpha=0.5, reg_lambda=1.0),
    xgb_params, cv=5, scoring='r2', n_jobs=-1, verbose=0
)
xgb_grid.fit(X_train, y_train)

xgb_model = xgb_grid.best_estimator_
print(f"✓ Best parameters:")
for param, value in xgb_grid.best_params_.items():
    print(f"    - {param}: {value}")

# Predictions
y_pred_xgb = xgb_model.predict(X_test)

# Metrics
xgb_r2 = r2_score(y_test, y_pred_xgb)
xgb_rmse = np.sqrt(mean_squared_error(y_test, y_pred_xgb))
xgb_mae = mean_absolute_error(y_test, y_pred_xgb)
xgb_cv = cross_val_score(xgb_model, X_train, y_train, cv=5, scoring='r2').mean()

with open("models/xgboost_model.pkl", "wb") as f:
    pickle.dump(xgb_model, f)

print(f"\n📈 Performance Metrics:")
print(f"  - R² Score (Test):        {xgb_r2:.4f}")
print(f"  - R² Score (CV 5-fold):   {xgb_cv:.4f}")
print(f"  - RMSE:                   ₹ {xgb_rmse:,.2f}")
print(f"  - MAE:                    ₹ {xgb_mae:,.2f}")

# ================= FEATURE IMPORTANCE =================
print("\n" + "="*70)
print("📊 FEATURE IMPORTANCE ANALYSIS")
print("="*70)

feature_importance = dict(zip(feature_columns, xgb_model.feature_importances_))
sorted_features = sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)

print(f"\n🔝 Top 10 Most Important Features (XGBoost):")
for i, (feature, importance) in enumerate(sorted_features[:10], 1):
    bar_length = int(importance * 50)
    bar = '█' * bar_length
    print(f"  {i:2d}. {feature:30s} {'│'} {bar} {importance:.4f}")

with open("models/feature_importance.pkl", "wb") as f:
    pickle.dump(feature_importance, f)

# ================= SAVE METRICS =================
metrics = {
    "Linear Regression": {
        "r2": ridge_r2, 
        "rmse": ridge_rmse, 
        "mae": ridge_mae, 
        "cv_r2": ridge_cv
    },
    "Random Forest": {
        "r2": rf_r2, 
        "rmse": rf_rmse, 
        "mae": rf_mae, 
        "cv_r2": rf_cv
    },
    "XGBoost": {
        "r2": xgb_r2, 
        "rmse": xgb_rmse, 
        "mae": xgb_mae, 
        "cv_r2": xgb_cv
    }
}

with open("models/model_metrics.pkl", "wb") as f:
    pickle.dump(metrics, f)

# ================= FINAL COMPARISON =================
print("\n" + "="*70)
print("🏆 FINAL MODEL COMPARISON")
print("="*70)

print(f"\n{'Model':<20} {'Test R²':<10} {'CV R²':<10} {'RMSE':<15} {'MAE':<15}")
print("-" * 70)

for model_name, model_metrics in metrics.items():
    print(f"{model_name:<20} "
          f"{model_metrics['r2']:<10.4f} "
          f"{model_metrics['cv_r2']:<10.4f} "
          f"₹{model_metrics['rmse']:>13,.2f} "
          f"₹{model_metrics['mae']:>13,.2f}")

# Determine best model
models_cv_scores = {name: metrics[name]['cv_r2'] for name in metrics}
best_model_name = max(models_cv_scores, key=models_cv_scores.get)
best_model_score = models_cv_scores[best_model_name]

print("\n" + "="*70)
print(f"🎯 BEST MODEL: {best_model_name}")
print(f"   Cross-Validation R² Score: {best_model_score:.4f}")
print(f"   Explanation: {best_model_score*100:.2f}% of profit variance explained")
print("="*70)

print("\n✅ Training complete! All models saved to './models/' directory")

# ================= SAVE SUMMARY REPORT =================
summary = {
    "dataset_info": {
        "original_size": len(df),
        "clean_size": len(df_clean),
        "outliers_removed": outliers_removed,
        "features": feature_columns,
        "target": "Profit"
    },
    "best_model": {
        "name": best_model_name,
        "cv_r2_score": best_model_score,
        "test_r2_score": metrics[best_model_name]['r2'],
        "rmse": metrics[best_model_name]['rmse'],
        "mae": metrics[best_model_name]['mae']
    },
    "all_models": metrics,
    "feature_importance": dict(sorted_features[:10])
}

with open("models/training_summary.pkl", "wb") as f:
    pickle.dump(summary, f)

print("📄 Training summary saved to './models/training_summary.pkl'")