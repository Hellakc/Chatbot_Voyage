# Évaluation des critères de succès du projet

## 1. Objectif de l'évaluation

Cette évaluation a pour objectif de vérifier les performances de deux composants de l'agent conversationnel pour une agence de voyage :

- **Classification des requêtes** : identifier automatiquement l'intention de l'utilisateur.
- **Détection de langue** : identifier la langue ou le dialecte utilisé dans le message.

L'objectif est de vérifier si les performances de ces composants respectent les critères de succès définis pour le projet.

---

# PARTIE 1 : CLASSIFICATION DES REQUÊTES

## 2. Objectif de la classification

Le modèle doit être capable de comprendre les demandes des utilisateurs et de les classer automatiquement dans l'une des quatre intentions suivantes :

- `reservation` : demandes de réservation.
- `cancellation` : demandes d'annulation.
- `gastronomy` : demandes liées à la gastronomie.
- `weather` : demandes liées à la météo.

L'objectif est de vérifier si les performances du modèle respectent les critères de succès définis pour la classification des requêtes.

## 3. Méthodologie d'évaluation

L'évaluation a été réalisée à l'aide du script `src/evaluate_classifier.py`, en utilisant la partition de test.

**Configuration de l'évaluation :**

- Modèle : classificateur d'intentions basé sur XLM-RoBERTa.
- Modèle chargé depuis : `models/intent_classifier`.
- Jeu de données : `data/splits/test.csv`.
- Nombre d'exemples évalués : 154.
- Environnement d'exécution : CPU.
- Nombre de classes : 4.

Le script recharge le modèle entraîné, effectue les prédictions sur les phrases du jeu de test et compare les intentions prédites avec les intentions réelles.

Les métriques suivantes sont calculées :

- **Accuracy** : proportion des prédictions correctes parmi toutes les prédictions.
- **Macro Precision** : moyenne des précisions des quatre classes.
- **Macro Recall** : moyenne des rappels des quatre classes.
- **Macro F1-score** : moyenne des F1-scores des quatre classes.

Une matrice de confusion est également générée afin d'analyser les bonnes classifications et les erreurs.

## 4. Résultats obtenus

### 4.1. Comparaison avec les critères de succès

| Critère | Objectif | Résultat obtenu | Statut |
|---|---:|---:|---|
| Accuracy | > 85 % | 97,40 % | Atteint |
| Macro F1-score | > 85 % | 97,40 % | Atteint |
| Matrice de confusion | Disponible | Générée | Atteint |

Les résultats montrent que le modèle dépasse les deux seuils de performance définis pour la classification des requêtes.

### 4.2. Métriques globales

| Métrique | Valeur |
|---|---:|
| Accuracy | 0.9740 |
| Macro Precision | 0.9742 |
| Macro Recall | 0.9742 |
| Macro F1-score | 0.9740 |

Le modèle a correctement classé **150 phrases sur 154**, soit une Accuracy de 97,40 %.

Il a commis 4 erreurs de classification sur l'ensemble du jeu de test.

### 4.3. Résultats détaillés par classe

| Classe | Precision | Recall | F1-score | Support |
|---|---:|---:|---:|---:|
| Reservation | 0.97 | 0.95 | 0.96 | 38 |
| Cancellation | 0.95 | 0.97 | 0.96 | 39 |
| Gastronomy | 1.00 | 0.97 | 0.99 | 40 |
| Weather | 0.97 | 1.00 | 0.99 | 37 |
| **Macro average** | **0.97** | **0.97** | **0.97** | **154** |

Les quatre classes présentent des performances élevées. La classe `weather` possède un rappel de 1.00, ce qui signifie que toutes les phrases météo du jeu de test ont été correctement identifiées.

## 5. Matrice de confusion

La matrice de confusion obtenue est la suivante.

**Ordre des classes :** reservation, cancellation, gastronomy, weather.

| Classe réelle / prédite | Reservation | Cancellation | Gastronomy | Weather |
|---|---:|---:|---:|---:|
| Reservation | 36 | 2 | 0 | 0 |
| Cancellation | 1 | 38 | 0 | 0 |
| Gastronomy | 0 | 0 | 39 | 1 |
| Weather | 0 | 0 | 0 | 37 |

### Analyse de la matrice

