import pytest
from fastapi.testclient import TestClient
from src.api.main import app
from types import SimpleNamespace

# Mock JWT
from src.core.auth import get_current_user
app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id=1, is_admin=True)
client = TestClient(app)

@pytest.mark.parametrize("lang,msg", [
    ("pt", "Usuários listados com sucesso"),
    ("en", "Users listed successfully"),
])
def test_list_users_multilang(lang, msg):
    r = client.get("/users", headers={"Accept-Language": lang})
    assert r.status_code == 200
    assert r.json()["message"] == msg


def test_create_get_update_delete_user():
    # Create
    data = {"email": "test@ex.com", "hashed_password": "123", "name": "Test"}
    r = client.post("/users", json=data)
    assert r.status_code == 201
    user = r.json()["data"]
    user_id = user["id"]

    # Get
    r = client.get(f"/users/{user_id}")
    assert r.status_code == 200
    assert r.json()["data"]["email"] == "test@ex.com"

    # Update
    r = client.put(f"/users/{user_id}", json={"name": "Novo"})
    assert r.status_code == 200
    assert r.json()["data"]["name"] == "Novo"

    # Delete
    r = client.delete(f"/users/{user_id}")
    assert r.status_code == 200
    assert r.json()["data"]["id"] == user_id

    # Get not found
    r = client.get(f"/users/{user_id}")
    assert r.status_code == 404
