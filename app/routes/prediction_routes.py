from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.prediction_service import predict_profit

prediction_bp = Blueprint("prediction", __name__, url_prefix="/api")


@prediction_bp.route("/predict", methods=["POST"])
@jwt_required()
def predict():
    user_id = int(get_jwt_identity())
    data = request.get_json()

    required_fields = [
        "rd_spend", "administration", "marketing_spend", "state", "model"
    ]

    # ✅ VALIDATION FIRST
    for field in required_fields:
        if field not in data:
            return jsonify({"error": f"{field} is required"}), 400

    try:
        # ✅ CALL SERVICE ONLY ONCE
        result = predict_profit(user_id, data)

        prediction = result["prediction"]  # ORM object
        roi = result["roi"]                # ORM object

    except Exception as e:
        return jsonify({"error": str(e)}), 400

    return jsonify({
        "predicted_profit": round(prediction.predicted_profit, 4),
        "total_investment": round(roi.total_investment, 2),
        "roi_percentage": round(roi.roi_percentage, 2)
    }), 200
