"""
Tool Executor Service
Migrated from jgnext_tool_executor.py
"""
import requests
import json
import logging
import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime

from app.services.agent.agent_selector import AgentSpecialty
from app.services.tools.tools_manager import JGNEXTToolsManager, ToolCategory

logger = logging.getLogger(__name__)

class JGNEXTToolExecutor:
    def __init__(self):
        self.tools_manager = JGNEXTToolsManager()
        self.execution_history = []
        
    def get_available_tools_for_agent(self, agent_specialty: AgentSpecialty) -> Dict[str, Any]:
        """Retorna todas as ferramentas disponíveis para um agente específico"""
        tools = self.tools_manager.get_agent_tools(agent_specialty)
        
        # Organiza ferramentas por categoria para melhor visualização
        tools_by_category = {}
        for tool in tools:
            category = tool['category']
            if category not in tools_by_category:
                tools_by_category[category] = []
            tools_by_category[category].append(tool)
        
        return {
            "agent": agent_specialty.value,
            "total_tools": len(tools),
            "tools_by_category": tools_by_category,
            "available_categories": list(tools_by_category.keys()),
            "top_priority_tools": sorted(tools, key=lambda x: x['priority'], reverse=True)[:10]
        }
    
    def execute_tool(self, agent_specialty: AgentSpecialty, tool_name: str, 
                    parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Executa uma ferramenta específica para um agente"""
        
        # Busca a ferramenta
        agent_tools = self.tools_manager.get_agent_tools(agent_specialty)
        tool = next((t for t in agent_tools if t['name'] == tool_name), None)
        
        if not tool:
            error_msg = f"Ferramenta '{tool_name}' não disponível para o agente {agent_specialty.value}"
            logger.error(error_msg)
            return {
                "success": False,
                "error": error_msg,
                "timestamp": datetime.now().isoformat(),
                "tool": tool_name,
                "agent": agent_specialty.value
            }
            
        # Registra a execução
        execution_record = {
            "tool": tool_name,
            "agent": agent_specialty.value,
            "parameters": parameters,
            "timestamp": datetime.now().isoformat()
        }
        
        # Implementação simplificada - a implementação completa deve ser migrada do arquivo original
        try:
            # Aqui viria a implementação real de execução da ferramenta
            result = {
                "success": True,
                "message": f"Execução simulada da ferramenta {tool_name}",
                "data": {"result": "Dados simulados da execução"}
            }
            
            # Atualiza o registro de execução
            execution_record["result"] = result
            execution_record["success"] = True
            self.execution_history.append(execution_record)
            
            return {
                "success": True,
                "data": result,
                "timestamp": datetime.now().isoformat(),
                "tool": tool_name,
                "agent": agent_specialty.value
            }
            
        except Exception as e:
            logger.error(f"Erro ao executar ferramenta {tool_name}: {str(e)}")
            
            # Atualiza o registro de execução
            execution_record["error"] = str(e)
            execution_record["success"] = False
            self.execution_history.append(execution_record)
            
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat(),
                "tool": tool_name,
                "agent": agent_specialty.value
            }
    
    def get_execution_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Retorna o histórico de execução das ferramentas"""
        return self.execution_history[-limit:]
        
    def get_agent_execution_history(self, agent_specialty: AgentSpecialty, limit: int = 20) -> List[Dict[str, Any]]:
        """Retorna o histórico de execução de um agente específico"""
        agent_history = [
            record for record in self.execution_history 
            if record["agent"] == agent_specialty.value
        ]
        return agent_history[-limit:]
