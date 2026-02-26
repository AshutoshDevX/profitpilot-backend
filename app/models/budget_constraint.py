from app.extensions import db
from datetime import datetime, timezone

class BudgetConstraint(db.Model):
    __tablename__ = "budget_constraints"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)

    max_rd_spend = db.Column(db.Float)
    max_marketing_spend = db.Column(db.Float)
    max_administration_cost = db.Column(db.Float)

    created_at = db.Column(
    db.DateTime(timezone=True),
    default=lambda: datetime.now(timezone.utc)
    )
