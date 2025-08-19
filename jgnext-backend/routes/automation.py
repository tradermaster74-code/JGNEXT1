#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Rotas API para Automação com N8N e Make.com
Endpoints para gerenciar workflows e cenários
"""

from flask import Blueprint, request, jsonify
from services.automation_integrations import automation_orchestrator, init_automation_integrations
import json
import os

automation_bp = Blueprint('automation', __name__, url_prefix='/api/automation')

# Inicializar na importação
init_automation_integrations()


@automation_bp.route('/status', methods=['GET'])
def get_automation_status():
    """Obtém status das integrações de automação"""
    try:
        status = automation_orchestrator.get_automation_status()
        return jsonify({
            "success": True,
            "status": status
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@automation_bp.route('/configure', methods=['POST'])
def configure_automation_platform():
    """Configura uma plataforma de automação"""
    try:
        data = request.get_json()
        platform = data.get('platform')  # 'n8n' ou 'make'
        config = data.get('config', {})
        
        success = False
        
        if platform == 'n8n':
            success = automation_orchestrator.configure_n8n(
                config.get('base_url', 'http://localhost:5678'),
                config.get('api_key'),
                config.get('username'),
                config.get('password')
            )
        elif platform == 'make':
            success = automation_orchestrator.configure_make(
                config.get('api_token'),
                config.get('team_id')
            )
        else:
            return jsonify({
                "success": False,
                "error": f"Plataforma '{platform}' não suportada"
            }), 400
        
        if success:
            return jsonify({
                "success": True,
                "message": f"Plataforma {platform} configurada com sucesso"
            })
        else:
            return jsonify({
                "success": False,
                "error": f"Falha ao configurar {platform}"
            }), 400
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# ===== N8N ENDPOINTS =====

@automation_bp.route('/n8n/workflows', methods=['GET'])
def n8n_list_workflows():
    """Lista workflows do N8N"""
    try:
        if not automation_orchestrator.n8n:
            return jsonify({"success": False, "error": "N8N não configurado"}), 400
        
        workflows = automation_orchestrator.n8n.list_workflows()
        return jsonify({
            "success": True,
            "workflows": workflows
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@automation_bp.route('/n8n/workflows/<workflow_id>', methods=['GET'])
def n8n_get_workflow(workflow_id):
    """Obtém detalhes de um workflow do N8N"""
    try:
        if not automation_orchestrator.n8n:
            return jsonify({"success": False, "error": "N8N não configurado"}), 400
        
        workflow = automation_orchestrator.n8n.get_workflow(workflow_id)
        if workflow:
            return jsonify({
                "success": True,
                "workflow": workflow
            })
        else:
            return jsonify({
                "success": False,
                "error": "Workflow não encontrado"
            }), 404
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@automation_bp.route('/n8n/workflows', methods=['POST'])
def n8n_create_workflow():
    """Cria um novo workflow no N8N"""
    try:
        if not automation_orchestrator.n8n:
            return jsonify({"success": False, "error": "N8N não configurado"}), 400
        
        data = request.get_json()
        workflow_id = automation_orchestrator.n8n.create_workflow(
            data.get('name'),
            data.get('nodes', []),
            data.get('connections', {})
        )
        
        if workflow_id:
            return jsonify({
                "success": True,
                "workflow_id": workflow_id,
                "message": "Workflow criado com sucesso"
            })
        else:
            return jsonify({
                "success": False,
                "error": "Falha ao criar workflow"
            }), 400
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@automation_bp.route('/n8n/workflows/<workflow_id>/activate', methods=['POST'])
def n8n_activate_workflow(workflow_id):
    """Ativa um workflow do N8N"""
    try:
        if not automation_orchestrator.n8n:
            return jsonify({"success": False, "error": "N8N não configurado"}), 400
        
        success = automation_orchestrator.n8n.activate_workflow(workflow_id)
        
        if success:
            return jsonify({
                "success": True,
                "message": f"Workflow {workflow_id} ativado"
            })
        else:
            return jsonify({
                "success": False,
                "error": "Falha ao ativar workflow"
            }), 400
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@automation_bp.route('/n8n/workflows/<workflow_id>/deactivate', methods=['POST'])
def n8n_deactivate_workflow(workflow_id):
    """Desativa um workflow do N8N"""
    try:
        if not automation_orchestrator.n8n:
            return jsonify({"success": False, "error": "N8N não configurado"}), 400
        
        success = automation_orchestrator.n8n.deactivate_workflow(workflow_id)
        
        if success:
            return jsonify({
                "success": True,
                "message": f"Workflow {workflow_id} desativado"
            })
        else:
            return jsonify({
                "success": False,
                "error": "Falha ao desativar workflow"
            }), 400
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@automation_bp.route('/n8n/workflows/<workflow_id>/execute', methods=['POST'])
def n8n_execute_workflow(workflow_id):
    """Executa um workflow do N8N"""
    try:
        if not automation_orchestrator.n8n:
            return jsonify({"success": False, "error": "N8N não configurado"}), 400
        
        data = request.get_json() or {}
        result = automation_orchestrator.n8n.execute_workflow(workflow_id, data.get('input_data'))
        
        if result:
            return jsonify({
                "success": True,
                "execution_result": result
            })
        else:
            return jsonify({
                "success": False,
                "error": "Falha ao executar workflow"
            }), 400
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@automation_bp.route('/n8n/workflows/<workflow_id>/executions', methods=['GET'])
def n8n_get_executions(workflow_id):
    """Obtém histórico de execuções de um workflow"""
    try:
        if not automation_orchestrator.n8n:
            return jsonify({"success": False, "error": "N8N não configurado"}), 400
        
        limit = request.args.get('limit', 20, type=int)
        executions = automation_orchestrator.n8n.get_executions(workflow_id, limit)
        
        return jsonify({
            "success": True,
            "executions": executions
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# ===== MAKE.COM ENDPOINTS =====

@automation_bp.route('/make/scenarios', methods=['GET'])
def make_list_scenarios():
    """Lista cenários do Make.com"""
    try:
        if not automation_orchestrator.make:
            return jsonify({"success": False, "error": "Make.com não configurado"}), 400
        
        scenarios = automation_orchestrator.make.list_scenarios()
        return jsonify({
            "success": True,
            "scenarios": scenarios
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@automation_bp.route('/make/scenarios/<scenario_id>', methods=['GET'])
def make_get_scenario(scenario_id):
    """Obtém detalhes de um cenário do Make.com"""
    try:
        if not automation_orchestrator.make:
            return jsonify({"success": False, "error": "Make.com não configurado"}), 400
        
        scenario = automation_orchestrator.make.get_scenario(scenario_id)
        if scenario:
            return jsonify({
                "success": True,
                "scenario": scenario
            })
        else:
            return jsonify({
                "success": False,
                "error": "Cenário não encontrado"
            }), 404
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@automation_bp.route('/make/scenarios/<scenario_id>/run', methods=['POST'])
def make_run_scenario(scenario_id):
    """Executa um cenário do Make.com"""
    try:
        if not automation_orchestrator.make:
            return jsonify({"success": False, "error": "Make.com não configurado"}), 400
        
        result = automation_orchestrator.make.run_scenario(scenario_id)
        
        if result:
            return jsonify({
                "success": True,
                "execution_result": result
            })
        else:
            return jsonify({
                "success": False,
                "error": "Falha ao executar cenário"
            }), 400
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@automation_bp.route('/make/scenarios/<scenario_id>/activate', methods=['POST'])
def make_activate_scenario(scenario_id):
    """Ativa um cenário do Make.com"""
    try:
        if not automation_orchestrator.make:
            return jsonify({"success": False, "error": "Make.com não configurado"}), 400
        
        success = automation_orchestrator.make.activate_scenario(scenario_id)
        
        if success:
            return jsonify({
                "success": True,
                "message": f"Cenário {scenario_id} ativado"
            })
        else:
            return jsonify({
                "success": False,
                "error": "Falha ao ativar cenário"
            }), 400
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@automation_bp.route('/make/scenarios/<scenario_id>/deactivate', methods=['POST'])
def make_deactivate_scenario(scenario_id):
    """Desativa um cenário do Make.com"""
    try:
        if not automation_orchestrator.make:
            return jsonify({"success": False, "error": "Make.com não configurado"}), 400
        
        success = automation_orchestrator.make.deactivate_scenario(scenario_id)
        
        if success:
            return jsonify({
                "success": True,
                "message": f"Cenário {scenario_id} desativado"
            })
        else:
            return jsonify({
                "success": False,
                "error": "Falha ao desativar cenário"
            }), 400
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@automation_bp.route('/make/scenarios/<scenario_id>/executions', methods=['GET'])
def make_get_executions(scenario_id):
    """Obtém histórico de execuções de um cenário"""
    try:
        if not automation_orchestrator.make:
            return jsonify({"success": False, "error": "Make.com não configurado"}), 400
        
        limit = request.args.get('limit', 20, type=int)
        executions = automation_orchestrator.make.get_scenario_executions(scenario_id, limit)
        
        return jsonify({
            "success": True,
            "executions": executions
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# ===== ENDPOINTS GERAIS =====

@automation_bp.route('/sync', methods=['POST'])
def sync_all_automations():
    """Sincroniza workflows e cenários de todas as plataformas"""
    try:
        automation_orchestrator.sync_workflows()
        
        return jsonify({
            "success": True,
            "message": "Automações sincronizadas com sucesso",
            "status": automation_orchestrator.get_automation_status()
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@automation_bp.route('/templates', methods=['GET'])
def get_automation_templates():
    """Lista templates de automação disponíveis"""
    templates = [
        {
            "id": "support_ticket_automation",
            "name": "Automação de Tickets de Suporte",
            "description": "Processa tickets automaticamente, classifica prioridade e atribui agentes",
            "platform": "n8n",
            "category": "support",
            "nodes": [
                {"type": "webhook", "name": "Receber Ticket"},
                {"type": "function", "name": "Processar e Classificar"},
                {"type": "http", "name": "Criar no JGNEXT"},
                {"type": "slack", "name": "Notificar Equipe"}
            ]
        },
        {
            "id": "lead_qualification",
            "name": "Qualificação de Leads",
            "description": "Qualifica leads automaticamente e os distribui para vendedores",
            "platform": "make",
            "category": "sales",
            "modules": [
                {"type": "webhook", "name": "Receber Lead"},
                {"type": "scoring", "name": "Calcular Score"},
                {"type": "crm", "name": "Criar no CRM"},
                {"type": "email", "name": "Enviar Boas-vindas"}
            ]
        },
        {
            "id": "integration_monitoring",
            "name": "Monitoramento de Integrações",
            "description": "Monitora status das integrações e alerta sobre falhas",
            "platform": "n8n",
            "category": "monitoring",
            "nodes": [
                {"type": "schedule", "name": "Verificação Periódica"},
                {"type": "function", "name": "Testar Integrações"},
                {"type": "condition", "name": "Verificar Status"},
                {"type": "slack", "name": "Alertar Falhas"}
            ]
        }
    ]
    
    return jsonify({
        "success": True,
        "templates": templates
    })


@automation_bp.route('/create-jgnext-automations', methods=['POST'])
def create_jgnext_automations():
    """Cria automações específicas para JGNEXT"""
    try:
        results = automation_orchestrator.create_jgnext_automations()
        
        return jsonify({
            "success": True,
            "message": "Automações JGNEXT criadas com sucesso",
            "results": results
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@automation_bp.route('/execute', methods=['POST'])
def execute_automation():
    """Executa uma automação específica"""
    try:
        data = request.get_json()
        platform = data.get('platform')  # 'n8n' ou 'make'
        automation_id = data.get('automation_id')
        input_data = data.get('input_data')
        
        result = automation_orchestrator.execute_automation(platform, automation_id, input_data)
        
        if result:
            return jsonify({
                "success": True,
                "execution_result": result
            })
        else:
            return jsonify({
                "success": False,
                "error": "Falha ao executar automação"
            }), 400
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@automation_bp.route('/analytics', methods=['GET'])
def get_automation_analytics():
    """Obtém analytics das automações"""
    try:
        status = automation_orchestrator.get_automation_status()
        
        # Dados fictícios para demonstração - em produção, coletar dados reais
        analytics = {
            "total_executions_today": 150,
            "success_rate": 94.5,
            "average_execution_time": 2.3,
            "most_used_workflows": [
                {"name": "Support Ticket Processing", "executions": 45},
                {"name": "Lead Qualification", "executions": 32},
                {"name": "Integration Monitoring", "executions": 28}
            ],
            "platform_distribution": {
                "n8n": status.get('total_workflows', 0),
                "make": status.get('total_scenarios', 0)
            },
            "error_rate_by_platform": {
                "n8n": 3.2,
                "make": 2.8
            }
        }
        
        return jsonify({
            "success": True,
            "analytics": analytics,
            "status": status
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500
