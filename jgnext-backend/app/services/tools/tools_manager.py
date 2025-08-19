"""
Tools Manager Service
Migrated from jgnext_tools_manager.py
"""
import sqlite3
import json
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from enum import Enum

from app.services.agent.agent_selector import AgentSpecialty

logger = logging.getLogger(__name__)

class ToolCategory(Enum):
    COMMUNICATION = "communication"
    ANALYSIS = "analysis"
    CREATION = "creation"
    AUTOMATION = "automation"
    INTEGRATION = "integration"
    SECURITY = "security"
    MONITORING = "monitoring"
    PRODUCTIVITY = "productivity"

class JGNEXTToolsManager:
    def __init__(self, db_path: str = "jgnext_tools.db"):
        self.db_path = db_path
        self.init_database()
        
    def init_database(self):
        """Inicializa o banco de dados de ferramentas"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Tabela de ferramentas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tools (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                description TEXT NOT NULL,
                category TEXT NOT NULL,
                endpoint TEXT,
                method TEXT DEFAULT 'POST',
                parameters TEXT,
                response_format TEXT,
                enabled BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Tabela de relação entre agentes e ferramentas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS agent_tools (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent TEXT NOT NULL,
                tool_id INTEGER NOT NULL,
                priority INTEGER DEFAULT 5,
                enabled BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (tool_id) REFERENCES tools (id),
                UNIQUE (agent, tool_id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    # Métodos para gerenciar ferramentas
    
    def register_tool(self, tool_data: Dict[str, Any]) -> Dict[str, Any]:
        """Registra uma nova ferramenta no sistema"""
        # Implementação simplificada - a implementação completa deve ser migrada do arquivo original
        required_fields = ["name", "description", "category"]
        for field in required_fields:
            if field not in tool_data:
                return {"success": False, "error": f"Campo obrigatório ausente: {field}"}
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Verifica se a ferramenta já existe
            cursor.execute("SELECT id FROM tools WHERE name = ?", (tool_data["name"],))
            if cursor.fetchone():
                conn.close()
                return {"success": False, "error": f"Ferramenta {tool_data['name']} já existe"}
            
            # Converte campos complexos para JSON
            if "parameters" in tool_data and isinstance(tool_data["parameters"], (dict, list)):
                tool_data["parameters"] = json.dumps(tool_data["parameters"])
                
            if "response_format" in tool_data and isinstance(tool_data["response_format"], (dict, list)):
                tool_data["response_format"] = json.dumps(tool_data["response_format"])
            
            # Insere a ferramenta
            cursor.execute('''
                INSERT INTO tools (name, description, category, endpoint, method, parameters, response_format)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                tool_data["name"],
                tool_data["description"],
                tool_data["category"],
                tool_data.get("endpoint", ""),
                tool_data.get("method", "POST"),
                tool_data.get("parameters", "{}"),
                tool_data.get("response_format", "{}")
            ))
            
            tool_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return {
                "success": True,
                "message": f"Ferramenta {tool_data['name']} registrada com sucesso",
                "tool_id": tool_id
            }
            
        except Exception as e:
            logger.error(f"Erro ao registrar ferramenta: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def assign_tool_to_agent(self, tool_name: str, agent_specialty: AgentSpecialty, priority: int = 5) -> Dict[str, Any]:
        """Associa uma ferramenta a um agente"""
        # Implementação simplificada - a implementação completa deve ser migrada do arquivo original
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Busca o ID da ferramenta
            cursor.execute("SELECT id FROM tools WHERE name = ?", (tool_name,))
            result = cursor.fetchone()
            if not result:
                conn.close()
                return {"success": False, "error": f"Ferramenta {tool_name} não encontrada"}
                
            tool_id = result[0]
            
            # Verifica se já existe associação
            cursor.execute(
                "SELECT id FROM agent_tools WHERE agent = ? AND tool_id = ?", 
                (agent_specialty.value, tool_id)
            )
            if cursor.fetchone():
                # Atualiza a prioridade
                cursor.execute(
                    "UPDATE agent_tools SET priority = ? WHERE agent = ? AND tool_id = ?",
                    (priority, agent_specialty.value, tool_id)
                )
            else:
                # Cria nova associação
                cursor.execute(
                    "INSERT INTO agent_tools (agent, tool_id, priority) VALUES (?, ?, ?)",
                    (agent_specialty.value, tool_id, priority)
                )
            
            conn.commit()
            conn.close()
            
            return {
                "success": True,
                "message": f"Ferramenta {tool_name} associada ao agente {agent_specialty.value}"
            }
            
        except Exception as e:
            logger.error(f"Erro ao associar ferramenta ao agente: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def get_agent_tools(self, agent_specialty: AgentSpecialty) -> List[Dict[str, Any]]:
        """Retorna todas as ferramentas disponíveis para um agente"""
        # Implementação simplificada - a implementação completa deve ser migrada do arquivo original
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row  # Para retornar resultados como dicionários
            cursor = conn.cursor()
            
            # Busca ferramentas do agente
            cursor.execute('''
                SELECT t.*, at.priority 
                FROM tools t
                JOIN agent_tools at ON t.id = at.tool_id
                WHERE at.agent = ? AND t.enabled = 1 AND at.enabled = 1
                ORDER BY at.priority DESC
            ''', (agent_specialty.value,))
            
            tools = []
            for row in cursor.fetchall():
                tool = dict(row)
                
                # Converte campos JSON
                if tool["parameters"]:
                    try:
                        tool["parameters"] = json.loads(tool["parameters"])
                    except:
                        tool["parameters"] = {}
                        
                if tool["response_format"]:
                    try:
                        tool["response_format"] = json.loads(tool["response_format"])
                    except:
                        tool["response_format"] = {}
                
                tools.append(tool)
            
            conn.close()
            return tools
            
        except Exception as e:
            logger.error(f"Erro ao obter ferramentas do agente: {str(e)}")
            return []
