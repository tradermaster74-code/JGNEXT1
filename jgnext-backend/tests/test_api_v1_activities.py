import pytest
from fastapi.testclient import TestClient
from src.api.main import app
from types import SimpleNamespace

from src.core.auth import get_current_user
app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id=1, is_admin=True)
client = TestClient(app)

@pytest.mark.parametrize("lang,msg", [
    ("pt", "Atividades listadas com sucesso"),
    ("en", "Activities listed successfully"),
])
def test_list_activities_multilang(lang, msg):
    r = client.get("/activities", headers={"Accept-Language": lang})
    assert r.status_code == 200
    assert r.json()["message"] == msg


def test_create_get_update_delete_activity():
    # Create
    data = {"name": "Teste", "description": "Desc"}
    r = client.post("/activities", json=data)
    assert r.status_code == 201
    activity = r.json()["data"]
    activity_id = activity["id"]

    # Get
    r = client.get(f"/activities/{activity_id}")
    assert r.status_code == 200
    assert r.json()["data"]["name"] == "Teste"

    # Update
    r = client.put(f"/activities/{activity_id}", json={"name": "Novo"})
    assert r.status_code == 200
    assert r.json()["data"]["name"] == "Novo"

    # Delete
    r = client.delete(f"/activities/{activity_id}")
    assert r.status_code == 200
    assert r.json()["data"]["id"] == activity_id

    # Get not found
    r = client.get(f"/activities/{activity_id}")
    assert r.status_code == 404


def test_pagination():
    # Cria várias atividades
    for i in range(15):
        client.post("/activities", json={"name": f"A{i}", "description": "D"})
    r = client.get("/activities?page=2&page_size=10")
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["page"] == 2
    assert len(data["items"]) <= 10
