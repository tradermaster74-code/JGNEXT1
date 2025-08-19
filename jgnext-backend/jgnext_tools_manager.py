# JGNEXT AGENT TOOLS MANAGER - Sistema de Ferramentas Integradas por Agente
# Gerencia todas as ferramentas disponíveis para cada agente especialista
# Cada agente tem acesso às ferramentas adequadas para sua função
# Data: 2025-08-16

import sqlite3
import json
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from enum import Enum
from jgnext_agent_selector import AgentSpecialty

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
        
        # Tabela de associações agente-ferramenta
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS agent_tools (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_specialty TEXT NOT NULL,
                tool_id INTEGER NOT NULL,
                priority INTEGER DEFAULT 1,
                custom_config TEXT,
                enabled BOOLEAN DEFAULT TRUE,
                FOREIGN KEY (tool_id) REFERENCES tools (id)
            )
        ''')
        
        # Tabela de histórico de uso
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tool_usage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tool_id INTEGER NOT NULL,
                agent_specialty TEXT NOT NULL,
                execution_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                success BOOLEAN,
                execution_duration REAL,
                input_data TEXT,
                output_data TEXT,
                error_message TEXT,
                FOREIGN KEY (tool_id) REFERENCES tools (id)
            )
        ''')
        
        conn.commit()
        conn.close()
        
        # Popula com ferramentas iniciais se vazio
        self._populate_initial_tools()
        
    def _populate_initial_tools(self):
        """Popula banco com ferramentas essenciais para cada agente"""
        tools_by_category = {
            ToolCategory.COMMUNICATION: [
                {
                    "name": "Email Sender",
                    "description": "Envio automatizado de emails profissionais",
                    "endpoint": "http://localhost:5200/api/email/send",
                    "method": "POST",
                    "parameters": json.dumps({
                        "to": "string",
                        "subject": "string", 
                        "body": "string",
                        "template": "string"
                    }),
                    "response_format": json.dumps({"success": "boolean", "message_id": "string"})
                },
                {
                    "name": "SMS Sender", 
                    "description": "Envio de SMS para clientes e leads",
                    "endpoint": "http://localhost:5200/api/sms/send",
                    "method": "POST",
                    "parameters": json.dumps({
                        "phone": "string",
                        "message": "string"
                    }),
                    "response_format": json.dumps({"success": "boolean", "sms_id": "string"})
                },
                {
                    "name": "WhatsApp Sender",
                    "description": "Envio de mensagens WhatsApp Business",
                    "endpoint": "http://localhost:5200/api/whatsapp/send", 
                    "method": "POST",
                    "parameters": json.dumps({
                        "phone": "string",
                        "message": "string",
                        "media_url": "string"
                    }),
                    "response_format": json.dumps({"success": "boolean", "wa_id": "string"})
                }
            ],
            
            ToolCategory.ANALYSIS: [
                {
                    "name": "Web Analytics",
                    "description": "Análise completa de dados de website",
                    "endpoint": "http://localhost:5200/api/analytics/website",
                    "method": "GET",
                    "parameters": json.dumps({
                        "domain": "string",
                        "period": "string",
                        "metrics": "array"
                    }),
                    "response_format": json.dumps({"traffic": "object", "conversions": "object", "sources": "array"})
                },
                {
                    "name": "SEO Analyzer",
                    "description": "Análise detalhada de SEO de websites",
                    "endpoint": "http://localhost:5200/api/seo/analyze",
                    "method": "POST",
                    "parameters": json.dumps({
                        "url": "string",
                        "keywords": "array"
                    }),
                    "response_format": json.dumps({"score": "number", "issues": "array", "recommendations": "array"})
                },
                {
                    "name": "Competition Analyzer",
                    "description": "Análise de concorrência e market intelligence",
                    "endpoint": "http://localhost:5200/api/analysis/competition",
                    "method": "POST",
                    "parameters": json.dumps({
                        "domain": "string",
                        "competitors": "array",
                        "analysis_type": "string"
                    }),
                    "response_format": json.dumps({"competitive_analysis": "object", "opportunities": "array"})
                }
            ],
            
            ToolCategory.CREATION: [
                {
                    "name": "AI Content Generator",
                    "description": "Geração de conteúdo com IA avançada",
                    "endpoint": "http://localhost:5200/api/content/generate",
                    "method": "POST",
                    "parameters": json.dumps({
                        "type": "string",
                        "topic": "string",
                        "tone": "string",
                        "length": "number"
                    }),
                    "response_format": json.dumps({"content": "string", "metadata": "object"})
                },
                {
                    "name": "Image Generator",
                    "description": "Geração de imagens com DALL-E/Stable Diffusion",
                    "endpoint": "http://localhost:5200/api/image/generate",
                    "method": "POST",
                    "parameters": json.dumps({
                        "prompt": "string",
                        "style": "string",
                        "size": "string"
                    }),
                    "response_format": json.dumps({"image_url": "string", "metadata": "object"})
                },
                {
                    "name": "Video Creator",
                    "description": "Criação automatizada de vídeos",
                    "endpoint": "http://localhost:5200/api/video/create",
                    "method": "POST", 
                    "parameters": json.dumps({
                        "script": "string",
                        "template": "string",
                        "assets": "array"
                    }),
                    "response_format": json.dumps({"video_url": "string", "duration": "number"})
                },
                {
                    "name": "PDF Generator",
                    "description": "Geração de PDFs profissionais",
                    "endpoint": "http://localhost:5200/api/pdf/generate",
                    "method": "POST",
                    "parameters": json.dumps({
                        "template": "string",
                        "data": "object",
                        "options": "object"
                    }),
                    "response_format": json.dumps({"pdf_url": "string", "pages": "number"})
                }
            ],
            
            ToolCategory.AUTOMATION: [
                {
                    "name": "Workflow Automator",
                    "description": "Automatização de workflows complexos",
                    "endpoint": "http://localhost:5200/api/automation/workflow",
                    "method": "POST",
                    "parameters": json.dumps({
                        "trigger": "object",
                        "actions": "array",
                        "conditions": "array"
                    }),
                    "response_format": json.dumps({"workflow_id": "string", "status": "string"})
                },
                {
                    "name": "Task Scheduler",
                    "description": "Agendamento inteligente de tarefas",
                    "endpoint": "http://localhost:5200/api/scheduler/create",
                    "method": "POST",
                    "parameters": json.dumps({
                        "task": "object",
                        "schedule": "string",
                        "recurrence": "object"
                    }),
                    "response_format": json.dumps({"schedule_id": "string", "next_run": "string"})
                }
            ],
            
            ToolCategory.INTEGRATION: [
                {
                    "name": "CRM Connector",
                    "description": "Integração com sistemas CRM",
                    "endpoint": "http://localhost:5200/api/crm/sync",
                    "method": "POST",
                    "parameters": json.dumps({
                        "crm_type": "string",
                        "action": "string",
                        "data": "object"
                    }),
                    "response_format": json.dumps({"sync_status": "string", "records_affected": "number"})
                },
                {
                    "name": "Payment Processor",
                    "description": "Processamento de pagamentos (Stripe, PayPal)",
                    "endpoint": "http://localhost:5200/api/payment/process",
                    "method": "POST",
                    "parameters": json.dumps({
                        "amount": "number",
                        "currency": "string",
                        "customer": "object",
                        "method": "string"
                    }),
                    "response_format": json.dumps({"payment_id": "string", "status": "string", "receipt_url": "string"})
                },
                {
                    "name": "Social Media Publisher",
                    "description": "Publicação automática em redes sociais",
                    "endpoint": "http://localhost:5200/api/social/publish",
                    "method": "POST",
                    "parameters": json.dumps({
                        "platforms": "array",
                        "content": "object",
                        "schedule": "string"
                    }),
                    "response_format": json.dumps({"post_ids": "object", "status": "string"})
                }
            ],
            
            ToolCategory.SECURITY: [
                {
                    "name": "Security Scanner",
                    "description": "Scan de vulnerabilidades em sistemas",
                    "endpoint": "http://localhost:5200/api/security/scan",
                    "method": "POST",
                    "parameters": json.dumps({
                        "target": "string",
                        "scan_type": "string",
                        "depth": "number"
                    }),
                    "response_format": json.dumps({"vulnerabilities": "array", "risk_score": "number", "recommendations": "array"})
                },
                {
                    "name": "LGPD Compliance Checker",
                    "description": "Verificação de conformidade com LGPD",
                    "endpoint": "http://localhost:5200/api/compliance/lgpd",
                    "method": "POST",
                    "parameters": json.dumps({
                        "website": "string",
                        "data_processing": "array"
                    }),
                    "response_format": json.dumps({"compliance_score": "number", "issues": "array", "action_plan": "array"})
                },
                {
                    "name": "Backup Manager",
                    "description": "Gerenciamento automatizado de backups",
                    "endpoint": "http://localhost:5200/api/backup/create",
                    "method": "POST",
                    "parameters": json.dumps({
                        "source": "string",
                        "destination": "string",
                        "schedule": "object"
                    }),
                    "response_format": json.dumps({"backup_id": "string", "status": "string", "size": "number"})
                }
            ],
            
            ToolCategory.MONITORING: [
                {
                    "name": "Performance Monitor",
                    "description": "Monitoramento de performance de sistemas",
                    "endpoint": "http://localhost:5200/api/monitor/performance",
                    "method": "GET",
                    "parameters": json.dumps({
                        "system": "string",
                        "metrics": "array",
                        "period": "string"
                    }),
                    "response_format": json.dumps({"metrics": "object", "alerts": "array", "trends": "object"})
                },
                {
                    "name": "Uptime Monitor",
                    "description": "Monitoramento de disponibilidade de serviços",
                    "endpoint": "http://localhost:5200/api/monitor/uptime",
                    "method": "POST",
                    "parameters": json.dumps({
                        "url": "string",
                        "interval": "number",
                        "alerts": "object"
                    }),
                    "response_format": json.dumps({"monitor_id": "string", "status": "string", "response_time": "number"})
                }
            ],
            
            ToolCategory.PRODUCTIVITY: [
                {
                    "name": "Document Manager",
                    "description": "Gerenciamento inteligente de documentos",
                    "endpoint": "http://localhost:5200/api/documents/manage",
                    "method": "POST",
                    "parameters": json.dumps({
                        "action": "string",
                        "documents": "array",
                        "metadata": "object"
                    }),
                    "response_format": json.dumps({"document_ids": "array", "status": "string"})
                },
                {
                    "name": "Calendar Manager",
                    "description": "Gerenciamento inteligente de calendários",
                    "endpoint": "http://localhost:5200/api/calendar/manage",
                    "method": "POST",
                    "parameters": json.dumps({
                        "action": "string",
                        "event": "object",
                        "attendees": "array"
                    }),
                    "response_format": json.dumps({"event_id": "string", "status": "string", "meeting_link": "string"})
                },
                {
                    "name": "Report Generator",
                    "description": "Geração automatizada de relatórios",
                    "endpoint": "http://localhost:5200/api/reports/generate",
                    "method": "POST",
                    "parameters": json.dumps({
                        "type": "string",
                        "data_sources": "array",
                        "template": "string",
                        "format": "string"
                    }),
                    "response_format": json.dumps({"report_url": "string", "format": "string", "generated_at": "string"})
                }
            ]
        }
        
        # Inserir ferramentas no banco
        for category, tools_list in tools_by_category.items():
            for tool_data in tools_list:
                self.add_tool(
                    name=tool_data["name"],
                    description=tool_data["description"],
                    category=category.value,
                    endpoint=tool_data["endpoint"],
                    method=tool_data["method"],
                    parameters=tool_data["parameters"],
                    response_format=tool_data["response_format"]
                )
    
    def add_tool(self, name: str, description: str, category: str, endpoint: str = None,
                 method: str = "POST", parameters: str = None, response_format: str = None) -> int:
        """Adiciona nova ferramenta ao sistema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO tools (name, description, category, endpoint, method, parameters, response_format)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (name, description, category, endpoint, method, parameters, response_format))
            
            tool_id = cursor.lastrowid
            conn.commit()
            logger.info(f"✅ Ferramenta '{name}' adicionada com ID {tool_id}")
            return tool_id
            
        except sqlite3.IntegrityError:
            logger.warning(f"⚠️ Ferramenta '{name}' já existe")
            return -1
        finally:
            conn.close()
    
    def assign_tool_to_agent(self, agent_specialty: AgentSpecialty, tool_id: int, 
                           priority: int = 1, custom_config: str = None) -> bool:
        """Atribui ferramenta a um agente específico"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO agent_tools (agent_specialty, tool_id, priority, custom_config)
                VALUES (?, ?, ?, ?)
            ''', (agent_specialty.value, tool_id, priority, custom_config))
            
            conn.commit()
            logger.info(f"✅ Ferramenta {tool_id} atribuída ao agente {agent_specialty.value}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Erro ao atribuir ferramenta: {e}")
            return False
        finally:
            conn.close()
    
    def get_agent_tools(self, agent_specialty: AgentSpecialty) -> List[Dict[str, Any]]:
        """Retorna todas as ferramentas disponíveis para um agente"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT t.id, t.name, t.description, t.category, t.endpoint, t.method, 
                   t.parameters, t.response_format, t.enabled, at.priority, at.custom_config
            FROM tools t
            JOIN agent_tools at ON t.id = at.tool_id
            WHERE at.agent_specialty = ? AND at.enabled = TRUE AND t.enabled = TRUE
            ORDER BY at.priority DESC, t.name
        ''', (agent_specialty.value,))
        
        tools = []
        for row in cursor.fetchall():
            tools.append({
                "id": row[0],
                "name": row[1],
                "description": row[2],
                "category": row[3],
                "endpoint": row[4],
                "method": row[5],
                "parameters": json.loads(row[6]) if row[6] else {},
                "response_format": json.loads(row[7]) if row[7] else {},
                "enabled": row[8],
                "priority": row[9],
                "custom_config": json.loads(row[10]) if row[10] else {}
            })
        
        conn.close()
        return tools
    
    def setup_agent_tools(self):
        """Configura ferramentas padrão para cada tipo de agente"""
        
        # Mapping de agentes para categorias de ferramentas relevantes
        agent_tool_mapping = {
            AgentSpecialty.MARKETING: [
                ToolCategory.COMMUNICATION,
                ToolCategory.ANALYSIS, 
                ToolCategory.CREATION,
                ToolCategory.INTEGRATION,
                ToolCategory.PRODUCTIVITY
            ],
            
            AgentSpecialty.DEVELOPMENT: [
                ToolCategory.CREATION,
                ToolCategory.AUTOMATION,
                ToolCategory.INTEGRATION,
                ToolCategory.MONITORING,
                ToolCategory.PRODUCTIVITY,
                ToolCategory.SECURITY
            ],
            
            AgentSpecialty.SECURITY: [
                ToolCategory.SECURITY,
                ToolCategory.MONITORING,
                ToolCategory.ANALYSIS,
                ToolCategory.AUTOMATION,
                ToolCategory.PRODUCTIVITY
            ],
            
            AgentSpecialty.SUPPORT: [
                ToolCategory.COMMUNICATION,
                ToolCategory.PRODUCTIVITY,
                ToolCategory.MONITORING,
                ToolCategory.ANALYSIS,
                ToolCategory.AUTOMATION
            ],
            
            AgentSpecialty.BUSINESS: [
                ToolCategory.ANALYSIS,
                ToolCategory.PRODUCTIVITY,
                ToolCategory.INTEGRATION,
                ToolCategory.CREATION,
                ToolCategory.COMMUNICATION
            ],
            
            AgentSpecialty.GENERAL: [
                # Acesso a TODAS as categorias
                ToolCategory.COMMUNICATION,
                ToolCategory.ANALYSIS,
                ToolCategory.CREATION,
                ToolCategory.AUTOMATION,
                ToolCategory.INTEGRATION,
                ToolCategory.SECURITY,
                ToolCategory.MONITORING,
                ToolCategory.PRODUCTIVITY
            ]
        }
        
        # Obter todas as ferramentas cadastradas
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT id, category FROM tools WHERE enabled = TRUE")
        all_tools = cursor.fetchall()
        conn.close()
        
        # Atribuir ferramentas aos agentes
        for agent, categories in agent_tool_mapping.items():
            for tool_id, tool_category in all_tools:
                if ToolCategory(tool_category) in categories:
                    # Define prioridade baseada na relevância
                    priority = self._calculate_tool_priority(agent, ToolCategory(tool_category))
                    self.assign_tool_to_agent(agent, tool_id, priority)
    
    def _calculate_tool_priority(self, agent: AgentSpecialty, category: ToolCategory) -> int:
        """Calcula prioridade da ferramenta para o agente específico"""
        priority_matrix = {
            AgentSpecialty.MARKETING: {
                ToolCategory.COMMUNICATION: 5,
                ToolCategory.ANALYSIS: 5,
                ToolCategory.CREATION: 4,
                ToolCategory.INTEGRATION: 4,
                ToolCategory.PRODUCTIVITY: 3
            },
            
            AgentSpecialty.DEVELOPMENT: {
                ToolCategory.CREATION: 5,
                ToolCategory.AUTOMATION: 5,
                ToolCategory.INTEGRATION: 4,
                ToolCategory.MONITORING: 4,
                ToolCategory.SECURITY: 4,
                ToolCategory.PRODUCTIVITY: 3
            },
            
            AgentSpecialty.SECURITY: {
                ToolCategory.SECURITY: 5,
                ToolCategory.MONITORING: 5,
                ToolCategory.ANALYSIS: 4,
                ToolCategory.AUTOMATION: 3,
                ToolCategory.PRODUCTIVITY: 3
            },
            
            AgentSpecialty.SUPPORT: {
                ToolCategory.COMMUNICATION: 5,
                ToolCategory.PRODUCTIVITY: 4,
                ToolCategory.MONITORING: 4,
                ToolCategory.ANALYSIS: 3,
                ToolCategory.AUTOMATION: 3
            },
            
            AgentSpecialty.BUSINESS: {
                ToolCategory.ANALYSIS: 5,
                ToolCategory.PRODUCTIVITY: 5,
                ToolCategory.INTEGRATION: 4,
                ToolCategory.CREATION: 3,
                ToolCategory.COMMUNICATION: 3
            },
            
            AgentSpecialty.GENERAL: {
                # Prioridades equilibradas para agente geral
                ToolCategory.COMMUNICATION: 4,
                ToolCategory.ANALYSIS: 4,
                ToolCategory.CREATION: 4,
                ToolCategory.AUTOMATION: 4,
                ToolCategory.INTEGRATION: 4,
                ToolCategory.SECURITY: 4,
                ToolCategory.MONITORING: 4,
                ToolCategory.PRODUCTIVITY: 4
            }
        }
        
        return priority_matrix.get(agent, {}).get(category, 1)
    
    def get_tools_summary(self) -> Dict[str, Any]:
        """Retorna resumo completo das ferramentas do sistema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Total de ferramentas
        cursor.execute("SELECT COUNT(*) FROM tools WHERE enabled = TRUE")
        total_tools = cursor.fetchone()[0]
        
        # Ferramentas por categoria  
        cursor.execute("SELECT category, COUNT(*) FROM tools WHERE enabled = TRUE GROUP BY category")
        tools_by_category = dict(cursor.fetchall())
        
        # Ferramentas por agente
        cursor.execute('''
            SELECT at.agent_specialty, COUNT(*)
            FROM agent_tools at
            JOIN tools t ON at.tool_id = t.id
            WHERE at.enabled = TRUE AND t.enabled = TRUE
            GROUP BY at.agent_specialty
        ''')
        tools_by_agent = dict(cursor.fetchall())
        
        conn.close()
        
        return {
            "total_tools": total_tools,
            "tools_by_category": tools_by_category,
            "tools_by_agent": tools_by_agent,
            "categories": [cat.value for cat in ToolCategory],
            "last_updated": datetime.now().isoformat()
        }


# Exemplo de uso e inicialização
if __name__ == "__main__":
    print("🛠️ JGNEXT Tools Manager - Configuração Completa de Ferramentas")
    print("=" * 70)
    
    # Inicializar gerenciador
    tools_manager = JGNEXTToolsManager()
    
    print("📦 Configurando ferramentas para todos os agentes...")
    tools_manager.setup_agent_tools()
    
    print("\n📊 RESUMO DO SISTEMA DE FERRAMENTAS:")
    summary = tools_manager.get_tools_summary()
    
    print(f"   🔧 Total de ferramentas: {summary['total_tools']}")
    print(f"   📂 Categorias disponíveis: {len(summary['categories'])}")
    
    print("\n   📋 Ferramentas por categoria:")
    for category, count in summary['tools_by_category'].items():
        print(f"      • {category.upper()}: {count} ferramentas")
    
    print("\n   👥 Ferramentas por agente:")
    for agent, count in summary['tools_by_agent'].items():
        print(f"      • {agent.upper()}: {count} ferramentas")
    
    print("\n🎯 TESTANDO FERRAMENTAS POR AGENTE:")
    print("=" * 70)
    
    # Testar ferramentas de cada agente
    from jgnext_agent_selector import AgentSpecialty
    
    for agent_type in AgentSpecialty:
        tools = tools_manager.get_agent_tools(agent_type)
        print(f"\n👤 AGENTE: {agent_type.value.upper()}")
        print(f"   🔧 {len(tools)} ferramentas disponíveis:")
        
        # Mostra top 5 ferramentas por prioridade
        for i, tool in enumerate(tools[:5], 1):
            print(f"      {i}. {tool['name']} (Prioridade: {tool['priority']}) - {tool['category']}")
        
        if len(tools) > 5:
            print(f"      ... e mais {len(tools) - 5} ferramentas")
    
    print(f"\n✅ Sistema de ferramentas configurado com sucesso!")
    print(f"📅 Última atualização: {summary['last_updated']}")
