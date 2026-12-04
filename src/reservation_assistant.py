
from src.entity_router import extract_request_entities
from src.reservation_router import route_reservation
from src.rag_reservation import answer_with_rag


# --------------------------------------------------
# 1. MESSAGES MULTILINGUES
# --------------------------------------------------

MISSING_INFO_MESSAGES = {
    "en": "To continue your reservation, I need the following information: ",
    "fr": "Pour continuer votre réservation, j'ai besoin des informations suivantes : ",
    "ar": "لمتابعة طلب الحجز، أحتاج إلى المعلومات التالية: ",
    "arabizi": "Bech nkamlou el réservation, nest7a9 el ma3loumet hedhi: "
}


FIELD_LABELS = {
    "origin": {
        "en": "departure city",
        "fr": "ville de départ",
        "ar": "مدينة الانطلاق",
        "arabizi": "mdina mta3 el départ"
    },
    "destination": {
        "en": "destination city",
        "fr": "ville de destination",
        "ar": "مدينة الوصول",
        "arabizi": "mdina el destination"
    },
    "departure_date": {
        "en": "departure date",
        "fr": "date de départ",
        "ar": "تاريخ المغادرة",
        "arabizi": "date mta3 el départ"
    },
    "return_date": {
        "en": "return date",
        "fr": "date de retour",
        "ar": "تاريخ العودة",
        "arabizi": "date mta3 el retour"
    },
    "passengers": {
        "en": "number of travelers",
        "fr": "nombre de voyageurs",
        "ar": "عدد المسافرين",
        "arabizi": "3adad el mousafrin"
    },
    "travelers": {
        "en": "number of travelers",
        "fr": "nombre de voyageurs",
        "ar": "عدد المسافرين",
        "arabizi": "3adad el mousafrin"
    },
    "guests": {
        "en": "number of guests",
        "fr": "nombre de personnes",
        "ar": "عدد الأشخاص",
        "arabizi": "3adad el nes"
    },
    "location": {
        "en": "destination or location",
        "fr": "destination ou lieu",
        "ar": "الوجهة أو المكان",
        "arabizi": "destination wala blasa"
    },
    "hotel_location": {
        "en": "hotel destination",
        "fr": "destination de l'hôtel",
        "ar": "وجهة الفندق",
        "arabizi": "blasa el hotel"
    },
    "pickup_location": {
        "en": "car pickup location",
        "fr": "lieu de prise en charge du véhicule",
        "ar": "مكان استلام السيارة",
        "arabizi": "blasa prise en charge el karhba"
    },
    "check_in_date": {
        "en": "check-in date",
        "fr": "date d'arrivée à l'hôtel",
        "ar": "تاريخ الوصول إلى الفندق",
        "arabizi": "date el arrivée lel hotel"
    },
    "check_out_date": {
        "en": "check-out date",
        "fr": "date de départ de l'hôtel",
        "ar": "تاريخ المغادرة من الفندق",
        "arabizi": "date el départ mel hotel"
    },
    "rooms": {
        "en": "number of rooms",
        "fr": "nombre de chambres",
        "ar": "عدد الغرف",
        "arabizi": "3adad el chambres"
    },
    "budget": {
        "en": "approximate budget",
        "fr": "budget approximatif",
        "ar": "الميزانية التقريبية",
        "arabizi": "budget ta9ribi"
    },
    "pickup_date": {
        "en": "car pickup date",
        "fr": "date de prise en charge du véhicule",
        "ar": "تاريخ استلام السيارة",
        "arabizi": "date prise en charge mta3 el karhba"
    },
    "vehicle_category": {
        "en": "vehicle category",
        "fr": "catégorie du véhicule",
        "ar": "نوع السيارة",
        "arabizi": "type mta3 el karhba"
    },
    "date": {
        "en": "date",
        "fr": "date",
        "ar": "التاريخ",
        "arabizi": "date"
    }
}


# --------------------------------------------------
# 2. UTILITY FUNCTIONS
# --------------------------------------------------

def get_value(entities, *keys):

    for key in keys:
        value = entities.get(key)

        if value is not None and value != "":
            return value

    return None


def get_missing_information(entities):

    missing = entities.get("missing_information", [])

    if not isinstance(missing, list):
        return []

    return missing


def format_missing_information(missing, language):

    if language not in FIELD_LABELS["origin"]:
        language = "en"

    labels = []

    for field in missing:

        label = FIELD_LABELS.get(field, {}).get(language)

        if label:
            labels.append(label)
        else:
            labels.append(str(field).replace("_", " "))

    if not labels:
        return ""

    return MISSING_INFO_MESSAGES[language] + ", ".join(labels) + "."


def merge_entities(previous_entities, new_entities):
    """
    Conserve les informations précédentes et les complète
    avec les nouvelles informations extraites.
    """

    merged = dict(previous_entities or {})

    for key, value in (new_entities or {}).items():

        if value is not None and value != "":
            merged[key] = value

    return merged


# --------------------------------------------------
# 3. BUILD STRUCTURED RESERVATION INFORMATION
# --------------------------------------------------