- **Reservation :** 36 phrases correctement classées et 2 confondues avec cancellation.
- **Cancellation :** 38 phrases correctement classées et 1 confondue avec reservation.
- **Gastronomy :** 39 phrases correctement classées et 1 confondue avec weather.
- **Weather :** les 37 phrases ont été correctement classées.

La majorité des prédictions se trouvent sur la diagonale de la matrice, ce qui indique une bonne capacité de classification.

Les erreurs observées concernent principalement une confusion entre les intentions reservation et cancellation.

## 6. Fichiers générés

À la fin de l'évaluation, le script a enregistré automatiquement les résultats dans le dossier `reports` :

| Fichier | Description |
|---|---|
| `day3_test_results.csv` | Détail des 154 phrases, intentions réelles, prédictions, confiances et exactitude des prédictions. |
| `day3_test_confusion_matrix.csv` | Matrice de confusion du jeu de test. |

**Script utilisé :** `src/evaluate_classifier.py`

Commande d'exécution :

```bash
python src/evaluate_classifier.py test
```

## 7. Conclusion de la classification des requêtes

L'évaluation du composant Classification des requêtes montre que le modèle atteint les objectifs de performance fixés dans les critères de succès du projet.

Avec une Accuracy de **97,40 %** et un Macro F1-score de **97,40 %**, le modèle dépasse le seuil attendu de 85 % pour les deux métriques.

La matrice de confusion confirme également une bonne classification des quatre intentions, avec seulement 4 erreurs sur 154 exemples.

**Conclusion : le critère de succès relatif à la classification des requêtes est validé.**

---

# PARTIE 2 : DÉTECTION DE LANGUE

## 8. Objectif de la détection de langue

Cette évaluation a pour objectif de vérifier la capacité du composant de détection de langue à identifier automatiquement la langue ou le dialecte utilisé par l'utilisateur dans ses messages.

Le système doit prendre en charge quatre catégories :

- `fr` : français.
- `en` : anglais.
- `ar` : arabe.
- `arabizi` : dialecte tunisien écrit en caractères latins et chiffres.

L'objectif est d'obtenir une Accuracy supérieure ou égale à 90 % pour chaque langue ou dialecte.

## 9. Méthodologie d'évaluation

L'évaluation a été réalisée à l'aide du script `src/evaluate_language_detector.py`, en utilisant la partition de test.

**Configuration de l'évaluation :**

- Modèle : `papluca/xlm-roberta-base-language-detection`.
- Script de détection : `src/language_detector.py`.
- Jeu de données : `data/splits/test.csv`.
- Nombre total d'exemples : 154.
- Nombre de catégories évaluées : 4.

Le script effectue les étapes suivantes :

1. Chargement des phrases du jeu de test.
2. Détection de la langue avec le modèle XLM-RoBERTa.
3. Comparaison entre la langue prédite et la langue réelle.
4. Calcul de l'Accuracy pour chaque langue ou dialecte.
5. Enregistrement des prédictions et des métriques dans des fichiers CSV.

## 10. Résultats obtenus

### 10.1. Comparaison avec les critères de succès

| Langue / dialecte | Nombre d'exemples | Prédictions correctes | Accuracy | Objectif ≥ 90 % | Statut |
|---|---:|---:|---:|---|---|
| Français (fr) | 49 | 49 | 100 % | Oui | Atteint |
| Anglais (en) | 38 | 38 | 100 % | Oui | Atteint |
| Arabe (ar) | 31 | 31 | 100 % | Oui | Atteint |
| Arabizi | 36 | 0 | 0 % | Non | Non atteint |

**Accuracy globale : 76,62 %.**

### 10.2. Analyse des résultats

Le modèle présente d'excellentes performances pour les trois langues prises en charge : français, anglais et arabe, avec une Accuracy de 100 % pour chacune.

En revanche, les 36 phrases en Arabizi ont été classées incorrectement.

Cette limitation s'explique par le fait que le modèle préentraîné utilisé ne possède pas de classe spécifique pour l'Arabizi.

Par exemple, lors d'un test individuel, la phrase suivante :

`N7eb nréservi hotel fi Paris`

a été identifiée comme du néerlandais (`nl`), avec une confiance de 80,71 %. La détection a donc été rejetée, car elle n'a pas dépassé le seuil de confiance de 90 %.

