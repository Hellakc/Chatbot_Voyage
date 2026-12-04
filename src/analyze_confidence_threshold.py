
import pandas as pd
from pathlib import Path

# ==========================================
# 1. CHARGER LES RESULTATS VALIDATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR / "reports" / "day3_validation_results.csv"
)

OUTPUT_FILE = (
    BASE_DIR / "reports" / "day3_threshold_analysis.csv"
)

df = pd.read_csv(INPUT_FILE)

total = len(df)

# ==========================================
# 2. TESTER PLUSIEURS SEUILS
# ==========================================

thresholds = [
    0.50, 0.60, 0.70, 0.75,
    0.80, 0.85, 0.90, 0.95, 0.98
]

results = []

for threshold in thresholds:

    accepted = df[df["confidence"] >= threshold]

    accepted_count = len(accepted)
    rejected_count = total - accepted_count

    if accepted_count > 0:

        correct_count = (
            accepted["correct"].astype(str).str.lower() == "true"
        ).sum()

        errors = accepted_count - correct_count

        accuracy = correct_count / accepted_count

        error_rate = errors / accepted_count

    else:

        correct_count = 0
        errors = 0
        accuracy = 0
        error_rate = 0

    coverage = accepted_count / total

    results.append({
        "threshold": threshold,
        "accepted": accepted_count,
        "rejected": rejected_count,
        "coverage": round(coverage, 4),
        "correct_accepted": int(correct_count),
        "errors_accepted": int(errors),
        "accuracy_accepted": round(accuracy, 4),
        "error_rate_accepted": round(error_rate, 4)
    })

# ==========================================
# 3. AFFICHER LES RESULTATS
# ==========================================

results_df = pd.DataFrame(results)

print("\n========== ANALYSE DES SEUILS ==========")
print(results_df.to_string(index=False))

# ==========================================
# 4. SAUVEGARDER
# ==========================================

results_df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

print("\nRésultats sauvegardés :", OUTPUT_FILE)
