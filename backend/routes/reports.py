"""
Reports & Export routes.
- Monthly summary report
- Category breakdown
- Income vs Expense trend
- PDF export (ReportLab)
- CSV/Excel export (Pandas)
"""
import os, io
from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import extract, func
from models import db, Expense, Income, Budget
from datetime import datetime, date
import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (SimpleDocTemplate, Table, TableStyle,
                                Paragraph, Spacer, HRFlowable)

reports_bp = Blueprint("reports", __name__)


# ─── Monthly Report Data ──────────────────────────────────────────────────────
@reports_bp.route("/monthly", methods=["GET"])
@jwt_required()
def monthly_report():
    user_id = int(get_jwt_identity())
    now     = datetime.now()
    month   = int(request.args.get("month", now.month))
    year    = int(request.args.get("year",  now.year))

    # Expenses grouped by category
    cat_expenses = db.session.query(
        Expense.category, func.sum(Expense.amount).label("total"), func.count(Expense.id).label("count")
    ).filter(
        Expense.user_id == user_id,
        extract("month", Expense.date) == month,
        extract("year",  Expense.date) == year
    ).group_by(Expense.category).all()

    # Income grouped by source
    src_income = db.session.query(
        Income.source, func.sum(Income.amount).label("total"), func.count(Income.id).label("count")
    ).filter(
        Income.user_id == user_id,
        extract("month", Income.date) == month,
        extract("year",  Income.date) == year
    ).group_by(Income.source).all()

    total_expenses = sum(float(r.total) for r in cat_expenses)
    total_income   = sum(float(r.total) for r in src_income)

    # Daily spending breakdown
    daily_exp = db.session.query(
        Expense.date, func.sum(Expense.amount).label("total")
    ).filter(
        Expense.user_id == user_id,
        extract("month", Expense.date) == month,
        extract("year",  Expense.date) == year
    ).group_by(Expense.date).order_by(Expense.date).all()

    return jsonify({
        "month": month, "year": year,
        "label": date(year, month, 1).strftime("%B %Y"),
        "total_income":   total_income,
        "total_expenses": total_expenses,
        "savings":        total_income - total_expenses,
        "savings_rate":   round((total_income - total_expenses) / total_income * 100, 1) if total_income else 0,
        "category_breakdown": [
            {"category": r.category, "total": float(r.total), "count": r.count,
             "percentage": round(float(r.total) / total_expenses * 100, 1) if total_expenses else 0}
            for r in cat_expenses
        ],
        "income_breakdown": [
            {"source": r.source, "total": float(r.total), "count": r.count}
            for r in src_income
        ],
        "daily_expenses": [
            {"date": str(r.date), "total": float(r.total)} for r in daily_exp
        ]
    }), 200


# ─── Multi-Month Trend ────────────────────────────────────────────────────────
@reports_bp.route("/trend", methods=["GET"])
@jwt_required()
def trend_report():
    user_id = int(get_jwt_identity())
    months  = int(request.args.get("months", 6))
    now     = datetime.now()
    result  = []

    for i in range(months - 1, -1, -1):
        m = now.month - i
        y = now.year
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

        result.append({
            "month": m, "year": y,
            "label": date(y, m, 1).strftime("%b %Y"),
            "income": float(inc), "expenses": float(exp),
            "savings": float(inc) - float(exp)
        })

    return jsonify({"trend": result}), 200


