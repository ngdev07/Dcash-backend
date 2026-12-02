from rest_framework import serializers


class DashboardOutputSerializer(serializers.Serializer):
    total_assets = serializers.DecimalField(max_digits=14, decimal_places=2)
    month_expenses = serializers.DecimalField(max_digits=14, decimal_places=2)
    recent_transactions = serializers.ListField()