
import re

from src.text_preprocessing import clean_text, validate_text


# --------------------------------------------------
# 1. DETECTION DE LA LANGUE
# --------------------------------------------------

def detect_user_language(text):

    arabizi_pattern = (
        r"\b(n7eb|nheb|najem|najjem|"
        r"ghodwa|lyoum|chnowa|chneya|"
        r"fi|men|bech|nesfer|nakel|"
        r"nrou7|nemchi|ta3ref)\b"
    )

    if re.search(arabizi_pattern, text.lower()):
        return {
            "language": "arabizi",
            "confidence": 1.0,
            "accepted": True
        }

    from src.language_detector import detect_language

    result = detect_language(text)
    label = result["language"].lower()

    if label in ["french", "français", "fr"]:
        language = "fr"
    elif label in ["arabic", "ar"]:
        language = "ar"
    elif label in ["english", "en"]:
        language = "en"
    else:
        language = "unknown"

    return {
        **result,
        "language": language
    }


# --------------------------------------------------
# 2. MESSAGES MULTILINGUES
# --------------------------------------------------

MESSAGES = {
    "empty": {
        "fr": "Veuillez saisir un message.",
        "en": "Please enter a message.",
        "ar": "يرجى إدخال رسالة.",
        "arabizi": "ekteb el message svp."
    },
    "too_short": {
        "fr": "Votre message est trop court. Pouvez-vous préciser votre demande ?",
        "en": "Your message is too short. Could you clarify your request?",
        "ar": "رسالتك قصيرة جداً. هل يمكنك توضيح طلبك؟",
        "arabizi": "El message 9sir barcha. Tnajjem twadha7 akther?"
    },
    "unknown_language": {
        "fr": "Je n'ai pas réussi à identifier la langue de votre message. Reformulez-le s'il vous plaît.",
        "en": "I could not identify the language of your message. Please rephrase it.",
        "ar": "لم أتمكن من تحديد لغة رسالتك. يرجى إعادة صياغتها.",
        "arabizi": "Ma najjemtech na3ref el langue. 3awed ekteb el message."
    },
    "off_topic": {
        "fr": "Je suis un assistant d'agence de voyage. Je peux vous aider pour les réservations, les annulations, la gastronomie et la météo.",
        "en": "I am a travel agency assistant. I can help with reservations, cancellations, gastronomy and weather.",
        "ar": "أنا مساعد لوكالة سفر. يمكنني مساعدتك في الحجوزات والإلغاءات والمأكولات والطقس.",
        "arabizi": "Ena assistant mta3 agence de voyage. Najjem n3awnek fel réservation, cancellation, gastronomie w meteo."
    },
    "uncertain": {
        "fr": "Pouvez-vous préciser votre demande de voyage ?",
        "en": "Could you clarify your travel request?",
        "ar": "هل يمكنك توضيح طلب السفر؟",
        "arabizi": "Tnajjem twadha7 demande mte3ek?"
    },
    "low_confidence": {
        "fr": "Je ne suis pas certain d'avoir bien compris. Pouvez-vous reformuler votre demande ?",
        "en": "I am not sure I understood correctly. Could you rephrase your request?",
        "ar": "لست متأكداً من أنني فهمت طلبك. يمكنك إعادة صياغة طلبك؟",
        "arabizi": "Mouch met2aked eli fhemet el demande mte3ek. Tnajjem t3awed?"
    }
}


def get_message(key, language):

    messages = MESSAGES.get(key, {})

    return messages.get(
        language,
        messages.get("en", "")
    )


# --------------------------------------------------
# 3. DETECTION RAPIDE DES DEMANDES AMBIGUES
# --------------------------------------------------

def is_ambiguous_request(text):

    normalized = text.lower().strip().rstrip(".!?")

    patterns = [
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
        r"n7eb na7جز"
    ]

    return any(
        re.fullmatch(pattern, normalized)
        for pattern in patterns
    )


# --------------------------------------------------
# 4. TRADUCTION DE LA REPONSE D'ANNULATION
# --------------------------------------------------

