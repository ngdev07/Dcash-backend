from io import BytesIO
from datetime import date, timedelta
from decimal import Decimal
from django.db.models import Sum
from django.template.loader import render_to_string
from xhtml2pdf import pisa  # <-- Nouvel import

from transactions.models import Transaction
from wallets.models import Wallet
from budgets.models import Budget, SavingsGoal
from ai.predictions import predict_next_period

def _format_currency(amount):
    if amount is None or amount == 0:
        return "0 FCFA"
    return f"{amount:,.0f} FCFA".replace(",", " ")

def generate_transactions_pdf(user, period="month", ref_date=None):
    if ref_date is None:
        ref_date = date.today()

    qs = Transaction.objects.filter(user=user).select_related(
        "category", "source_wallet", "destination_wallet"
    )
    
    if period == "day":
        qs = qs.filter(occurred_at__date=ref_date)
        period_label = f"Journée du {ref_date.strftime('%d/%m/%Y')}"
    elif period == "week":
        start = ref_date - timedelta(days=ref_date.weekday())
        end = start + timedelta(days=6)
        qs = qs.filter(occurred_at__date__gte=start, occurred_at__date__lte=end)
        period_label = f"Semaine du {start.strftime('%d/%m')} au {end.strftime('%d/%m/%Y')}"
    elif period == "month":
        qs = qs.filter(occurred_at__year=ref_date.year, occurred_at__month=ref_date.month)
        period_label = f"Mois de {ref_date.strftime('%B %Y')}"
    else:
        period_label = "Toutes les transactions"

    transactions_data = []
    total_expenses = Decimal(0)
    
    for tx in qs:
        sign = "+" if tx.type in ["deposit", "saving"] else "-"
        if tx.type == "expense":
            total_expenses += tx.amount
            
        if tx.type == "transfer":
            compte = f"{tx.source_wallet.name if tx.source_wallet else ''} → {tx.destination_wallet.name if tx.destination_wallet else ''}"
        elif tx.destination_wallet:
            compte = tx.destination_wallet.name
        else:
            compte = tx.source_wallet.name if tx.source_wallet else "—"

        transactions_data.append({
            "date_str": tx.occurred_at.strftime("%d/%m · %H:%M"),
            "motif": tx.motif or "—",
            "category": tx.category.name if tx.category else "—",
            "compte": compte,
            "amount_str": f"{sign} {_format_currency(tx.amount)}",
            "is_positive": sign == "+"
        })

    total_assets = Wallet.objects.filter(user=user).aggregate(s=Sum("balance"))["s"] or Decimal(0)
    total_savings = SavingsGoal.objects.filter(user=user, is_completed=False).aggregate(s=Sum("target_amount"))["s"] or Decimal(0)
    
    wallets_data = [
        {"name": w.name, "balance": _format_currency(w.balance)}
        for w in Wallet.objects.filter(user=user).order_by("-balance")
    ]

    budgets = Budget.objects.filter(
        user=user, month__year=ref_date.year, month__month=ref_date.month
    ).select_related("category")
    
    budgets_data = []
    for b in budgets:
        spent = qs.filter(category=b.category, type=Transaction.Type.EXPENSE).aggregate(s=Sum("amount"))["s"] or 0
        pct = int((spent / b.amount * 100)) if b.amount else 0
        budgets_data.append({
            "category": b.category.name,
            "progress": pct,
            "spent": _format_currency(spent),
            "amount": _format_currency(b.amount),
            "is_warning": pct >= 80,
        })

    predictions = predict_next_period(user, days_back=30)
    top_goal = SavingsGoal.objects.filter(user=user, is_completed=False).first()
    
    goal_data = None
    if top_goal:
        goal_data = {
            "title": top_goal.title,
            "target": _format_currency(top_goal.target_amount),
            "saved": _format_currency(0),
            "progress": 0,
        }

    context = {
        "user": user,
        "period_label": period_label,
        "export_date": date.today().strftime("%d/%m/%Y"),
        "total_assets": _format_currency(total_assets),
        "total_expenses": _format_currency(total_expenses),
        "total_savings": _format_currency(total_savings),
        "wallets": wallets_data,
        "budgets": budgets_data,
        "transactions": transactions_data,
        "prediction_amount": _format_currency(predictions.get("total_predicted_30_days", 0)),
        "top_goal": goal_data,
    }

    html_string = render_to_string("pdf_report.html", context)
    
    # --- Rendu avec xhtml2pdf ---
    pdf_buffer = BytesIO()
    pisa_status = pisa.CreatePDF(html_string, dest=pdf_buffer)
    
    if pisa_status.err:
        raise Exception("Erreur lors de la génération du PDF avec xhtml2pdf.")
        
    pdf_buffer.seek(0)
    return pdf_buffer