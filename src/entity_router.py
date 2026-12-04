
import re

from src.ner_extractor import extract_entities
from src.date_normalizer import normalize_date


# ============================================================
# 1. Contextes pour identifier origine et destination
# ============================================================

ORIGIN_PATTERNS = [
    r"\bfrom\s+$",
    r"\bdeparting\s+from\s+$",
    r"\bstarting\s+from\s+$",
    r"\bde\s+$",
    r"\bdepuis\s+$",
    r"\bà\s+partir\s+de\s+$",
    r"\bmen\s+$",
    r"\bmin\s+$",
    r"من\s*$",
]

DESTINATION_PATTERNS = [
    r"\bto\s+$",
    r"\btowards?\s+$",
    r"\binto\s+$",
    r"\bvers\s+$",
    r"\bإلى\s*$",
    r"\bالى\s*$",
    r"\bila\s+$",
    r"\bil[aâ]\s+$",
    r"\bl\s+$",
    r"\bà\s+$",
]


TRAVEL_VERBS = [
    "travel", "go", "fly", "visit", "depart", "book a flight",
    "voyager", "aller", "partir", "voler", "réserver un vol",
    "nsafar", "nemchi", "nrou7", "nheb nsafar",
    "السفر", "أسافر", "اذهب", "أذهب", "رحلة", "أسافر",
]


GENERIC_HOTEL_WORDS = {
    "hotel", "hôtel", "hotels", "hôtels",
    "hotel name", "guesthouse",
}


# ============================================================
# 2. Fonctions générales
# ============================================================

def matches_context(patterns, context):
    for pattern in patterns:
        if re.search(pattern, context, flags=re.IGNORECASE):
            return True
    return False


def is_travel_context(text):
    text_lower = text.lower()
    return any(verb in text_lower for verb in TRAVEL_VERBS)


def get_number(value):
    """Convertit une chaîne numérique en entier si possible."""

    try:
        return int(value)
    except (ValueError, TypeError):
        return None


# ============================================================
# 3. Classification des localisations
# ============================================================

def classify_location_role(text, entity, intent):
    """
    Détermine si une localisation représente :
    ORIGIN, DESTINATION ou LOCATION.
    """

    if intent == "weather":
        return "LOCATION"

    start = entity["start"]
    context = text[max(0, start - 50):start]

    if matches_context(ORIGIN_PATTERNS, context):
        return "ORIGIN"

    if matches_context(DESTINATION_PATTERNS, context):

        # Pour un hôtel, "à Rome" représente le lieu de l'hôtel.
        hotel_context = re.search(
            r"\b(hôtel|hotel|accommodation|hébergement)\b",
            context,
            flags=re.IGNORECASE
        )

        if hotel_context:
            return "LOCATION"

        # "à Paris" peut être une destination si le message
        # décrit un déplacement.
        if re.search(r"\bà\s+$", context, flags=re.IGNORECASE):
            if not is_travel_context(text):
                return "LOCATION"

        return "DESTINATION"

    return "LOCATION"


# ============================================================
# 4. Extraction des nombres écrits en lettres
# ============================================================

NUMBER_WORDS = {
    # Anglais
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,

    # Français
    "un": 1,
    "une": 1,
    "deux": 2,
    "trois": 3,
    "quatre": 4,
    "cinq": 5,

    # Arabizi
    "wa7ed": 1,
    "wahed": 1,
    "we7ed": 1,
    "zouz": 2,
    "thnin": 2,
    "tnin": 2,
    "thletha": 3,
    "tletha": 3,
    "arba": 4,
    "arba3a": 4,
    "khamsa": 5,

    # Arabe
    "واحد": 1,
    "واحدة": 1,
    "اثنين": 2,
    "إثنين": 2,
    "اثنتين": 2,
    "اثنتان": 2,
    "ثلاثة": 3,
    "ثلاث": 3,
    "أربعة": 4,
    "اربعة": 4,
    "خمسة": 5,
}


