import pytest

from fastapi.testclient import TestClient
from src.api.main import app
from uuid import uuid4

client = TestClient(app)

TEST_PASSWORD = "apitest123"

def get_jwt():
    # Cria usuário de teste
    unique_email = f"apitest+{uuid4().hex}@example.com"
    payload = {"email": unique_email, "password": TEST_PASSWORD, "is_admin": False}
    client.post("/api/v1/users", json=payload)
    # Autentica e obtém JWT
    login_payload = {"email": unique_email, "password": TEST_PASSWORD}
    resp = client.post("/api/v1/login", json=login_payload)
    assert resp.status_code == 200
    token = resp.json()["access_token"]
    return f"Bearer {token}"

def get_headers(lang="pt"):
    jwt = get_jwt()
    return {"Authorization": jwt, "Accept-Language": lang}

def test_list_users():
    headers = get_headers("pt")
    response = client.get("/users/", headers=headers)
    if response.status_code == 404:
        response = client.get("/api/v1/users", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "status" in data and "message" in data and "data" in data
    assert data["message"] == "Usuários listados com sucesso"

def test_create_user():
    headers = get_headers("pt")
    unique_email = f"test2+{uuid4().hex}@example.com"
    payload = {"email": unique_email, "password": "testpass", "is_admin": False}
    response = client.post("/users/", json=payload, headers=headers)
    if response.status_code == 404:
        response = client.post("/api/v1/users", json=payload, headers=headers)
    assert response.status_code == 201
    data = response.json()
    assert data["message"] == "Usuário criado com sucesso"
    assert data["data"]["email"] == unique_email
    global user_id
    user_id = data["data"]["id"]

def test_get_user():
    headers = get_headers("pt")
    test_create_user()
    response = client.get(f"/users/{user_id}", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Usuário encontrado"

def test_update_user():
    headers = get_headers("pt")
    test_create_user()
    payload = {"name": "Updated User"}
    response = client.put(f"/users/{user_id}", json=payload, headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Usuário atualizado"
    assert data["data"]["name"] == "Updated User"

def test_delete_user():
    headers = get_headers("pt")
    test_create_user()
    response = client.delete(f"/users/{user_id}", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Usuário removido"

def test_create_activity():
    headers = get_headers("pt")
    payload = {"name": "Test Activity", "description": "Desc"}
    response = client.post("/activities/", json=payload, headers=headers)
    assert response.status_code == 201
    data = response.json()
    assert data["message"] == "Atividade criada com sucesso"
    global activity_id
    activity_id = data["data"]["id"]

def test_list_activities_pagination():
    headers = get_headers("pt")
    test_create_activity()
    response = client.get("/activities/?page=1&page_size=1", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "items" in data["data"]
    assert data["data"]["page"] == 1
    assert data["data"]["page_size"] == 1

def test_get_activity():
    headers = get_headers("pt")
    test_create_activity()
    response = client.get(f"/activities/{activity_id}", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Atividade encontrada"

def test_update_activity():
    headers = get_headers("pt")
    test_create_activity()
    payload = {"title": "Updated Activity"}
    response = client.put(f"/activities/{activity_id}", json=payload, headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Atividade atualizada"
    assert data["data"]["title"] == "Updated Activity"

def test_delete_activity():
    headers = get_headers("pt")
    test_create_activity()
    response = client.delete(f"/activities/{activity_id}", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Atividade removida"

def test_get_insights():
    headers = get_headers("pt")
    response = client.get("/insights/", headers=headers)
    assert response.status_code == 200 or response.status_code == 500
    data = response.json()
    assert "status" in data and "message" in data and "data" in data

def test_list_users_en():
    headers = get_headers("en")
    response = client.get("/users/", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Users listed successfully"

def test_jwt_required():
    response = client.get("/users/")
    assert response.status_code == 401 or response.status_code == 403
