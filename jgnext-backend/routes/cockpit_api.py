"""
🚀 JGNEXT COCKPIT API - Conexões completas com IAs e Relatórios
Sistema de APIs para integração total do dashboard cockpit
"""

from flask import Blueprint, jsonify, request, current_app
from models import db
from models.agent import AIAgent
from models.user import User
from models.plan import Plan
import psutil
import datetime
import json
import os
from sqlalchemy import func
from services.openai_service import openai_service
from services.claude_service import claude_service
from services.groq_service import groq_service

cockpit_bp = Blueprint('cockpit', __name__)

# ============================================================================
# 🤖 AGENTES IA - STATUS E COMUNICAÇÃO
# ============================================================================

@cockpit_bp.route('/api/cockpit/agents/status', methods=['GET'])
def get_agents_status():
    """Retorna status em tempo real de todos os agentes"""
    try:
        agents = AIAgent.query.all()
        agents_data = []
        
        for agent in agents:
            agent_data = {
                'id': agent.id,
                'name': agent.name,
                'avatar': f'static/penguin{agent.id}.png',
                'status': agent.status,
                'specialty': agent.specialty,
                'last_activity': agent.last_activity.isoformat() if agent.last_activity else None,
                'performance_score': calculate_agent_performance(agent.id),
                'tasks_completed': get_agent_tasks_count(agent.id),
                'is_online': agent.status == 'ativo',
                'response_time': get_agent_response_time(agent.id)
            }
            agents_data.append(agent_data)
        
        return jsonify({
            'success': True,
            'agents': agents_data,
            'total_agents': len(agents_data),
            'online_agents': len([a for a in agents_data if a['is_online']])
        })
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@cockpit_bp.route('/api/cockpit/agents/<int:agent_id>/chat', methods=['POST'])
def agent_chat(agent_id):
    """Comunicação direta com agente específico"""
    try:
        data = request.get_json()
        message = data.get('message', '')
        
        agent = AIAgent.query.get_or_404(agent_id)
        
        # Processar mensagem com o agente específico
        response = process_agent_message(agent, message)
        
        # Registrar interação no log
        log_agent_interaction(agent_id, message, response)
        
        return jsonify({
            'success': True,
            'agent_name': agent.name,
            'response': response,
            'timestamp': datetime.datetime.utcnow().isoformat()
        })
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# 📊 MÉTRICAS E RELATÓRIOS EM TEMPO REAL
# ============================================================================

@cockpit_bp.route('/api/cockpit/metrics/realtime', methods=['GET'])
def get_realtime_metrics():
    """Métricas em tempo real para o dashboard"""
    try:
        # Métricas de sistema
        cpu_usage = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        # Métricas de negócio
        total_users = User.query.count()
        active_agents = AIAgent.query.filter_by(status='ativo').count()
        total_revenue = calculate_total_revenue()
        
        # Métricas de IA
        ai_requests_today = get_ai_requests_count(datetime.date.today())
        tokens_consumed = get_tokens_consumed_today()
        
        return jsonify({
            'success': True,
            'timestamp': datetime.datetime.utcnow().isoformat(),
            'system': {
                'cpu_usage': cpu_usage,
                'memory_usage': memory.percent,
                'memory_total': memory.total,
                'memory_available': memory.available,
                'disk_usage': (disk.used / disk.total) * 100,
                'disk_free': disk.free,
                'disk_total': disk.total
            },
            'business': {
                'total_users': total_users,
                'active_agents': active_agents,
                'total_revenue': total_revenue,
                'revenue_growth': calculate_revenue_growth()
            },
            'ai_performance': {
                'requests_today': ai_requests_today,
                'tokens_consumed': tokens_consumed,
                'average_response_time': get_average_response_time(),
                'success_rate': get_ai_success_rate()
            }
        })
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@cockpit_bp.route('/api/cockpit/reports/generate', methods=['POST'])
def generate_report():
    """Geração de relatórios personalizados"""
    try:
        data = request.get_json()
        report_type = data.get('type', 'general')
        date_range = data.get('date_range', 'last_30_days')
        
        report_data = {}
        
        if report_type == 'agents_performance':
            report_data = generate_agents_performance_report(date_range)
        elif report_type == 'financial':
            report_data = generate_financial_report(date_range)
        elif report_type == 'system_health':
            report_data = generate_system_health_report(date_range)
        elif report_type == 'ai_usage':
            report_data = generate_ai_usage_report(date_range)
        else:
            report_data = generate_general_report(date_range)
        
        return jsonify({
            'success': True,
            'report_type': report_type,
            'date_range': date_range,
            'generated_at': datetime.datetime.utcnow().isoformat(),
            'data': report_data
        })
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# 🔄 ORQUESTRAÇÃO DE AGENTES
# ============================================================================