def extract_number_before_words(text, keywords, max_value=20):
    """
    Cherche un nombre avant un mot indicateur.
    Exemple : 2 rooms, deux chambres, 3 adultes.
    """

    number_words_pattern = "|".join(
        re.escape(word)
        for word in sorted(NUMBER_WORDS, key=len, reverse=True)
    )

    numeric_pattern = r"\d+"
    number_pattern = rf"(?:{numeric_pattern}|{number_words_pattern})"

    keyword_pattern = "|".join(
        re.escape(word)
        for word in keywords
    )

    pattern = (
        rf"({number_pattern})\s*"
        rf"(?:{keyword_pattern})"
    )

    match = re.search(
        pattern,
        text,
        flags=re.IGNORECASE
    )

    if not match:
        return None

    raw_value = match.group(1).lower()

    if raw_value.isdigit():
        value = int(raw_value)
    else:
        value = NUMBER_WORDS.get(raw_value)

    if value is not None and 1 <= value <= max_value:
        return value

    return None


# ============================================================
# 5. Extraction du nombre de voyageurs
# ============================================================

PASSENGER_KEYWORDS = [
    "people", "persons", "passengers", "adults",
    "personnes", "voyageurs", "passagers",
    "مسافر", "مسافرين", "شخص", "أشخاص",
    "اشخاص", "راكبين",
    "nes",
]


def extract_passengers(text):
    """
    Extrait le nombre de voyageurs en anglais,
    français, arabe et Arabizi.
    """

    value = extract_number_before_words(
        text,
        PASSENGER_KEYWORDS
    )

    if value is not None:
        return value

    # Formes arabes implicites : لشخصين، شخصان...
    arabic_patterns = [
        (r"ل?شخصين", 2),
        (r"شخصان", 2),
        (r"لمسافرين", 2),
        (r"راكبين", 2),
    ]

    for pattern, number in arabic_patterns:
        if re.search(pattern, text):
            return number

    # Arabizi : pour zouz nes
    arabizi_match = re.search(
        r"\b(zouz|thnin|tnin|wa7ed|wahed|we7ed|"
        r"thletha|tletha|arba3a|arba|khamsa)"
        r"\s+(?:nes|personnes|passagers|passengers)\b",
        text,
        flags=re.IGNORECASE
    )

    if arabizi_match:
        return NUMBER_WORDS.get(arabizi_match.group(1).lower())

    return None


# ============================================================
# 6. Extraction du nombre de chambres
# ============================================================

def extract_rooms(text):
    return extract_number_before_words(
        text,
        [
            "rooms", "room",
            "chambres", "chambre",
            "غرف", "غرفة", "غرفات",
        ]
    )


# ============================================================
# 7. Extraction du budget
# ============================================================

def extract_budget(text):
    """
    Extrait un budget numérique.
    Exemples : budget 500 EUR, 800 euros, 1000 DT.
    """

    patterns = [
        r"\b(?:budget|maximum|max|under|moins de|environ|around)"
        r"\s*(?:de\s*)?(\d+(?:[.,]\d+)?)\s*"
        r"(EUR|€|DT|TND|USD|\$|euros?|dinars?)?\b",

        r"\b(\d+(?:[.,]\d+)?)\s*"
        r"(EUR|€|DT|TND|USD|\$|euros?|dinars?)\b",

        r"(?:ميزانية|بميزانية)\s*(\d+(?:[.,]\d+)?)\s*"
        r"(د\.ت|دينار|يورو)?",
    ]

    for pattern in patterns:
        match = re.search(
            pattern,
            text,
            flags=re.IGNORECASE
        )

        if match:
            amount = float(match.group(1).replace(",", "."))
            currency = match.group(2) if match.lastindex >= 2 else None

            return {
                "amount": amount,
                "currency": currency
            }

    return None


# ============================================================
# 8. Extraction de la catégorie de voiture
# ============================================================

