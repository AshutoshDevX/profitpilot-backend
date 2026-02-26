from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models.budget_constraint import BudgetConstraint
from app.extensions import db

budget_bp = Blueprint("budget", __name__, url_prefix="/api")


# ✅ CREATE / UPDATE BUDGET
@budget_bp.route("/budget", methods=["POST"])
@jwt_required()
def set_budget():
    user_id = get_jwt_identity()
    data = request.get_json()

    budget = BudgetConstraint.query.filter_by(user_id=user_id).first()

    if not budget:
        budget = BudgetConstraint(user_id=user_id)

    budget.max_rd_spend = data.get("max_rd_spend")
    budget.max_marketing_spend = data.get("max_marketing_spend")
    budget.max_administration_cost = data.get("max_administration_cost")

    db.session.add(budget)
    db.session.commit()

    return jsonify({
        "message": "Budget constraints saved successfully"
    }), 200


# ✅ GET BUDGET
@budget_bp.route("/budget", methods=["GET"])
@jwt_required()
def get_budget():
    user_id = get_jwt_identity()

    budget = BudgetConstraint.query.filter_by(user_id=user_id).first()

    if not budget:
        return jsonify({}), 200

    return jsonify({
        "max_rd_spend": budget.max_rd_spend,
        "max_marketing_spend": budget.max_marketing_spend,
        "max_administration_cost": budget.max_administration_cost
    }), 200
