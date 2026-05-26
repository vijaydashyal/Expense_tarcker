"""
Category management routes — CRUD for user-defined categories.
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Category

categories_bp = Blueprint("categories", __name__)


@categories_bp.route("/", methods=["GET", "POST"])
@jwt_required()
def categories():
    user_id = int(get_jwt_identity())

    if request.method == "POST":
        data = request.get_json()
        if not data.get("name") or not data.get("type"):
            return jsonify({"error": "Name and type are required"}), 400

        cat = Category(
            user_id = user_id,
            name    = data["name"].strip(),
            type    = data["type"],       # 'expense' or 'income'
            color   = data.get("color", "#6366f1")
        )
        db.session.add(cat)
        db.session.commit()
        return jsonify({"message": "Category created", "category": cat.to_dict()}), 201

    # GET — optionally filter by type
    query = Category.query.filter_by(user_id=user_id)
    cat_type = request.args.get("type")
    if cat_type:
        query = query.filter_by(type=cat_type)
    return jsonify({"categories": [c.to_dict() for c in query.all()]}), 200


@categories_bp.route("/<int:cat_id>", methods=["PUT", "DELETE"])
@jwt_required()
def category_detail(cat_id):
    user_id = int(get_jwt_identity())
    cat     = Category.query.filter_by(id=cat_id, user_id=user_id).first_or_404()

    if request.method == "PUT":
        data = request.get_json()
        if "name"  in data: cat.name  = data["name"].strip()
        if "color" in data: cat.color = data["color"]
        db.session.commit()
        return jsonify({"message": "Category updated", "category": cat.to_dict()}), 200

    if request.method == "DELETE":
        db.session.delete(cat)
        db.session.commit()
        return jsonify({"message": "Category deleted"}), 200