def translate_cancellation_answer(result, language):

    if result.get("needs_clarification"):

        clarification_messages = {
            "fr": (
                "Que souhaitez-vous annuler : un vol, un hôtel, "
                "un voyage organisé ou une location de voiture ?"
            ),
            "en": (
                "What would you like to cancel: a flight, a hotel, "
                "a travel package, or a car rental?"
            ),
            "ar": (
                "ماذا تريد أن تلغي: رحلة طيران، فندق، رحلة منظمة، "
                "أم كراء سيارة؟"
            ),
            "arabizi": (
                "Chnowa t7eb t'annuli: vol, hotel, voyage organisé "
                "walla location karhba?"
            )
        }

        return clarification_messages.get(
            language,
            clarification_messages["en"]
        )

    cancellation_type = result.get("sub_intent", "general")
    phone = result.get("phone_number")

    labels = {
        "flight": {
            "fr": "vol",
            "en": "flight",
            "ar": "رحلة الطيران",
            "arabizi": "vol"
        },
        "hotel": {
            "fr": "hôtel",
            "en": "hotel",
            "ar": "الفندق",
            "arabizi": "hotel"
        },
        "organized_trip": {
            "fr": "voyage organisé",
            "en": "organized trip",
            "ar": "الرحلة المنظمة",
            "arabizi": "voyage organisé"
        },
        "car_rental": {
            "fr": "location de voiture",
            "en": "car rental",
            "ar": "كراء السيارة",
            "arabizi": "location karhba"
        },
        "general": {
            "fr": "réservation",
            "en": "reservation",
            "ar": "الحجز",
            "arabizi": "réservation"
        }
    }

    item = labels.get(
        cancellation_type,
        labels["general"]
    )[language]

    if language == "fr":
        if phone:
            return (
                f"Votre demande d'annulation concernant votre {item} "
                f"a été reçue. Un agent vous contactera au {phone}."
            )

        return (
            f"Votre demande d'annulation concernant votre {item} "
            "a été reçue. Veuillez communiquer votre numéro de téléphone "
            "à l'agent du service client."
        )

    if language == "ar":
        if phone:
            return (
                f"تم استلام طلب إلغاء {item}. "
                f"سيتصل بك أحد الموظفين على الرقم {phone}."
            )

        return (
            f"تم استلام طلب إلغاء {item}. "
            "يرجى تقديم رقم هاتفك حتى يتمكن موظف من التواصل معك."
        )

    if language == "arabizi":
        if phone:
            return (
                f"Demande cancellation mta3 {item} weslet. "
                f"un agent to yotelbek 3al {phone}."
            )

        return (
            f"Demande cancellation mta3 {item} weslet. "
            "A3tina numéro téléphone bech l'agent yotelbek."
        )

    if phone:
        return (
            f"Your cancellation request for your {item} "
            f"has been received. An agent will contact you at {phone}."
        )

    return (
        f"Your cancellation request for your {item} has been received. "
        "Please provide your phone number so an agent can contact you."
    )


# --------------------------------------------------
# 5. TRAITEMENT D'UNE RESERVATION EN COURS
# --------------------------------------------------

def process_pending_reservation(user_message, conversation_context):

    from src.reservation_assistant import process_reservation

    language = conversation_context.get("language", "en")
    reservation_type = conversation_context.get("reservation_type")

    result = process_reservation(
        user_message,
        intent="reservation",
        language=language,
        conversation_context=conversation_context,
        previous_reservation_type=reservation_type
    )

    updated_context = result.get("conversation_context")

    if result.get("stage") != "collecting_information":
        updated_context = None

    return {
        "success": True,
        "intent": "reservation",
        "language": language,
        "language_confidence": conversation_context.get(
            "language_confidence", 1.0
        ),
        "intent_confidence": conversation_context.get(
            "intent_confidence", 1.0
        ),
        "entities": result.get("entities"),
        "sub_intent": result.get("sub_intent"),
        "answer": result.get("answer", ""),
        "retrieved_documents": result.get(
            "retrieved_documents", []
        ),
        "stage": result.get("stage"),
        "conversation_context": updated_context
    }


# --------------------------------------------------
# 6. PIPELINE PRINCIPAL
# --------------------------------------------------

