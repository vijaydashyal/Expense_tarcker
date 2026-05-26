<<<<<<< HEAD
# 💰 Personal Expense Tracker with Reports

A full-stack personal finance management web application built with **React + Flask + SQLite**.

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+

### 1. Start the Backend (Flask — Port 5000)
```bash
cd backend
python -m pip install -r requirements.txt
python app.py
```

### 2. Start the Frontend (React — Port 3000)
```bash
cd frontend
npm install
npm run dev
```

### 3. Open in Browser
- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:5000/api/health

---

## 📁 Folder Structure

```
project/
├── backend/
│   ├── app.py              # Flask entry point
│   ├── config.py           # Configuration
│   ├── models.py           # SQLAlchemy ORM models
│   ├── auth.py             # JWT auth routes
│   ├── requirements.txt    # Python dependencies
│   ├── database/           # SQLite DB (auto-created)
│   └── routes/
│       ├── expenses.py     # Expense CRUD API
│       ├── income.py       # Income CRUD API
│       ├── budgets.py      # Budget CRUD + alerts
│       ├── categories.py   # Category management
│       ├── dashboard.py    # Dashboard analytics
│       └── reports.py      # Reports + PDF/CSV/Excel export
├── frontend/
│   ├── index.html
│   ├── vite.config.js
│   ├── package.json
│   └── src/
│       ├── App.jsx
│       ├── main.jsx
│       ├── index.css       # Full design system
│       ├── context/
│       │   ├── AuthContext.jsx
│       │   └── ThemeContext.jsx
│       ├── services/
│       │   └── api.js      # Axios + JWT interceptor
│       ├── components/
│       │   └── Sidebar.jsx
│       └── pages/
│           ├── Login.jsx
│           ├── Register.jsx
│           ├── Dashboard.jsx
│           ├── Expenses.jsx
│           ├── Income.jsx
│           ├── Budgets.jsx
│           └── Reports.jsx
└── README.md
```

---

## ✨ Features

| Feature | Details |
|---------|---------|
| 🔐 Authentication | JWT login/register, bcrypt passwords, auto-logout |
| 📊 Dashboard | Income/expense cards, 6-month trend chart, recent transactions |
| 💸 Expenses | Full CRUD, search, filter by category, sort by date/amount |
| 💰 Income | Full CRUD, filter by source, sort options |
| 🎯 Budgets | Monthly budgets per category, progress bars, 80% alerts |
| 📈 Reports | Bar/Line/Pie/Doughnut charts via Chart.js |
| 📄 Export | PDF (ReportLab), CSV, Excel (openpyxl) downloads |
| 🌙 Dark/Light | Theme toggle, persisted in localStorage |

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register new user |
| POST | `/api/auth/login` | Login + get JWT token |
| GET | `/api/auth/me` | Current user info |
| GET/POST | `/api/expenses/` | List / Add expense |
| GET/PUT/DELETE | `/api/expenses/<id>` | Read / Edit / Delete |
| GET/POST | `/api/income/` | List / Add income |
| GET/PUT/DELETE | `/api/income/<id>` | Read / Edit / Delete |
| GET/POST | `/api/budgets/` | List / Set budget |
| DELETE | `/api/budgets/<id>` | Delete budget |
| GET | `/api/categories/` | List categories |
| GET | `/api/dashboard/` | Dashboard analytics |
| GET | `/api/reports/monthly` | Monthly report data |
| GET | `/api/reports/trend` | 6-month trend data |
| GET | `/api/reports/export/pdf` | Download PDF report |
| GET | `/api/reports/export/csv` | Download CSV report |
| GET | `/api/reports/export/excel` | Download Excel report |

---

## 🗄️ Database Schema

```
users(id, name, email, password, created_at)
expenses(id, user_id, amount, category, description, date, created_at)
income(id, user_id, amount, source, description, date, created_at)
categories(id, user_id, name, type, color)
budgets(id, user_id, category, limit_amount, period, month, year)
```

---

## 🎨 Tech Stack

- **Frontend:** React 18, Vite, React Router v6, Chart.js, Axios
- **Backend:** Python Flask, Flask-JWT-Extended, Flask-SQLAlchemy
- **Database:** SQLite (auto-created at `backend/database/expense_tracker.db`)
- **Auth:** JWT tokens + bcrypt password hashing
- **Charts:** Chart.js via react-chartjs-2
- **Export:** ReportLab (PDF), Pandas + openpyxl (CSV/Excel)

---

## 🧪 Sample Data

On first registration, 14 default categories are automatically created:
- **Expense:** Food & Dining, Transportation, Shopping, Entertainment, Healthcare, Utilities, Rent & Housing, Education, Others
- **Income:** Salary, Freelance, Business, Investments, Other Income
=======
# Expense_tarcker
>>>>>>> 7f31aea56ba23bd3d68981bf35c478cedfb029e3
