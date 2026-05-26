"""
Expense CRUD routes with search, filter, and sort support.
All endpoints are JWT-protected.
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import date
from models import db, Expense

expenses_bp = Blueprint("expenses", __name__)


# ─── List / Create ────────────────────────────────────────────────────────────
@expenses_bp.route("/", methods=["GET", "POST"])
@jwt_required()
def expenses():
    user_id = int(get_jwt_identity())

    if request.method == "POST":
        data = request.get_json()
        if not data.get("amount") or not data.get("category"):
            return jsonify({"error": "Amount and category are required"}), 400

        exp = Expense(
            user_id     = user_id,
            amount      = float(data["amount"]),
            category    = data["category"],
            description = data.get("description", ""),
            date        = date.fromisoformat(data["date"]) if data.get("date") else date.today()
        )
        db.session.add(exp)
        db.session.commit()
        return jsonify({"message": "Expense added", "expense": exp.to_dict()}), 201

    # GET — filter, search, sort
    query = Expense.query.filter_by(user_id=user_id)

    # Category filter
    category = request.args.get("category")
    if category:
        query = query.filter(Expense.category == category)

    # Date range filter
    date_from = request.args.get("date_from")
    date_to   = request.args.get("date_to")
    if date_from:
        query = query.filter(Expense.date >= date.fromisoformat(date_from))
    if date_to:
        query = query.filter(Expense.date <= date.fromisoformat(date_to))

    # Month/Year filter
    month = request.args.get("month")
    year  = request.args.get("year")
    if month and year:
        from sqlalchemy import extract
        query = query.filter(
            extract("month", Expense.date) == int(month),
            extract("year",  Expense.date) == int(year)
        )

    # Search in description
    search = request.args.get("search")
    if search:
        query = query.filter(Expense.description.ilike(f"%{search}%"))

    # Min/Max amount filter
    min_amount = request.args.get("min_amount")
    max_amount = request.args.get("max_amount")
    if min_amount:
        query = query.filter(Expense.amount >= float(min_amount))
    if max_amount:
        query = query.filter(Expense.amount <= float(max_amount))

    # Sorting
    sort_by  = request.args.get("sort_by", "date")
    sort_dir = request.args.get("sort_dir", "desc")
    sort_col = getattr(Expense, sort_by, Expense.date)
    query    = query.order_by(sort_col.desc() if sort_dir == "desc" else sort_col.asc())

    # Pagination
    page     = int(request.args.get("page", 1))
    per_page = int(request.args.get("per_page", 50))
    paginated = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        "expenses": [e.to_dict() for e in paginated.items],
        "total": paginated.total,
        "pages": paginated.pages,
        "page": page
    }), 200


# ─── Read / Update / Delete ───────────────────────────────────────────────────
@expenses_bp.route("/<int:expense_id>", methods=["GET", "PUT", "DELETE"])
@jwt_required()
def expense_detail(expense_id):
    user_id = int(get_jwt_identity())
    exp     = Expense.query.filter_by(id=expense_id, user_id=user_id).first_or_404()

    if request.method == "GET":
        return jsonify(exp.to_dict()), 200

    if request.method == "PUT":
        data = request.get_json()
        if "amount"      in data: exp.amount      = float(data["amount"])
        if "category"    in data: exp.category    = data["category"]
        if "description" in data: exp.description = data["description"]
        if "date"        in data: exp.date        = date.fromisoformat(data["date"])
        db.session.commit()
        return jsonify({"message": "Expense updated", "expense": exp.to_dict()}), 200

    if request.method == "DELETE":
        db.session.delete(exp)
        db.session.commit()
        return jsonify({"message": "Expense deleted"}), 200
