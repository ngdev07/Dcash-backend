from rest_framework import serializers
from .models import Transaction


class ExpenseInputSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=14, decimal_places=2)
    wallet_id = serializers.IntegerField()
    category_id = serializers.IntegerField(required=False, allow_null=True)
    motif = serializers.CharField(max_length=255, required=False, allow_blank=True)
    occurred_at = serializers.DateTimeField()


class DepositInputSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=14, decimal_places=2)
    wallet_id = serializers.IntegerField()
    motif = serializers.CharField(max_length=255, required=False, allow_blank=True)
    occurred_at = serializers.DateTimeField()


class WithdrawalInputSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=14, decimal_places=2)
    fees = serializers.DecimalField(
        max_digits=10, decimal_places=2, required=False, default=0
    )
    wallet_id = serializers.IntegerField()
    motif = serializers.CharField(max_length=255, required=False, allow_blank=True)
    occurred_at = serializers.DateTimeField()


class TransferInputSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=14, decimal_places=2)
    fees = serializers.DecimalField(
        max_digits=10, decimal_places=2, required=False, default=0
    )
    source_id = serializers.IntegerField()
    destination_id = serializers.IntegerField()
    motif = serializers.CharField(max_length=255, required=False, allow_blank=True)
    occurred_at = serializers.DateTimeField()


class TransactionOutputSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    source_wallet_name = serializers.CharField(
        source="source_wallet.name", read_only=True
    )
    destination_wallet_name = serializers.CharField(
        source="destination_wallet.name", read_only=True
    )

    class Meta:
        model = Transaction
        fields = (
            "id", "type", "amount", "fees",
            "category", "category_name",
            "source_wallet", "source_wallet_name",
            "destination_wallet", "destination_wallet_name",
            "goal", "motif", "occurred_at", "created_at",
        )

class SavingInputSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=14, decimal_places=2)
    wallet_id = serializers.IntegerField()          # wallet source
    goal_id = serializers.IntegerField()
    motif = serializers.CharField(max_length=255, required=False, allow_blank=True)
    occurred_at = serializers.DateTimeField()