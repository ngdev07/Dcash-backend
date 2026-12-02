from rest_framework import serializers
from .models import Wallet


class WalletInputSerializer(serializers.Serializer):
    """Forme du JSON entrant."""
    name = serializers.CharField(max_length=80)
    type = serializers.ChoiceField(choices=Wallet.Type.choices)
    number = serializers.CharField(max_length=40, required=False, allow_blank=True)


class WalletOutputSerializer(serializers.ModelSerializer):
    """Forme du JSON sortant."""
    class Meta:
        model = Wallet
        fields = ("id", "name", "type", "number", "balance", "created_at")
        read_only_fields = ("id", "balance", "created_at")