@cockpit_bp.route('/api/cockpit/orchestration/assign-task', methods=['POST'])
def assign_task_to_agent():
    """Atribuir tarefa específica para agente"""
    try:
        data = request.get_json()
        agent_id = data.get('agent_id')
        task_description = data.get('task')
        priority = data.get('priority', 'medium')
        
        agent = AIAgent.query.get_or_404(agent_id)
        
        # Processar tarefa
        task_result = process_agent_task(agent, task_description, priority)
        
        return jsonify({
            'success': True,
            'agent_name': agent.name,
            'task_id': task_result['task_id'],
            'status': task_result['status'],
            'estimated_completion': task_result['estimated_completion']
        })
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@cockpit_bp.route('/api/cockpit/orchestration/multi-agent', methods=['POST'])
def multi_agent_collaboration():
    """Colaboração entre múltiplos agentes"""
    try:
        data = request.get_json()
        agent_ids = data.get('agent_ids', [])
        project_description = data.get('project')
        
        # Orquestrar colaboração
        collaboration_result = orchestrate_multi_agent_task(agent_ids, project_description)
        
        return jsonify({
            'success': True,
            'collaboration_id': collaboration_result['id'],
            'participating_agents': collaboration_result['agents'],
            'project_status': collaboration_result['status'],
            'progress': collaboration_result['progress']
        })
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# 📈 ANALYTICS E INTELIGÊNCIA DE NEGÓCIO
# ============================================================================

@cockpit_bp.route('/api/cockpit/analytics/revenue-forecast', methods=['GET'])
def revenue_forecast():
    """Previsão de receita usando IA"""
    try:
        # Dados históricos
        historical_data = get_historical_revenue_data()
        
        # Usar IA para prever receita
        forecast = predict_revenue_with_ai(historical_data)
        
        return jsonify({
            'success': True,
            'forecast_period': '90_days',
            'current_revenue': forecast['current'],
            'predicted_revenue': forecast['predicted'],
            'growth_rate': forecast['growth_rate'],
            'confidence': forecast['confidence'],
            'recommendations': forecast['recommendations']
        })
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@cockpit_bp.route('/api/cockpit/analytics/user-behavior', methods=['GET'])
def user_behavior_analysis():
    """Análise de comportamento de usuários"""
    try:
        analysis = analyze_user_behavior_patterns()
        
        return jsonify({
            'success': True,
            'total_analyzed': analysis['total_users'],
            'behavior_patterns': analysis['patterns'],
            'engagement_metrics': analysis['engagement'],
            'churn_risk': analysis['churn_risk'],
            'recommendations': analysis['recommendations']
        })
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# 🚨 ALERTAS E MONITORAMENTO
# ============================================================================

@cockpit_bp.route('/api/cockpit/alerts/active', methods=['GET'])
def get_active_alerts():
    """Alertas ativos do sistema"""
    try:
        alerts = get_system_alerts()
        
        return jsonify({
            'success': True,
            'alerts': alerts,
            'critical_count': len([a for a in alerts if a['level'] == 'critical']),
            'warning_count': len([a for a in alerts if a['level'] == 'warning'])
        })
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# 🛠️ FUNÇÕES AUXILIARES
# ============================================================================

def calculate_agent_performance(agent_id):
    """Calcula performance do agente"""
    # Implementar lógica de cálculo de performance
    return 85.7  # Placeholder

def get_agent_tasks_count(agent_id):
    """Retorna número de tarefas do agente"""
    # Implementar contagem de tarefas
    return 42  # Placeholder

def get_agent_response_time(agent_id):
    """Tempo médio de resposta do agente"""
    # Implementar cálculo de tempo de resposta
    return 1.2  # Placeholder em segundos

