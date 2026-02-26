from app.extensions import db
from datetime import datetime, timezone

class Prediction(db.Model):
    __tablename__ = "predictions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)

    rd_spend = db.Column(db.Float, nullable=False)
    administration = db.Column(db.Float, nullable=False)
    marketing_spend = db.Column(db.Float, nullable=False)
    state = db.Column(db.String(50), nullable=False)

    model_name = db.Column(db.String(50), nullable=False)
    predicted_profit = db.Column(db.Float, nullable=False)

    created_at = db.Column(
    db.DateTime(timezone=True),
    default=lambda: datetime.now(timezone.utc)
    )
