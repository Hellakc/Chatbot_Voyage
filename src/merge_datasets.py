
import pandas as pd
from pathlib import Path

# Dossier contenant les fichiers initiaux
DATA_DIR = Path("data/raw")

# Fichiers à fusionner
files = [
    "reservation_examples.csv",
    "cancellation_examples.csv",
    "gastronomy_examples.csv",
    "weather_examples.csv"
]

datasets = []

for file in files:
    path = DATA_DIR / file

    df = pd.read_csv(path)
    datasets.append(df)

# Fusion des quatre datasets
dataset = pd.concat(datasets, ignore_index=True)

# Sauvegarde du dataset complet
output_path = DATA_DIR / "dataset.csv"
dataset.to_csv(output_path, index=False, encoding="utf-8-sig")

print("Fusion terminée !")
print("Nombre total d'exemples :", len(dataset))
print("\nRépartition des intentions :")
print(dataset["intent"].value_counts())

print("\nAperçu du dataset :")
print(dataset.head(10))
