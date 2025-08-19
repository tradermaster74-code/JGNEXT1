"""
Exemplo de teste para o serviço de seleção de agentes
"""
import pytest
from app.services.agent.agent_selector import JGNEXTAgentSelector, AgentSpecialty

@pytest.fixture
def agent_selector():
    """Fixture para criar uma instância do seletor de agentes"""
    return JGNEXTAgentSelector()

def test_detect_specialty_marketing(agent_selector):
    """Teste para verificar se a especialidade de marketing é detectada corretamente"""
    message = "Preciso melhorar minha estratégia de SEO e aumentar conversões no site"
    specialty = agent_selector.detect_specialty(message)
    assert specialty == AgentSpecialty.MARKETING

def test_detect_specialty_development(agent_selector):
    """Teste para verificar se a especialidade de desenvolvimento é detectada corretamente"""
    message = "Como posso integrar uma API REST com meu sistema usando Python?"
    specialty = agent_selector.detect_specialty(message)
    assert specialty == AgentSpecialty.DEVELOPMENT

def test_detect_specialty_security(agent_selector):
    """Teste para verificar se a especialidade de segurança é detectada corretamente"""
    message = "Como posso proteger meu site contra ataques de hackers e cumprir a LGPD?"
    specialty = agent_selector.detect_specialty(message)
    assert specialty == AgentSpecialty.SECURITY

def test_detect_specialty_business(agent_selector):
    """Teste para verificar se a especialidade de negócios é detectada corretamente"""
    message = "Qual a melhor estratégia para aumentar o lucro da minha empresa?"
    specialty = agent_selector.detect_specialty(message)
    assert specialty == AgentSpecialty.BUSINESS

def test_detect_specialty_general(agent_selector):
    """Teste para verificar se a especialidade geral é o fallback padrão"""
    message = "Qual é a capital da França?"
    specialty = agent_selector.detect_specialty(message)
    assert specialty == AgentSpecialty.GENERAL

def test_get_agent_info(agent_selector):
    """Teste para verificar se as informações do agente são retornadas corretamente"""
    agent_info = agent_selector.get_agent_info(AgentSpecialty.MARKETING)
    assert agent_info["name"] == "Iris"

def test_format_response_with_agent(agent_selector):
    """Teste para verificar se a resposta é formatada corretamente com o nome do agente"""
    response = agent_selector.format_response_with_agent(
        "Esta é uma resposta de teste.", 
        AgentSpecialty.MARKETING
    )
    assert response.startswith("Iris: ")
