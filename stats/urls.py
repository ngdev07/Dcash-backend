from django.urls import path
from .views import (
    dashboard_view, stats_by_period_view, stats_by_category_view,
    export_pdf_view,
)
from .admin_views import platform_stats_view  # <-- Nouvel import

urlpatterns = [
    path("dashboard/", dashboard_view),
    path("stats/by-period/", stats_by_period_view),
    path("stats/by-category/", stats_by_category_view),
    path("export/pdf/", export_pdf_view),
    path("admin/stats/", platform_stats_view),  # <-- Nouvelle route
]