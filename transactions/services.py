from decimal import Decimal
from django.db import transaction
from django.core.exceptions import ValidationError
from django.db.models.aggregates import Sum

from wallets.models import Wallet
from .models import Transaction


@transaction.atomic
def create_expense(user, *, amount, wallet, category, motif, occurred_at):
    amount = Decimal(amount)
    if wallet.balance < amount:
        raise ValidationError("Solde insuffisant.")
    wallet.balance -= amount
    wallet.save(update_fields=["balance"])
    return Transaction.objects.create(
        user=user, type=Transaction.Type.EXPENSE, amount=amount,
        source_wallet=wallet, category=category,
        motif=motif, occurred_at=occurred_at,
    )


@transaction.atomic
def create_deposit(user, *, amount, wallet, motif, occurred_at):
    amount = Decimal(amount)
    wallet.balance += amount
    wallet.save(update_fields=["balance"])
    return Transaction.objects.create(
        user=user, type=Transaction.Type.DEPOSIT, amount=amount,
        destination_wallet=wallet,
        motif=motif, occurred_at=occurred_at,
    )


@transaction.atomic
def create_withdrawal(user, *, amount, fees, wallet, motif, occurred_at):
    amount, fees = Decimal(amount), Decimal(fees)
    total = amount + fees
    if wallet.balance < total:
        raise ValidationError("Solde insuffisant (montant + frais).")
    wallet.balance -= total
    wallet.save(update_fields=["balance"])
    return Transaction.objects.create(
        user=user, type=Transaction.Type.WITHDRAWAL, amount=amount, fees=fees,
        source_wallet=wallet,
        motif=motif, occurred_at=occurred_at,
    )


@transaction.atomic
def create_transfer(user, *, amount, fees, source, destination, motif, occurred_at):
    amount, fees = Decimal(amount), Decimal(fees)
    total = amount + fees
    if source.balance < total:
        raise ValidationError("Solde insuffisant (montant + frais).")
    source.balance -= total
    destination.balance += amount
    source.save(update_fields=["balance"])
    destination.save(update_fields=["balance"])
    return Transaction.objects.create(
        user=user, type=Transaction.Type.TRANSFER, amount=amount, fees=fees,
        source_wallet=source, destination_wallet=destination,
        motif=motif, occurred_at=occurred_at,
    )


@transaction.atomic
def create_saving(user, *, amount, source, goal, motif, occurred_at):
    """
    Versement d'épargne :
      - débite le wallet source
      - crédite le wallet Épargne de l'utilisateur
      - lie la transaction au goal
    """
    amount = Decimal(amount)

    if source.balance < amount:
        raise ValidationError("Solde insuffisant.")

    savings_wallet = Wallet.objects.filter(
        user=user, type=Wallet.Type.SAVINGS
    ).first()
    if not savings_wallet:
        raise ValidationError("Aucun wallet Épargne configuré.")

    if savings_wallet.id == source.id:
        raise ValidationError(
            "Le wallet source doit être différent du wallet Épargne."
        )

    source.balance -= amount
    savings_wallet.balance += amount
    source.save(update_fields=["balance"])
    savings_wallet.save(update_fields=["balance"])

    tx = Transaction.objects.create(
        user=user, type=Transaction.Type.SAVING, amount=amount,
        source_wallet=source, destination_wallet=savings_wallet,
        goal=goal, motif=motif, occurred_at=occurred_at,
    )

    # Marquer le goal complété si la cible est atteinte
    saved_total = (
        Transaction.objects
        .filter(user=user, type=Transaction.Type.SAVING, goal=goal)
        .aggregate(s=Sum("amount"))["s"]
    ) or 0

    if saved_total >= goal.target_amount and not goal.is_completed:
        goal.is_completed = True
        goal.save(update_fields=["is_completed"])

    return tx