def extract_vehicle_category(text):
    text_lower = text.lower()

    categories = {
        "economy": [
            "economy", "economic", "économique",
            "petite voiture", "small car",
        ],
        "compact": [
            "compact", "compacte",
        ],
        "suv": [
            "suv", "4x4", "tout terrain",
        ],
        "luxury": [
            "luxury", "luxury car", "luxe",
            "voiture de luxe",
        ],
        "family": [
            "family", "familiale", "family car",
        ],
    }

    for category, keywords in categories.items():
        for keyword in keywords:
            if keyword in text_lower:
                return category

    return None


# ============================================================
# 9. Extraction des entités et normalisation des dates
# ============================================================

def extract_request_entities(
    text,
    intent,
    language="en",
    sub_intent=None,
    reference_date=None
):
    """
    Combine GLiNER et les règles Python.

    Les dates sont conservées dans une liste afin de distinguer
    une date aller et une date retour.
    """

    detected = extract_entities(text)

    result = {
        "intent": intent,
        "sub_intent": sub_intent,

        "origin": None,
        "destination": None,
        "location": None,

        "date_text": None,
        "date_normalized": None,
        "dates": [],

        "departure_date": None,
        "return_date": None,
        "check_in_date": None,
        "check_out_date": None,
        "pickup_date": None,

        "time": None,
        "airline": None,
        "hotel": None,

        "passengers": extract_passengers(text),
        "rooms": extract_rooms(text),
        "budget": extract_budget(text),
        "vehicle_category": extract_vehicle_category(text),

        "all_entities": [],
        "missing_information": [],
    }

    locations = []
    date_entities = []

    # --------------------------------------------------------
    # Parcours des entités GLiNER
    # --------------------------------------------------------

    for entity in detected:

        label = entity["label"]
        value = entity["text"]

        enriched_entity = entity.copy()

        if label == "LOCATION":

            role = classify_location_role(
                text,
                entity,
                intent
            )

            enriched_entity["label"] = role
            locations.append((role, value))

        elif label == "DATE":

            normalized = normalize_date(
                value,
                language=language,
                reference_date=reference_date
            )

            date_entities.append({
                "text": value,
                "normalized": normalized,
                "start": entity["start"],
                "end": entity["end"],
            })

        elif label == "TIME":
            if result["time"] is None:
                result["time"] = value

        elif label == "AIRLINE":
            result["airline"] = value

        elif label == "HOTEL":
            if value.lower().strip() not in GENERIC_HOTEL_WORDS:
                result["hotel"] = value
            else:
                enriched_entity["label"] = "HOTEL_TYPE"

        result["all_entities"].append(enriched_entity)

    # --------------------------------------------------------
    # Affectation des localisations
    # --------------------------------------------------------

    for role, value in locations:

        if role == "ORIGIN" and result["origin"] is None:
            result["origin"] = value

        elif role == "DESTINATION" and result["destination"] is None:
            result["destination"] = value

        elif role == "LOCATION" and result["location"] is None:
            result["location"] = value

    # --------------------------------------------------------
    # Tri et conservation des dates
    # --------------------------------------------------------

    date_entities.sort(key=lambda item: item["start"])

    result["dates"] = date_entities

    if date_entities:
        result["date_text"] = date_entities[0]["text"]
        result["date_normalized"] = date_entities[0]["normalized"]

    valid_dates = [
        item["normalized"]
        for item in date_entities
        if item["normalized"] is not None
    ]

    # --------------------------------------------------------
    # Affectation des dates selon le type de réservation
    # --------------------------------------------------------

    if sub_intent == "hotel":

        if len(valid_dates) >= 1:
            result["check_in_date"] = valid_dates[0]

        if len(valid_dates) >= 2:
            result["check_out_date"] = valid_dates[1]

    elif sub_intent == "travel_package":

        if len(valid_dates) >= 1:
            result["departure_date"] = valid_dates[0]

        if len(valid_dates) >= 2:
            result["return_date"] = valid_dates[1]

    elif sub_intent == "car_rental":

        if len(valid_dates) >= 1:
            result["pickup_date"] = valid_dates[0]

        if len(valid_dates) >= 2:
            result["return_date"] = valid_dates[1]

    elif sub_intent == "flight":

        if len(valid_dates) >= 1:
            result["departure_date"] = valid_dates[0]

        if len(valid_dates) >= 2:
            result["return_date"] = valid_dates[1]

    # --------------------------------------------------------
    # Informations manquantes selon le type de réservation
    # --------------------------------------------------------

    missing = []

    if intent == "weather":

        if result["location"] is None:
            missing.append("location")

    elif intent == "reservation":

        if sub_intent == "flight":

            if result["origin"] is None:
                missing.append("origin")

            if result["destination"] is None:
                missing.append("destination")

            if result["departure_date"] is None:
                missing.append("departure_date")

            if result["passengers"] is None:
                missing.append("passengers")

        elif sub_intent == "hotel":

            if result["location"] is None and result["destination"] is None:
                missing.append("hotel_location")

            if result["check_in_date"] is None:
                missing.append("check_in_date")

            if result["check_out_date"] is None:
                missing.append("check_out_date")

            if result["passengers"] is None:
                missing.append("guests")

            if result["rooms"] is None:
                missing.append("rooms")

        elif sub_intent == "travel_package":

            if result["origin"] is None:
                missing.append("origin")

            if result["destination"] is None:
                missing.append("destination")

            if result["departure_date"] is None:
                missing.append("departure_date")

            if result["return_date"] is None:
                missing.append("return_date")

            if result["passengers"] is None:
                missing.append("travelers")

            if result["budget"] is None:
                missing.append("budget")

        elif sub_intent == "car_rental":

            if result["location"] is None and result["destination"] is None:
                missing.append("pickup_location")

            if result["pickup_date"] is None:
                missing.append("pickup_date")

            if result["return_date"] is None:
                missing.append("return_date")

            if result["vehicle_category"] is None:
                missing.append("vehicle_category")

        else:
            if result["date_normalized"] is None:
                missing.append("date")

    result["missing_information"] = missing

    return result


