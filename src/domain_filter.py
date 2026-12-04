
import json
import re
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2:1b"

ALLOWED_CATEGORIES = [
    "travel_related",
    "off_topic",
    "insult",
    "uncertain"
]


def check_travel_domain(text):
    normalized = text.strip().lower()

    # 1. Demandes manifestement ambiguës
    ambiguous_patterns = [
        r"je veux voyager",
        r"je veux réserver",
        r"je veux partir(?:\s+\w+)?",
        r"je veux aller",
        r"i want to travel",
        r"i want to book(?: something)?",
        r"i want to leave(?:\s+\w+)?",
        r"i want to go",
        r"n7eb nsafar",
        r"nheb nsafar",
        r"n7eb na7جز",
    ]

    for pattern in ambiguous_patterns:
        if re.fullmatch(pattern + r"[.!?]*", normalized):
            return {
                "category": "uncertain",
                "reason": "The message is too ambiguous."
            }

    # 2. Questions clairement hors domaine
    off_topic_patterns = [
        r"\bpython\b",
        r"\bjava\b",
        r"\bprogramming\b",
        r"\bprogrammation\b",
        r"\bcode\b",
        r"\bmachine learning\b",
        r"\bintelligence artificielle\b",
        r"\bmathematics\b",
        r"\bmathématiques\b",
        r"\bboucles\b",
        r"\balgorithme\b",
    ]

    if any(re.search(pattern, normalized) for pattern in off_topic_patterns):
        return {
            "category": "off_topic",
            "reason": "The message concerns a non-travel topic."
        }

    # 3. Messages clairement liés au voyage
    travel_patterns = [
        r"\bhotel\b",
        r"\bhôtel\b",
        r"\bflight\b",
        r"\bvol\b",
        r"\bbillet\b",
        r"\breservation\b",
        r"\bréservation\b",
        r"\bannuler\b",
        r"\bannulation\b",
        r"\bcancel\b",
        r"\bcancellation\b",
        r"\bweather\b",
        r"\bmétéo\b",
        r"\btemps\b",
        r"\brestaurant\b",
        r"\bplats\b",
        r"\bgastronomie\b",
        r"\bcouscous\b",
        r"\bvacances\b",
        r"\bvoyage\b",
        r"\btravel\b",
        r"\btourism\b",
        r"\btourisme\b",
        r"\bparis\b",
        r"\brome\b",
        r"\btunis\b",
        r"\bsousse\b",
        r"\bghodwa\b",
        r"\bnesfer\b",
    ]

    if any(re.search(pattern, normalized) for pattern in travel_patterns):
        return {
            "category": "travel_related",
            "reason": "Travel-related keyword detected."
        }

    # 4. Ollama uniquement pour les cas difficiles
    prompt = f"""
Classify this message for a travel agency chatbot.

Choose exactly one category:
- travel_related
- off_topic
- insult
- uncertain

Rules:
- travel_related: clearly about travel, reservations, cancellation,
  destinations, tourism, gastronomy or destination weather.
- off_topic: clearly unrelated to travel.
- insult: contains an insult.
- uncertain: too vague to determine the purpose.

Return only JSON with exactly two keys:
category and reason.

Message: {text}
"""

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False,
                "format": "json",
                "options": {
                    "temperature": 0,
                    "seed": 42
                }
            },
            timeout=15
        )

        response.raise_for_status()

        classification = json.loads(response.json()["response"])

        category = classification.get("category", "uncertain")

        if category not in ALLOWED_CATEGORIES:
            category = "uncertain"

        return {
            "category": category,
            "reason": classification.get("reason", "")
        }

    except (
        requests.exceptions.RequestException,
        ValueError,
        KeyError,
        TypeError
    ) as error:
        return {
            "category": "uncertain",
            "reason": f"Classification error: {error}"
        }


if __name__ == "__main__":

    examples = [
        "Je veux réserver un hôtel à Rome.",
        "I want to book a flight to London.",
        "Quels sont les plats traditionnels tunisiens ?",
        "Quel temps fera-t-il demain à Paris ?",
        "Explique-moi le langage Python.",
        "Je veux partir.",
        "Je veux partir demain.",
        "Je veux partir en vacances à Istanbul.",
        "N7eb nréservi hotel fi Paris",
        "نحب نحجز فندق في باريس"
    ]

    for text in examples:
        result = check_travel_domain(text)
        print("\nMessage :", text)
        print("Catégorie :", result["category"])
        print("Raison :", result["reason"])
