from rest_framework import serializers
from .models import Category


class CategoryInputSerializer(serializers.Serializer):
    """Forme du JSON entrant."""
    name = serializers.CharField(max_length=60)
    color = serializers.CharField(max_length=20, required=False, allow_blank=True)
    icon = serializers.CharField(max_length=40, required=False, allow_blank=True)


class CategoryOutputSerializer(serializers.ModelSerializer):
    """Forme du JSON sortant."""
    class Meta:
        model = Category
        fields = ("id", "name", "color", "icon", "is_default", "created_at")
        read_only_fields = ("id", "is_default", "created_at")