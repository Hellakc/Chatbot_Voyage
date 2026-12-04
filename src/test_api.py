
from fastapi.testclient import TestClient
from src.api import app

client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "OK"


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_chat():
    response = client.post(
        "/chat",
        json={
            "message": "Quels plats traditionnels dois-je goûter à Tunis ?"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["answer"]
    assert data["intent"] == "gastronomy"
    assert data["session_id"]


def test_empty_message():
    response = client.post(
        "/chat",
        json={"message": ""}
    )

    assert response.status_code == 400


def test_conversation_session():
    first = client.post(
        "/chat",
        json={
            "message": "Je veux réserver un hôtel à Rome demain."
        }
    )

    assert first.status_code == 200

    session_id = first.json()["session_id"]

    second = client.post(
        "/chat",
        json={
            "message": "Pour deux personnes.",
            "session_id": session_id
        }
    )

    assert second.status_code == 200
    assert second.json()["session_id"] == session_id


def test_delete_conversation():
    response = client.post(
        "/chat",
        json={"message": "Je veux réserver un hôtel à Tunis demain."}
    )

    session_id = response.json()["session_id"]

    deleted = client.delete(
        f"/conversation/{session_id}"
    )

    assert deleted.status_code == 200


if __name__ == "__main__":
    print("Lancement des tests API...")
