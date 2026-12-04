
import re
import unicodedata


# --------------------------------------------------
# 1. KEYWORDS
# --------------------------------------------------

SUB_INTENT_KEYWORDS = {
    "flight": [
        # English
        "flight", "flights", "plane ticket", "air ticket",
        "book a flight", "airline ticket", "flight ticket",
        "airplane",

        # Français
        "vol", "vols", "billet avion", "billet d'avion",
        "billets avion", "billets d'avion",
        "réserver un vol", "réservation de vol",
        "billet de vol", "avion",

        # Arabe
        "رحلة طيران", "تذكرة طيران", "حجز طيران",
        "السفر بالطائرة", "تذكرة للطائرة",

        # Arabizi
        "billet tayara", "n7eb billet", "nheb billet",
        "n7eb nesfer", "nheb nesfer",
        "n7eb nsafar", "nheb nsafar",
        "n7eb nsafer", "nheb nsafer",
        "nsafar bel tayara", "nsafer bel tayara",
    ],

    "hotel": [
        # English
        "hotel", "hotels", "accommodation", "room booking",
        "book a room", "hotel reservation",

        # Français
        "hôtel", "hôtels", "hébergement",
        "réserver une chambre", "réservation hôtel",
        "chambre d'hôtel", "nuitée",

        # Arabe
        "فندق", "فنادق", "حجز فندق", "غرفة في فندق",

        # Arabizi
        "hotela", "chambre", "ghorfa",
        "n7eb hotel", "nheb hotel",
    ],

    "travel_package": [
        # English
        "travel package", "holiday package", "tour package",
        "all inclusive package", "organized trip",
        "organized tour", "package holiday",

        # Français
        "forfait voyage", "forfait touristique",
        "séjour organisé", "voyage organisé",
        "circuit touristique", "package voyage",
        "offre voyage",

        # Arabe
        "باقة سياحية", "رحلة منظمة", "عرض سياحي",
        "برنامج سياحي",

        # Arabizi
        "forfait voyage", "voyage organise",
        "sejour organise", "programme touristique",
    ],

    "car_rental": [
        # English
        "car rental", "rent a car", "rental car",
        "hire a car", "vehicle rental",

        # Français
        "location voiture", "location de voiture",
        "louer une voiture", "réserver une voiture",
        "voiture de location",

        # Arabe
        "كراء سيارة", "تأجير سيارة", "استئجار سيارة",

        # Arabizi
        "location karhba", "n7eb nkari karhba",
        "nheb nkari karhba", "nkari karhba",
        "karhba location",
    ],
}


# --------------------------------------------------
# 2. TEXT NORMALIZATION
# --------------------------------------------------

def normalize_text(text):
    if not isinstance(text, str):
        return ""

    text = text.lower().strip()

    normalized = unicodedata.normalize("NFKD", text)

    text = "".join(
        char
        for char in normalized
        if not unicodedata.combining(char)
    )

    text = re.sub(r"\s+", " ", text)

    return text


# --------------------------------------------------
# 3. KEYWORD MATCHING
# --------------------------------------------------

def keyword_matches(text, keyword):
    pattern = r"(?<!\w)" + re.escape(keyword) + r"(?!\w)"
    return re.search(pattern, text) is not None


# --------------------------------------------------
# 4. CONTEXTUAL FLIGHT DETECTION
# --------------------------------------------------

def has_city_to_city_travel_pattern(text):

    travel_verbs = [
        "nsafar", "nsafer", "nesfer",
        "nsfer", "nheb nsafar", "n7eb nsafar",
        "travel", "fly", "voyager", "partir",
        "السفر", "أسافر", "اريد السفر",
        "أريد السفر", "اريد ان اسافر",
        "أريد أن أسافر",
    ]

    has_travel_verb = any(
        keyword_matches(text, normalize_text(verb))
        for verb in travel_verbs
    )

    if not has_travel_verb:
        return False

    route_patterns = [
        r"\bfrom\b.+\bto\b",
        r"\bde\b.+\ba\b",
        r"\bmen\b.+\bl\b",
        r"\bmen\b.+\blel\b",
        r"من.+إلى",
        r"من.+الى",
    ]

    return any(
        re.search(pattern, text)
        for pattern in route_patterns
    )


# --------------------------------------------------
# 5. RESERVATION TYPE DETECTION
# --------------------------------------------------

def detect_reservation_type(user_message):

    text = normalize_text(user_message)

    if not text:
        return "general_reservation"

    scores = {
        category: 0
        for category in SUB_INTENT_KEYWORDS
    }

    for category, keywords in SUB_INTENT_KEYWORDS.items():

        for keyword in keywords:

            normalized_keyword = normalize_text(keyword)

            if keyword_matches(text, normalized_keyword):

                scores[category] += len(
                    normalized_keyword.split()
                )

    # Détection contextuelle d'un vol uniquement
    # lorsqu'aucune autre catégorie explicite n'a été détectée.
    explicit_non_flight = any(
        scores[category] > 0
        for category in ("hotel", "travel_package", "car_rental")
    )

    if (
        has_city_to_city_travel_pattern(text)
        and not explicit_non_flight
    ):
        scores["flight"] += 5

    best_score = max(scores.values())

    if best_score == 0:
        return "general_reservation"

    categories_with_best_score = [
        category
        for category, score in scores.items()
        if score == best_score
    ]

    if len(categories_with_best_score) > 1:
        return "general_reservation"

    return max(scores, key=scores.get)


# --------------------------------------------------
# 6. MAIN ROUTER
# --------------------------------------------------

def route_reservation(user_message):
    return detect_reservation_type(user_message)


# --------------------------------------------------
# 7. TESTS
# --------------------------------------------------

if __name__ == "__main__":

    test_messages = [
        # Flights
        "I want to book a flight from Tunis to Paris",
        "Je veux réserver un billet d'avion",
        "أريد حجز تذكرة طيران",
        "N7eb nsafar men Tunis l Paris ghodwa.",
        "Nheb nesfer men Tunis lel Paris",

        # Hotels
        "I need a hotel in Rome",
        "Je cherche un hôtel à Paris",
        "نحب نحجز فندق",
        "N7eb hotel fi Sousse",

        # Travel packages
        "I want a travel package from Tunis to Rome",
        "I want a travel package to Italy",
        "Je cherche un forfait voyage à Rome",
        "نحب رحلة منظمة",

        # Car rental
        "I want to rent a car in Tunis",
        "Je veux louer une voiture",
        "نحب نكري كرهبة",

        # General requests
        "I want to travel to Paris",
        "Je cherche des informations sur les voyages",
        "forfait",
    ]

    print("\n===== RESERVATION ROUTER TESTS =====\n")

    for message in test_messages:

        result = route_reservation(message)

        print(f"Message : {message}")
        print(f"Type    : {result}")
        print("-" * 50)
