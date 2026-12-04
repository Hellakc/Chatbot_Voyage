
import sys
import pandas as pd
import torch

from pathlib import Path
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification
)

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)

# ==========================================
# 1. CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_DIR = BASE_DIR / "models" / "intent_classifier"

SPLIT = sys.argv[1].lower() if len(sys.argv) > 1 else "validation"

if SPLIT not in ["validation", "test"]:
    raise ValueError(
        "Utilisation : python src/evaluate_classifier.py validation"
        " ou python src/evaluate_classifier.py test"
    )

DATA_FILE = BASE_DIR / "data" / "splits" / f"{SPLIT}.csv"

OUTPUT_FILE = (
    BASE_DIR / "reports" / f"day3_{SPLIT}_results.csv"
)

device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

print("Partition évaluée :", SPLIT)
print("Appareil utilisé :", device)

# ==========================================
# 2. CHARGEMENT DU MODELE
# ==========================================

print("\nChargement du modèle...")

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

labels = [
    id2label[i]
    for i in range(len(id2label))
]

label2id = {
    value: key
    for key, value in id2label.items()
}

print("Intentions :", labels)

# ==========================================
# 3. CHARGEMENT DES DONNEES
# ==========================================

df = pd.read_csv(DATA_FILE)

texts = df["text"].astype(str).tolist()
true_labels = df["intent"].tolist()

true_ids = [
    label2id[label]
    for label in true_labels
]

print("Nombre d'exemples :", len(df))

# ==========================================
# 4. PREDICTIONS PAR LOTS
# ==========================================

all_probabilities = []

with torch.no_grad():

    for start in range(0, len(texts), 16):

        batch_texts = texts[start:start + 16]

        encodings = tokenizer(
            batch_texts,
            truncation=True,
            padding=True,
            max_length=128,
            return_tensors="pt"
        )

        encodings = {
            key: value.to(device)
            for key, value in encodings.items()
        }

        outputs = model(**encodings)

        probabilities = torch.softmax(
            outputs.logits,
            dim=1
        )

        all_probabilities.extend(
            probabilities.cpu().numpy()
        )

probabilities = torch.tensor(all_probabilities)

predictions = torch.argmax(
    probabilities,
    dim=1
).numpy()

# ==========================================
# 5. METRIQUES
# ==========================================

accuracy = accuracy_score(true_ids, predictions)

precision = precision_score(
    true_ids,
    predictions,
    average="macro",
    zero_division=0
)

recall = recall_score(
    true_ids,
    predictions,
    average="macro",
    zero_division=0
)

macro_f1 = f1_score(
    true_ids,
    predictions,
    average="macro",
    zero_division=0
)

print("\n========== RESULTATS ==========")
print("Accuracy :", round(accuracy, 4))
print("Macro Precision :", round(precision, 4))
print("Macro Recall :", round(recall, 4))
print("Macro F1 :", round(macro_f1, 4))

# ==========================================
# 6. RAPPORT DE CLASSIFICATION
# ==========================================

print("\n========== RAPPORT DE CLASSIFICATION ==========")

print(
    classification_report(
        true_ids,
        predictions,
        labels=list(range(len(labels))),
        target_names=labels,
        zero_division=0
    )
)

# ==========================================
# 7. MATRICE DE CONFUSION
# ==========================================

matrix = confusion_matrix(
    true_ids,
    predictions,
    labels=list(range(len(labels)))
)

print("\n========== MATRICE DE CONFUSION ==========")
print(matrix)

matrix_df = pd.DataFrame(
    matrix,
    index=labels,
    columns=labels
)

# ==========================================
# 8. SAUVEGARDE DES PREDICTIONS
# ==========================================

predicted_labels = [
    id2label[int(prediction)]
    for prediction in predictions
]

confidence = probabilities.max(dim=1).values.numpy()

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

matrix_file = (
    BASE_DIR / "reports" / f"day3_{SPLIT}_confusion_matrix.csv"
)

matrix_df.to_csv(
    matrix_file,
    encoding="utf-8-sig"
)

print("\nPrédictions sauvegardées :", OUTPUT_FILE)
print("Matrice sauvegardée :", matrix_file)
print("\nÉVALUATION TERMINÉE")
