from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, OTPCode


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "phone", "is_staff", "is_active", "created_at")
    list_filter = ("is_staff", "is_active")
    search_fields = ("username", "phone")
    ordering = ("-created_at",)
    
    fieldsets = UserAdmin.fieldsets + (
        ("Dcash", {"fields": ("phone", "accepted_terms", "accepted_privacy")}),
    )


@admin.register(OTPCode)
class OTPCodeAdmin(admin.ModelAdmin):
    list_display = ("user", "code", "is_used", "expires_at", "created_at")
    list_filter = ("is_used",)
    search_fields = ("user__username",)