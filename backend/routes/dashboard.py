"""
Dashboard analytics endpoint — aggregated stats for the current user.
Returns: total income, total expenses, balance, recent transactions, monthly summaries.
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import extract, func
from models import db, Expense, Income, Budget
from datetime import datetime, date

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/", methods=["GET"])
@jwt_required()
def dashboard():
    user_id = int(get_jwt_identity())
    now     = datetime.now()
    month   = int(request.args.get("month", now.month))
    year    = int(request.args.get("year",  now.year))

    # ── Total income & expenses for the selected month ─────────────────────────
    total_income = db.session.query(func.sum(Income.amount)).filter(
        Income.user_id == user_id,
        extract("month", Income.date) == month,
        extract("year",  Income.date) == year
    ).scalar() or 0

    total_expenses = db.session.query(func.sum(Expense.amount)).filter(
        Expense.user_id == user_id,
        extract("month", Expense.date) == month,
        extract("year",  Expense.date) == year
    ).scalar() or 0

    # ── All-time totals ────────────────────────────────────────────────────────
    all_income   = db.session.query(func.sum(Income.amount)).filter_by(user_id=user_id).scalar() or 0
    all_expenses = db.session.query(func.sum(Expense.amount)).filter_by(user_id=user_id).scalar() or 0

    # ── Category-wise expenses (current month) ─────────────────────────────────
    cat_expenses = db.session.query(
        Expense.category, func.sum(Expense.amount).label("total")
    ).filter(
        Expense.user_id == user_id,
        extract("month", Expense.date) == month,
        extract("year",  Expense.date) == year
    ).group_by(Expense.category).all()

    # ── Recent 10 transactions (combined expenses + income, sorted by date) ────
    recent_expenses = Expense.query.filter_by(user_id=user_id).order_by(Expense.date.desc()).limit(5).all()
    recent_income   = Income.query.filter_by(user_id=user_id).order_by(Income.date.desc()).limit(5).all()

    recent = []
    for e in recent_expenses:
        d = e.to_dict(); d["transaction_type"] = "expense"
        recent.append(d)
    for i in recent_income:
        d = i.to_dict(); d["transaction_type"] = "income"
        recent.append(d)
    recent.sort(key=lambda x: x["date"], reverse=True)
    recent = recent[:10]

    # ── Last 6 months trend ───────────────────────────────────────────────────
    monthly_trend = []
    for i in range(5, -1, -1):
        # Calculate month offset
        m = month - i
        y = year
        while m <= 0:
            m += 12; y -= 1

        inc = db.session.query(func.sum(Income.amount)).filter(
            Income.user_id == user_id,
            extract("month", Income.date) == m,
            extract("year",  Income.date) == y
        ).scalar() or 0

        exp = db.session.query(func.sum(Expense.amount)).filter(
            Expense.user_id == user_id,
            extract("month", Expense.date) == m,
            extract("year",  Expense.date) == y
        ).scalar() or 0

        monthly_trend.append({
            "month": m, "year": y,
            "label": date(y, m, 1).strftime("%b %Y"),
            "income": float(inc), "expenses": float(exp),
            "savings": float(inc) - float(exp)
        })

    return jsonify({
        "month": month, "year": year,
        "summary": {
            "total_income":    float(total_income),
            "total_expenses":  float(total_expenses),
            "balance":         float(total_income) - float(total_expenses),
            "savings_rate":    round((float(total_income) - float(total_expenses)) / float(total_income) * 100, 1) if total_income else 0,
            "all_time_income":   float(all_income),
            "all_time_expenses": float(all_expenses),
            "all_time_balance":  float(all_income) - float(all_expenses),
        },
        "category_breakdown": [{"category": c, "total": float(t)} for c, t in cat_expenses],
        "recent_transactions": recent,
        "monthly_trend": monthly_trend,
    }), 200
