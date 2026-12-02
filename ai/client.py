# ai/client.py
from django.conf import settings
from openai import OpenAI

_client = None

def get_client():
    global _client
    if _client is None:
        # On utilise la clé Groq depuis settings
        api_key = getattr(settings, "GROQ_API_KEY", "")
        if not api_key:
            raise RuntimeError("GROQ_API_KEY non configurée.")
        
        # C'est ici que tout se joue : on change l'URL de base
        _client = OpenAI(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1"
        )
    return _client