from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.insights_service import get_user_insights

insights_bp = Blueprint("insights", __name__, url_prefix="/api")

@insights_bp.route("/insights", methods=["GET"])
@jwt_required()
def get_insights():
    """
    Get personalized insights and recommendations for the user.
    Analyzes prediction history and profile to provide tailored advice.
    """
    user_id = get_jwt_identity()
    
    try:
        insights = get_user_insights(user_id)
        return jsonify(insights), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
