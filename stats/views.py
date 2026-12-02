from datetime import date , datetime

from django.db.models import Sum
from django.db.models.functions import TruncDay, TruncMonth, TruncWeek
from rest_framework.decorators import api_view
from rest_framework.response import Response

from wallets.models import Wallet
from transactions.models import Transaction
from transactions.serializers import TransactionOutputSerializer
from .serializers import DashboardOutputSerializer
from django.http import HttpResponse
from .pdf_export import generate_transactions_pdf

@api_view(["GET"])
def dashboard_view(request):
    user = request.user

    # 1) Total des actifs (somme des soldes de tous les wallets)
    total_assets = (
        Wallet.objects.filter(user=user).aggregate(s=Sum("balance"))["s"] or 0
    )

    # 2) Dépenses du mois en cours
    today = date.today()
    first_of_month = today.replace(day=1)
    month_expenses = (
        Transaction.objects
        .filter(
            user=user,
            type=Transaction.Type.EXPENSE,
            occurred_at__date__gte=first_of_month,
        )
        .aggregate(s=Sum("amount"))["s"] or 0
    )

    # 3) 10 dernières transactions
    recent = Transaction.objects.filter(user=user)[:10]

    payload = {
        "total_assets": total_assets,
        "month_expenses": month_expenses,
        "recent_transactions": TransactionOutputSerializer(recent, many=True).data,
    }
    return Response(DashboardOutputSerializer(payload).data)


@api_view(["GET"])
def stats_by_period_view(request):
    period = request.query_params.get("period", "day")

    trunc_map = {
        "day": TruncDay,
        "week": TruncWeek,
        "month": TruncMonth,
    }
    if period not in trunc_map:
        return Response(
            {"detail": "period doit être 'day', 'week' ou 'month'."},
            status=400,
        )

    trunc = trunc_map[period]

    qs = (
        Transaction.objects
        .filter(user=request.user, type=Transaction.Type.EXPENSE)
        .annotate(bucket=trunc("occurred_at"))
        .values("bucket")
        .annotate(total=Sum("amount"))
        .order_by("bucket")
    )

    return Response([
        {"date": row["bucket"], "total": row["total"]}
        for row in qs
    ])


@api_view(["GET"])
def stats_by_category_view(request):
    qs = (
        Transaction.objects
        .filter(user=request.user, type=Transaction.Type.EXPENSE)
        .values("category__name")
        .annotate(total=Sum("amount"))
        .order_by("-total")
    )

    return Response([
        {
            "category": row["category__name"] or "Sans catégorie",
            "total": row["total"],
        }
        for row in qs
    ])


@api_view(["GET"])
def export_pdf_view(request):
    period = request.query_params.get("period", "month")
    if period not in ("day", "week", "month", "all"):
        return Response(
            {"detail": "period doit être 'day', 'week', 'month' ou 'all'."},
            status=400,
        )

    ref_date_str = request.query_params.get("date")
    if ref_date_str:
        try:
            ref_date = datetime.strptime(ref_date_str, "%Y-%m-%d").date()
        except ValueError:
            return Response(
                {"detail": "date doit être au format YYYY-MM-DD."},
                status=400,
            )
    else:
        ref_date = date.today()

    buffer = generate_transactions_pdf(request.user, period, ref_date)

    response = HttpResponse(buffer.getvalue(), content_type="application/pdf")
    filename = f"dcash_{period}_{ref_date.strftime('%Y-%m-%d')}.pdf"
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response