from django.urls import path
from .views import categories_view, category_detail_view

urlpatterns = [
    path("", categories_view),
    path("<int:pk>/", category_detail_view),
]