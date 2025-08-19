from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

def test_root_ok():
    res = client.get("/")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"

def test_chat_message_echo():
    res = client.post("/api/v1/chat/message", json={"user_id": "u1", "message": "hello"})
    assert res.status_code == 200
    data = res.json()
    assert data["user_id"] == "u1"
    assert data["echo"] == "hello"
    assert set(["specialty", "complexity"]).issubset(data.keys())
