# Day 4 - Named Entity Recognition (NER) and Entity Extraction

## 1. Objective

The objective of Day 4 was to identify and extract useful entities from multilingual travel-related user messages.

The extracted entities are used by the chatbot to understand travel requests and prepare the information required by the reservation and weather modules.

## 2. Entity schema

The implemented entity schema includes:

| Entity | Description | Example |
|---|---|---|
| ORIGIN | Departure city | Tunis |
| DESTINATION | Arrival city | Paris |
| LOCATION | General geographical location | Sousse |
| DATE | Travel or requested date | tomorrow |
| TIME | Requested time | 10:30 |
| AIRLINE | Airline name | Tunisair |
| HOTEL | Hotel name | Hotel Africa |

The geographical entities are initially detected as locations. A contextual routing component then determines whether a location represents an origin, destination, or general location.

## 3. Technologies used

- GLiNER multilingual model for entity extraction.
- Regular expressions for complementary date and time detection.
- A Tunisian city gazetteer for complementary city detection.
- dateparser for date normalization.
- Contextual rules for distinguishing origin, destination, and general location.
- Python for implementation and evaluation.

## 4. Date normalization

Relative and explicit dates are normalized to the ISO format:

YYYY-MM-DD

Examples tested with reference date 2026-12-01:

| Input | Normalized date |
|---|---|
| tomorrow | 2026-12-02 |
| demain | 2026-12-02 |
| غدا | 2026-12-02 |
| ghodwa | 2026-12-02 |
| ba3d ghodwa | 2026-12-03 |
| lyoum | 2026-12-01 |
| 25 December | 2026-12-25 |
| 15 décembre | 2026-12-15 |
| 25/12/2026 | 2026-12-25 |

Timezone used: Africa/Tunis.

## 5. Entity routing

The routing component uses the detected intent and contextual expressions to assign geographical entities to their roles.

Examples:
- "from Tunis to Paris" -> ORIGIN: Tunis, DESTINATION: Paris
- "à Rome" in a hotel request -> LOCATION: Rome
- "weather in Sousse" -> LOCATION: Sousse

The system also identifies missing information required by a reservation request.

## 6. Evaluation results

Evaluation dataset: 222 multilingual phrases.

| Metric | Result |
|---|---:|
| True Positives | 403 |
| False Positives | 54 |
| False Negatives | 137 |
| Precision | 0.8818 |
| Recall | 0.7463 |
| F1-score | 0.8084 |

### Results by language

| Language | Precision | Recall | F1-score |
|---|---:|---:|---:|
| English | 0.9262 | 0.7847 | 0.8496 |
| French | 0.8559 | 0.7037 | 0.7724 |
| Arabic | 0.9035 | 0.7923 | 0.8443 |
| Arabizi | 0.8364 | 0.7023 | 0.7635 |

These values correspond to the evaluation run before the latest corrections to false location detections and Tunisian city recognition. A new evaluation is required to measure the impact of those corrections.

## 7. Improvements performed

The following improvements were added after analyzing the test results:

- Filtering false geographical detections such as "Chnowa el jaw".
- Adding complementary detection of Tunisian cities.
- Improving the handling of multilingual and Arabizi expressions.
- Keeping contextual role assignment separate from generic geographical entity detection.

## 8. Generated files

- src/ner_extractor.py
- src/date_normalizer.py
- src/entity_router.py
- src/test_ner.py
- src/evaluate_ner.py
- data/ner_test_cases.csv
- reports/day4_ner_predictions.csv
- reports/day4_ner_metrics.csv

## 9. Conclusion

The Day 4 module provides multilingual entity extraction, date normalization, and contextual routing of travel entities.

Its output can now be reused by the reservation module to obtain information such as departure city, destination, travel date, and time.

The evaluation shows promising results, while further improvements remain possible, particularly for Arabizi and contextual location detection.
