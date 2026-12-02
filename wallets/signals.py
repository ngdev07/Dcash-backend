from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Wallet


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_default_wallets(sender, instance, created, **kwargs):
    if created:
        Wallet.objects.create(
            user=instance,
            name="Espèces",
            type=Wallet.Type.PHYSICAL,
            balance=0,
        )
        Wallet.objects.create(
            user=instance,
            name="Épargne",
            type=Wallet.Type.SAVINGS,
            balance=0,
        )