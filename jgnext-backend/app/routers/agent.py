"""
Agent routes
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import Dict, List, Any, Optional

from app.services.agent.agent_selector import JGNEXTAgentSelector, AgentSpecialty

router = APIRouter(prefix="/api/agents", tags=["agents"])

# Instância global do seletor de agentes
agent_selector = JGNEXTAgentSelector()

@router.get("/")
async def get_all_agents():
    """
    Retorna todos os agentes disponíveis
    """
    agents = {}
    for specialty in AgentSpecialty:
        agents[specialty.value] = agent_selector.get_agent_info(specialty)
    
    return {"agents": agents}

@router.get("/{specialty}")
async def get_agent_by_specialty(specialty: str):
    """
    Retorna informações sobre um agente específico
    """
    try:
        agent_specialty = AgentSpecialty(specialty)
        agent_info = agent_selector.get_agent_info(agent_specialty)
        return agent_info
    except ValueError:
        raise HTTPException(
            status_code=404, 
            detail=f"Especialidade '{specialty}' não encontrada"
        )

@router.post("/detect")
async def detect_specialty(data: Dict[str, Any]):
    """
    Detecta a especialidade necessária com base na mensagem
    """
    message = data.get("message", "")
    if not message:
        raise HTTPException(status_code=400, detail="Mensagem vazia")
        
    specialty = agent_selector.detect_specialty(message)
    agent_info = agent_selector.get_agent_info(specialty)
    
    return {
        "message": message,
        "detected_specialty": specialty.value,
        "agent": agent_info
    }
