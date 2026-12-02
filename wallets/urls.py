from django.urls import path
from .views import wallets_view, wallet_detail_view

urlpatterns = [
    path("", wallets_view),
    path("<int:pk>/", wallet_detail_view),
]