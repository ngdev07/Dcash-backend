from django.conf import settings
from django.db import models


class Wallet(models.Model):
    class Type(models.TextChoices):
        PHYSICAL = "physical", "Physique"
        ORANGE_MONEY = "orange_money", "Orange Money"
        MTN_MONEY = "mtn_money", "MTN Money"
        BANK = "bank", "Bancaire"
        OTHER = "other", "Autre"
        SAVINGS = "savings", "Épargne"

    user = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name="wallets",)
    name = models.CharField(max_length=80)
    type = models.CharField(max_length=20, choices=Type.choices)
    number = models.CharField(max_length=40, blank=True)
    balance = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user"],
                condition=models.Q(type="physical"),
                name="unique_physical_wallet_per_user",
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.type})"