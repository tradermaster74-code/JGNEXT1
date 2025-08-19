#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Integrações com N8N e Make.com para Automação Avançada
Sistema completo de automação externa
"""

import requests
import json
import base64
from datetime import datetime
from typing import Dict, List, Any, Optional


class N8NIntegration:
    """Integração completa com N8N para automação de workflows"""
    
    def __init__(self, base_url: str, api_key: str = None, username: str = None, password: str = None):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.session = requests.Session()
        
        if api_key:
            self.session.headers.update({'X-N8N-API-KEY': api_key})
        elif username and password:
            # Basic Auth
            credentials = base64.b64encode(f"{username}:{password}".encode()).decode()
            self.session.headers.update({'Authorization': f'Basic {credentials}'})
    
    def test_connection(self) -> bool:
        """Testa conexão com N8N"""
        try:
            response = self.session.get(f"{self.base_url}/api/v1/workflows")
            return response.status_code == 200
        except Exception:
            return False
    
    def list_workflows(self) -> List[Dict]:
        """Lista todos os workflows"""
        try:
            response = self.session.get(f"{self.base_url}/api/v1/workflows")
            response.raise_for_status()
            return response.json().get('data', [])
        except Exception as e:
            print(f"Erro ao listar workflows: {e}")
            return []
    
    def get_workflow(self, workflow_id: str) -> Optional[Dict]:
        """Obtém detalhes de um workflow específico"""
        try:
            response = self.session.get(f"{self.base_url}/api/v1/workflows/{workflow_id}")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Erro ao obter workflow {workflow_id}: {e}")
            return None
    
    def create_workflow(self, name: str, nodes: List[Dict], connections: Dict) -> Optional[str]:
        """Cria um novo workflow"""
        workflow_data = {
            "name": name,
            "nodes": nodes,
            "connections": connections,
            "active": False,
            "settings": {},
            "staticData": {}
        }
        
        try:
            response = self.session.post(
                f"{self.base_url}/api/v1/workflows",
                json=workflow_data
            )
            response.raise_for_status()
            return response.json().get('id')
        except Exception as e:
            print(f"Erro ao criar workflow: {e}")
            return None
    
    def activate_workflow(self, workflow_id: str) -> bool:
        """Ativa um workflow"""
        try:
            response = self.session.post(f"{self.base_url}/api/v1/workflows/{workflow_id}/activate")
            response.raise_for_status()
            return True
        except Exception as e:
            print(f"Erro ao ativar workflow {workflow_id}: {e}")
            return False
    
    def deactivate_workflow(self, workflow_id: str) -> bool:
        """Desativa um workflow"""
        try:
            response = self.session.post(f"{self.base_url}/api/v1/workflows/{workflow_id}/deactivate")
            response.raise_for_status()
            return True
        except Exception as e:
            print(f"Erro ao desativar workflow {workflow_id}: {e}")
            return False
    
    def execute_workflow(self, workflow_id: str, input_data: Dict = None) -> Optional[Dict]:
        """Executa um workflow manualmente"""
        try:
            payload = {"workflowData": input_data} if input_data else {}
            response = self.session.post(
                f"{self.base_url}/api/v1/workflows/{workflow_id}/execute",
                json=payload
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Erro ao executar workflow {workflow_id}: {e}")
            return None
    
    def get_executions(self, workflow_id: str, limit: int = 20) -> List[Dict]:
        """Obtém histórico de execuções de um workflow"""
        try:
            params = {"limit": limit}
            response = self.session.get(
                f"{self.base_url}/api/v1/executions",
                params=params
            )
            response.raise_for_status()
            executions = response.json().get('data', [])
            
            # Filtrar por workflow_id se fornecido
            if workflow_id:
                executions = [ex for ex in executions if ex.get('workflowId') == workflow_id]
            
            return executions
        except Exception as e:
            print(f"Erro ao obter execuções: {e}")
            return []
    
    def create_jgnext_support_workflow(self) -> Optional[str]:
        """Cria workflow específico para suporte JGNEXT"""
        nodes = [
            {
                "id": "webhook-node",
                "name": "Webhook",
                "type": "n8n-nodes-base.webhook",
                "position": [250, 300],
                "parameters": {
                    "path": "jgnext-support",
                    "httpMethod": "POST",
                    "responseMode": "onReceived"
                }
            },
            {
                "id": "function-node",
                "name": "Process Ticket",
                "type": "n8n-nodes-base.function",
                "position": [450, 300],
                "parameters": {
                    "functionCode": """
                        const ticket = items[0].json;
                        
                        // Classificar prioridade
                        let priority = 'low';
                        if (ticket.description.toLowerCase().includes('urgent') || 
                            ticket.description.toLowerCase().includes('critical')) {
                            priority = 'high';
                        } else if (ticket.description.toLowerCase().includes('important')) {
                            priority = 'medium';
                        }
                        
                        // Categorizar tipo
                        let category = 'general';
                        if (ticket.description.toLowerCase().includes('api') || 
                            ticket.description.toLowerCase().includes('integration')) {
                            category = 'technical';
                        } else if (ticket.description.toLowerCase().includes('billing') || 
                                   ticket.description.toLowerCase().includes('payment')) {
                            category = 'billing';
                        }
                        
                        return [{
                            json: {
                                ...ticket,
                                priority: priority,
                                category: category,
                                assigned_agent: category === 'technical' ? 'Gabriel Silva' : 
                                              category === 'billing' ? 'Diego Martins' : 'Humberto',
                                created_at: new Date().toISOString()
                            }
                        }];
                    """
                }
            },
            {
                "id": "http-node",
                "name": "Create JGNEXT Ticket",
                "type": "n8n-nodes-base.httpRequest",
                "position": [650, 300],
                "parameters": {
                    "url": "http://localhost:5000/api/support/tickets",
                    "method": "POST",
                    "sendBody": True,
                    "specifyBody": "json",
                    "jsonBody": "={{ $json }}"
                }
            },
            {
                "id": "slack-node",
                "name": "Notify Slack",
                "type": "n8n-nodes-base.slack",
                "position": [850, 300],
                "parameters": {
                    "channel": "#jgnext-support",
                    "text": "🎫 Novo ticket criado: {{ $json.title }}\n📋 Categoria: {{ $json.category }}\n⚡ Prioridade: {{ $json.priority }}\n👤 Atribuído para: {{ $json.assigned_agent }}"
                }
            }
        ]
        
        connections = {
            "Webhook": {
                "main": [[{"node": "Process Ticket", "type": "main", "index": 0}]]
            },
            "Process Ticket": {
                "main": [[{"node": "Create JGNEXT Ticket", "type": "main", "index": 0}]]
            },
            "Create JGNEXT Ticket": {
                "main": [[{"node": "Notify Slack", "type": "main", "index": 0}]]
            }
        }
        
        return self.create_workflow("JGNEXT Support Automation", nodes, connections)


class MakeComIntegration:
    """Integração completa com Make.com (ex-Integromat)"""
    
    def __init__(self, api_token: str, team_id: str = None):
        self.api_token = api_token
        self.team_id = team_id
        self.base_url = "https://eu1.make.com/api/v2"
        self.headers = {
            "Authorization": f"Token {api_token}",
            "Content-Type": "application/json"
        }
    
    def test_connection(self) -> bool:
        """Testa conexão com Make.com"""
        try:
            response = requests.get(f"{self.base_url}/scenarios", headers=self.headers)
            return response.status_code == 200
        except Exception:
            return False
    
    def list_scenarios(self) -> List[Dict]:
        """Lista todos os cenários"""
        try:
            params = {}
            if self.team_id:
                params['teamId'] = self.team_id
            
            response = requests.get(f"{self.base_url}/scenarios", headers=self.headers, params=params)
            response.raise_for_status()
            return response.json().get('scenarios', [])
        except Exception as e:
            print(f"Erro ao listar cenários: {e}")
            return []
    
    def get_scenario(self, scenario_id: str) -> Optional[Dict]:
        """Obtém detalhes de um cenário específico"""
        try:
            response = requests.get(f"{self.base_url}/scenarios/{scenario_id}", headers=self.headers)
            response.raise_for_status()
            return response.json().get('scenario')
        except Exception as e:
            print(f"Erro ao obter cenário {scenario_id}: {e}")
            return None
    
    def run_scenario(self, scenario_id: str) -> Optional[Dict]:
        """Executa um cenário manualmente"""
        try:
            response = requests.post(f"{self.base_url}/scenarios/{scenario_id}/run", headers=self.headers)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Erro ao executar cenário {scenario_id}: {e}")
            return None
    
    def activate_scenario(self, scenario_id: str) -> bool:
        """Ativa um cenário"""
        try:
            response = requests.patch(
                f"{self.base_url}/scenarios/{scenario_id}",
                headers=self.headers,
                json={"isActive": True}
            )
            response.raise_for_status()
            return True
        except Exception as e:
            print(f"Erro ao ativar cenário {scenario_id}: {e}")
            return False
    
    def deactivate_scenario(self, scenario_id: str) -> bool:
        """Desativa um cenário"""
        try:
            response = requests.patch(
                f"{self.base_url}/scenarios/{scenario_id}",
                headers=self.headers,
                json={"isActive": False}
            )
            response.raise_for_status()
            return True
        except Exception as e:
            print(f"Erro ao desativar cenário {scenario_id}: {e}")
            return False
    
    def get_scenario_executions(self, scenario_id: str, limit: int = 20) -> List[Dict]:
        """Obtém histórico de execuções de um cenário"""
        try:
            params = {"limit": limit}
            response = requests.get(
                f"{self.base_url}/scenarios/{scenario_id}/executions",
                headers=self.headers,
                params=params
            )
            response.raise_for_status()
            return response.json().get('executions', [])
        except Exception as e:
            print(f"Erro ao obter execuções do cenário: {e}")
            return []
    
    def create_webhook_scenario(self, webhook_name: str, webhook_url: str) -> Optional[str]:
        """Cria um cenário básico com webhook"""
        scenario_data = {
            "name": f"JGNEXT {webhook_name}",
            "isActive": False,
            "blueprint": {
                "flow": [
                    {
                        "id": 1,
                        "module": "webhook:triggerWebhook",
                        "version": 1,
                        "parameters": {
                            "hook": webhook_url
                        },
                        "mapper": {},
                        "metadata": {
                            "designer": {
                                "x": 0,
                                "y": 0
                            }
                        }
                    }
                ]
            }
        }
        
        try:
            if self.team_id:
                scenario_data['teamId'] = self.team_id
            
            response = requests.post(
                f"{self.base_url}/scenarios",
                headers=self.headers,
                json=scenario_data
            )
            response.raise_for_status()
            return response.json().get('scenario', {}).get('id')
        except Exception as e:
            print(f"Erro ao criar cenário: {e}")
            return None


class AutomationOrchestrator:
    """Orquestrador principal para automações N8N e Make.com"""
    
    def __init__(self):
        self.n8n = None
        self.make = None
        self.workflows = {}
        self.scenarios = {}
    
    def configure_n8n(self, base_url: str, api_key: str = None, username: str = None, password: str = None):
        """Configura integração com N8N"""
        self.n8n = N8NIntegration(base_url, api_key, username, password)
        return self.n8n.test_connection()
    
    def configure_make(self, api_token: str, team_id: str = None):
        """Configura integração com Make.com"""
        self.make = MakeComIntegration(api_token, team_id)
        return self.make.test_connection()
    
    def sync_workflows(self):
        """Sincroniza workflows de ambas as plataformas"""
        if self.n8n:
            self.workflows['n8n'] = self.n8n.list_workflows()
        
        if self.make:
            self.scenarios['make'] = self.make.list_scenarios()
    
    def get_automation_status(self) -> Dict[str, Any]:
        """Obtém status geral das automações"""
        status = {
            'n8n_connected': self.n8n is not None and self.n8n.test_connection(),
            'make_connected': self.make is not None and self.make.test_connection(),
            'total_workflows': 0,
            'active_workflows': 0,
            'total_scenarios': 0,
            'active_scenarios': 0
        }
        
        if self.n8n:
            workflows = self.n8n.list_workflows()
            status['total_workflows'] = len(workflows)
            status['active_workflows'] = len([w for w in workflows if w.get('active', False)])
        
        if self.make:
            scenarios = self.make.list_scenarios()
            status['total_scenarios'] = len(scenarios)
            status['active_scenarios'] = len([s for s in scenarios if s.get('isActive', False)])
        
        return status
    
    def create_jgnext_automations(self) -> Dict[str, str]:
        """Cria automações específicas para JGNEXT"""
        results = {}
        
        # Criar workflows N8N
        if self.n8n:
            support_workflow_id = self.n8n.create_jgnext_support_workflow()
            if support_workflow_id:
                results['n8n_support_workflow'] = support_workflow_id
                self.n8n.activate_workflow(support_workflow_id)
        
        # Criar cenários Make.com
        if self.make:
            webhook_scenario_id = self.make.create_webhook_scenario(
                "Support Integration",
                "https://your-app.com/webhooks/make-support"
            )
            if webhook_scenario_id:
                results['make_support_scenario'] = webhook_scenario_id
                self.make.activate_scenario(webhook_scenario_id)
        
        return results
    
    def execute_automation(self, platform: str, automation_id: str, input_data: Dict = None):
        """Executa uma automação específica"""
        if platform == 'n8n' and self.n8n:
            return self.n8n.execute_workflow(automation_id, input_data)
        elif platform == 'make' and self.make:
            return self.make.run_scenario(automation_id)
        else:
            return None


# Instância global do orquestrador
automation_orchestrator = AutomationOrchestrator()


def init_automation_integrations():
    """Inicializa integrações de automação"""
    import os
    
    # Configurar N8N se disponível
    n8n_url = os.getenv('N8N_URL', 'http://localhost:5678')
    n8n_api_key = os.getenv('N8N_API_KEY')
    n8n_username = os.getenv('N8N_USERNAME')
    n8n_password = os.getenv('N8N_PASSWORD')
    
    if n8n_api_key or (n8n_username and n8n_password):
        success = automation_orchestrator.configure_n8n(
            n8n_url, n8n_api_key, n8n_username, n8n_password
        )
        if success:
            print("✅ N8N configurado com sucesso")
        else:
            print("❌ Falha ao configurar N8N")
    
    # Configurar Make.com se disponível
    make_token = os.getenv('MAKE_API_TOKEN')
    make_team_id = os.getenv('MAKE_TEAM_ID')
    
    if make_token:
        success = automation_orchestrator.configure_make(make_token, make_team_id)
        if success:
            print("✅ Make.com configurado com sucesso")
        else:
            print("❌ Falha ao configurar Make.com")


if __name__ == "__main__":
    print("🤖 Testando integrações de automação...")
    init_automation_integrations()
    
    status = automation_orchestrator.get_automation_status()
    print(f"Status das automações: {json.dumps(status, indent=2)}")
    
    if status['n8n_connected'] or status['make_connected']:
        results = automation_orchestrator.create_jgnext_automations()
        print(f"Automações criadas: {json.dumps(results, indent=2)}")
    else:
        print("⚠️ Configure as variáveis de ambiente para usar as automações")
