from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models.alerts import Alert

alerts_bp = Blueprint("alerts", __name__, url_prefix="/api")


@alerts_bp.route("/alerts", methods=["GET"])
@jwt_required()
def get_alerts():
    user_id = get_jwt_identity()

    alerts = Alert.query.filter_by(user_id=user_id).order_by(
        Alert.created_at.desc()
    ).all()

    return jsonify([
        {
            "id": a.id,
            "type": a.alert_type,
            "message": a.message,
            "severity": a.severity,
            "created_at": a.created_at.isoformat()
        }
        for a in alerts
    ])
