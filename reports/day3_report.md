
# Rapport du Jour 3 — Classification des intentions

## 1. Objectif

Développer un modèle multilingue capable de classifier les messages des utilisateurs selon quatre intentions :
- reservation
- cancellation
- gastronomy
- weather

## 2. Dataset

- Nombre total d'exemples : 1000
- Nombre d'intentions : 4
- Train : 700 exemples (70 %)
- Validation : 150 exemples (15 %)
- Test : 150 exemples (15 %)

## 3. Modèle utilisé

- Modèle : xlm-roberta-base
- Méthode : Fine-tuning
- Nombre d'epochs : 3
- Batch size : 8
- Learning rate : 2e-5
- Longueur maximale : 128 tokens
- Environnement : CPU

## 4. Résultats

Validation :
- Accuracy : 98,67 %
- Macro F1 : 98,67 %

Test :
- Accuracy : 98 %
- Macro F1 : 98 %

Tests personnalisés :
- Messages testés : 10
- Prédictions correctes : 10
- Résultat : 100 %

## 5. Analyse

Le modèle a correctement identifié les quatre intentions.
Les tests ont couvert le français, l'anglais, l'arabe et l'Arabizi.

La matrice de confusion montre trois erreurs sur les 150 messages de test :
- Une confusion entre cancellation et reservation.
- Une confusion entre gastronomy et reservation.
- Une confusion entre gastronomy et weather.

## 6. Conclusion

Le fine-tuning de XLM-RoBERTa a permis d'obtenir
de bons résultats pour la classification multilingue
des quatre intentions du chatbot.

Le modèle est sauvegardé dans :
models/intent_classifier

Des tests supplémentaires sur des messages réels
et des formulations variées seront nécessaires
pour vérifier sa robustesse.


### Limites identifiées lors des tests supplémentaires

Le modèle présente quelques difficultés avec certaines formulations en dialecte tunisien.

Par exemple, le message "Chnowa najem nakel fi Tounes?" a été classé comme reservation au lieu de gastronomy.

Cela montre que le dataset doit être enrichi avec davantage d'exemples en dialecte tunisien, notamment pour l'intention gastronomy.

Certains messages correctement classés présentent également une confiance plus faible, comme une demande d'annulation formulée en dialecte tunisien.
