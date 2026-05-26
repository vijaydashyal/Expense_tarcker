"""
Income CRUD routes.
All endpoints are JWT-protected.
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import date
from models import db, Income

income_bp = Blueprint("income", __name__)


# ─── List / Create ────────────────────────────────────────────────────────────
@income_bp.route("/", methods=["GET", "POST"])
@jwt_required()
def income_list():
    user_id = int(get_jwt_identity())

    if request.method == "POST":
        data = request.get_json()
        if not data.get("amount") or not data.get("source"):
            return jsonify({"error": "Amount and source are required"}), 400

        inc = Income(
            user_id     = user_id,
            amount      = float(data["amount"]),
            source      = data["source"],
            description = data.get("description", ""),
            date        = date.fromisoformat(data["date"]) if data.get("date") else date.today()
        )
        db.session.add(inc)
        db.session.commit()
        return jsonify({"message": "Income added", "income": inc.to_dict()}), 201

    # GET — filter & sort
    query = Income.query.filter_by(user_id=user_id)

    source = request.args.get("source")
    if source:
        query = query.filter(Income.source == source)

    date_from = request.args.get("date_from")
    date_to   = request.args.get("date_to")
    if date_from:
        query = query.filter(Income.date >= date.fromisoformat(date_from))
    if date_to:
        query = query.filter(Income.date <= date.fromisoformat(date_to))

    month = request.args.get("month")
    year  = request.args.get("year")
    if month and year:
        from sqlalchemy import extract
        query = query.filter(
            extract("month", Income.date) == int(month),
            extract("year",  Income.date) == int(year)
        )

    search = request.args.get("search")
    if search:
        query = query.filter(Income.description.ilike(f"%{search}%"))

    sort_by  = request.args.get("sort_by", "date")
    sort_dir = request.args.get("sort_dir", "desc")
    sort_col = getattr(Income, sort_by, Income.date)
    query    = query.order_by(sort_col.desc() if sort_dir == "desc" else sort_col.asc())

    page     = int(request.args.get("page", 1))
    per_page = int(request.args.get("per_page", 50))
    paginated = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        "income": [i.to_dict() for i in paginated.items],
        "total": paginated.total,
        "pages": paginated.pages,
        "page": page
    }), 200


# ─── Read / Update / Delete ───────────────────────────────────────────────────
@income_bp.route("/<int:income_id>", methods=["GET", "PUT", "DELETE"])
@jwt_required()
def income_detail(income_id):
    user_id = int(get_jwt_identity())
    inc     = Income.query.filter_by(id=income_id, user_id=user_id).first_or_404()

    if request.method == "GET":
        return jsonify(inc.to_dict()), 200

    if request.method == "PUT":
        data = request.get_json()
        if "amount"      in data: inc.amount      = float(data["amount"])
        if "source"      in data: inc.source      = data["source"]
        if "description" in data: inc.description = data["description"]
        if "date"        in data: inc.date        = date.fromisoformat(data["date"])
        db.session.commit()
        return jsonify({"message": "Income updated", "income": inc.to_dict()}), 200

    if request.method == "DELETE":
        db.session.delete(inc)
        db.session.commit()
        return jsonify({"message": "Income deleted"}), 200
