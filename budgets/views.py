from django.db import IntegrityError
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from categories.models import Category
from .models import Budget, SavingsGoal
from .serializers import BudgetInputSerializer, BudgetOutputSerializer, SavingsGoalInputSerializer, SavingsGoalOutputSerializer


@api_view(["GET", "POST"])
def budgets_view(request):
    if request.method == "GET":
        budgets = Budget.objects.filter(user=request.user)
        return Response(BudgetOutputSerializer(budgets, many=True).data)

    # POST
    serializer = BudgetInputSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    data = serializer.validated_data

    category = get_object_or_404(
        Category, pk=data["category_id"], user=request.user
    )

    # On normalise le mois au 1er du mois (peu importe le jour envoyé)
    month = data["month"].replace(day=1)

    try:
        budget = Budget.objects.create(
            user=request.user,
            category=category,
            amount=data["amount"],
            month=month,
        )
    except IntegrityError:
        return Response(
            {"detail": "Un budget existe déjà pour cette catégorie ce mois-là."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    return Response(
        BudgetOutputSerializer(budget).data,
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET", "PATCH", "DELETE"])
def budget_detail_view(request, pk):
    budget = get_object_or_404(Budget, pk=pk, user=request.user)

    if request.method == "GET":
        return Response(BudgetOutputSerializer(budget).data)

    if request.method == "DELETE":
        budget.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    # PATCH
    serializer = BudgetInputSerializer(data=request.data, partial=True)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    data = serializer.validated_data

    if "category_id" in data:
        category = get_object_or_404(
            Category, pk=data["category_id"], user=request.user
        )
        budget.category = category
    if "amount" in data:
        budget.amount = data["amount"]
    if "month" in data:
        budget.month = data["month"].replace(day=1)

    try:
        budget.save()
    except IntegrityError:
        return Response(
            {"detail": "Un budget existe déjà pour cette catégorie ce mois-là."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    return Response(BudgetOutputSerializer(budget).data)


@api_view(["GET", "POST"])
def savings_goals_view(request):
    if request.method == "GET":
        goals = SavingsGoal.objects.filter(user=request.user)
        return Response(SavingsGoalOutputSerializer(goals, many=True).data)

    # POST
    serializer = SavingsGoalInputSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    data = serializer.validated_data

    goal = SavingsGoal.objects.create(
        user=request.user,
        title=data["title"],
        target_amount=data["target_amount"],
        deadline=data.get("deadline"),
    )

    return Response(
        SavingsGoalOutputSerializer(goal).data,
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET", "PATCH", "DELETE"])
def savings_goal_detail_view(request, pk):
    goal = get_object_or_404(SavingsGoal, pk=pk, user=request.user)

    if request.method == "GET":
        return Response(SavingsGoalOutputSerializer(goal).data)

    if request.method == "DELETE":
        goal.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    # PATCH
    serializer = SavingsGoalInputSerializer(data=request.data, partial=True)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    data = serializer.validated_data

    if "title" in data:
        goal.title = data["title"]
    if "target_amount" in data:
        goal.target_amount = data["target_amount"]
    if "deadline" in data:
        goal.deadline = data["deadline"]

    goal.save()
    return Response(SavingsGoalOutputSerializer(goal).data)