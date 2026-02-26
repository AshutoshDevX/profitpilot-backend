from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
import pickle
import os

metrics_bp = Blueprint("metrics", __name__)

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)
METRICS_PATH = os.path.join(BASE_DIR, "models", "model_metrics.pkl")


@metrics_bp.route("/models/metrics", methods=["GET"])
@jwt_required()
def get_model_metrics():
    if not os.path.exists(METRICS_PATH):
        return jsonify({"error": "Model metrics not found"}), 404

    with open(METRICS_PATH, "rb") as f:
        metrics = pickle.load(f)

    return jsonify(metrics), 200
