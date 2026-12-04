
import pandas as pd
from collections import defaultdict

from src.entity_router import extract_request_entities


INPUT_FILE = "data/ner_test_cases.csv"

OUTPUT_FILE = "reports/day4_ner_predictions.csv"
METRICS_FILE = "reports/day4_ner_metrics.csv"


def parse_expected(value):
    entities = set()

    if pd.isna(value) or not str(value).strip():
        return entities

    for item in str(value).split("|"):
        if ":" not in item:
            continue

        label, entity_text = item.split(":", 1)

        entities.add((
            label.strip().upper(),
            entity_text.strip().lower()
        ))

    return entities


def parse_predictions(result):
    entities = set()

    for entity in result["all_entities"]:
        label = entity["label"].upper()
        entity_text = entity["text"].strip().lower()

        if label in {
            "ORIGIN", "DESTINATION", "LOCATION",
            "DATE", "TIME", "AIRLINE", "HOTEL"
        }:
            entities.add((label, entity_text))

    return entities


def calculate_metrics(tp, fp, fn):

    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    return precision, recall, f1


def main():

    df = pd.read_csv(INPUT_FILE)

    total_tp = 0
    total_fp = 0
    total_fn = 0

    language_stats = defaultdict(
        lambda: {"tp": 0, "fp": 0, "fn": 0}
    )

    output_rows = []

    for _, row in df.iterrows():

        text = row["text"]
        language = row["language"]
        intent = row["intent"]

        sub_intent = (
            row["sub_intent"]
            if "sub_intent" in df.columns
            and pd.notna(row.get("sub_intent"))
            else None
        )

        expected = parse_expected(
            row["expected_entities"]
        )

        result = extract_request_entities(
            text=text,
            intent=intent,
            sub_intent=sub_intent,
            language=language
        )

        predicted = parse_predictions(result)

        tp = len(expected & predicted)
        fp = len(predicted - expected)
        fn = len(expected - predicted)

        total_tp += tp
        total_fp += fp
        total_fn += fn

        language_stats[language]["tp"] += tp
        language_stats[language]["fp"] += fp
        language_stats[language]["fn"] += fn

        output_rows.append({
            "text": text,
            "language": language,
            "intent": intent,
            "expected": str(expected),
            "predicted": str(predicted),
            "correct": str(expected & predicted),
            "false_positives": str(predicted - expected),
            "false_negatives": str(expected - predicted)
        })

    precision, recall, f1 = calculate_metrics(
        total_tp, total_fp, total_fn
    )

    print("\n========== NER GLOBAL RESULTS ==========")
    print("Nombre de phrases :", len(df))
    print("True Positives :", total_tp)
    print("False Positives :", total_fp)
    print("False Negatives :", total_fn)
    print(f"Precision : {precision:.4f}")
    print(f"Recall : {recall:.4f}")
    print(f"F1-score : {f1:.4f}")

    print("\n========== RESULTS BY LANGUAGE ==========")

    metrics_rows = [{
        "language": "GLOBAL",
        "precision": precision,
        "recall": recall,
        "f1_score": f1
    }]

    for language, stats in language_stats.items():

        p, r, f = calculate_metrics(
            stats["tp"],
            stats["fp"],
            stats["fn"]
        )

        print(
            f"{language} | "
            f"Precision: {p:.4f} | "
            f"Recall: {r:.4f} | "
            f"F1: {f:.4f}"
        )

        metrics_rows.append({
            "language": language,
            "precision": p,
            "recall": r,
            "f1_score": f
        })

    pd.DataFrame(output_rows).to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8-sig"
    )

    pd.DataFrame(metrics_rows).to_csv(
        METRICS_FILE,
        index=False,
        encoding="utf-8-sig"
    )

    print("\nFichiers sauvegardés :")
    print(OUTPUT_FILE)
    print(METRICS_FILE)


if __name__ == "__main__":
    main()
