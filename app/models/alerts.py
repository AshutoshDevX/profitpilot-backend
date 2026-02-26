from app.extensions import db
from datetime import datetime, timezone

class Alert(db.Model):
    __tablename__ = "alerts"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    prediction_id = db.Column(db.Integer, db.ForeignKey("predictions.id"), nullable=False)

    alert_type = db.Column(db.String(50))
    message = db.Column(db.String(255))
    severity = db.Column(db.String(20))  # low / medium / high

    created_at = db.Column(
    db.DateTime(timezone=True),
    default=lambda: datetime.now(timezone.utc)
    )
