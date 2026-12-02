from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from budgets.models import SavingsGoal
from categories.models import Category
from wallets.models import Wallet
from .models import Transaction
from .serializers import (
    ExpenseInputSerializer, DepositInputSerializer, SavingInputSerializer,
    WithdrawalInputSerializer, TransferInputSerializer,
    TransactionOutputSerializer,
)
from . import services


@api_view(["GET"])
def transactions_list_view(request):
    qs = Transaction.objects.filter(user=request.user)

    if t := request.query_params.get("type"):
        qs = qs.filter(type=t)
    if c := request.query_params.get("category"):
        qs = qs.filter(category_id=c)
    if w := request.query_params.get("wallet"):
        qs = qs.filter(source_wallet_id=w) | qs.filter(destination_wallet_id=w)
    if d := request.query_params.get("date"):
        qs = qs.filter(occurred_at__date=d)

    return Response(TransactionOutputSerializer(qs, many=True).data)


@api_view(["GET"])
def transaction_detail_view(request, pk):
    tx = get_object_or_404(Transaction, pk=pk, user=request.user)
    return Response(TransactionOutputSerializer(tx).data)


@api_view(["POST"])
def expense_create_view(request):
    serializer = ExpenseInputSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    data = serializer.validated_data

    wallet = get_object_or_404(Wallet, pk=data["wallet_id"], user=request.user)

    category = None
    if data.get("category_id"):
        category = get_object_or_404(
            Category, pk=data["category_id"], user=request.user
        )

    try:
        tx = services.create_expense(
            request.user,
            amount=data["amount"], wallet=wallet, category=category,
            motif=data.get("motif", ""), occurred_at=data["occurred_at"],
        )
    except ValidationError as e:
        return Response(
            {"detail": e.messages[0]}, status=status.HTTP_400_BAD_REQUEST
        )

    return Response(
        TransactionOutputSerializer(tx).data, status=status.HTTP_201_CREATED
    )


@api_view(["POST"])
def deposit_create_view(request):
    serializer = DepositInputSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    data = serializer.validated_data

    wallet = get_object_or_404(Wallet, pk=data["wallet_id"], user=request.user)

    try:
        tx = services.create_deposit(
            request.user,
            amount=data["amount"], wallet=wallet,
            motif=data.get("motif", ""), occurred_at=data["occurred_at"],
        )
    except ValidationError as e:
        return Response(
            {"detail": e.messages[0]}, status=status.HTTP_400_BAD_REQUEST
        )

    return Response(
        TransactionOutputSerializer(tx).data, status=status.HTTP_201_CREATED
    )


@api_view(["POST"])
def withdrawal_create_view(request):
    serializer = WithdrawalInputSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    data = serializer.validated_data

    wallet = get_object_or_404(Wallet, pk=data["wallet_id"], user=request.user)

    try:
        tx = services.create_withdrawal(
            request.user,
            amount=data["amount"], fees=data.get("fees", 0), wallet=wallet,
            motif=data.get("motif", ""), occurred_at=data["occurred_at"],
        )
    except ValidationError as e:
        return Response(
            {"detail": e.messages[0]}, status=status.HTTP_400_BAD_REQUEST
        )

    return Response(
        TransactionOutputSerializer(tx).data, status=status.HTTP_201_CREATED
    )


@api_view(["POST"])
def transfer_create_view(request):
    serializer = TransferInputSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    data = serializer.validated_data

    source = get_object_or_404(
        Wallet, pk=data["source_id"], user=request.user
    )
    destination = get_object_or_404(
        Wallet, pk=data["destination_id"], user=request.user
    )

    try:
        tx = services.create_transfer(
            request.user,
            amount=data["amount"], fees=data.get("fees", 0),
            source=source, destination=destination,
            motif=data.get("motif", ""), occurred_at=data["occurred_at"],
        )
    except ValidationError as e:
        return Response(
            {"detail": e.messages[0]}, status=status.HTTP_400_BAD_REQUEST
        )

    return Response(
        TransactionOutputSerializer(tx).data, status=status.HTTP_201_CREATED
    )


@api_view(["POST"])
def saving_create_view(request):
    serializer = SavingInputSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    data = serializer.validated_data

    source = get_object_or_404(
        Wallet, pk=data["wallet_id"], user=request.user
    )
    goal = get_object_or_404(
        SavingsGoal, pk=data["goal_id"], user=request.user
    )

    try:
        tx = services.create_saving(
            request.user,
            amount=data["amount"], source=source, goal=goal,
            motif=data.get("motif", ""), occurred_at=data["occurred_at"],
        )
    except ValidationError as e:
        return Response(
            {"detail": e.messages[0]}, status=status.HTTP_400_BAD_REQUEST
        )

    return Response(
        TransactionOutputSerializer(tx).data,
        status=status.HTTP_201_CREATED,
    )