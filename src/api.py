
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
from uuid import uuid4

from src.pipeline import process_message


app = FastAPI(
    title="Travel Chatbot API",
    description="API du chatbot intelligent pour agence de voyage",
    version="1.0.0",
    telemetry={
        "logs": False,
        "tracing": False,
        "metrics": False
    }
)

# Contexte temporaire des conversations
conversations = {}


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


@app.get("/")
def home():
    return {
        "message": "Travel Chatbot API is running",
        "status": "OK"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


@app.post("/chat")
def chat(request: ChatRequest):

    message = request.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Le message ne peut pas être vide."
        )

    # Créer ou récupérer la session
    session_id = request.session_id or str(uuid4())

    context = conversations.get(session_id)

    try:
        # Appeler le pipeline principal
        result = process_message(
            message,
            conversation_context=context
        )

        # Sauvegarder le contexte de réservation
        updated_context = result.get("conversation_context")

        if updated_context:
            conversations[session_id] = updated_context
        else:
            conversations.pop(session_id, None)

        return {
            "session_id": session_id,
            "success": result.get("success", False),
            "intent": result.get("intent"),
            "language": result.get("language"),
            "stage": result.get("stage"),
            "answer": result.get("answer", ""),
            "entities": result.get("entities"),
            "conversation_context": updated_context
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur pendant le traitement : {str(error)}"
        )


@app.delete("/conversation/{session_id}")
def delete_conversation(session_id: str):

    if session_id not in conversations:
        return {
            "message": "Aucune conversation active trouvée.",
            "session_id": session_id
        }

    del conversations[session_id]

    return {
        "message": "Conversation supprimée.",
        "session_id": session_id
    }
