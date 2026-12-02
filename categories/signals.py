from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Category

DEFAULT_CATEGORIES = [
    ("Alimentation", "utensils", "#F97316"),
    ("Éducation",    "graduation-cap", "#3B82F6"),
    ("Transport",    "car", "#10B981"),
    ("Connexion",    "wifi", "#8B5CF6"),
    ("Paris sportif","trophy", "#EF4444"),
    ("Divers",       "shapes", "#6B7280"),
]


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_default_categories(sender, instance, created, **kwargs):
    if created:
        Category.objects.bulk_create([
            Category(user=instance, name=name, icon=icon, color=color, is_default=True)
            for name, icon, color in DEFAULT_CATEGORIES
        ])