
import sys
from pathlib import Path

import streamlit as st

# Ajouter la racine du projet au chemin Python
PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.pipeline import process_message


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="DreamTravel Tunisia",
    page_icon="✈️",
    layout="centered"
)


# --------------------------------------------------
# STYLE ET TITRE
# --------------------------------------------------

st.title("✈️ DreamTravel Tunisia")
st.caption("Votre assistant conversationnel de voyage")

st.info(
    "Je peux vous aider avec les réservations, "
    "les annulations, la gastronomie et la météo."
)


# --------------------------------------------------
# INITIALISATION DE LA CONVERSATION
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "feedback" not in st.session_state:
    st.session_state.feedback = {}

# Conserver le contexte entre les messages
if "conversation_context" not in st.session_state:
    st.session_state.conversation_context = None


# --------------------------------------------------
# AFFICHER LES ANCIENS MESSAGES
# --------------------------------------------------

for index, message in enumerate(st.session_state.messages):

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant" and message.get("details"):

            details = message["details"]

            with st.expander("Détails de traitement"):

                st.write("Intention :", details.get("intent"))
                st.write("Langue :", details.get("language"))
                st.write(
                    "Confiance intention :",
                    details.get("intent_confidence")
                )
                st.write("Étape :", details.get("stage"))

                documents = details.get("retrieved_documents", [])

                if documents:
                    st.write("Passages récupérés par le RAG :")

                    for doc in documents:
                        st.write(f"Score : {doc['score']:.4f}")
                        st.write(doc["text"])
                        st.divider()

            # Feedback positif / négatif
            col1, col2 = st.columns(2)

            with col1:
                if st.button("👍 Utile", key=f"like_{index}"):
                    st.session_state.feedback[index] = "positive"
                    st.success("Merci pour votre retour !")

            with col2:
                if st.button("👎 Pas utile", key=f"dislike_{index}"):
                    st.session_state.feedback[index] = "negative"
                    st.success("Merci pour votre retour !")


# --------------------------------------------------
# SAISIE UTILISATEUR
# --------------------------------------------------

user_input = st.chat_input("Écrivez votre demande ici...")


if user_input:

    # Afficher et enregistrer le message utilisateur
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    # Traiter la demande
    with st.chat_message("assistant"):

        with st.spinner("Je traite votre demande..."):

            try:
                # Transmettre le contexte de la conversation
                result = process_message(
                    user_input,
                    conversation_context=st.session_state.conversation_context
                )

                # Mettre à jour le contexte de la conversation
                st.session_state.conversation_context = result.get(
                    "conversation_context"
                )

                answer = result.get(
                    "answer",
                    "Je n'ai pas pu générer une réponse."
                )

                st.markdown(answer)

                # Enregistrer la réponse et ses détails techniques
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "details": result
                })

            except Exception as error:

                answer = (
                    "Une erreur est survenue pendant le traitement. "
                    "Vérifiez que les modèles et les services "
                    "nécessaires sont disponibles."
                )

                st.error(answer)
                st.caption(f"Détail technique : {error}")

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "details": {
                        "stage": "error",
                        "error": str(error)
                    }
                })


# --------------------------------------------------
# NOUVELLE CONVERSATION
# --------------------------------------------------

if st.sidebar.button("Nouvelle conversation"):

    st.session_state.messages = []
    st.session_state.feedback = {}
    st.session_state.conversation_context = None

    st.rerun()


# --------------------------------------------------
# INFORMATIONS SUR LE PROTOTYPE
# --------------------------------------------------

st.sidebar.title("À propos")

st.sidebar.write(
    "DreamTravel Tunisia est un prototype académique "
    "d'assistant conversationnel multilingue."
)

st.sidebar.caption(
    "Les prix et disponibilités de réservation sont simulés. "
    "Aucune réservation ou transaction réelle n'est effectuée."
)
