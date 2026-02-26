from app.extensions import db
from datetime import datetime , timezone

class ROIAnalysis(db.Model):
    __tablename__ = "roi_analysis"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    prediction_id = db.Column(db.Integer, db.ForeignKey("predictions.id"), nullable=False)

    total_investment = db.Column(db.Float, nullable=False)
    predicted_profit = db.Column(db.Float, nullable=False)
    roi_percentage = db.Column(db.Float, nullable=False)

    created_at = db.Column(
    db.DateTime(timezone=True),
    default=lambda: datetime.now(timezone.utc)
    )
