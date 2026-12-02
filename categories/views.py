from django.db import IntegrityError
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Category
from .serializers import CategoryInputSerializer, CategoryOutputSerializer


@api_view(["GET", "POST"])
def categories_view(request):
    if request.method == "GET":
        categories = Category.objects.filter(user=request.user)
        return Response(CategoryOutputSerializer(categories, many=True).data)

    # POST
    serializer = CategoryInputSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    data = serializer.validated_data

    try:
        category = Category.objects.create(
            user=request.user,
            name=data["name"],
            color=data.get("color") or "#3DDC97",
            icon=data.get("icon", ""),
            is_default=False,
        )
    except IntegrityError:
        return Response(
            {"detail": "Une catégorie avec ce nom existe déjà."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    return Response(
        CategoryOutputSerializer(category).data,
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET", "PATCH", "DELETE"])
def category_detail_view(request, pk):
    category = get_object_or_404(Category, pk=pk, user=request.user)

    if request.method == "GET":
        return Response(CategoryOutputSerializer(category).data)

    if request.method == "DELETE":
        category.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    # PATCH
    serializer = CategoryInputSerializer(data=request.data, partial=True)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    data = serializer.validated_data

    if "name" in data:
        category.name = data["name"]
    if "color" in data:
        category.color = data["color"]
    if "icon" in data:
        category.icon = data["icon"]

    try:
        category.save()
    except IntegrityError:
        return Response(
            {"detail": "Une catégorie avec ce nom existe déjà."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    return Response(CategoryOutputSerializer(category).data)