def build_enriched_question(
    user_message,
    reservation_type,
    entities
):

    details = [
        "IMPORTANT: The structured information below was extracted "
        "by the Python application.",
        "Use normalized dates exactly as provided.",
        "Do not recalculate relative dates.",
        "",
        f"Reservation type: {reservation_type}",
        f"Original user request: {user_message}",
        "",
        "EXTRACTED INFORMATION:"
    ]

    fields = {
        "origin": ("Departure city", ["origin"]),
        "destination": ("Destination city", ["destination"]),
        "location": ("Location", ["location", "hotel_location"]),
        "departure_date": ("Departure date", ["departure_date"]),
        "return_date": ("Return date", ["return_date"]),
        "check_in_date": ("Hotel check-in date", ["check_in_date"]),
        "check_out_date": ("Hotel check-out date", ["check_out_date"]),
        "pickup_location": ("Car pickup location", ["pickup_location"]),
        "pickup_date": ("Car pickup date", ["pickup_date"]),
        "passengers": ("Number of travelers", ["passengers", "travelers"]),
        "guests": ("Number of guests", ["guests"]),
        "rooms": ("Number of rooms", ["rooms"]),
        "budget": ("Approximate budget", ["budget"]),
        "vehicle_category": ("Vehicle category", ["vehicle_category"]),
        "time": ("Preferred time", ["time"]),
        "airline": ("Preferred airline", ["airline"]),
        "hotel": ("Hotel name", ["hotel"])
    }

    for field, (label, keys) in fields.items():

        value = get_value(entities, *keys)

        if value is not None:
            details.append(f"{label}: {value}")

    # Dates normalisées
    normalized_dates = entities.get("dates", [])

    if normalized_dates:

        details.append("")
        details.append("NORMALIZED DATES (AUTHORITATIVE):")

        for item in normalized_dates:

            normalized = item.get("normalized")

            if normalized:

                original = item.get("text", "")

                details.append(
                    f"Original expression: {original} | "
                    f"Normalized date: {normalized}"
                )

    normalized_date_fields = [
        ("departure_date", "Normalized departure date"),
        ("return_date", "Normalized return date"),
        ("check_in_date", "Normalized hotel check-in date"),
        ("check_out_date", "Normalized hotel check-out date"),
        ("pickup_date", "Normalized car pickup date")
    ]

    for field, label in normalized_date_fields:

        value = entities.get(field)

        if value:
            details.append(f"{label}: {value}")

    details.extend([
        "",
        "The normalized dates above are authoritative.",
        "Do not calculate them again from the original message."
    ])

    return "\n".join(details)


# --------------------------------------------------
# 4. MAIN RESERVATION PROCESSING
# --------------------------------------------------

def process_reservation(
    user_message,
    intent="reservation",
    language="en",
    reference_date=None,
    conversation_context=None,
    previous_reservation_type=None
):

    # 1. Récupérer le contexte précédent
    context = conversation_context or {}

    previous_request = context.get("original_request", "")
    previous_entities = context.get("entities", {})

    # 2. Déterminer le type de réservation
    if previous_reservation_type:
        reservation_type = previous_reservation_type
    elif context.get("reservation_type"):
        reservation_type = context["reservation_type"]
    else:
        reservation_type = route_reservation(user_message)

    # 3. Combiner la demande précédente avec la nouvelle réponse
    if previous_request:
        complete_request = previous_request + " " + user_message
    else:
        complete_request = user_message

    # 4. Extraire les informations de la demande complète
    new_entities = extract_request_entities(
        text=complete_request,
        intent=intent,
        language=language,
        sub_intent=reservation_type,
        reference_date=reference_date
    )

    if not isinstance(new_entities, dict):
        new_entities = {}

    # 5. Fusionner les informations précédentes et nouvelles
    entities = merge_entities(
        previous_entities,
        new_entities
    )

    # 6. Construire la demande enrichie
    enriched_question = build_enriched_question(
        user_message=complete_request,
        reservation_type=reservation_type,
        entities=entities
    )

    # 7. Vérifier les informations obligatoires
    missing_information = get_missing_information(entities)

    # 8. Conserver le contexte pour le prochain message
    updated_context = {
        "reservation_type": reservation_type,
        "original_request": complete_request,
        "entities": entities
    }

    if missing_information:

        answer = format_missing_information(
            missing_information,
            language
        )

        return {
            "success": True,
            "intent": intent,
            "sub_intent": reservation_type,
            "entities": entities,
            "missing_information": missing_information,
            "enriched_question": enriched_question,
            "conversation_context": updated_context,
            "answer": answer,
            "retrieved_documents": [],
            "stage": "collecting_information"
        }

    # 9. Toutes les informations sont disponibles : lancer le RAG
    rag_result = answer_with_rag(
        enriched_question,
        language=language
    )

    if not isinstance(rag_result, dict):
        rag_result = {}

    answer = rag_result.get(
        "answer",
        "I could not generate an answer. Please try again."
    )

    return {
        "success": True,
        "intent": intent,
        "sub_intent": reservation_type,
        "entities": entities,
        "missing_information": [],
        "enriched_question": enriched_question,
        "conversation_context": updated_context,
        "answer": answer,
        "retrieved_documents": rag_result.get(
            "retrieved_documents",
            []
        ),
        "stage": "rag_response"
    }
