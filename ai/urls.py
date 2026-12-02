from django.urls import path
from .views import parse_message_view, transcribe_view, predictions_view

urlpatterns = [
    path("parse/", parse_message_view),
    path("transcribe/", transcribe_view),
    path("predictions/", predictions_view),
]