
# Data Card - Travel Chatbot

## 1. Description du dataset

Dataset multilingue destiné à l'entrainement
d'un agent conversationnel pour une agence de voyage.

## 2. Objectif

Détecter automatiquement l'intention principale
des messages des clients.

## 3. Intentions

- reservation
- cancellation
- gastronomy
- weather

## 4. Langues

- Français (fr)
- Anglais (en)
- Arabe standard (ar)
- Tunisien (ar_tn)
- Arabizi (arabizi)

## 5. Structure

- text
- intent
- sub_intent
- language

## 6. Origine des données

Exemples rédigés manuellement et exemples
synthétiques générés puis vérifiés.

Aucune donnée personnelle réelle n'est utilisée.

## 7. Préparation

- Suppression des doublons exacts.
- Vérification des labels.
- Contrôle des valeurs manquantes.
- Séparation train / validation / test.

## 8. Limites

- Dataset initial de petite taille.
- Couverture limitée des dialectes.
- Exemples synthétiques à vérifier.
- Performances à mesurer sur un test indépendant.

## 9. Utilisation

Entrainement et évaluation du classifieur
d'intentions basé sur XLM-RoBERTa.
