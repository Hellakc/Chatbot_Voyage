
from src.reservation_router import route_reservation
from src.rag_reservation import retrieve_documents, answer_with_rag
from src.reservation_assistant import process_reservation


def test_router():

    examples = [
        ("I want to book a flight to Paris", "flight"),
        ("Je veux réserver un hôtel à Rome", "hotel"),
        ("I need a travel package", "travel_package"),
        ("I want to rent a car in Tunis", "car_rental")
    ]

    print("\n========== ROUTER TESTS ==========")

    for message, expected in examples:

        result = route_reservation(message)

        actual = result["sub_intent"]

        print("\nMessage:", message)
        print("Expected:", expected)
        print("Actual:", actual)
        print("Correct:", actual == expected)


def test_retrieval():

    questions = [
        "What information is required to book a flight?",
        "What information do I need for a hotel reservation?",
        "What information is needed to rent a car?"
    ]

    print("\n========== RETRIEVAL TESTS ==========")

    for question in questions:

        results = retrieve_documents(question)

        print("\nQuestion:", question)

        for result in results:

            print(
                "Score:",
                round(result["score"], 4)
            )

            print(result["text"])


def test_generation():

    question = (
        "What information do I need to reserve a flight?"
    )

    print("\n========== GENERATION TEST ==========")

    result = answer_with_rag(question)

    print("\nQuestion:")
    print(result["question"])

    print("\nAnswer:")
    print(result["answer"])


def test_integration():

    message = (
        "I want to book a flight from Tunis to Paris tomorrow"
    )

    print("\n========== INTEGRATION TEST ==========")

    result = process_reservation(
        message,
        intent="reservation",
        language="en"
    )

    print("\nMain intent:")
    print(result["intent"])

    print("\nSub-intent:")
    print(result["sub_intent"])

    print("\nEntities:")
    print(result.get("entities"))

    print("\nAnswer:")
    print(result["answer"])


if __name__ == "__main__":

    test_router()

    test_retrieval()

    test_generation()

    test_integration()