# ─── Export CSV ───────────────────────────────────────────────────────────────
@reports_bp.route("/export/csv", methods=["GET"])
@jwt_required()
def export_csv():
    user_id = int(get_jwt_identity())
    now     = datetime.now()
    month   = request.args.get("month")
    year    = request.args.get("year")

    exp_q = Expense.query.filter_by(user_id=user_id)
    inc_q = Income.query.filter_by(user_id=user_id)

    if month and year:
        exp_q = exp_q.filter(extract("month", Expense.date) == int(month),
                              extract("year",  Expense.date) == int(year))
        inc_q = inc_q.filter(extract("month", Income.date) == int(month),
                              extract("year",  Income.date) == int(year))

    exp_rows = [{"Date": e.date, "Type": "Expense", "Category/Source": e.category,
                 "Amount": e.amount, "Description": e.description} for e in exp_q.all()]
    inc_rows = [{"Date": i.date, "Type": "Income",  "Category/Source": i.source,
                 "Amount": i.amount, "Description": i.description} for i in inc_q.all()]

    rows = sorted(exp_rows + inc_rows, key=lambda x: str(x["Date"]), reverse=True)
    df   = pd.DataFrame(rows)

    output = io.BytesIO()
    df.to_csv(output, index=False)
    output.seek(0)

    filename = f"expense_report_{month or 'all'}_{year or now.year}.csv"
    return send_file(output, mimetype="text/csv",
                     as_attachment=True, download_name=filename)


# ─── Export Excel ─────────────────────────────────────────────────────────────
@reports_bp.route("/export/excel", methods=["GET"])
@jwt_required()
def export_excel():
    user_id = int(get_jwt_identity())
    now     = datetime.now()
    month   = request.args.get("month")
    year    = request.args.get("year")

    exp_q = Expense.query.filter_by(user_id=user_id)
    inc_q = Income.query.filter_by(user_id=user_id)

    if month and year:
        exp_q = exp_q.filter(extract("month", Expense.date) == int(month),
                              extract("year",  Expense.date) == int(year))
        inc_q = inc_q.filter(extract("month", Income.date) == int(month),
                              extract("year",  Income.date) == int(year))

    exp_rows = [{"Date": str(e.date), "Type": "Expense", "Category": e.category,
                 "Amount": e.amount, "Description": e.description} for e in exp_q.all()]
    inc_rows = [{"Date": str(i.date), "Type": "Income",  "Category": i.source,
                 "Amount": i.amount, "Description": i.description} for i in inc_q.all()]

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        pd.DataFrame(exp_rows).to_excel(writer, sheet_name="Expenses", index=False)
        pd.DataFrame(inc_rows).to_excel(writer, sheet_name="Income",   index=False)
        combined = sorted(exp_rows + inc_rows, key=lambda x: x["Date"], reverse=True)
        pd.DataFrame(combined).to_excel(writer, sheet_name="All Transactions", index=False)
    output.seek(0)

    filename = f"expense_report_{month or 'all'}_{year or now.year}.xlsx"
    return send_file(output,
                     mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                     as_attachment=True, download_name=filename)


