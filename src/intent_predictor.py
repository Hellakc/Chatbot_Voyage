
from pathlib import Path

import torch
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification
)

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "models" / "intent_classifier"

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

tokenizer = None
model = None


def load_intent_model():
    """Charge le modèle une seule fois."""

    global tokenizer, model

    if model is not None and tokenizer is not None:
        return

    if not MODEL_DIR.exists():
        raise FileNotFoundError(
            f"Modèle introuvable : {MODEL_DIR}"
        )

    tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)

    model = AutoModelForSequenceClassification.from_pretrained(
        MODEL_DIR
    )

    model.to(DEVICE)
    model.eval()


def predict_intent(text):
    """Retourne l'intention prédite et sa confiance."""

    load_intent_model()

    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=128
    )

    inputs = {
        key: value.to(DEVICE)
        for key, value in inputs.items()
    }

    with torch.no_grad():
        outputs = model(**inputs)

        probabilities = torch.softmax(
            outputs.logits,
            dim=1
        )

    predicted_id = probabilities.argmax(dim=1).item()
    confidence = probabilities[0][predicted_id].item()

    intent = model.config.id2label.get(
        predicted_id,
        str(predicted_id)
    ).lower()

    # Secours si le modèle utilise LABEL_0, LABEL_1, etc.
    if intent.startswith("label_") or intent.isdigit():
        fallback_labels = [
            "reservation",
            "cancellation",
            "gastronomy",
            "weather"
        ]
        intent = fallback_labels[predicted_id]

    return {
        "intent": intent,
        "confidence": round(confidence, 4),
        "probabilities": {
            model.config.id2label.get(i, str(i)): round(
                float(probabilities[0][i].item()), 4
            )
            for i in range(probabilities.shape[1])
        }
    }


if __name__ == "__main__":
    examples = [
        "Je veux réserver un hôtel à Rome.",
        "I want to cancel my flight.",
        "Quels plats traditionnels dois-je goûter à Tunis ?",
        "Quel temps fera-t-il demain à Paris ?"
    ]

    for message in examples:
        print("\nMessage :", message)
        print(predict_intent(message))
