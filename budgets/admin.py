from django.contrib import admin
from .models import Budget, SavingsGoal


@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    list_display = ("user", "category", "amount", "month")
    list_filter = ("month",)
    search_fields = ("user__username", "category__name")


@admin.register(SavingsGoal)
class SavingsGoalAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "target_amount", "deadline", "is_completed")
    list_filter = ("is_completed",)
    search_fields = ("title", "user__username")