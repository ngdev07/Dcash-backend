from django.db import IntegrityError
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Wallet
from .serializers import WalletInputSerializer, WalletOutputSerializer


@api_view(["GET", "POST"])
def wallets_view(request):
    if request.method == "GET":
        wallets = Wallet.objects.filter(user=request.user)
        return Response(WalletOutputSerializer(wallets, many=True).data)

    # POST
    serializer = WalletInputSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    data = serializer.validated_data

    if data["type"] == Wallet.Type.PHYSICAL:
        if Wallet.objects.filter(
            user=request.user, type=Wallet.Type.PHYSICAL
        ).exists():
            return Response(
                {"detail": "Un seul compte physique est autorisé."},
                status=status.HTTP_400_BAD_REQUEST,
            )

    try:
        wallet = Wallet.objects.create(
            user=request.user,
            name=data["name"],
            type=data["type"],
            number=data.get("number", ""),
        )
    except IntegrityError:
        return Response(
            {"detail": "Un seul compte physique est autorisé."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    return Response(
        WalletOutputSerializer(wallet).data,
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET", "PATCH", "DELETE"])
def wallet_detail_view(request, pk):
    wallet = get_object_or_404(Wallet, pk=pk, user=request.user)

    if request.method == "GET":
        return Response(WalletOutputSerializer(wallet).data)

    if request.method == "DELETE":
        if wallet.type == Wallet.Type.PHYSICAL:
            return Response(
                {"detail": "Le compte physique ne peut pas être supprimé."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        wallet.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    # PATCH
    serializer = WalletInputSerializer(data=request.data, partial=True)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    data = serializer.validated_data

    if "type" in data and data["type"] == Wallet.Type.PHYSICAL:
        if wallet.type != Wallet.Type.PHYSICAL:
            if Wallet.objects.filter(
                user=request.user, type=Wallet.Type.PHYSICAL
            ).exists():
                return Response(
                    {"detail": "Un seul compte physique est autorisé."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

    for field in ("name", "type", "number"):
        if field in data:
            setattr(wallet, field, data[field])

    try:
        wallet.save()
    except IntegrityError:
        return Response(
            {"detail": "Un seul compte physique est autorisé."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    return Response(WalletOutputSerializer(wallet).data)