def process_agent_message(agent, message):
    """Processa mensagem com agente específico usando múltiplas IAs"""
    try:
        agent_name = agent.name.lower()
        
        # Usar Groq para respostas rápidas por padrão
        if len(message) < 500:  # Mensagens curtas
            response = groq_service.agent_response(agent_name, message)
        elif 'análise' in message.lower() or 'relatório' in message.lower():  # Análises complexas
            response = claude_service.agent_response(agent_name, message)
        else:  # Casos gerais
            response = openai_service.agent_response(agent_name, message)
        
        if response and response.get('success'):
            return response.get('content', 'Erro no processamento')
        else:
            return f"Desculpe, não consegui processar sua mensagem. Erro: {response.get('error', 'Desconhecido')}"
            
    except Exception as e:
        return f"Erro na comunicação: {str(e)}"

def log_agent_interaction(agent_id, message, response):
    """Registra interação no log"""
    # Implementar logging
    pass

def calculate_total_revenue():
    """Calcula receita total"""
    # Implementar cálculo real
    return 125000.50

def get_ai_requests_count(date):
    """Conta requisições de IA por data"""
    # Implementar contagem real
    return 1247

def get_tokens_consumed_today():
    """Tokens consumidos hoje"""
    # Implementar contagem real
    return 89450

def calculate_revenue_growth():
    """Calcula crescimento de receita"""
    # Implementar cálculo real
    return 15.7

def get_average_response_time():
    """Tempo médio de resposta da IA"""
    # Implementar cálculo real
    return 0.8

def get_ai_success_rate():
    """Taxa de sucesso da IA"""
    # Implementar cálculo real
    return 97.3

def generate_agents_performance_report(date_range):
    """Gera relatório de performance dos agentes"""
    # Implementar geração de relatório
    return {"status": "generated", "agents_analyzed": 6}

def generate_financial_report(date_range):
    """Gera relatório financeiro"""
    # Implementar geração de relatório
    return {"revenue": 125000, "growth": 15.7}

def generate_system_health_report(date_range):
    """Gera relatório de saúde do sistema"""
    # Implementar geração de relatório
    return {"uptime": 99.9, "performance": "excellent"}

def generate_ai_usage_report(date_range):
    """Gera relatório de uso de IA"""
    # Implementar geração de relatório
    return {"requests": 15000, "tokens": 2500000}

def generate_general_report(date_range):
    """Gera relatório geral"""
    # Implementar geração de relatório
    return {"summary": "All systems operational"}

def process_agent_task(agent, task_description, priority):
    """Processa tarefa do agente"""
    # Implementar processamento real
    return {
        "task_id": "task_001",
        "status": "in_progress",
        "estimated_completion": "2025-08-14T18:00:00"
    }

def orchestrate_multi_agent_task(agent_ids, project_description):
    """Orquestra tarefa multi-agente"""
    # Implementar orquestração real
    return {
        "id": "collab_001",
        "agents": agent_ids,
        "status": "active",
        "progress": 25
    }

def get_historical_revenue_data():
    """Obtém dados históricos de receita"""
    # Implementar obtenção real de dados
    return [10000, 12000, 15000, 18000, 22000]

def predict_revenue_with_ai(historical_data):
    """Previsão de receita com IA"""
    # Implementar previsão real
    return {
        "current": 125000,
        "predicted": 145000,
        "growth_rate": 16.0,
        "confidence": 87.5,
        "recommendations": ["Increase marketing", "Optimize pricing"]
    }

def analyze_user_behavior_patterns():
    """Analisa padrões de comportamento"""
    # Implementar análise real
    return {
        "total_users": 1500,
        "patterns": ["High engagement weekdays", "Mobile preference"],
        "engagement": {"daily": 65, "weekly": 78, "monthly": 85},
        "churn_risk": 12.5,
        "recommendations": ["Improve mobile UX", "Weekend content"]
    }

def get_system_alerts():
    """Obtém alertas do sistema"""
    # Implementar obtenção real de alertas
    return [
        {"id": 1, "level": "warning", "message": "High CPU usage", "timestamp": "2025-08-14T15:30:00"},
        {"id": 2, "level": "info", "message": "New user registered", "timestamp": "2025-08-14T15:25:00"}
    ]