# ─── Export PDF ───────────────────────────────────────────────────────────────
@reports_bp.route("/export/pdf", methods=["GET"])
@jwt_required()
def export_pdf():
    user_id = int(get_jwt_identity())
    now     = datetime.now()
    month   = int(request.args.get("month", now.month))
    year    = int(request.args.get("year",  now.year))
    label   = date(year, month, 1).strftime("%B %Y")

    # Data
    expenses = Expense.query.filter(
        Expense.user_id == user_id,
        extract("month", Expense.date) == month,
        extract("year",  Expense.date) == year
    ).order_by(Expense.date.desc()).all()

    incomes = Income.query.filter(
        Income.user_id == user_id,
        extract("month", Income.date) == month,
        extract("year",  Income.date) == year
    ).order_by(Income.date.desc()).all()

    total_exp = sum(e.amount for e in expenses)
    total_inc = sum(i.amount for i in incomes)

    # Build PDF
    output  = io.BytesIO()
    doc     = SimpleDocTemplate(output, pagesize=A4,
                                 leftMargin=2*cm, rightMargin=2*cm,
                                 topMargin=2*cm, bottomMargin=2*cm)
    styles  = getSampleStyleSheet()
    title_s = ParagraphStyle("title", fontSize=20, textColor=colors.HexColor("#6366f1"),
                              fontName="Helvetica-Bold", spaceAfter=6)
    sub_s   = ParagraphStyle("sub",   fontSize=11, textColor=colors.HexColor("#64748b"),
                              fontName="Helvetica", spaceAfter=12)
    head_s  = ParagraphStyle("head",  fontSize=13, textColor=colors.HexColor("#1e293b"),
                              fontName="Helvetica-Bold", spaceBefore=12, spaceAfter=6)

    story = [
        Paragraph("💰 Personal Expense Tracker", title_s),
        Paragraph(f"Monthly Report — {label}", sub_s),
        HRFlowable(width="100%", thickness=1, color=colors.HexColor("#e2e8f0")),
        Spacer(1, 12),

        # Summary table
        Paragraph("Summary", head_s),
    ]

    summary_data = [
        ["Metric", "Amount"],
        ["Total Income",   f"₹{total_inc:,.2f}"],
        ["Total Expenses", f"₹{total_exp:,.2f}"],
        ["Net Savings",    f"₹{total_inc - total_exp:,.2f}"],
        ["Savings Rate",   f"{round((total_inc-total_exp)/total_inc*100,1) if total_inc else 0}%"],
    ]
    summary_table = Table(summary_data, colWidths=[8*cm, 6*cm])
    summary_table.setStyle(TableStyle([
        ("BACKGROUND",   (0,0), (-1,0),  colors.HexColor("#6366f1")),
        ("TEXTCOLOR",    (0,0), (-1,0),  colors.white),
        ("FONTNAME",     (0,0), (-1,0),  "Helvetica-Bold"),
        ("FONTSIZE",     (0,0), (-1,-1), 10),
        ("ROWBACKGROUNDS",(0,1),(-1,-1), [colors.HexColor("#f8fafc"), colors.white]),
        ("GRID",         (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ("ALIGN",        (1,0), (1,-1),  "RIGHT"),
        ("PADDING",      (0,0), (-1,-1), 8),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 16))

    # Expenses table
    if expenses:
        story.append(Paragraph("Expense Transactions", head_s))
        exp_data = [["Date", "Category", "Description", "Amount"]]
        for e in expenses:
            exp_data.append([str(e.date), e.category, e.description[:30], f"₹{e.amount:,.2f}"])
        exp_table = Table(exp_data, colWidths=[3*cm, 4*cm, 7*cm, 3*cm])
        exp_table.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#ef4444")),
            ("TEXTCOLOR",  (0,0), (-1,0), colors.white),
            ("FONTNAME",   (0,0), (-1,0), "Helvetica-Bold"),
            ("FONTSIZE",   (0,0), (-1,-1), 9),
            ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.HexColor("#fef2f2"), colors.white]),
            ("GRID",       (0,0), (-1,-1), 0.3, colors.HexColor("#fecaca")),
            ("ALIGN",      (3,0), (3,-1), "RIGHT"),
            ("PADDING",    (0,0), (-1,-1), 6),
        ]))
        story.append(exp_table)
        story.append(Spacer(1, 16))

    # Income table
    if incomes:
        story.append(Paragraph("Income Transactions", head_s))
        inc_data = [["Date", "Source", "Description", "Amount"]]
        for i in incomes:
            inc_data.append([str(i.date), i.source, i.description[:30], f"₹{i.amount:,.2f}"])
        inc_table = Table(inc_data, colWidths=[3*cm, 4*cm, 7*cm, 3*cm])
        inc_table.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#22c55e")),
            ("TEXTCOLOR",  (0,0), (-1,0), colors.white),
            ("FONTNAME",   (0,0), (-1,0), "Helvetica-Bold"),
            ("FONTSIZE",   (0,0), (-1,-1), 9),
            ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.HexColor("#f0fdf4"), colors.white]),
            ("GRID",       (0,0), (-1,-1), 0.3, colors.HexColor("#bbf7d0")),
            ("ALIGN",      (3,0), (3,-1), "RIGHT"),
            ("PADDING",    (0,0), (-1,-1), 6),
        ]))
        story.append(inc_table)

    story.append(Spacer(1, 20))
    story.append(Paragraph(f"Generated on {now.strftime('%d %B %Y, %I:%M %p')}",
                            ParagraphStyle("footer", fontSize=8, textColor=colors.HexColor("#94a3b8"))))

    doc.build(story)
    output.seek(0)
    return send_file(output, mimetype="application/pdf",
                     as_attachment=True,
                     download_name=f"report_{label.replace(' ','_')}.pdf")
