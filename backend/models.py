"""
SQLAlchemy ORM models for the Expense Tracker application.
Defines: User, Expense, Income, Category, Budget tables.
"""
from datetime import datetime, date
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    """Stores registered user accounts."""
    __tablename__ = "users"

    id            = db.Column(db.Integer, primary_key=True)
    name          = db.Column(db.String(100), nullable=False)
    email         = db.Column(db.String(150), unique=True, nullable=False)
    password      = db.Column(db.String(255), nullable=False)  # bcrypt hash
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships for easy querying
    expenses      = db.relationship("Expense",  backref="user", lazy=True, cascade="all, delete-orphan")
    incomes       = db.relationship("Income",   backref="user", lazy=True, cascade="all, delete-orphan")
    categories    = db.relationship("Category", backref="user", lazy=True, cascade="all, delete-orphan")
    budgets       = db.relationship("Budget",   backref="user", lazy=True, cascade="all, delete-orphan")

    def to_dict(self):
        return {"id": self.id, "name": self.name, "email": self.email, "created_at": self.created_at.isoformat()}


class Expense(db.Model):
    """Records individual expense transactions."""
    __tablename__ = "expenses"

    id          = db.Column(db.Integer, primary_key=True)
    user_id     = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    amount      = db.Column(db.Float, nullable=False)
    category    = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(500), default="")
    date        = db.Column(db.Date, nullable=False, default=date.today)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id, "user_id": self.user_id,
            "amount": self.amount, "category": self.category,
            "description": self.description,
            "date": self.date.isoformat() if self.date else None,
            "created_at": self.created_at.isoformat()
        }


class Income(db.Model):
    """Records individual income transactions."""
    __tablename__ = "income"

    id          = db.Column(db.Integer, primary_key=True)
    user_id     = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    amount      = db.Column(db.Float, nullable=False)
    source      = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(500), default="")
    date        = db.Column(db.Date, nullable=False, default=date.today)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id, "user_id": self.user_id,
            "amount": self.amount, "source": self.source,
            "description": self.description,
            "date": self.date.isoformat() if self.date else None,
            "created_at": self.created_at.isoformat()
        }


class Category(db.Model):
    """User-defined expense/income categories with colors."""
    __tablename__ = "categories"

    id      = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    name    = db.Column(db.String(100), nullable=False)
    type    = db.Column(db.String(20), nullable=False)   # 'expense' or 'income'
    color   = db.Column(db.String(20), default="#6366f1") # hex color

    def to_dict(self):
        return {"id": self.id, "user_id": self.user_id, "name": self.name, "type": self.type, "color": self.color}


class Budget(db.Model):
    """Monthly budget limits per category."""
    __tablename__ = "budgets"

    id           = db.Column(db.Integer, primary_key=True)
    user_id      = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    category     = db.Column(db.String(100), nullable=False)
    limit_amount = db.Column(db.Float, nullable=False)
    period       = db.Column(db.String(20), default="monthly")  # 'monthly' / 'yearly'
    month        = db.Column(db.Integer, nullable=False)  # 1-12
    year         = db.Column(db.Integer, nullable=False)

    def to_dict(self):
        return {
            "id": self.id, "user_id": self.user_id,
            "category": self.category, "limit_amount": self.limit_amount,
            "period": self.period, "month": self.month, "year": self.year
        }
