
import csv
import time
from pathlib import Path

from src.pipeline import process_message


# Requêtes volontairement ambiguës
TEST_MESSAGES = [
    "Je veux voyager.",
    "Je veux réserver.",
    "Je veux partir demain.",
    "I want to book something.",
    "N7eb nsafar.",
]

OUTPUT_FILE = Path("reports/ambiguity_response_times.csv")
TARGET_SECONDS = 2.0


def asks_for_clarification(result):
    """Détermine si le pipeline semble demander une précision."""

    if not isinstance(result, dict):
        return False

    stage = str(result.get("stage", "")).lower()
    answer = str(result.get("answer", "")).lower()

    clarification_stages = {
        "awaiting_clarification",
        "collecting_information",
    }

    if stage in clarification_stages:
        return True

    if result.get("needs_clarification") is True:
        return True

    clarification_words = [
        "préciser",
        "précision",
        "veuillez préciser",
        "pouvez-vous préciser",
        "quel type",
        "combien",
        "quelle date",
        "which",
        "please specify",
        "could you clarify",
        "what would you like",
        "chneya",
        "chnowa",
    ]

    return any(word in answer for word in clarification_words)


def main():
    print("=" * 65)
    print("ÉVALUATION : TEMPS DE RÉPONSE ET REQUÊTES AMBIGUËS")
    print("=" * 65)

    print("\nInitialisation des modèles (mesure exclue)...")

    # Échauffement : le temps de chargement des modèles n'est pas mesuré.
    process_message("Je veux réserver un hôtel à Rome demain.")

    print("\nDébut des tests...\n")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    results = []

    for message in TEST_MESSAGES:
        print("-" * 65)
        print("MESSAGE :", message)

        start = time.perf_counter()

        try:
            result = process_message(message)
            elapsed = time.perf_counter() - start

            answer = str(result.get("answer", "Aucune réponse"))
            stage = str(result.get("stage", "inconnu"))
            intent = str(result.get("intent", "None"))
            clarification = asks_for_clarification(result)

            success = elapsed < TARGET_SECONDS

            print(f"INTENTION : {intent}")
            print(f"ÉTAPE : {stage}")
            print(f"CLARIFICATION : {'OUI' if clarification else 'NON'}")
            print(f"TEMPS : {elapsed:.3f} secondes")
            print(f"OBJECTIF < 2 s : {'ATTEINT' if success else 'NON ATTEINT'}")
            print("RÉPONSE :", answer)

            results.append({
                "message": message,
                "intent": intent,
                "stage": stage,
                "clarification": clarification,
                "response_time_seconds": round(elapsed, 3),
                "under_2_seconds": success,
                "answer": answer,
            })

        except Exception as error:
            elapsed = time.perf_counter() - start
            print("ERREUR :", error)

            results.append({
                "message": message,
                "intent": "error",
                "stage": "error",
                "clarification": False,
                "response_time_seconds": round(elapsed, 3),
                "under_2_seconds": elapsed < TARGET_SECONDS,
                "answer": str(error),
            })

    # Sauvegarde des résultats
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

    # Statistiques
    times = [item["response_time_seconds"] for item in results]
    average_time = sum(times) / len(times)

    fast_count = sum(item["under_2_seconds"] for item in results)
    clarification_count = sum(item["clarification"] for item in results)

    print("\n" + "=" * 65)
    print("RÉSULTATS GLOBAUX")
    print("=" * 65)

    print(f"Nombre de requêtes : {len(results)}")
    print(f"Temps moyen : {average_time:.3f} secondes")
    print(f"Temps maximum : {max(times):.3f} secondes")
    print(f"Requêtes traitées en moins de 2 s : {fast_count}/{len(results)}")
    print(
        f"Requêtes avec demande de clarification : "
        f"{clarification_count}/{len(results)}"
    )

    print("\nFichier sauvegardé :", OUTPUT_FILE)

    print("\nÉVALUATION :")

    if fast_count == len(results):
        print("Objectif de temps inférieur à 2 secondes : ATTEINT")
    else:
        print("Objectif de temps inférieur à 2 secondes : NON ATTEINT")

    if clarification_count == len(results):
        print("Gestion des requêtes ambiguës : ATTEINTE")
    else:
        print("Gestion des requêtes ambiguës : À AMÉLIORER")


if __name__ == "__main__":
    main()
