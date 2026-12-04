
from src.pipeline import process_message


TEST_MESSAGES = [
    # Français
    "Je veux réserver un vol de Tunis vers Paris demain pour 2 passagers.",
    "Je veux annuler ma réservation d'hôtel.",
    "Quels plats traditionnels dois-je goûter à Tunis ?",
    "Quel temps fera-t-il demain à Paris ?",

    # Anglais
    "I want to book a flight from Tunis to Paris tomorrow for 2 passengers.",
    "I want to cancel my hotel reservation.",
    "What traditional food should I try in Tunis?",
    "What is the weather in Paris tomorrow?",

    # Arabe
    "أريد حجز رحلة من تونس إلى باريس غدا لشخصين.",
    "أريد إلغاء حجز الفندق.",
    "ما هي الأكلات التقليدية التي يجب أن أجربها في تونس؟",
    "كيف سيكون الطقس غدا في باريس؟",

    # Arabizi
    "N7eb nsafar men Tunis l Paris ghodwa.",
    "N7eb n'annuli reservation mte3 hotel.",
    "Chnowa najem nakel fi Tounes?",
    "Chnowa el jaw ghodwa fi Tunis?"
]


def run_integration_tests():

    results = []

    for message in TEST_MESSAGES:

        print("\n" + "=" * 70)
        print("MESSAGE :", message)

        try:

            result = process_message(message)

            print("LANGUE :", result.get("language"))
            print("INTENTION :", result.get("intent"))
            print(
                "CONFIANCE :",
                result.get("intent_confidence")
            )
            print("ÉTAPE :", result.get("stage"))
            print("RÉPONSE :", result.get("answer"))

            results.append({
                "message": message,
                "success": result.get("success", False),
                "intent": result.get("intent"),
                "language": result.get("language"),
                "error": None
            })

        except Exception as error:

            print("ERREUR :", error)

            results.append({
                "message": message,
                "success": False,
                "intent": None,
                "language": None,
                "error": str(error)
            })

    print("\n" + "=" * 70)
    print("RÉSUMÉ DES TESTS")

    successful = sum(
        1 for result in results
        if result["success"]
    )

    print("Nombre de messages :", len(results))
    print("Traitements réussis :", successful)
    print("Erreurs :", len(results) - successful)

    return results


if __name__ == "__main__":
    run_integration_tests()
