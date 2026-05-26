"""
Authentication routes: Register, Login, Logout.
Uses bcrypt for password hashing and JWT for session tokens.
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
import bcrypt
from models import db, User

auth_bp = Blueprint("auth", __name__)

# ─── Register ────────────────────────────────────────────────────────────────
@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    name     = data.get("name", "").strip()
    email    = data.get("email", "").strip().lower()
    password = data.get("password", "")

    # Basic validation
    if not name or not email or not password:
        return jsonify({"error": "Name, email and password are required"}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400
    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already registered"}), 409

    # Hash password with bcrypt
    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    user = User(name=name, email=email, password=hashed)
    db.session.add(user)
    db.session.commit()

    # Seed default categories for the new user
    _seed_default_categories(user.id)

    token = create_access_token(identity=str(user.id))
    return jsonify({"message": "Registration successful", "token": token, "user": user.to_dict()}), 201


# ─── Login ────────────────────────────────────────────────────────────────────
@auth_bp.route("/login", methods=["POST"])
def login():
    data     = request.get_json()
    email    = data.get("email", "").strip().lower()
    password = data.get("password", "")

    user = User.query.filter_by(email=email).first()
    if not user or not bcrypt.checkpw(password.encode("utf-8"), user.password.encode("utf-8")):
        return jsonify({"error": "Invalid email or password"}), 401

    token = create_access_token(identity=str(user.id))
    return jsonify({"message": "Login successful", "token": token, "user": user.to_dict()}), 200


# ─── Get Current User ─────────────────────────────────────────────────────────
@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def me():
    user_id = int(get_jwt_identity())
    user    = User.query.get_or_404(user_id)
    return jsonify(user.to_dict()), 200


# ─── Update Profile ───────────────────────────────────────────────────────────
@auth_bp.route("/profile", methods=["PUT"])
@jwt_required()
def update_profile():
    user_id = int(get_jwt_identity())
    user    = User.query.get_or_404(user_id)
    data    = request.get_json()

    if "name" in data:
        user.name = data["name"].strip()
    if "password" in data and len(data["password"]) >= 6:
        user.password = bcrypt.hashpw(data["password"].encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    db.session.commit()
    return jsonify({"message": "Profile updated", "user": user.to_dict()}), 200


# ─── Seed Default Categories ──────────────────────────────────────────────────
def _seed_default_categories(user_id):
    """Create default expense & income categories for a new user."""
    from models import Category
    defaults = [
        # Expense categories
        {"name": "Food & Dining",    "type": "expense", "color": "#f97316"},
        {"name": "Transportation",   "type": "expense", "color": "#3b82f6"},
        {"name": "Shopping",         "type": "expense", "color": "#ec4899"},
        {"name": "Entertainment",    "type": "expense", "color": "#8b5cf6"},
        {"name": "Healthcare",       "type": "expense", "color": "#ef4444"},
        {"name": "Utilities",        "type": "expense", "color": "#14b8a6"},
        {"name": "Rent & Housing",   "type": "expense", "color": "#f59e0b"},
        {"name": "Education",        "type": "expense", "color": "#06b6d4"},
        {"name": "Others",           "type": "expense", "color": "#6b7280"},
        # Income categories
        {"name": "Salary",           "type": "income",  "color": "#22c55e"},
        {"name": "Freelance",        "type": "income",  "color": "#10b981"},
        {"name": "Business",         "type": "income",  "color": "#84cc16"},
        {"name": "Investments",      "type": "income",  "color": "#a3e635"},
        {"name": "Other Income",     "type": "income",  "color": "#4ade80"},
    ]
    for cat in defaults:
        db.session.add(Category(user_id=user_id, **cat))
    db.session.commit()
