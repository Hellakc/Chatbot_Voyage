
import re


def clean_text(text):

    # Vérifier que l'entrée est une chaîne de caractères
    if not isinstance(text, str):
        return ""

    # Supprimer les espaces au début et à la fin
    text = text.strip()

    # Supprimer les URL
    text = re.sub(
        r"https?://\S+|www\.\S+",
        "",
        text
    )

    # Supprimer les caractères de contrôle
    text = re.sub(
        r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]",
        "",
        text
    )

    # Remplacer plusieurs espaces par un seul espace
    text = re.sub(r"\s+", " ", text)

    # Supprimer les espaces restants au début et à la fin
    text = text.strip()

    return text


def validate_text(text, min_length=2):

    if not text:
        return {
            "valid": False,
            "reason": "empty_message"
        }

    if len(text) < min_length:
        return {
            "valid": False,
            "reason": "message_too_short"
        }

    return {
        "valid": True,
        "reason": "valid_message"
    }


if __name__ == "__main__":

    examples = [
        "   Bonjour, je veux réserver un hôtel   ",
        "Je veux réserver un hôtel https://example.com",
        "   نحب نمشي لتونس   ",
        "",
        "  ?  "
    ]

    for text in examples:

        cleaned = clean_text(text)
        validation = validate_text(cleaned)

        print("\nTexte original :", repr(text))
        print("Texte nettoyé :", repr(cleaned))
        print("Validation :", validation)
