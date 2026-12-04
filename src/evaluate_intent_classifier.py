
import pandas as pd
import torch

from pathlib import Path
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification
)

from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score
)


# ==========================================
# 1. CHEMINS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_DIR = BASE_DIR / "models" / "intent_classifier"
#TEST_FILE = BASE_DIR / "data" / "splits" / "test.csv"
VALIDATION_FILE = BASE_DIR / "data" / "splits" / "validation.csv"

#OUTPUT_FILE = BASE_DIR / "reports" / "day3_test_results.csv"

OUTPUT_FILE = BASE_DIR / "reports" / "day3_validation_results.csv"

device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


# ==========================================
# 2. CHARGER LE MODELE
# ==========================================

tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)

model = AutoModelForSequenceClassification.from_pretrained(
    MODEL_DIR
)

model.to(device)
model.eval()

id2label = {
    int(key): value
    for key, value in model.config.id2label.items()
}

print("Intentions reconnues :", id2label)


# ==========================================
# 3. CHARGER LES DONNEES DE TEST
# ==========================================

#df = pd.read_csv(TEST_FILE)
df = pd.read_csv(VALIDATION_FILE)

texts = df["text"].astype(str).tolist()
true_labels = df["intent"].tolist()

label2id = {
    value: key
    for key, value in id2label.items()
}

true_ids = [
    label2id[label]
    for label in true_labels
]


# ==========================================
# 4. TOKENISER LES TEXTES
# ==========================================

encodings = tokenizer(
    texts,
    truncation=True,
    padding=True,
    max_length=128,
    return_tensors="pt"
)

encodings = {
    key: value.to(device)
    for key, value in encodings.items()
}


# ==========================================
# 5. FAIRE LES PREDICTIONS
# ==========================================

with torch.no_grad():

    outputs = model(**encodings)

    probabilities = torch.softmax(
        outputs.logits,
        dim=1
    )

    predictions = torch.argmax(
        probabilities,
        dim=1
    ).cpu().numpy()


# ==========================================
# 6. CALCULER LES METRIQUES
# ==========================================

accuracy = accuracy_score(
    true_ids,
    predictions
)

print("\nAccuracy :", round(accuracy, 4))

print("\nRapport de classification :")

print(
    classification_report(
        true_ids,
        predictions,
        labels=list(range(len(id2label))),
        target_names=[
            id2label[i]
            for i in range(len(id2label))
        ],
        zero_division=0
    )
)

print("\nMatrice de confusion :")

print(
    confusion_matrix(
        true_ids,
        predictions,
        labels=list(range(len(id2label)))
    )
)


# ==========================================
# 7. SAUVEGARDER LES RESULTATS
# ==========================================

predicted_labels = [
    id2label[int(prediction)]
    for prediction in predictions
]

confidence = (
    probabilities.max(dim=1).values.cpu().numpy()
)

results = pd.DataFrame({
    "text": texts,
    "true_intent": true_labels,
    "predicted_intent": predicted_labels,
    "confidence": confidence,
    "correct": [
        true == predicted
        for true, predicted in zip(
            true_labels,
            predicted_labels
        )
    ]
})

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

results.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

print("\nRésultats sauvegardés dans :", OUTPUT_FILE)
