"""
Exemplo de teste para o roteador de agentes
"""
import pytest
from fastapi.testclient import TestClient

from app.services.agent.agent_selector import AgentSpecialty

def test_get_all_agents(client):
    """Teste para verificar se todos os agentes são retornados"""
    response = client.get("/api/agents/")
    assert response.status_code == 200
    
    data = response.json()
    assert "agents" in data
    
    # Verifica se todos os agentes estão presentes
    for specialty in [spec.value for spec in AgentSpecialty]:
        assert specialty in data["agents"]

def test_get_agent_by_specialty(client):
    """Teste para verificar se um agente específico é retornado"""
    response = client.get("/api/agents/marketing")
    assert response.status_code == 200
    
    data = response.json()
    assert data["name"] == "Iris"  # Nome do agente de marketing

def test_get_agent_invalid_specialty(client):
    """Teste para verificar o comportamento com uma especialidade inválida"""
    response = client.get("/api/agents/invalid_specialty")
    assert response.status_code == 404

def test_detect_specialty(client):
    """Teste para verificar a detecção de especialidade"""
    response = client.post(
        "/api/agents/detect",
        json={"message": "Preciso de uma estratégia de marketing digital"}
    )
    assert response.status_code == 200
    
    data = response.json()
    assert data["detected_specialty"] == "marketing"
    assert "agent" in data
