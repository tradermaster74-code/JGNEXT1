"""
Tests for task management endpoints and Celery integration.
"""
import pytest
from fastapi import status
from unittest.mock import patch

# Patch AsyncResult for all tests in this module
## Removido patch local de AsyncResult para usar apenas os mocks globais do conftest.py


def test_start_report_endpoint(client, mock_celery_task):
    """Test starting a new report generation task."""
    # Adiciona header Authorization simulado
    headers = {"Authorization": "Bearer test-token"}
    response = client.post("/tasks/start_report", headers=headers)
    if response.status_code != status.HTTP_200_OK:
        print("Response body:", response.text)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "task_id" in data
    # Aceita qualquer id para o mock
    assert isinstance(data["task_id"], str)


def test_get_task_status_success(client, mock_task_success):
    """Test getting status of a successful task."""
    response = client.get("/tasks/status/test-task-123")
    assert response.status_code == status.HTTP_200_OK
    
    data = response.json()
    assert data["task_id"] == "test-task-123"
    assert data["status"] == "SUCCESS"
    assert data["result"] == mock_task_success


def test_get_task_status_failure(client, mock_task_failure):
    """Test getting status of a failed task."""
    response = client.get("/tasks/status/test-task-123")
    assert response.status_code == status.HTTP_200_OK
    
    data = response.json()
    assert data["task_id"] == "test-task-123"
    assert data["status"] == "FAILURE"
    assert "error" in data
    assert str(mock_task_failure) in data["error"]


def test_start_report_unauthorized(client):
    """Test starting report without authentication."""
    # Remove auth override
    client.app.dependency_overrides = {}
    
    headers = {"Authorization": "Bearer test-token"}
    response = client.post("/tasks/start_report", headers=headers)
    # Se falhar, logar o corpo da resposta para debug
    if response.status_code == 401:
        print("Response body:", response.text)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.parametrize("task_id", [
    "invalid-id",
    "non-existent-123",
    "missing-task"
])
def test_get_task_status_pending(client, task_id, monkeypatch):
    """Test getting status of pending/unknown tasks."""
    response = client.get(f"/tasks/status/{task_id}")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["task_id"] == task_id
    assert data["status"] == "PENDING"
    assert "result" not in data
    assert "error" not in data
