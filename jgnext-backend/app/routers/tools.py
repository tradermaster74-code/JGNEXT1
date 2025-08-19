"""
Tools routes
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import Dict, List, Any, Optional

from app.services.tools.tools_manager import JGNEXTToolsManager, ToolCategory
from app.services.tools.tool_executor import JGNEXTToolExecutor
from app.services.agent.agent_selector import AgentSpecialty

router = APIRouter(prefix="/api/tools", tags=["tools"])

# Instâncias globais
tools_manager = JGNEXTToolsManager()
tool_executor = JGNEXTToolExecutor()

@router.get("/categories")
async def get_tool_categories():
    """
    Retorna todas as categorias de ferramentas disponíveis
    """
    categories = [category.value for category in ToolCategory]
    return {"categories": categories}

@router.get("/{agent_specialty}")
async def get_tools_by_agent(agent_specialty: str):
    """
    Retorna todas as ferramentas disponíveis para um agente específico
    """
    try:
        specialty = AgentSpecialty(agent_specialty)
        tools = tool_executor.get_available_tools_for_agent(specialty)
        return tools
    except ValueError:
        raise HTTPException(
            status_code=404, 
            detail=f"Especialidade '{agent_specialty}' não encontrada"
        )

@router.post("/execute")
async def execute_tool(data: Dict[str, Any]):
    """
    Executa uma ferramenta específica
    """
    agent = data.get("agent", "")
    tool_name = data.get("tool", "")
    parameters = data.get("parameters", {})
    
    if not agent or not tool_name:
        raise HTTPException(
            status_code=400, 
            detail="Agente e ferramenta são obrigatórios"
        )
        
    try:
        specialty = AgentSpecialty(agent)
    except ValueError:
        raise HTTPException(
            status_code=404, 
            detail=f"Especialidade '{agent}' não encontrada"
        )
    
    result = tool_executor.execute_tool(specialty, tool_name, parameters)
    
    if not result.get("success", False):
        raise HTTPException(
            status_code=400,
            detail=result.get("error", "Erro ao executar ferramenta")
        )
        
    return result
