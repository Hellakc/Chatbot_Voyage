
import re
from gliner import GLiNER


# ============================================================
# 1. CONFIGURATION GLiNER
# ============================================================

MODEL_NAME = "urchade/gliner_multi-v2.1"

print("Chargement du modèle GLiNER...")
model = GLiNER.from_pretrained(MODEL_NAME)
print("Modèle GLiNER chargé.")


ENTITY_LABELS = [
    "city",
    "country",
    "geographical location",
    "date",
    "time",
    "airline",
    "hotel name"
]


LABEL_MAPPING = {
    "city": "LOCATION",
    "country": "LOCATION",
    "geographical location": "LOCATION",
    "date": "DATE",
    "time": "TIME",
    "airline": "AIRLINE",
    "hotel name": "HOTEL"
}


# ============================================================
# 2. DÉTECTION DES DATES
# ============================================================

DATE_PATTERNS = [
    r"\bday after tomorrow\b",
    r"\btomorrow\b",
    r"\btoday\b",
    r"\byesterday\b",
    r"\bafter tomorrow\b",
    r"\bnext week\b",
    r"\bnext month\b",

    r"\bdemain\b",
    r"\baujourd'hui\b",
    r"\bhier\b",
    r"\baprès-demain\b",
    r"\bla semaine prochaine\b",
    r"\ble mois prochain\b",

    r"\bghodwa\b",
    r"\bba3d ghodwa\b",
    r"\blyoum\b",
    r"\bel youm\b",
    r"\b3am jey\b",

    r"غدا",
    r"غدًا",
    r"اليوم",
    r"أمس",
    r"بعد غد",
    r"بعد غدٍ"
]


NUMERIC_DATE_PATTERN = (
    r"\b\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?\b"
)


# ============================================================
# 3. DÉTECTION DES HEURES
# ============================================================

TIME_PATTERN = (
    r"(?<!\d)"
    r"(?:[01]?\d|2[0-3])"
    r"(?::[0-5]\d|h(?:[0-5]\d)?|\s?(?:am|pm))"
    r"(?!\d)"
)


# ============================================================
# 4. VILLES TUNISIENNES
# ============================================================

TUNISIAN_CITIES = [
    "tunis", "sousse", "sfax", "monastir",
    "hammamet", "nabeul", "bizerte", "gabes",
    "djerba", "kairouan", "mahdia", "tozeur",
    "kef", "beja", "zaghouan", "medenine",
    "tataouine", "gafsa", "sidi bouzid",
    "siliana", "kasserine"
]


# ============================================================
# 5. EXPRESSIONS QUI NE SONT PAS DES LOCALISATIONS
# ============================================================

NON_LOCATION_EXPRESSIONS = [
    "chnowa el jaw",
    "chneya el jaw",
    "chna7wel",
    "el jaw",
    "what is the weather",
    "what's the weather",
    "quel temps",
    "quelle météo"
]


def is_false_location(text):

    normalized = text.lower().strip()

    return any(
        expression in normalized
        for expression in NON_LOCATION_EXPRESSIONS
    )


# ============================================================
# 6. AJOUT D'UNE ENTITÉ
# ============================================================

def add_entity(results, text, label, start, end, score=1.0):

    text = text.strip()

    if not text:
        return

    for entity in results:

        if (
            entity["label"] == label
            and entity["start"] == start
            and entity["end"] == end
        ):
            return

    results.append({
        "text": text,
        "label": label,
        "score": round(float(score), 4),
        "start": int(start),
        "end": int(end)
    })


# ============================================================
# 7. AJOUT DES DATES ET HEURES PAR REGEX
# ============================================================

def add_regex_entities(text, results):

    patterns = [
        (DATE_PATTERNS, "DATE"),
        ([NUMERIC_DATE_PATTERN], "DATE"),
        ([TIME_PATTERN], "TIME")
    ]

    for regex_list, label in patterns:

        for pattern in regex_list:

            for match in re.finditer(
                pattern,
                text,
                flags=re.IGNORECASE
            ):

                add_entity(
                    results,
                    match.group(),
                    label,
                    match.start(),
                    match.end(),
                    score=1.0
                )


# ============================================================
# 8. SUPPRESSION DES ENTITÉS CHEVAUCHANTES
# ============================================================

def remove_overlapping_entities(entities):

    priority = {
        "DATE": 0,
        "TIME": 0,
        "LOCATION": 1,
        "AIRLINE": 1,
        "HOTEL": 1
    }

    ordered = sorted(
        entities,
        key=lambda e: (
            priority.get(e["label"], 2),
            -e["score"],
            -(e["end"] - e["start"])
        )
    )

    selected = []

    for entity in ordered:

        overlaps = any(
            entity["start"] < existing["end"]
            and entity["end"] > existing["start"]
            for existing in selected
        )

        if not overlaps:
            selected.append(entity)

    return sorted(
        selected,
        key=lambda e: e["start"]
    )


# ============================================================
# 9. EXTRACTION HYBRIDE
# ============================================================

def extract_entities(text, threshold=0.35):

    if not isinstance(text, str) or not text.strip():
        return []

    results = []

    # GLiNER
    predictions = model.predict_entities(
        text,
        ENTITY_LABELS,
        threshold=threshold
    )

    for entity in predictions:

        original_label = entity["label"].strip().lower()

        final_label = LABEL_MAPPING.get(original_label)

        if final_label is None:
            continue

        if final_label == "LOCATION":

            if is_false_location(entity["text"]):
                continue

        add_entity(
            results,
            entity["text"],
            final_label,
            entity["start"],
            entity["end"],
            entity["score"]
        )

    # Regex : dates et heures
    add_regex_entities(text, results)

    # Nettoyage
    return remove_overlapping_entities(results)


# ============================================================
# 10. TESTS
# ============================================================

if __name__ == "__main__":

    examples = [

        "I want to book a flight from Tunis to Paris tomorrow at 10:30.",

        "Je veux réserver un hôtel à Rome demain.",

        "What's the weather in Sousse tomorrow?",

        "N7eb nsafar men Tunis l Paris ghodwa.",

        "أريد السفر من تونس إلى باريس غدا",

        "Book a hotel in Paris from 25/12/2026 to 28/12/2026",

        "Je veux louer une voiture à Tunis demain à 14h30"
    ]

    for sentence in examples:

        print("\n" + "=" * 60)

        print("Message :", sentence)

        for entity in extract_entities(sentence):
            print(entity)
