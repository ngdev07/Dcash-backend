from django.contrib.auth import authenticate, get_user_model
from django.db import IntegrityError
from django.db.models import Count, Sum
from rest_framework import status
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny,  IsAdminUser
from rest_framework_simplejwt.tokens import RefreshToken
from django.conf import settings
from rest_framework_simplejwt.exceptions import TokenError
from .serializers import LoginInputSerializer, RegisterInputSerializer, UserOutputSerializer


User = get_user_model()
@api_view(["POST"])
@permission_classes([AllowAny])
def register_view(request):
    serializer = RegisterInputSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    data = serializer.validated_data

    try:
        user = User(username=data["username"], phone=data.get("phone", ""))
        user.set_password(data["password"])
        user.save()
    except IntegrityError:
        return Response(
            {"detail": "Ce nom d'utilisateur est déjà pris."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    return Response(
        {"user": UserOutputSerializer(user).data},
        status=status.HTTP_201_CREATED,
    )




@api_view(["POST"])
@permission_classes([AllowAny])
def login_view(request):
    serializer = LoginInputSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    data = serializer.validated_data
    user = authenticate(username=data["username"], password=data["password"])
    if user is None:
        return Response(
            {"detail": "Identifiants invalides."},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    refresh = RefreshToken.for_user(user)
    access = str(refresh.access_token)

    response = Response({"user": UserOutputSerializer(user).data})

    # Pose les cookies
    response.set_cookie(
        key=settings.AUTH_COOKIE_ACCESS,
        value=access,
        max_age=int(settings.SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"].total_seconds()),
        httponly=True,
        secure=settings.AUTH_COOKIE_SECURE,
        samesite=settings.AUTH_COOKIE_SAMESITE,
        path="/",
    )
    response.set_cookie(
        key=settings.AUTH_COOKIE_REFRESH,
        value=str(refresh),
        max_age=int(settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"].total_seconds()),
        httponly=True,
        secure=settings.AUTH_COOKIE_SECURE,
        samesite=settings.AUTH_COOKIE_SAMESITE,
        path="/",
    )
    return response


@api_view(["GET"])
def me_view(request):
    return Response(UserOutputSerializer(request.user).data)



@api_view(["POST"])
@permission_classes([AllowAny])
def refresh_view(request):
    token_str = request.COOKIES.get(settings.AUTH_COOKIE_REFRESH)
    if not token_str:
        return Response(
            {"detail": "Refresh token manquant."},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    try:
        refresh = RefreshToken(token_str)
        new_access = str(refresh.access_token)
    except TokenError:
        return Response(
            {"detail": "Refresh token invalide ou expiré."},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    response = Response({"detail": "Access token renouvelé."})
    response.set_cookie(
        key=settings.AUTH_COOKIE_ACCESS,
        value=new_access,
        max_age=int(settings.SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"].total_seconds()),
        httponly=True,
        secure=settings.AUTH_COOKIE_SECURE,
        samesite=settings.AUTH_COOKIE_SAMESITE,
        path="/",
    )
    return response

@api_view(["GET"])
@permission_classes([IsAdminUser])
def admin_users_list_view(request):
    # On récupère tous les users et on compte leurs relations
    users = User.objects.annotate(
        transactions_count=Count('transactions', distinct=True),
        wallets_count=Count('wallets', distinct=True),
        total_balance=Sum('wallets__balance')  # Bonus : le solde total de l'utilisateur
    ).order_by("-date_joined")
    
    data = []
    for u in users:
        data.append({
            "id": u.id,
            "username": u.username,
            "phone": u.phone,
            "is_staff": u.is_staff,
            "is_active": u.is_active,
            "date_joined": u.date_joined,
            "last_login": u.last_login,
            "transactions_count": u.transactions_count,
            "wallets_count": u.wallets_count,
            "total_balance": u.total_balance or 0,
        })
    return Response(data)