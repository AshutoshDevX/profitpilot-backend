from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from app.services.feature_importance_service import load_feature_importance

feature_bp = Blueprint("feature_importance", __name__)

@feature_bp.route("/models/feature-importance", methods=["GET"])
@jwt_required()
def get_feature_importance():
    data = load_feature_importance()

    if not data:
        return jsonify({"error": "Feature importance not found"}), 404

    return jsonify(data), 200
