from django.db.models import Sum
from rest_framework import serializers

from transactions.models import Transaction
from .models import Budget, SavingsGoal


class BudgetInputSerializer(serializers.Serializer):
    category_id = serializers.IntegerField()
    amount = serializers.DecimalField(max_digits=14, decimal_places=2)
    month = serializers.DateField(help_text="Format YYYY-MM-DD, ex. 2024-06-01")


class BudgetOutputSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    spent = serializers.SerializerMethodField()
    progress = serializers.SerializerMethodField()

    class Meta:
        model = Budget
        fields = (
            "id", "category", "category_name",
            "amount", "month", "spent", "progress",
        )

    def get_spent(self, obj):
        total = (
            Transaction.objects
            .filter(
                user=obj.user,
                type=Transaction.Type.EXPENSE,
                category=obj.category,
                occurred_at__year=obj.month.year,
                occurred_at__month=obj.month.month,
            )
            .aggregate(s=Sum("amount"))["s"]
        )
        return total or 0

    def get_progress(self, obj):
        if not obj.amount:
            return 0.0
        spent = self.get_spent(obj)
        return round(float(spent / obj.amount) * 100, 1)


    from django.db.models import Sum

from wallets.models import Wallet


class SavingsGoalInputSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=120)
    target_amount = serializers.DecimalField(max_digits=14, decimal_places=2)
    deadline = serializers.DateField(required=False, allow_null=True)


class SavingsGoalOutputSerializer(serializers.ModelSerializer):
    saved_amount = serializers.SerializerMethodField()
    progress = serializers.SerializerMethodField()

    class Meta:
        model = SavingsGoal
        fields = (
            "id", "title", "target_amount", "saved_amount",
            "deadline", "is_completed", "progress", "created_at",
        )

    def get_saved_amount(self, obj):
        total = (
            Transaction.objects
            .filter(
                user=obj.user,
                type=Transaction.Type.SAVING,
                goal=obj,
            )
            .aggregate(s=Sum("amount"))["s"]
        )
        return total or 0

    def get_progress(self, obj):
        if not obj.target_amount:
            return 0.0
        saved = self.get_saved_amount(obj)
        return round(float(saved / obj.target_amount) * 100, 1)