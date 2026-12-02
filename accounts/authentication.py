from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework import HTTP_HEADER_ENCODING
from django.conf import settings


class CookieJWTAuthentication(JWTAuthentication):
    """JWTAuthentication qui lit aussi le token depuis un cookie."""

    def get_header(self, request):
        # 1) D'abord le header classique (Authorization: Bearer ...)
        header = super().get_header(request)
        if header is not None:
            return header

        # 2) Sinon, le cookie
        token = request.COOKIES.get(settings.AUTH_COOKIE_ACCESS)
        if not token:
            return None

        # 3) SimpleJWT attend le format "Bearer <token>" encodé
        return f"Bearer {token}".encode(HTTP_HEADER_ENCODING)