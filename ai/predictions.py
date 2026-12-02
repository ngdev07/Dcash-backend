from datetime import date, timedelta
from decimal import Decimal

from django.db.models import Sum
from django.db.models.functions import TruncDay

from transactions.models import Transaction


def predict_next_period(user, days_back=30):
    """
    Prédit les dépenses des prochains jours en se basant sur la moyenne
    journalière des `days_back` derniers jours, **par catégorie**.
    """
    since = date.today() - timedelta(days=days_back)

    qs = (
        Transaction.objects
        .filter(
            user=user,
            type=Transaction.Type.EXPENSE,
            occurred_at__date__gte=since,
        )
        .annotate(bucket=TruncDay("occurred_at"))
        .values("bucket", "category__name")
        .annotate(total=Sum("amount"))
    )

    # Regroupe : { "Transport": { total: 3000, jours_actifs: 5 }, ... }
    by_cat = {}
    for row in qs:
        name = row["category__name"] or "Sans catégorie"
        entry = by_cat.setdefault(name, {"total": Decimal("0"), "days": 0})
        entry["total"] += row["total"]
        entry["days"] += 1

    # Prédictions
    predictions = []
    for name, data in by_cat.items():
        daily_avg = data["total"] / data["days"] if data["days"] else Decimal("0")
        predictions.append({
            "category": name,
            "daily_average": daily_avg,
            "predicted_7_days": daily_avg * 7,
            "predicted_30_days": daily_avg * 30,
        })

    # Total global
    total_7 = sum(p["predicted_7_days"] for p in predictions) or Decimal("0")
    total_30 = sum(p["predicted_30_days"] for p in predictions) or Decimal("0")

    return {
        "period_days_back": days_back,
        "predictions": predictions,
        "total_predicted_7_days": total_7,
        "total_predicted_30_days": total_30,
    }