from rest_framework import status
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response

from .parser import parse_message
from .transcribe import transcribe_audio
from .predictions import predict_next_period


@api_view(["POST"])
def parse_message_view(request):
    text = request.data.get("text", "").strip()
    if not text:
        return Response(
            {"detail": "Champ 'text' requis."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        result = parse_message(text)
    except Exception as e:
        return Response(
            {"detail": f"Erreur IA : {e}"},
            status=status.HTTP_502_BAD_GATEWAY,
        )

    return Response(result)


@api_view(["POST"])
@parser_classes([MultiPartParser, FormParser])
def transcribe_view(request):
    audio = request.FILES.get("audio")
    if not audio:
        return Response(
            {"detail": "Fichier 'audio' requis (multipart/form-data)."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        text = transcribe_audio(audio)
    except Exception as e:
        return Response(
            {"detail": f"Erreur transcription : {e}"},
            status=status.HTTP_502_BAD_GATEWAY,
        )

    return Response({"text": text})


@api_view(["GET"])
def predictions_view(request):
    days_back = request.query_params.get("days", "30")
    try:
        days_back = int(days_back)
        if days_back < 1 or days_back > 365:
            raise ValueError
    except ValueError:
        return Response(
            {"detail": "Paramètre 'days' doit être un entier entre 1 et 365."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    return Response(predict_next_period(request.user, days_back=days_back))