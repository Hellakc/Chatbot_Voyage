
import torch

from pathlib import Path
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification
)


BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_DIR = BASE_DIR / "models" / "intent_classifier"

device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


# Charger le modèle et le tokenizer
tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)

model = AutoModelForSequenceClassification.from_pretrained(
    MODEL_DIR
)

model.to(device)
model.eval()


def predict_intent(text):

    # Transformer le message en tokens
    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=128
    )

    inputs = {
        key: value.to(device)
        for key, value in inputs.items()
    }

    # Faire la prédiction
    with torch.no_grad():

        outputs = model(**inputs)

        probabilities = torch.softmax(
            outputs.logits,
            dim=1
        )

        predicted_id = probabilities.argmax(
            dim=1
        ).item()

        confidence = probabilities[0][predicted_id].item()

    # Récupérer le nom de l'intention
    intent = model.config.id2label[predicted_id]
    print("Toutes les probabilités :", probabilities[0].cpu().tolist())

    return {
        "intent": intent,
        "confidence": round(confidence, 4)
    }


# Exemples de test
examples = [
    "Je veux réserver un hôtel à Rome.",
    "I want to book a flight to London.",
    "أريد حجز فندق في باريس",
    "N7eb nréservi hotel fi Paris",

    "Je voudrais annuler ma réservation.",
    "I need to cancel my hotel booking.",

    "Quels sont les plats traditionnels tunisiens ?",
    "What food should I try in Tunisia?",

    "Quel temps fera-t-il demain à Paris ?",
    "What is the weather in London today?",

    # Réservation
    "N7eb نحجز hotel fi Tunis",
    "N7eb nréservi billet avion",
    "7abbit nréservi billet lel Paris",
    "Chnowa les hotels disponibles fi Sousse?",
    "Fama hotel behi fi Sousse?",
    "Win najem nal9a hotel fi Hammamet?",
    "Win najem nréservi karhba fi Amerique?",


    # Annulation
    "N7eb nalghi reservation mte3i",
    "Manich bech nemchi, n7eb nalghi voyage",
    "N7eb n'annuli réservation mte3i",
    "7abbit nalghi billet avion",
    "Ma3adech bech nesfer, n7eb n'annuli",

    # Gastronomie
    "Chnowa najem nakel fi Tounes?",
    "Chnowa najem nekel fi Tounes?",
    "Chnowa najem nakel fi Paris?",
    "Chnowa fama makla behya fi Tounes?",
    "Chnowa fama mekla behya fi Tounes?",
    "Chnowa tans7ouni nakel fi Sousse?",
    "Chnowa tans7ouni nekel fi Sousse?",
    "Aatini des plats traditionnels tounsiya",
    "Win najem nakel kosksi fi Tunis?",
    "Chnowa les spécialités fi London?",
    "Chnowa el mekla el ma3roufa fi Tunis",
    "Win najem nekel fi Paris?",

    # Météo
    "Chnowa el jaw ghodwa fi Tunis?",
    "El jaw kifech ghodwa fi Sousse?",
    "Fama chta fi Tunis lyoum?",
    "Chnowa température fi Paris demain?",
    "El jaw bared fi Tounes cette semaine?",
    "Est-ce qu'il va pleuvoir ghodwa fi Sfax?",
    "Chnowa a7wel el ta9ess demain fi Tounes?"
]


for text in examples:

    result = predict_intent(text)

    print("\nMessage :", text)
    print("Intention :", result["intent"])
    print("Confiance :", result["confidence"])
