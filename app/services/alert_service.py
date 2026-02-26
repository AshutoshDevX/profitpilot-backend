from app.models.alerts import Alert
from app.extensions import db


def create_alert(user_id, prediction_id, alert_type, message, severity="warning"):
    alert = Alert(
        user_id=user_id,
        prediction_id=prediction_id,
        alert_type=alert_type,
        message=message,
        severity=severity
    )

    db.session.add(alert)
    db.session.commit()

    return alert
