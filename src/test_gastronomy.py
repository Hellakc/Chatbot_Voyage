
from src.gastronomy_handler import process_gastronomy


def test_gastronomy():
    tests = [
        ("What traditional food should I try in Tunis?", "Tunis"),
        ("I want to discover the food in Sousse", "Sousse"),
        ("What should I eat in Rome?", "Rome"),
    ]

    passed = 0

    for message, expected_location in tests:
        result = process_gastronomy(message, language="en")
        actual_location = result.get("location")

        correct = (
            actual_location is not None
            and actual_location.lower() == expected_location.lower()
        )

        print("\n" + "=" * 60)
        print("Message:", message)
        print("Expected location:", expected_location)
        print("Detected location:", actual_location)
        print("Correct:", correct)

        if correct:
            passed += 1

    print(f"\nLocation tests: {passed}/{len(tests)} passed")

    # Test sans destination
    result = process_gastronomy(
        "I want to discover traditional food",
        language="en"
    )

    print("\nMissing location test:")
    print("Location:", result["location"])
    print("Answer:", result["answer"])


if __name__ == "__main__":
    test_gastronomy()
