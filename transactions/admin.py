from django.contrib import admin
from .models import Transaction


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = (
        "occurred_at", "user", "type", "amount", "fees", "category",
        "source_wallet", "destination_wallet",
    )
    list_filter = ("type", "category")
    search_fields = ("user__username", "motif")
    date_hierarchy = "occurred_at"
    list_select_related = ("user", "category", "source_wallet", "destination_wallet")
    
    readonly_fields = ("created_at",)