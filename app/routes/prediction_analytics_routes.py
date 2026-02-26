import os
import pickle
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import func

from app.models.predictions import Prediction
from app.extensions import db

analytics_bp = Blueprint("analytics", __name__, url_prefix="/api")

# ---------- LOAD BEST MODEL FROM MODEL METRICS ----------
BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)
MODEL_METRICS_PATH = os.path.join(BASE_DIR, "models", "model_metrics.pkl")

_model_metrics = None

def get_best_model_from_metrics():
    """
    Dynamically determine the best model based on R² score.
    Reads model_metrics.pkl and returns the model with highest R² score.
    """
    global _model_metrics
    if _model_metrics is None:
        try:
            with open(MODEL_METRICS_PATH, "rb") as f:
                _model_metrics = pickle.load(f)
        except FileNotFoundError:
            _model_metrics = {}
    
    if not _model_metrics:
        return "XGBoost"  # Default fallback
    
    # Normalize metrics to 0-1 scale for fair comparison
    # Get min/max for normalization
    all_rmse = [m.get('rmse', 0) for m in _model_metrics.values()]
    all_mae = [m.get('mae', 0) for m in _model_metrics.values()]
    
    min_rmse, max_rmse = min(all_rmse), max(all_rmse)
    min_mae, max_mae = min(all_mae), max(all_mae)
    
    def normalize(val, min_val, max_val):
        if max_val == min_val:
            return 1.0
        return 1 - (val - min_val) / (max_val - min_val)  # Inverted: lower is better
    
    def model_score(m):
        r2 = m.get('r2', 0)
        rmse_norm = normalize(m.get('rmse', 0), min_rmse, max_rmse)
        mae_norm = normalize(m.get('mae', 0), min_mae, max_mae)
        # Weighted score: 50% R², 30% RMSE, 20% MAE
        return 0.5 * r2 + 0.3 * rmse_norm + 0.2 * mae_norm
    
    best_model = max(_model_metrics.items(), key=lambda x: model_score(x[1]))
    return best_model[0]  # Return model name

@analytics_bp.route("/predictions/summary", methods=["GET"])
@jwt_required()
def prediction_summary():
    user_id = int(get_jwt_identity())

    total = db.session.query(func.count(Prediction.id)) \
                      .filter(Prediction.user_id == user_id) \
                      .scalar()

    avg_profit = db.session.query(func.avg(Prediction.predicted_profit)) \
                           .filter(Prediction.user_id == user_id) \
                           .scalar()

    # Get best model dynamically based on R² score from training metrics
    best_model_name = get_best_model_from_metrics()

    return jsonify({
        "total_predictions": total or 0,
        "average_profit": round(avg_profit, 2) if avg_profit else 0,
        "best_model": best_model_name
    }), 200
