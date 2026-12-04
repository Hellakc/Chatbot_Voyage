
from src.cancellation_handler import process_cancellation


def test_cancellation():
    tests = [
        ("I want to cancel my flight", "flight"),
        ("I want to cancel my hotel reservation", "hotel"),
        ("I want to cancel my organized trip", "organized_trip"),
        ("I want to cancel my car rental", "car_rental"),
    ]

    passed = 0

    for message, expected in tests:
        result = process_cancellation(message)
        actual = result["sub_intent"]

        correct = actual == expected

        print(f"\nMessage: {message}")
        print(f"Expected: {expected}")
        print(f"Actual: {actual}")
        print(f"Correct: {correct}")

        if correct:
            passed += 1

    print(f"\nResults: {passed}/{len(tests)} tests passed")

    # Test du numéro de téléphone
    result = process_cancellation(
        "I want to cancel my flight. My phone number is +216 20 123 456"
    )

    print("\nPhone number test:")
    print(result)


if __name__ == "__main__":
    test_cancellation()
