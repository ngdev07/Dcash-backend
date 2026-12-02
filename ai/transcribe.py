from .client import get_client


def transcribe_audio(file):
    """Transcrit un fichier audio (whisper-1)."""
    client = get_client()
    response = client.audio.transcriptions.create(
        model="whisper-large-v3",
        file=file,
    )
    return response.text