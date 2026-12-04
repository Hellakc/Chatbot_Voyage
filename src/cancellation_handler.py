
import re


def detect_cancellation_type(user_message):
    text = user_message.lower()

    keywords = {
        "flight": [
            "flight", "airline", "plane", "vol", "avion",
            "billet", "tunisair", "nouvelair"
        ],
        "hotel": [
            "hotel", "room", "accommodation", "hôtel",
            "chambre", "hébergement"
        ],
        "organized_trip": [
            "travel package", "organized trip", "tour package",
            "package tour", "voyage organisé", "séjour organisé",
            "forfait voyage"
        ],
        "car_rental": [
            "car rental", "rental car", "rent a car",
            "location de voiture", "voiture de location"
        ]
    }

    for category, terms in keywords.items():
        if any(term in text for term in terms):
            return category

    return "general"


def extract_phone_number(user_message):
    pattern = r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)"
    match = re.search(pattern, user_message)

    if match:
        return match.group().strip()

    return None


def process_cancellation(user_message):
    cancellation_type = detect_cancellation_type(user_message)

    # Demander une précision avant de continuer
    # si le type de réservation n'est pas identifié.
    if cancellation_type == "general":
        return {
            "intent": "cancellation",
            "sub_intent": "general",
            "phone_number": None,
            "needs_clarification": True,
            "answer": (
                "Please specify what you want to cancel: "
                "a flight, a hotel, a travel package, or a car rental."
            )
        }

    phone_number = extract_phone_number(user_message)

    if phone_number is None:
        answer = (
            "Your cancellation request has been received. "
            "A customer service agent will handle your request. "
            "Please provide your phone number so the agent can contact you."
        )
    else:
        answer = (
            "Your cancellation request has been received. "
            "A customer service agent will contact you "
            f"at {phone_number} to handle your request."
        )

    return {
        "intent": "cancellation",
        "sub_intent": cancellation_type,
        "phone_number": phone_number,
        "needs_clarification": False,
        "answer": answer
    }


if __name__ == "__main__":
    test_messages = [
        "I want to cancel my reservation",
        "I want to cancel my flight",
        "I want to cancel my hotel reservation",
        "I want to cancel my organized trip",
        "I want to cancel my car rental",
        "I want to cancel my flight. My phone number is +216 20 123 456"
    ]

    for message in test_messages:
        result = process_cancellation(message)

        print("\n" + "=" * 60)
        print("MESSAGE:", message)
        print("RESULT:", result)
