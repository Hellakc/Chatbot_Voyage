
import pandas as pd

df = pd.read_csv("data/raw/dataset.csv")

# 1. Vérifier les colonnes
print("Colonnes :")
print(df.columns.tolist())

# 2. Vérifier les valeurs manquantes
print("\nValeurs manquantes :")
print(df.isnull().sum())

# 3. Vérifier les doublons exacts
print("\nNombre de doublons :")
print(df.duplicated().sum())

# 4. Vérifier les intentions
print("\nIntentions présentes :")
print(df["intent"].value_counts())

# 5. Vérifier les langues
print("\nLangues présentes :")
print(df["language"].value_counts())

# 6. Vérifier les sous-catégories
print("\nSous-catégories :")
print(df.groupby(["intent", "sub_intent"]).size())

# 7. Vérifier les phrases vides
print("\nPhrases vides :")
print((df["text"].astype(str).str.strip() == "").sum())

# supprimer les espaces inutiles :
df["text"] = df["text"].astype(str).str.strip()

# 6. Sauvegarder le dataset dans le dossier processed
df.to_csv(
    "data/processed/dataset.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nDataset sauvegardé avec succès !")