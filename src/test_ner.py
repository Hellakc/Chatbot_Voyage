
from src.entity_router import extract_request_entities


TEST_CASES = [
    {
        "text": "I want to book a flight from Tunis to Paris tomorrow at 10:30",
        "intent": "reservation",
        "sub_intent": "flight",
        "language": "en"
    },
    {
        "text": "Je veux réserver un hôtel à Rome demain",
        "intent": "reservation",
        "sub_intent": "hotel",
        "language": "fr"
    },
    {
        "text": "What's the weather in Sousse tomorrow?",
        "intent": "weather",
        "language": "en"
    },
    {
        "text": "N7eb nsafar men Tunis l Paris ghodwa",
        "intent": "reservation",
        "sub_intent": "flight",
        "language": "arabizi"
    },
    {
        "text": "أريد السفر من تونس إلى باريس غدا",
        "intent": "reservation",
        "sub_intent": "flight",
        "language": "ar"
    },
    {
        "text": "Je souhaite voyager de Sfax vers Lyon le 20 janvier à 08:00",
        "intent": "reservation",
        "sub_intent": "flight",
        "language": "fr"
    },
    {
        "text": "Chnowa el jaw fi Sousse ghodwa",
        "intent": "weather",
        "language": "arabizi"
    }
]


def main():

    for i, example in enumerate(TEST_CASES, start=1):

        print("\n" + "=" * 70)
        print(f"TEST {i}")
        print("Message :", example["text"])

        result = extract_request_entities(
            text=example["text"],
            intent=example["intent"],
            sub_intent=example.get("sub_intent"),
            language=example["language"]
        )

        print("\nRésultat :")

        for key, value in result.items():
            print(f"{key}: {value}")


if __name__ == "__main__":
    main()
