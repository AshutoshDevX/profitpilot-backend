from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.models.predictions import Prediction

history_bp = Blueprint("history", __name__, url_prefix="/api")

@history_bp.route("/predictions", methods=["GET"])
@jwt_required()
def get_predictions():
    user_id = int(get_jwt_identity())

    records = Prediction.query.filter_by(user_id=user_id) \
                              .order_by(Prediction.created_at.desc()) \
                              .all()

    results = []
    for r in records:
        results.append({
            "id": r.id,
            "rd_spend": r.rd_spend,
            "administration": r.administration,
            "marketing_spend": r.marketing_spend,
            "state": r.state,
            "model": r.model_name,
            "predicted_profit": round(r.predicted_profit, 4),
            "created_at": r.created_at.isoformat()
        })

    return jsonify(results), 200
