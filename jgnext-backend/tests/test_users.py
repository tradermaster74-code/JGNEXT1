import pytest
import uuid


def unique_email():
    return f"test+{uuid.uuid4().hex}@example.com"


def test_crud_user_flow(client):
    # Create user (public endpoint)
    email = unique_email()
    payload = {"email": email, "password": "secret123", "is_admin": False}
    resp = client.post("/api/v1/users/", json=payload)
    assert resp.status_code == 201
    body = resp.json()
    assert body["status"] == 201
    user = body["data"]
    user_id = user["id"]

    # Login
    login_resp = client.post("/api/v1/login", json={"email": email, "password": "secret123"})
    assert login_resp.status_code == 200
    token = login_resp.json()["access_token"]
    assert token

    headers = {"Authorization": f"Bearer {token}"}

    # Get user
    get_resp = client.get(f"/api/v1/users/{user_id}", headers=headers)
    import uuid


    def unique_email():
        return f"test+{uuid.uuid4().hex}@example.com"


    def test_crud_user_flow(client):
        # Create user (public endpoint)
        email = unique_email()
        payload = {"email": email, "password": "secret123", "is_admin": False}
        resp = client.post("/api/v1/users/", json=payload)
        assert resp.status_code == 201, resp.text
        body = resp.json()
        assert body["status"] == 201
        user = body["data"]
        user_id = user["id"]

        # Login
        login_resp = client.post("/api/v1/login", json={"email": email, "password": "secret123"})
        assert login_resp.status_code == 200, login_resp.text
        token = login_resp.json().get("access_token")
        assert token

        headers = {"Authorization": f"Bearer {token}"}

        # Get user
        get_resp = client.get(f"/api/v1/users/{user_id}", headers=headers)
        assert get_resp.status_code == 200, get_resp.text
        assert get_resp.json()["data"]["email"] == email

        # Update user
        update_resp = client.put(f"/api/v1/users/{user_id}", headers=headers, json={"name": "New Name"})
        assert update_resp.status_code == 200, update_resp.text
        assert update_resp.json()["data"].get("name") == "New Name"

        # Delete user
        del_resp = client.delete(f"/api/v1/users/{user_id}", headers=headers)
        assert del_resp.status_code == 200, del_resp.text
