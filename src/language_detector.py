from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch


# Modèle multilingue de détection de langue
MODEL_NAME = "papluca/xlm-roberta-base-language-detection"

# Seuil de confiance demandé pour le projet
CONFIDENCE_THRESHOLD = 0.90


print("Chargement du modèle de détection de langue...")

#Le tokenizer transforme le texte en nombres que le modèle peut traiter :
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

model = AutoModelForSequenceClassification.from_pretrained(
    MODEL_NAME
)
#Le modèle utilise ces nombres pour prédire la langue
model.eval()

print("Modèle chargé avec succès !")


def detect_language(text):

    # Vérifier que le texte n'est pas vide
    if not isinstance(text, str) or not text.strip():
        return {
            "language": "unknown",
            "confidence": 0.0,
            "accepted": False
        }

    # Transformer le texte en entrée compréhensible par le modèle
    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        max_length=256
    )

    # Désactiver le calcul des gradients pour accélérer l'inférence
    with torch.no_grad():
        outputs = model(**inputs)

    # Transformer les scores en probabilités, Le modèle produit des scores. softmax les transforme en probabilités.
    probabilities = torch.softmax(outputs.logits, dim=1)

    # Récupérer la probabilité maximale
    confidence, predicted_class = torch.max(
        probabilities,
        dim=1
    )

    confidence = confidence.item()
    predicted_class = predicted_class.item()

    # Cette instruction récupère le nom de la langue associé à la classe prédite :
    language = model.config.id2label[predicted_class]

    # Vérifier si la confiance dépasse le seuil
    accepted = confidence > CONFIDENCE_THRESHOLD

    return {
        "language": language,
        "confidence": round(confidence, 4),
        "accepted": accepted
    }


if __name__ == "__main__":

    examples = [
        "Je veux réserver un hôtel à Paris.",
        "I want to book a hotel in Paris.",
        "أريد حجز فندق في باريس",
        "نحب نحجز فندق في باريس",
        "N7eb nréservi hotel fi Paris"
    ]

    for text in examples:

        result = detect_language(text)

        print("\nMessage :", text)
        print("Langue :", result["language"])
        print("Confiance :", result["confidence"])
        print("Détection acceptée :", result["accepted"])
