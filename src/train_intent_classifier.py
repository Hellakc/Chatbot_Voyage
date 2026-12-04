#Ce code réalise une opération appelée Fine-tuning d'un modèle de Deep Learning pour la classification des intentions des utilisateurs.
#L'objectif est que le modèle comprenne automatiquement l'intention de chaque message.
# le code code entraîne un modèle appelé XLM-RoBERTa pour reconnaître exactement quatre intentions
#À la fin, tu obtiens un modèle entraîné capable de prédire l'intention d'un nouveau message.


import random  #-->Générer des valeurs aléatoires
import numpy as np  #-->Manipuler des tableaux numériques
import pandas as pd  #-->Lire et manipuler les datasets CSV
import torch  #-->Construire et entraîner le réseau de neurones

from pathlib import Path
from torch.utils.data import Dataset, DataLoader #-->DataLoader: fournit les données au modèle par lots (batches).
from torch.optim import AdamW #-->algorithme qui ajuste les paramètres du modèle pendant l'entraînement

from transformers import (
    AutoTokenizer, #-->transforme les phrases en nombres compréhensibles par le modèle
    AutoModelForSequenceClassification #-->charge un modèle pré-entraîné adapté à la classification de textes
)

from sklearn.metrics import accuracy_score, f1_score #-->Permet de mesurer les performances du modèle.




# ==========================================
# 1. CONFIGURATION
# ==========================================

MODEL_NAME = "xlm-roberta-base"

BASE_DIR = Path(__file__).resolve().parent.parent

TRAIN_FILE = BASE_DIR / "data" / "splits" / "train.csv"
VALIDATION_FILE = BASE_DIR / "data" / "splits" / "validation.csv"

OUTPUT_DIR = BASE_DIR / "models" / "intent_classifier" #-->dossier où sera sauvegardé le meilleur modèle

LABELS = [   #-->les quatre classes que le modèle doit apprendre
    "reservation",
    "cancellation",
    "gastronomy",
    "weather"
]

label2id = { #-->Parce que le modèle ne travaille pas directement avec les mots « reservation » ou « weather », donc lrésultat bch i5alleha  "reservation": 0,"cancellation": 1 ect

    label: index
    for index, label in enumerate(LABELS)
}

id2label = { #-->Et id2label fait l'opération inverse de label2id
    index: label
    for label, index in label2id.items()
}

MAX_LENGTH = 128 #Nombre maximal de tokens par message
BATCH_SIZE = 8 #Nombre de messages traités ensemble
EPOCHS = 3 #Nombre de passages sur les données
LEARNING_RATE = 2e-5 #Vitesse d'apprentissage
#==> Ces valeurs sont un point de départ, pas des paramètres optimaux garantis.

# ==========================================
# 2. REPRODUCTIBILITE
# ==========================================

#--> contrôler l'aléatoire pour rendre les expériences plus reproductibles
SEED = 42

random.seed(SEED)
np.random.seed(SEED)
torch.manual_seed(SEED)

if torch.cuda.is_available():
    torch.cuda.manual_seed_all(SEED)


# ==========================================
# 3. CHOISIR LE CPU OU LE GPU
# ==========================================

device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

print("Appareil utilisé :", device)


# ==========================================
# 4. CHARGER LES DONNEES
# ==========================================

train_df = pd.read_csv(TRAIN_FILE)
validation_df = pd.read_csv(VALIDATION_FILE)

# Vérifier que les intentions sont correctes
for label in train_df["intent"].unique():
    if label not in LABELS:
        raise ValueError(f"Intention inconnue dans Train : {label}")

for label in validation_df["intent"].unique():
    if label not in LABELS:
        raise ValueError(f"Intention inconnue dans Validation : {label}")

print("Nombre de données Train :", len(train_df))
print("Nombre de données Validation :", len(validation_df))


# ==========================================
# 5. CHARGER LE TOKENIZER
# ==========================================

print("\nChargement du tokenizer...")

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

print("Tokenizer chargé !")


# ==========================================
# 6. PREPARER LES DONNEES
# ==========================================

class IntentDataset(Dataset):

    def __init__(self, dataframe, tokenizer):

        self.texts = dataframe["text"].astype(str).tolist()

        self.labels = [
            label2id[label]
            for label in dataframe["intent"]
        ]

        self.encodings = tokenizer(
            self.texts,
            truncation=True, #-->Coupe les phrases trop longues
            padding=True,  #-->Ajoute du remplissage pour aligner les séquences
            max_length=MAX_LENGTH, #-->Limite la longueur à 128 tokens
            return_tensors="pt" #-->Retourne des tenseurs PyTorch
        )

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, index):

        item = {
            key: value[index]
            for key, value in self.encodings.items()
        }

        item["labels"] = torch.tensor(
            self.labels[index],
            dtype=torch.long
        )

        return item


train_dataset = IntentDataset(train_df, tokenizer)

validation_dataset = IntentDataset(
    validation_df,
    tokenizer
)


# ==========================================
# 7. CREER LES DATA LOADERS
# ==========================================

