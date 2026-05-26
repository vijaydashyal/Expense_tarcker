"""
Flask application entry point.
Registers all blueprints, initializes DB, configures JWT and CORS.

Run:
    python app.py
"""

import os
import sys
import io

from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from config import Config
from models import db


# ─────────────────────────────────────────────────────────────
# App Factory
# ─────────────────────────────────────────────────────────────
def create_app():
    app = Flask(__name__)

    # Load configuration
    app.config.from_object(Config)

    # ─────────────────────────────────────────────────────────
    # Create required directories
    # ─────────────────────────────────────────────────────────
    db_path = app.config["SQLALCHEMY_DATABASE_URI"].replace("sqlite:///", "")
    db_folder = os.path.dirname(db_path)

    if db_folder:
        os.makedirs(db_folder, exist_ok=True)

    os.makedirs(app.config.get("REPORTS_DIR", "reports"), exist_ok=True)

    # ─────────────────────────────────────────────────────────
    # Initialize Extensions
    # ─────────────────────────────────────────────────────────
    db.init_app(app)
    JWTManager(app)

    CORS(
        app,
        resources={r"/api/*": {"origins": Config.CORS_ORIGINS}},
        supports_credentials=True
    )

    # ─────────────────────────────────────────────────────────
    # Register Blueprints
    # ─────────────────────────────────────────────────────────
    from auth import auth_bp
    from routes.expenses import expenses_bp
    from routes.income import income_bp
    from routes.budgets import budgets_bp
    from routes.categories import categories_bp
    from routes.dashboard import dashboard_bp
    from routes.reports import reports_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(expenses_bp, url_prefix="/api/expenses")
    app.register_blueprint(income_bp, url_prefix="/api/income")
    app.register_blueprint(budgets_bp, url_prefix="/api/budgets")
    app.register_blueprint(categories_bp, url_prefix="/api/categories")
    app.register_blueprint(dashboard_bp, url_prefix="/api/dashboard")
    app.register_blueprint(reports_bp, url_prefix="/api/reports")

    # ─────────────────────────────────────────────────────────
    # Home Route
    # ─────────────────────────────────────────────────────────
    @app.route("/")
    def home():
        return jsonify({
            "message": "Personal Expense Tracker Backend Running Successfully 🚀",
            "status": "success"
        }), 200

    # ─────────────────────────────────────────────────────────
    # Health Check Route
    # ─────────────────────────────────────────────────────────
    @app.route("/api/health")
    def health():
        return jsonify({
            "status": "ok",
            "message": "Expense Tracker API is running 🚀"
        }), 200

    # ─────────────────────────────────────────────────────────
    # Error Handlers
    # ─────────────────────────────────────────────────────────
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "error": "Resource not found"
        }), 404

    @app.errorhandler(500)
    def server_error(error):
        return jsonify({
            "error": "Internal server error"
        }), 500

    # ─────────────────────────────────────────────────────────
    # Create Database Tables
    # ─────────────────────────────────────────────────────────
    with app.app_context():
        db.create_all()
        print("[OK] Database tables created successfully")

    return app


# ─────────────────────────────────────────────────────────────
# Run Application
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":

    # Fix Unicode printing in Windows terminal
    sys.stdout = io.TextIOWrapper(
        sys.stdout.buffer,
        encoding="utf-8",
        errors="replace"
    )

    app = create_app()

    print("[START] Expense Tracker Backend running...")
    print("[URL] Local:   http://127.0.0.1:5000")
    print("[URL] Network: http://0.0.0.0:5000")

    app.run(
        debug=True,
        host="0.0.0.0",
        port=5000
    )