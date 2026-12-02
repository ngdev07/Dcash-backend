import json
from datetime import datetime

from .client import get_client

SYSTEM_PROMPT = """Tu es un assistant qui extrait des données structurées d'une phrase \
d'un utilisateur d'une app de gestion de dépenses (Dcash, monnaie FCFA).

Tu dois renvoyer UNIQUEMENT un objet JSON avec exactement ces clés :
- "suggested_type": "expense" (dépense), "deposit" (entrée d'argent), "transfer", \
"withdrawal", ou null si incertain
- "amount": nombre décimal (sans devise) ou null
- "category_name": un nom de catégorie parmi ["Alimentation","Éducation","Transport",\
"Connexion","Paris sportif","Divers"] ou null
- "occurred_at": date ISO 8601 "YYYY-MM-DDTHH:MM:SS" (heure par défaut 12:00:00) ou null
- "confidence": entier 0-3 (3 = tout détecté, 0 = rien compris)

Règles :
- Ne mets JAMAIS de texte avant ou après le JSON.
- Si un champ est ambigu, mets null plutôt qu'inventer.
- Aujourd'hui = {today}. "Hier" = la veille. "Avant-hier" = 2 jours avant.
- "balles", "briques", "F", "FCFA", "francs", "cfa" = FCFA.
- Le motif exact de la transaction n'est pas à extraire, on le garde côté front.
"""


def parse_message(text):
    """Appelle OpenAI pour extraire les données structurées d'une phrase."""
    client = get_client()

    today = datetime.now().strftime("%Y-%m-%d")

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT.replace("{today}", today)},
            {"role": "user", "content": text},
        ],
        temperature=0,
        response_format={"type": "json_object"},
    )

    raw = response.choices[0].message.content
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return {
            "suggested_type": None,
            "amount": None,
            "category_name": None,
            "occurred_at": None,
            "motif": text.strip(),
            "confidence": 0,
            "error": "Réponse IA non parseable.",
        }

    return {
        "suggested_type": data.get("suggested_type"),
        "amount": str(data["amount"]) if data.get("amount") is not None else None,
        "category_name": data.get("category_name"),
        "occurred_at": data.get("occurred_at"),
        "motif": text.strip(),
        "confidence": int(data.get("confidence") or 0),
    }