train_loader = DataLoader(
    train_dataset,
    batch_size=BATCH_SIZE,
    shuffle=True #--True Pour mélanger les exemples avant chaque époque et éviter que le modèle apprenne à partir d'un ordre fixe.

)

validation_loader = DataLoader(
    validation_dataset,
    batch_size=BATCH_SIZE,
    shuffle=False #-->On ne mélange pas les données de validation, car on veut une évaluation stable.

)


# ==========================================
# 8. CHARGER LE MODELE
# ==========================================

#--> C'est ici que tu charges réellement le modèle.


print("\nChargement de XLM-RoBERTa...")

model = AutoModelForSequenceClassification.from_pretrained(
    MODEL_NAME,
    num_labels=len(LABELS), #-->indique que tu souhaites quatre classes, donc le modèle ajoute une tête de classification adaptée à ces quatre catégories
    id2label=id2label,
    label2id=label2id
)

model.to(device) #-->Place le modèle sur le CPU

print("Modèle chargé !")


# ==========================================
# 9. CONFIGURER L'OPTIMISEUR
# ==========================================

optimizer = AdamW(
    model.parameters(),
    lr=LEARNING_RATE #-->Le Learning Rate est le taux d'apprentissage

    #2e-5 :C'est une valeur couramment utilisée pour le fine-tuning des modèles Transformer pré-entraînés,
    #Une valeur trop grande peut déstabiliser l'apprentissage. Une valeur trop petite peut ralentir la convergence.

)


# ==========================================
# 10. FONCTION D'EVALUATION
# ==========================================

def evaluate(model, dataloader):

    model.eval() # le modèle passe en mode évaluation, donc il ne doit plus se comporter comme pendant l'entraînement.



    all_predictions = []
    all_labels = []

    with torch.no_grad():  #-->Cela désactive le calcul des gradients,Parce que pendant l'évaluation, tu ne veux pas modifier les paramètres du modèle. Tu veux simplement mesurer ses performances.



        for batch in dataloader:

            batch = {
                key: value.to(device)
                for key, value in batch.items()
            }

            labels = batch["labels"]

            outputs = model( #-->Le modèle reçoit les messages et retourne des scores appelés logits.
                input_ids=batch["input_ids"],
                attention_mask=batch["attention_mask"]
            )

            predictions = torch.argmax( #-->argmax récupère l'indice du score le plus élevé.
                outputs.logits,
                dim=1
            )

            all_predictions.extend(
                predictions.cpu().numpy()
            )

            all_labels.extend(
                labels.cpu().numpy()
            )

    accuracy = accuracy_score( #-->L'Accuracy mesure le pourcentage de prédictions correctes.
        all_labels,
        all_predictions
    )

    macro_f1 = f1_score( #-->une bonne métrique pour suivre les performances de tes quatre intentions.
#Le Macro F1 calcule le F1 de chaque catégorie, puis fait la moyenne en donnant le même poids à chaque catégorie.

        all_labels,
        all_predictions,
        average="macro",
        zero_division=0
    )

    return accuracy, macro_f1


# ==========================================
# 11. ENTRAINEMENT
# ==========================================

best_f1 = -1

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

for epoch in range(EPOCHS):

    model.train() #place le modèle en mode entraînement.

    total_loss = 0

    print(f"\n===== EPOCH {epoch + 1}/{EPOCHS} =====")

    for batch in train_loader:    #-->Le programme récupère les batches de huit exemples.

        batch = {
            key: value.to(device)
            for key, value in batch.items()
        }

        optimizer.zero_grad()

        outputs = model(**batch)

        loss = outputs.loss   #-->La Loss représente l'erreur de prédiction

        loss.backward() #-->C'est la rétropropagation du gradient (Backpropagation), elle calcule comment modifier les paramètres du modèle pour réduire l'erreur

        optimizer.step()

        total_loss += loss.item() #-->Tu additionnes les pertes de tous les batches pour calculer la Loss moyenne de l'époque.

    average_loss = total_loss / len(train_loader)

    accuracy, macro_f1 = evaluate( #-->Après chaque époque, tu évalues le modèle :

        model,
        validation_loader
    )

    #Une époque signifie que le modèle parcourt une fois l'ensemble des données d'entraînement.
    #Tu demandes donc trois passages complets.



    print("Loss :", round(average_loss, 4))
    print("Validation Accuracy :", round(accuracy, 4))
    print("Validation Macro F1 :", round(macro_f1, 4))

    # Sauvegarder le meilleur modèle selon Macro F1
    if macro_f1 > best_f1:

        best_f1 = macro_f1

        model.save_pretrained(OUTPUT_DIR)
        tokenizer.save_pretrained(OUTPUT_DIR)

        print("Meilleur modèle sauvegardé !")


print("\n===================================")
print("ENTRAINEMENT TERMINE")
print("Meilleur Validation Macro F1 :", round(best_f1, 4))
print("Modèle sauvegardé dans :", OUTPUT_DIR)
print("===================================")
