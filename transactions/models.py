from django.conf import settings
from django.db import models


class Transaction(models.Model):
    class Type(models.TextChoices):
        EXPENSE = "expense", "Dépense"
        DEPOSIT = "deposit", "Dépôt"
        WITHDRAWAL = "withdrawal", "Retrait"
        TRANSFER = "transfer", "Transfert"
        SAVING = "saving", "Épargne"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="transactions",
    )
    type = models.CharField(max_length=20, choices=Type.choices)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    fees = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    category = models.ForeignKey(
        "categories.Category",
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="transactions",
    )
    source_wallet = models.ForeignKey(
        "wallets.Wallet",
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="outgoing_transactions",
    )
    destination_wallet = models.ForeignKey(
        "wallets.Wallet",
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="incoming_transactions",
    )
    goal = models.ForeignKey(
        "budgets.SavingsGoal",
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="transactions",
    )
    motif = models.CharField(max_length=255, blank=True)
    occurred_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-occurred_at",)

    def __str__(self):
        return f"{self.type} {self.amount} - {self.user.username}"