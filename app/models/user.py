from app.extensions import db
from datetime import datetime , timezone

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), default="user")
    created_at = db.Column(
    db.DateTime(timezone=True),
    default=lambda: datetime.now(timezone.utc)
    )

    def __repr__(self):
        return f"<User {self.email}>"
