from django.urls import path
from .views import budgets_view, budget_detail_view, savings_goal_detail_view, savings_goals_view

urlpatterns = [
    path("", budgets_view),
    path("<int:pk>/", budget_detail_view),
    path("goals/", savings_goals_view),  # New
    path("goals/<int:pk>/", savings_goal_detail_view),  # New
]