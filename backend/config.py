"""
Configuration settings for the Expense Tracker Flask backend.
"""
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_DIR = os.path.join(BASE_DIR, "database")

class Config:
    # Secret key for JWT signing — change in production!
    SECRET_KEY = os.environ.get("SECRET_KEY", "expense-tracker-super-secret-key-2024")
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "jwt-secret-expense-tracker-2024")

    # SQLite database path
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(DB_DIR, 'expense_tracker.db')}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # JWT token expiry
    JWT_ACCESS_TOKEN_EXPIRES = 86400  # 24 hours in seconds

    # CORS allowed origins
    CORS_ORIGINS = ["http://localhost:3000", "http://127.0.0.1:3000"]

    # Report output directory
    REPORTS_DIR = os.path.join(BASE_DIR, "..", "reports")
