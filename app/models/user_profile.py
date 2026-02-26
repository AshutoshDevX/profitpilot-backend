from app.extensions import db
from datetime import datetime, timezone
class UserProfile(db.Model):
    __tablename__ = "user_profiles"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        unique=True
    )

    company_name = db.Column(db.String(120))
    industry_type = db.Column(db.String(100))
    company_stage = db.Column(db.String(100))
    annual_turnover = db.Column(db.Float)

    created_at = db.Column(
    db.DateTime(timezone=True),
    default=lambda: datetime.now(timezone.utc)
    )

    user = db.relationship("User", backref=db.backref("profile", uselist=False))
