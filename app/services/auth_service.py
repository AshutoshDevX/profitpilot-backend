from app.models.user import User
from app.extensions import db, bcrypt
from flask_jwt_extended import create_access_token, create_refresh_token

def register_user(name, email, password):
    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        return None, "User already exists"

    hashed_password = bcrypt.generate_password_hash(password).decode("utf-8")

    user = User(
        name=name,
        email=email,
        password=hashed_password
    )

    db.session.add(user)
    db.session.commit()

    return user, None


def login_user(email, password):
    user = User.query.filter_by(email=email).first()
    if not user:
        return None, None, "Invalid email or password"

    if not bcrypt.check_password_hash(user.password, password):
        return None, None, "Invalid email or password"

    access_token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))

    return access_token, refresh_token, None
