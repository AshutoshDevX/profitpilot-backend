from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models.user_profile import UserProfile
from app.models.user import User
from app.extensions import db

profile_bp = Blueprint("profile", __name__, url_prefix="/api")

@profile_bp.route("/profile", methods=["GET"])
@jwt_required()
def get_profile():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    profile = UserProfile.query.filter_by(user_id=user_id).first()

    return jsonify({
        "user_name": user.name if user else "User",
        "email": user.email if user else None,
        "company_name": profile.company_name if profile else None,
        "industry_type": profile.industry_type if profile else None,
        "company_stage": profile.company_stage if profile else None,
        "annual_turnover": profile.annual_turnover if profile else None
    })


@profile_bp.route("/profile", methods=["POST"])
@jwt_required()
def create_or_update_profile():
    user_id = get_jwt_identity()
    print( "user_id:::",user_id )
    print( "request.json:::",request.json )
    data = request.json

    # 🔍 Check if profile already exists
    profile = UserProfile.query.filter_by(user_id=user_id).first()

    if not profile:
        # 🆕 CREATE NEW PROFILE
        profile = UserProfile(
            user_id=user_id,
            company_name=data.get("company_name"),
            industry_type=data.get("industry_type"),
            company_stage=data.get("company_stage"),
            annual_turnover=data.get("annual_turnover", 0),
        )
        db.session.add(profile)
        message = "Profile created successfully"
    else:
        # 🔄 UPDATE EXISTING PROFILE
        profile.company_name = data.get("company_name")
        profile.industry_type = data.get("industry_type")
        profile.company_stage = data.get("company_stage")
        profile.annual_turnover = data.get("annual_turnover", 0)
        message = "Profile updated successfully"

    db.session.commit()

    return jsonify({"message": message}), 200

