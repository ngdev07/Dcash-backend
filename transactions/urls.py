from django.urls import path
from .views import (
    saving_create_view, transactions_list_view, transaction_detail_view,
    expense_create_view, deposit_create_view,
    withdrawal_create_view, transfer_create_view,
)

urlpatterns = [
    path("", transactions_list_view),
    path("<int:pk>/", transaction_detail_view),
    path("expense/", expense_create_view),
    path("deposit/", deposit_create_view),
    path("withdrawal/", withdrawal_create_view),
    path("transfer/", transfer_create_view),
    path("saving/", saving_create_view),  # New endpoint for savings
]