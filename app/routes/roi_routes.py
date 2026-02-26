from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models.roi_analysis import ROIAnalysis

roi_bp = Blueprint("roi", __name__, url_prefix="/api")

@roi_bp.route("/roi", methods=["GET"])
@jwt_required()
def get_roi_history():
    user_id = get_jwt_identity()

    records = ROIAnalysis.query.filter_by(user_id=user_id).order_by(
        ROIAnalysis.created_at.desc()
    ).all()

    return jsonify([
        {
            "total_investment": r.total_investment,
            "predicted_profit": r.predicted_profit,
            "roi_percentage": round(r.roi_percentage, 2),
            "created_at": r.created_at.isoformat()
        }
        for r in records
    ])
