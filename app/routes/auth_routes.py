from flask import Blueprint, request, jsonify
from app.services.auth_service import register_user, login_user
from app.models.user_profile import UserProfile
from app.extensions import db
from flask_jwt_extended import jwt_required, get_jwt_identity, create_access_token

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()

    name = data.get("name")
    email = data.get("email")
    password = data.get("password")

    if not name or not email or not password:
        return jsonify({"error": "All fields are required"}), 400

    user, error = register_user(name, email, password)

    if error:
        return jsonify({"error": error}), 400

    # ✅ CREATE USER PROFILE AUTOMATICALLY
    profile = UserProfile(
        user_id=user.id,
        company_name=None,
        industry_type=None,
        company_stage=None,
        annual_turnover=0
    )

    db.session.add(profile)
    db.session.commit()

    return jsonify({
        "message": "User registered successfully",
        "profile_created": True
    }), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    access_token, refresh_token, error = login_user(email, password)

    if error:
        return jsonify({"error": error}), 401

    return jsonify({
        "access_token": access_token,
        "refresh_token": refresh_token
    }), 200

@auth_bp.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    user_id = get_jwt_identity()
    new_access_token = create_access_token(identity=user_id)
    return jsonify({"access_token": new_access_token}), 200