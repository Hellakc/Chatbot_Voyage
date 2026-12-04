
import sys
from pathlib import Path

import pandas as pd

from src.language_detector import detect_language


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

TEST_FILE = BASE_DIR / "data" / "splits" / "test.csv"
REPORTS_DIR = BASE_DIR / "reports"

PREDICTIONS_FILE = REPORTS_DIR / "language_detection_predictions.csv"
METRICS_FILE = REPORTS_DIR / "language_detection_metrics.csv"

EXPECTED_LANGUAGES = ["fr", "en", "ar", "arabizi"]


# ============================================================
# NORMALISATION DES LABELS
# ============================================================

def normalize_language(language):

    if pd.isna(language):
        return "unknown"

    language = str(language).strip().lower()

    aliases = {
        "french": "fr",
        "français": "fr",
        "english": "en",
        "anglais": "en",
        "arabic": "ar",
        "arabe": "ar",
        "arabizi": "arabizi",
    }

    return aliases.get(language, language)


# ============================================================
# CHARGEMENT DU DATASET
# ============================================================

def load_test_dataset():

    if not TEST_FILE.exists():
        raise FileNotFoundError(
            f"Dataset introuvable : {TEST_FILE}"
        )

    df = pd.read_csv(TEST_FILE)

    required_columns = {"text", "language"}

    if not required_columns.issubset(df.columns):
        raise ValueError(
            "Le dataset doit contenir les colonnes : "
            "text et language."
        )

    df = df.dropna(subset=["text", "language"]).copy()

    df["language"] = df["language"].apply(normalize_language)

    # Garder uniquement les quatre langues
    df = df[
        df["language"].isin(EXPECTED_LANGUAGES)
    ].copy()

    if df.empty:
        raise ValueError(
            "Aucun exemple valide trouvé dans le dataset."
        )

    return df


# ============================================================
# EVALUATION
# ============================================================

def evaluate_language_detector():

    print("\n" + "=" * 60)
    print(" EVALUATION DE LA DETECTION DE LANGUE")
    print("=" * 60)

    df = load_test_dataset()

    print(f"\nNombre total de phrases : {len(df)}")

    print("\nDistribution des langues réelles :")
    print(df["language"].value_counts().to_string())

    results = []

    # Prédiction de chaque phrase
    for index, row in df.iterrows():

        text = str(row["text"])
        true_language = row["language"]

        prediction = detect_language(text)

        predicted_language = normalize_language(
            prediction["language"]
        )

        correct = predicted_language == true_language

        results.append({
            "text": text,
            "true_language": true_language,
            "predicted_language": predicted_language,
            "correct": correct
        })

        if (len(results) % 20 == 0) or (len(results) == len(df)):
            print(
                f"\rProgression : {len(results)}/{len(df)}",
                end=""
            )

    print("\n")

    results_df = pd.DataFrame(results)

    # ========================================================
    # ACCURACY PAR LANGUE
    # ========================================================

    metrics = []

    for language in EXPECTED_LANGUAGES:

        subset = results_df[
            results_df["true_language"] == language
        ]

        total = len(subset)

        if total == 0:
            continue

        correct = int(subset["correct"].sum())

        accuracy = (correct / total) * 100

        metrics.append({
            "language": language,
            "total_examples": total,
            "correct_predictions": correct,
            "incorrect_predictions": total - correct,
            "accuracy_percent": round(accuracy, 2)
        })

    metrics_df = pd.DataFrame(metrics)

    print("=" * 60)
    print(" ACCURACY PAR LANGUE")
    print("=" * 60)

    print(metrics_df.to_string(index=False))

    # ========================================================
    # SAUVEGARDE DES RESULTATS
    # ========================================================

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    results_df.to_csv(
        PREDICTIONS_FILE,
        index=False,
        encoding="utf-8-sig"
    )

    metrics_df.to_csv(
        METRICS_FILE,
        index=False,
        encoding="utf-8-sig"
    )

    print("\nFichiers générés :")
    print(f"1. {PREDICTIONS_FILE}")
    print(f"2. {METRICS_FILE}")

    print("\nEvaluation terminée.")


# ============================================================
# EXECUTION
# ============================================================

if __name__ == "__main__":

    try:
        evaluate_language_detector()

    except Exception as error:
        print(f"\nErreur : {error}")
        sys.exit(1)
