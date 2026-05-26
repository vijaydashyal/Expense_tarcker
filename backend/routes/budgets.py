"""
Budget CRUD routes with real-time spending calculation and alerts.
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import extract, func
from models import db, Budget, Expense
from datetime import datetime

budgets_bp = Blueprint("budgets", __name__)


# ─── Helper: Get spent amount for a category/month/year ───────────────────────
def _get_spent(user_id, category, month, year):
    result = db.session.query(func.sum(Expense.amount)).filter(
        Expense.user_id  == user_id,
        Expense.category == category,
        extract("month", Expense.date) == month,
        extract("year",  Expense.date) == year
    ).scalar()
    return float(result or 0)


# ─── List / Create ────────────────────────────────────────────────────────────
@budgets_bp.route("/", methods=["GET", "POST"])
@jwt_required()
def budgets():
    user_id = int(get_jwt_identity())

    if request.method == "POST":
        data = request.get_json()
        if not data.get("category") or not data.get("limit_amount"):
            return jsonify({"error": "Category and limit_amount are required"}), 400

        now   = datetime.now()
        month = int(data.get("month", now.month))
        year  = int(data.get("year",  now.year))

        # Replace existing budget for same category/month/year
        existing = Budget.query.filter_by(
            user_id=user_id, category=data["category"], month=month, year=year
        ).first()

        if existing:
            existing.limit_amount = float(data["limit_amount"])
            existing.period       = data.get("period", "monthly")
            db.session.commit()
            budget = existing
        else:
            budget = Budget(
                user_id      = user_id,
                category     = data["category"],
                limit_amount = float(data["limit_amount"]),
                period       = data.get("period", "monthly"),
                month        = month,
                year         = year
            )
            db.session.add(budget)
            db.session.commit()

        spent   = _get_spent(user_id, budget.category, budget.month, budget.year)
        result  = budget.to_dict()
        result.update({"spent": spent, "remaining": budget.limit_amount - spent,
                        "percentage": round((spent / budget.limit_amount) * 100, 1) if budget.limit_amount else 0,
                        "alert": spent >= budget.limit_amount * 0.8})
        return jsonify({"message": "Budget saved", "budget": result}), 201

    # GET — list budgets for a month/year with spending info
    now   = datetime.now()
    month = int(request.args.get("month", now.month))
    year  = int(request.args.get("year",  now.year))

    budgets_list = Budget.query.filter_by(user_id=user_id, month=month, year=year).all()
    result = []
    for b in budgets_list:
        spent = _get_spent(user_id, b.category, b.month, b.year)
        d     = b.to_dict()
        d.update({
            "spent":      spent,
            "remaining":  b.limit_amount - spent,
            "percentage": round((spent / b.limit_amount) * 100, 1) if b.limit_amount else 0,
            "alert":      spent >= b.limit_amount * 0.8   # Alert at 80% usage
        })
        result.append(d)

    return jsonify({"budgets": result, "month": month, "year": year}), 200


# ─── Read / Update / Delete ───────────────────────────────────────────────────
@budgets_bp.route("/<int:budget_id>", methods=["GET", "PUT", "DELETE"])
@jwt_required()
def budget_detail(budget_id):
    user_id = int(get_jwt_identity())
    budget  = Budget.query.filter_by(id=budget_id, user_id=user_id).first_or_404()

    if request.method == "GET":
        spent = _get_spent(user_id, budget.category, budget.month, budget.year)
        d     = budget.to_dict()
        d.update({"spent": spent, "remaining": budget.limit_amount - spent,
                   "percentage": round((spent / budget.limit_amount) * 100, 1) if budget.limit_amount else 0,
                   "alert": spent >= budget.limit_amount * 0.8})
        return jsonify(d), 200

    if request.method == "PUT":
        data = request.get_json()
        if "limit_amount" in data: budget.limit_amount = float(data["limit_amount"])
        if "period"        in data: budget.period        = data["period"]
        db.session.commit()
        return jsonify({"message": "Budget updated", "budget": budget.to_dict()}), 200

    if request.method == "DELETE":
        db.session.delete(budget)
        db.session.commit()
        return jsonify({"message": "Budget deleted"}), 200
