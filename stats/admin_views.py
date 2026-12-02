from datetime import date, timedelta
from django.db.models import Sum, Count
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from django.contrib.auth import get_user_model
from wallets.models import Wallet
from transactions.models import Transaction
from budgets.models import Budget, SavingsGoal

User = get_user_model()


@api_view(["GET"])
@permission_classes([IsAdminUser])  # Seuls les superadmins peuvent accéder
def platform_stats_view(request):
    # 1. Utilisateurs
    total_users = User.objects.count()
    users_last_7_days = User.objects.filter(
        created_at__gte=date.today() - timedelta(days=7)
    ).count()

    # 2. Comptes (Wallets)
    total_wallets = Wallet.objects.count()
    wallets_by_type = list(
        Wallet.objects.values("type")
        .annotate(count=Count("id"))
        .order_by("-count")
    )

    # 3. Volume financier (somme de tous les soldes de tous les wallets)
    total_money_in_circulation = Wallet.objects.aggregate(
        s=Sum("balance")
    )["s"] or 0

    # 4. Transactions
    total_transactions = Transaction.objects.count()
    transactions_by_type = list(
        Transaction.objects.values("type")
        .annotate(count=Count("id"))
        .order_by("-count")
    )
    
    # Volume total échangé (hors transferts internes pour ne pas compter double)
    total_volume_exchanged = Transaction.objects.filter(
        type__in=["expense", "deposit"]
    ).aggregate(s=Sum("amount"))["s"] or 0

    # 5. Budgets & Épargne
    total_budgets = Budget.objects.count()
    total_savings_goals = SavingsGoal.objects.count()
    total_savings_target = SavingsGoal.objects.aggregate(
        s=Sum("target_amount")
    )["s"] or 0

    return Response({
        "users": {
            "total": total_users,
            "new_last_7_days": users_last_7_days,
        },
        "wallets": {
            "total": total_wallets,
            "by_type": wallets_by_type,
        },
        "money": {
            "total_in_circulation": total_money_in_circulation,
            "total_volume_exchanged": total_volume_exchanged,
        },
        "transactions": {
            "total": total_transactions,
            "by_type": transactions_by_type,
        },
        "budgets": {
            "total": total_budgets,
            "savings_goals": total_savings_goals,
            "savings_target": total_savings_target,
        }
    })