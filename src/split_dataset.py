import pandas as pd

from sklearn.model_selection import train_test_split

# Charger le dataset nettoyé
df = pd.read_csv("data/processed/dataset.csv")

# Première séparation : 70 % train, 30 % temporaire
train, temp = train_test_split(
    df,
    test_size=0.30,
    random_state=42,
    stratify=df["intent"]
)

# Deuxième séparation : 15 % validation, 15 % test
validation, test = train_test_split(
    temp,
    test_size=0.50,
    random_state=42,
    stratify=temp["intent"]
)

# Sauvegarder les trois fichiers
train.to_csv("data/splits/train.csv", index=False)
validation.to_csv("data/splits/validation.csv", index=False)
test.to_csv("data/splits/test.csv", index=False)

print("Séparation terminée !")

print("Train :", len(train))
print("Validation :", len(validation))
print("Test :", len(test))

print("\nRépartition Train :")
print(train["intent"].value_counts())

print("\nRépartition Validation :")
print(validation["intent"].value_counts())

print("\nRépartition Test :")
print(test["intent"].value_counts())
