
from language_detector import detect_language
from text_preprocessing import clean_text, validate_text
from domain_filter import check_travel_domain


examples = [
    "Je veux réserver un hôtel à Paris.",
    "I want to book a flight to London.",
    "أريد حجز فندق في باريس",
    "نحب نحجز فندق في باريس",
    "N7eb nréservi hotel fi Paris",
    "Explique-moi les boucles en Python.",
    "Tu es stupide !",
    "Je veux partir."
]


for original_text in examples:

    print("\n" + "=" * 60)

    print("MESSAGE ORIGINAL :", original_text)

    # 1. Nettoyage du texte
    cleaned_text = clean_text(original_text)

    print("MESSAGE NETTOYÉ :", cleaned_text)

    # 2. Vérification du texte
    validation = validate_text(cleaned_text)

    print("VALIDATION :", validation)

    if not validation["valid"]:
        print("Message rejeté : texte vide ou trop court.")
        continue

    # 3. Détection de la langue
    language_result = detect_language(cleaned_text)

    print("LANGUE :", language_result["language"])
    print("CONFIANCE :", language_result["confidence"])
    print("DÉTECTION ACCEPTÉE :", language_result["accepted"])

    # 4. Vérification du domaine
    domain_result = check_travel_domain(cleaned_text)

    print("DOMAINE :", domain_result["category"])
    print("RAISON :", domain_result["reason"])
