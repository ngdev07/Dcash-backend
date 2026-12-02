from django.contrib import admin
from .models import Wallet


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "type", "balance", "created_at")
    list_filter = ("type",)
    search_fields = ("name", "user__username", "number")
    list_select_related = ("user",)