Il est important de distinguer la détection de l'arabe écrit en caractères arabes de celle de l'Arabizi : le modèle reconnaît correctement l'arabe, mais ne reconnaît pas le dialecte tunisien écrit en caractères latins.

### 10.3. Tests individuels de détection

Des tests individuels ont également été effectués pour vérifier le fonctionnement du composant sur différentes langues.

| Message testé | Langue prédite | Confiance | Détection acceptée |
|---|---|---:|---|
| Je veux réserver un hôtel à Paris. | fr | 99,32 % | Oui |
| I want to book a hotel in Paris. | en | 98,97 % | Oui |
| أريد حجز فندق في باريس | ar | 99,42 % | Oui |
| نحب نحجز فندق في باريس | ar | 99,21 % | Oui |
| N7eb nréservi hotel fi Paris | nl | 80,71 % | Non |

Ces tests confirment le bon fonctionnement de la détection pour le français, l'anglais et l'arabe. Ils mettent également en évidence la difficulté de reconnaissance de l'Arabizi.

## 11. Fichiers générés

Le script a généré automatiquement les fichiers suivants dans le dossier `reports` :

| Fichier | Description |
|---|---|
| `language_detection_predictions.csv` | Détail des phrases, langues réelles, langues prédites et exactitude des prédictions. |
| `language_detection_metrics.csv` | Accuracy calculée séparément pour chaque langue et dialecte. |

**Script utilisé :** `src/evaluate_language_detector.py`

Commande d'exécution :

```bash
python -m src.evaluate_language_detector
```

## 12. Améliorations envisagées

Afin d'améliorer la reconnaissance de l'Arabizi, une évolution possible consiste à adapter le modèle par **Fine-tuning** sur un dataset contenant des exemples représentatifs du dialecte tunisien écrit en caractères latins et chiffres.

Une autre possibilité est de développer un mécanisme spécifique de détection de l'Arabizi avant d'utiliser le modèle multilingue existant.

Ces améliorations permettraient de mieux prendre en charge les messages rédigés en Derja tunisienne.

Il est important de préciser que le Fine-tuning spécifique à l'Arabizi n'a pas encore été réalisé dans la version actuelle du projet.

## 13. Conclusion de la détection de langue

L'évaluation montre que le composant de détection de langue atteint le seuil de 90 % pour le français, l'anglais et l'arabe, avec une Accuracy de 100 % pour chacune de ces catégories.

Cependant, le système ne prend pas encore correctement en charge l'Arabizi, avec une Accuracy de 0 % sur cette catégorie.

**Conclusion : le critère de succès relatif à la détection de langue est partiellement atteint.** Une amélioration spécifique de la détection de l'Arabizi est nécessaire pour atteindre l'objectif fixé pour les quatre catégories.

---

# 14. Conclusion générale

Les évaluations réalisées permettent de constater que les deux composants présentent des niveaux de performance différents.

- **Classification des requêtes :** critère validé, avec une Accuracy de 97,40 % et un Macro F1-score de 97,40 %.
- **Détection de langue :** critère partiellement atteint, avec une Accuracy de 100 % pour le français, l'anglais et l'arabe, mais de 0 % pour l'Arabizi.

La classification des intentions répond aux objectifs fixés. En revanche, la détection de l'Arabizi constitue un axe d'amélioration pour renforcer la prise en charge du dialecte tunisien dans les messages des utilisateurs.

### Évaluation du temps de réponse et de la gestion des requêtes ambiguës

Une optimisation du pipeline a été réalisée afin de réduire le temps de traitement des requêtes ambiguës. Une détection rapide basée sur des règles Python a été ajoutée après la détection de langue, permettant d'identifier les demandes incomplètes sans déclencher les appels à Ollama, au classificateur d'intentions ou au module RAG.

L'évaluation a été effectuée sur 5 requêtes ambiguës en mesurant le temps de traitement après le chargement des modèles.

**Résultats obtenus :**
- Temps de réponse moyen : 0,022 seconde.
- Temps de réponse maximal : 0,036 seconde.
- Requêtes traitées en moins de 2 secondes : 5/5 (100 %).
- Requêtes ayant déclenché une demande de clarification : 5/5 (100 %).

**Conclusion :** Le critère de temps de réponse inférieur à 2 secondes et la gestion des requêtes ambiguës sont atteints sur l'échantillon testé.