# ============================================================
# 10. Tests
# ============================================================

if __name__ == "__main__":

    examples = [
        {
            "text": (
                "I want to book a flight from Tunis to Paris "
                "tomorrow for 2 passengers"
            ),
            "intent": "reservation",
            "sub_intent": "flight",
            "language": "en",
        },
        {
            "text": (
                "Je veux réserver un hôtel à Rome "
                "du 25/12/2026 au 28/12/2026 "
                "pour deux personnes et 1 chambre"
            ),
            "intent": "reservation",
            "sub_intent": "hotel",
            "language": "fr",
        },
        {
            "text": (
                "I need a travel package from Tunis to Rome "
                "from 25/12/2026 to 30/12/2026 "
                "for 2 people with a budget of 800 EUR"
            ),
            "intent": "reservation",
            "sub_intent": "travel_package",
            "language": "en",
        },
        {
            "text": (
                "I want to rent an economy car in Tunis "
                "from 25/12/2026 to 28/12/2026"
            ),
            "intent": "reservation",
            "sub_intent": "car_rental",
            "language": "en",
        },
        {
            "text": "What's the weather in Sousse tomorrow?",
            "intent": "weather",
            "language": "en",
        },
    ]

    for example in examples:

        print("\n" + "=" * 65)
        print("MESSAGE :", example["text"])

        result = extract_request_entities(
            text=example["text"],
            intent=example["intent"],
            sub_intent=example.get("sub_intent"),
            language=example["language"],
            reference_date="2026-12-01",
        )

        print("ORIGIN :", result["origin"])
        print("DESTINATION :", result["destination"])
        print("LOCATION :", result["location"])
        print("DATES :", result["dates"])
        print("DEPARTURE DATE :", result["departure_date"])
        print("RETURN DATE :", result["return_date"])
        print("PICKUP DATE :", result["pickup_date"])
        print("CHECK-IN :", result["check_in_date"])
        print("CHECK-OUT :", result["check_out_date"])
        print("PASSENGERS :", result["passengers"])
        print("ROOMS :", result["rooms"])
        print("BUDGET :", result["budget"])
        print("VEHICLE CATEGORY :", result["vehicle_category"])
        print("MISSING :", result["missing_information"])