def process_message(user_message, conversation_context=None):

    # A. Nettoyage et validation
    cleaned_text = clean_text(user_message)

    validation = validate_text(cleaned_text)

    if not validation["valid"]:

        key = (
            "empty"
            if validation["reason"] == "empty_message"
            else "too_short"
        )

        return {
            "success": False,
            "answer": get_message(key, "fr"),
            "stage": "validation",
            "conversation_context": conversation_context
        }

    # B. Continuer une réservation déjà commencée
    if (
        conversation_context
        and conversation_context.get("reservation_type")
        and conversation_context.get("entities")
    ):

        return process_pending_reservation(
            cleaned_text,
            conversation_context
        )

    # C. Détection de langue
    # Cette étape est conservée pour tous les nouveaux messages.
    language_result = detect_user_language(cleaned_text)
    language = language_result["language"]

    if language == "unknown":

        return {
            "success": False,
            "answer": get_message("unknown_language", "fr"),
            "stage": "language_detection",
            "language_result": language_result,
            "conversation_context": None
        }

    # D. Détection rapide des demandes ambiguës
    # Évite les appels coûteux à Ollama, au classificateur et au RAG.
    if is_ambiguous_request(cleaned_text):

        return {
            "success": True,
            "intent": None,
            "language": language,
            "language_confidence": language_result["confidence"],
            "intent_confidence": 0.0,
            "domain": {
                "category": "uncertain",
                "reason": "Ambiguous request detected by Python rules."
            },
            "entities": {},
            "sub_intent": None,
            "answer": get_message("uncertain", language),
            "retrieved_documents": [],
            "stage": "awaiting_clarification",
            "conversation_context": None
        }

    # E. Filtrage du domaine voyage
    from src.domain_filter import check_travel_domain

    domain_result = check_travel_domain(cleaned_text)
    domain_category = domain_result.get("category", "uncertain")

    if domain_category in ["off_topic", "insult"]:

        return {
            "success": True,
            "intent": None,
            "language": language,
            "language_confidence": language_result["confidence"],
            "domain": domain_result,
            "answer": get_message("off_topic", language),
            "stage": "domain_filter",
            "conversation_context": None
        }

    if domain_category != "travel_related":

        return {
            "success": True,
            "intent": None,
            "language": language,
            "language_confidence": language_result["confidence"],
            "domain": domain_result,
            "answer": get_message("uncertain", language),
            "stage": "awaiting_clarification",
            "conversation_context": None
        }

    # F. Classification de l'intention
    # XLM-R reste utilisé pour les demandes claires.
    from src.intent_predictor import predict_intent

    intent_result = predict_intent(cleaned_text)

    intent = intent_result["intent"]
    confidence = intent_result["confidence"]

    allowed_intents = [
        "reservation",
        "cancellation",
        "gastronomy",
        "weather"
    ]

    if intent not in allowed_intents or confidence < 0.50:

        return {
            "success": True,
            "intent": intent,
            "language": language,
            "language_confidence": language_result["confidence"],
            "intent_confidence": confidence,
            "domain": domain_result,
            "answer": get_message("low_confidence", language),
            "stage": "intent_classification",
            "conversation_context": None
        }

    # G. Routage vers le module approprié

    updated_context = None

    if intent == "reservation":

        from src.reservation_assistant import process_reservation

        result = process_reservation(
            cleaned_text,
            intent="reservation",
            language=language
        )

        updated_context = result.get("conversation_context")

        if (
            result.get("stage") != "collecting_information"
            or not updated_context
            or not updated_context.get("entities", {}).get(
                "missing_information"
            )
        ):
            updated_context = None

        if updated_context:
            updated_context["language"] = language
            updated_context["language_confidence"] = (
                language_result["confidence"]
            )
            updated_context["intent_confidence"] = confidence

    elif intent == "cancellation":

        from src.cancellation_handler import process_cancellation

        result = process_cancellation(cleaned_text)

        result["answer"] = translate_cancellation_answer(
            result,
            language
        )

        if result.get("needs_clarification"):
            result["stage"] = "awaiting_clarification"
        else:
            result["stage"] = "completed"

    elif intent == "gastronomy":

        from src.gastronomy_handler import process_gastronomy

        result = process_gastronomy(
            cleaned_text,
            language=language
        )

    elif intent == "weather":

        from src.weather_handler import process_weather

        result = process_weather(
            cleaned_text,
            language=language
        )

    else:

        result = {
            "answer": get_message("low_confidence", language),
            "stage": "completed"
        }

    # H. Résultat final
    return {
        "success": True,
        "intent": intent,
        "language": language,
        "language_confidence": language_result["confidence"],
        "intent_confidence": confidence,
        "domain": domain_result,
        "entities": result.get("entities"),
        "sub_intent": result.get("sub_intent"),
        "answer": result.get("answer", ""),
        "retrieved_documents": result.get(
            "retrieved_documents", []
        ),
        "stage": result.get("stage", "completed"),
        "conversation_context": updated_context
    }


# --------------------------------------------------
# 7. TESTS
# --------------------------------------------------

if __name__ == "__main__":

    examples = [
        "Je veux réserver un hôtel à Rome demain.",
        "I want to cancel my flight.",
        "I want to cancel my reservation.",
        "Quels plats traditionnels dois-je goûter à Tunis ?",
        "Quel temps fera-t-il demain à Paris ?",
        "Explique-moi les boucles en Python.",
        "Je veux voyager.",
        "Je veux réserver.",
        "Je veux partir demain.",
        "I want to book something.",
        "N7eb nsafar men Tunis l Paris ghodwa.",
        "N7eb nsafar."
    ]

    for message in examples:

        print("\n" + "=" * 60)
        print("MESSAGE :", message)

        try:
            result = process_message(message)

            print("INTENTION :", result.get("intent"))
            print("LANGUE :", result.get("language"))
            print("ÉTAPE :", result.get("stage"))
            print("RÉPONSE :", result.get("answer"))
            print("CONTEXTE :", result.get("conversation_context"))

        except Exception as error:
            print("ERREUR :", error)
