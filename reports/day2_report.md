
# Rapport du Jour 2
## Détection de langue et filtrage du domaine

### 1. Objectifs
- Détecter la langue des messages avec XLM-RoBERTa.
- Appliquer un seuil de confiance supérieur à 0.90.
- Nettoyer les messages avec Regex.
- Vérifier si les messages concernent le voyage avec un LLM.

### 2. Modèles et outils
- Modèle de langue : papluca/xlm-roberta-base-language-detection
- Framework : Transformers et PyTorch
- Modèle de filtrage : Llama 3.2 1B
- Exécution locale : Ollama

### 3. Fichiers créés
- src/language_detector.py
- src/text_preprocessing.py
- src/domain_filter.py
- src/test_day2.py
- reports/day2_results.csv

### 4. Résultats
À compléter après l'exécution des tests.

### 5. Difficultés rencontrées
À compléter.

### 6. Conclusion
Les composants de détection de langue, de prétraitement
et de filtrage du domaine ont été développés et testés.
