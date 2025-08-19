import pytest
from fastapi.testclient import TestClient
from src.api.main import app
from src.core.auth import create_access_token
from src.models.user import User

client = TestClient(app)

@pytest.fixture(scope="module")
def auth_headers():
    # Crie um usuário de teste e gere um token para ele
    # Este é um exemplo simples, em um cenário real você pode querer usar um banco de dados de teste
    test_user = {"username": "testuser", "id": 1}
    token = create_access_token(data={"sub": test_user["username"], "user_id": test_user["id"]})
    return {"Authorization": f"Bearer {token}"}

def test_create_user(auth_headers):
    response = client.post("/users/", headers=auth_headers, json={"username": "newuser", "email": "newuser@example.com"})
    assert response.status_code == 201
    data = response.json()
    assert data["message"] == "Usuário criado com sucesso"
    assert data["data"]["username"] == "newuser"

def test_list_users(auth_headers):
    response = client.get("/users/", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Usuários listados com sucesso"
    assert isinstance(data["data"], list)

def test_get_user(auth_headers):
    # Crie um usuário primeiro para garantir que ele exista
    response = client.post("/users/", headers=auth_headers, json={"username": "testget", "email": "testget@example.com"})
    user_id = response.json()["data"]["id"]

    response = client.get(f"/users/{user_id}", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Usuário encontrado"
    assert data["data"]["id"] == user_id

def test_update_user(auth_headers):
    # Crie um usuário primeiro
    response = client.post("/users/", headers=auth_headers, json={"username": "testupdate", "email": "testupdate@example.com"})
    user_id = response.json()["data"]["id"]

    response = client.put(f"/users/{user_id}", headers=auth_headers, json={"email": "updated@example.com"})
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Usuário atualizado"
    assert data["data"]["email"] == "updated@example.com"

def test_delete_user(auth_headers):
    # Crie um usuário primeiro
    response = client.post("/users/", headers=auth_headers, json={"username": "testdelete", "email": "testdelete@example.com"})
    user_id = response.json()["data"]["id"]

    response = client.delete(f"/users/{user_id}", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Usuário removido"

    # Verifique se o usuário foi realmente removido
    response = client.get(f"/users/{user_id}", headers=auth_headers)
    assert response.status_code == 404
