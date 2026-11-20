
# Travel Chatbot

## Description

Agent conversationnel multilingue pour une agence
de voyage.

## Objectif

Comprendre les demandes des clients et détecter
automatiquement leurs intentions.

## Intentions prises en charge

1. Reservation
2. Cancellation
3. Gastronomy
4. Weather

## Technologies

- Python
- PyTorch
- Hugging Face Transformers
- XLM-RoBERTa
- Pandas
- Scikit-learn
- Streamlit

## Architecture

Détection de langue
-> Prétraitement
-> Vérification du domaine
-> Traduction
-> Classification des intentions
-> Extraction des entités
-> Génération de réponse
-> Traduction finale

## Structure

- data/
- models/
- src/
- notebooks/
- reports/
- config/

## Installation

pip install -r requirements.txt
