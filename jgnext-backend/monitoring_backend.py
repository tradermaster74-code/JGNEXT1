"""
🔍 JGNEXT - Backend de Monitoramento Completo
APIs para monitoramento em tempo real de TODOS os aspectos
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import json
import threading
import time
from datetime import datetime, timedelta
from services.system_monitor import system_monitor
import sqlite3
import os

app = Flask(__name__)
CORS(app)

# Configuração
app.config['SECRET_KEY'] = 'jgnext-monitoring-2025'

# Variáveis globais para cache
monitoring_cache = {}
cache_timeout = 5  # 5 segundos

def update_monitoring_cache():
    """Atualiza cache de monitoramento em background"""
    while True:
        try:
            # Coletar todas as métricas
            system_health = system_monitor.get_system_health()
            system_metrics = system_monitor.get_system_metrics()
            agent_metrics = system_monitor.get_agent_metrics()
            client_metrics = system_monitor.get_client_metrics()
            financial_metrics = system_monitor.get_financial_metrics()
            ai_credits_metrics = system_monitor.get_ai_credits_metrics()
            
            # Atualizar cache
            monitoring_cache.update({
                'system_health': system_health,
                'system_metrics': system_metrics.__dict__,
                'agent_metrics': [a.__dict__ for a in agent_metrics],
                'client_metrics': [c.__dict__ for c in client_metrics],
                'financial_metrics': financial_metrics.__dict__,
                'ai_credits_metrics': ai_credits_metrics.__dict__,
                'last_update': datetime.utcnow().isoformat()
            })
            
            print(f"📊 Cache atualizado: {datetime.now().strftime('%H:%M:%S')}")
            
        except Exception as e:
            print(f"❌ Erro atualizando cache: {e}")
            
        time.sleep(cache_timeout)

# Iniciar thread de monitoramento
monitoring_thread = threading.Thread(target=update_monitoring_cache, daemon=True)
monitoring_thread.start()

# ============================================================================
# 🏠 ROTAS PRINCIPAIS
# ============================================================================

@app.route('/')
def home():
    """Status principal do sistema de monitoramento"""
    return jsonify({
        'status': 'success',
        'service': 'JGNEXT Monitoring System',
        'version': '2.0.0',
        'timestamp': datetime.utcnow().isoformat(),
        'monitoring_active': True,
        'cache_last_update': monitoring_cache.get('last_update', 'never'),
        'available_endpoints': {
            'system': [
                '/api/monitoring/system/health',
                '/api/monitoring/system/metrics',
                '/api/monitoring/system/performance'
            ],
            'agents': [
                '/api/monitoring/agents/status',
                '/api/monitoring/agents/performance',
                '/api/monitoring/agents/{id}/details'
            ],
            'clients': [
                '/api/monitoring/clients/overview',
                '/api/monitoring/clients/credits',
                '/api/monitoring/clients/{id}/usage'
            ],
            'financial': [
                '/api/monitoring/financial/overview',
                '/api/monitoring/financial/revenue',
                '/api/monitoring/financial/costs'
            ],
            'ai': [
                '/api/monitoring/ai/credits/overview',
                '/api/monitoring/ai/credits/usage',
                '/api/monitoring/ai/services/performance'
            ],
            'realtime': [
                '/api/monitoring/realtime/dashboard',
                '/api/monitoring/realtime/alerts'
            ]
        }
    })

# ============================================================================
# 🖥️ MONITORAMENTO DO SISTEMA
# ============================================================================

@app.route('/api/monitoring/system/health')
def system_health():
    """Saúde geral do sistema"""
    try:
        health_data = monitoring_cache.get('system_health', {})
        if not health_data:
            health_data = system_monitor.get_system_health()
        
        return jsonify({
            'status': 'success',
            'timestamp': datetime.utcnow().isoformat(),
            'data': health_data
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

@app.route('/api/monitoring/system/metrics')
def system_metrics():
    """Métricas detalhadas do sistema"""
    try:
        metrics_data = monitoring_cache.get('system_metrics', {})
        if not metrics_data:
            metrics = system_monitor.get_system_metrics()
            metrics_data = metrics.__dict__
        
        return jsonify({
            'status': 'success',
            'timestamp': datetime.utcnow().isoformat(),
            'data': metrics_data
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

@app.route('/api/monitoring/system/performance')
def system_performance():
    """Performance detalhada do sistema"""
    try:
        import psutil
        
        # Métricas avançadas de performance
        performance_data = {
            'cpu': {
                'percent': psutil.cpu_percent(interval=0.1),
                'count': psutil.cpu_count(),
                'freq': psutil.cpu_freq()._asdict() if psutil.cpu_freq() else {},
                'per_cpu': psutil.cpu_percent(interval=0.1, percpu=True)
            },
            'memory': {
                'virtual': psutil.virtual_memory()._asdict(),
                'swap': psutil.swap_memory()._asdict()
            },
            'disk': {
                'usage': psutil.disk_usage('C:' if os.name == 'nt' else '/')._asdict(),
                'io': psutil.disk_io_counters()._asdict() if psutil.disk_io_counters() else {}
            },
            'network': {
                'io': psutil.net_io_counters()._asdict(),
                'connections': len(psutil.net_connections())
            },
            'processes': {
                'count': len(psutil.pids()),
                'top_cpu': [p.info for p in psutil.process_iter(['pid', 'name', 'cpu_percent']) 
                           if p.info['cpu_percent'] and p.info['cpu_percent'] > 1.0][:10],
                'top_memory': [p.info for p in psutil.process_iter(['pid', 'name', 'memory_percent']) 
                              if p.info['memory_percent'] and p.info['memory_percent'] > 1.0][:10]
            }
        }
        
        return jsonify({
            'status': 'success',
            'timestamp': datetime.utcnow().isoformat(),
            'data': performance_data
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

# ============================================================================
# 🤖 MONITORAMENTO DOS AGENTES
# ============================================================================

@app.route('/api/monitoring/agents/status')
def agents_status():
    """Status de todos os agentes"""
    try:
        agents_data = monitoring_cache.get('agent_metrics', [])
        if not agents_data:
            agents = system_monitor.get_agent_metrics()
            agents_data = [a.__dict__ for a in agents]
        
        # Estatísticas resumidas
        total_agents = len(agents_data)
        active_agents = len([a for a in agents_data if a['status'] == 'ativo'])
        avg_performance = sum(a['performance_score'] for a in agents_data) / total_agents if total_agents > 0 else 0
        total_tasks = sum(a['tasks_completed'] for a in agents_data)
        
        return jsonify({
            'status': 'success',
            'timestamp': datetime.utcnow().isoformat(),
            'summary': {
                'total_agents': total_agents,
                'active_agents': active_agents,
                'inactive_agents': total_agents - active_agents,
                'average_performance': round(avg_performance, 2),
                'total_tasks_completed': total_tasks
            },
            'agents': agents_data
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

@app.route('/api/monitoring/agents/performance')
def agents_performance():
    """Performance detalhada dos agentes"""
    try:
        agents_data = monitoring_cache.get('agent_metrics', [])
        if not agents_data:
            agents = system_monitor.get_agent_metrics()
            agents_data = [a.__dict__ for a in agents]
        
        # Análise de performance
        performance_analysis = {
            'top_performers': sorted(agents_data, key=lambda x: x['performance_score'], reverse=True)[:3],
            'bottom_performers': sorted(agents_data, key=lambda x: x['performance_score'])[:3],
            'response_times': {
                'fastest': min(agents_data, key=lambda x: x['response_time_avg'])['response_time_avg'] if agents_data else 0,
                'slowest': max(agents_data, key=lambda x: x['response_time_avg'])['response_time_avg'] if agents_data else 0,
                'average': sum(a['response_time_avg'] for a in agents_data) / len(agents_data) if agents_data else 0
            },
            'resource_usage': {
                'total_cpu': sum(a['cpu_usage'] for a in agents_data),
                'total_memory': sum(a['memory_usage'] for a in agents_data),
                'average_cpu': sum(a['cpu_usage'] for a in agents_data) / len(agents_data) if agents_data else 0,
                'average_memory': sum(a['memory_usage'] for a in agents_data) / len(agents_data) if agents_data else 0
            }
        }
        
        return jsonify({
            'status': 'success',
            'timestamp': datetime.utcnow().isoformat(),
            'data': performance_analysis
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

@app.route('/api/monitoring/agents/<int:agent_id>/details')
def agent_details(agent_id):
    """Detalhes específicos de um agente"""
    try:
        agents_data = monitoring_cache.get('agent_metrics', [])
        if not agents_data:
            agents = system_monitor.get_agent_metrics()
            agents_data = [a.__dict__ for a in agents]
        
        # Encontrar agente específico
        agent = next((a for a in agents_data if a['agent_id'] == agent_id), None)
        
        if not agent:
            return jsonify({
                'status': 'error',
                'message': f'Agente {agent_id} não encontrado',
                'timestamp': datetime.utcnow().isoformat()
            }), 404
        
        # Métricas detalhadas do agente
        agent_details = {
            **agent,
            'health_status': 'healthy' if agent['performance_score'] > 80 else 'warning' if agent['performance_score'] > 60 else 'critical',
            'efficiency_rating': 'excellent' if agent['response_time_avg'] < 1.0 else 'good' if agent['response_time_avg'] < 2.0 else 'needs_improvement',
            'uptime_percentage': (agent['uptime_hours'] / 72.0) * 100 if agent['uptime_hours'] <= 72.0 else 100,
            'task_success_rate': (agent['tasks_completed'] / (agent['tasks_completed'] + agent['tasks_failed'])) * 100 if (agent['tasks_completed'] + agent['tasks_failed']) > 0 else 0
        }
        
        return jsonify({
            'status': 'success',
            'timestamp': datetime.utcnow().isoformat(),
            'data': agent_details
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

# ============================================================================
# 👥 MONITORAMENTO DOS CLIENTES
# ============================================================================

@app.route('/api/monitoring/clients/overview')
def clients_overview():
    """Visão geral dos clientes"""
    try:
        clients_data = monitoring_cache.get('client_metrics', [])
        if not clients_data:
            clients = system_monitor.get_client_metrics()
            clients_data = [c.__dict__ for c in clients]
        
        # Estatísticas dos clientes
        total_clients = len(clients_data)
        active_clients = len([c for c in clients_data if c['status'] == 'active'])
        total_revenue = sum(c['monthly_spend'] for c in clients_data)
        total_credits_allocated = sum(c['credits_total'] for c in clients_data)
        total_credits_used = sum(c['credits_used'] for c in clients_data)
        
        # Distribuição por planos
        plan_distribution = {}
        for client in clients_data:
            plan = client['plan_type']
            if plan not in plan_distribution:
                plan_distribution[plan] = 0
            plan_distribution[plan] += 1
        
        return jsonify({
            'status': 'success',
            'timestamp': datetime.utcnow().isoformat(),
            'summary': {
                'total_clients': total_clients,
                'active_clients': active_clients,
                'inactive_clients': total_clients - active_clients,
                'total_monthly_revenue': round(total_revenue, 2),
                'average_revenue_per_client': round(total_revenue / total_clients, 2) if total_clients > 0 else 0,
                'total_credits_allocated': total_credits_allocated,
                'total_credits_used': total_credits_used,
                'credits_utilization': round((total_credits_used / total_credits_allocated * 100), 2) if total_credits_allocated > 0 else 0
            },
            'plan_distribution': plan_distribution,
            'clients': clients_data
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

@app.route('/api/monitoring/clients/credits')
def clients_credits():
    """Análise detalhada de créditos dos clientes"""
    try:
        clients_data = monitoring_cache.get('client_metrics', [])
        if not clients_data:
            clients = system_monitor.get_client_metrics()
            clients_data = [c.__dict__ for c in clients]
        
        # Análise de créditos
        credits_analysis = {
            'high_usage_clients': [c for c in clients_data if (c['credits_used'] / c['credits_total']) > 0.8 if c['credits_total'] > 0],
            'low_usage_clients': [c for c in clients_data if (c['credits_used'] / c['credits_total']) < 0.2 if c['credits_total'] > 0],
            'credits_about_to_expire': [c for c in clients_data if c['credits_remaining'] < 1000],
            'top_consumers': sorted(clients_data, key=lambda x: x['credits_used'], reverse=True)[:5],
            'credits_distribution': {
                'total_allocated': sum(c['credits_total'] for c in clients_data),
                'total_used': sum(c['credits_used'] for c in clients_data),
                'total_remaining': sum(c['credits_remaining'] for c in clients_data)
            }
        }
        
        return jsonify({
            'status': 'success',
            'timestamp': datetime.utcnow().isoformat(),
            'data': credits_analysis
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

@app.route('/api/monitoring/clients/<client_id>/usage')
def client_usage(client_id):
    """Uso detalhado de um cliente específico"""
    try:
        clients_data = monitoring_cache.get('client_metrics', [])
        if not clients_data:
            clients = system_monitor.get_client_metrics()
            clients_data = [c.__dict__ for c in clients]
        
        # Encontrar cliente específico
        client = next((c for c in clients_data if c['client_id'] == client_id), None)
        
        if not client:
            return jsonify({
                'status': 'error',
                'message': f'Cliente {client_id} não encontrado',
                'timestamp': datetime.utcnow().isoformat()
            }), 404
        
        # Buscar dados de uso detalhados do banco
        try:
            with system_monitor.get_database_connection() as conn:
                cursor = conn.cursor()
                
                # Uso por serviço
                cursor.execute('''
                    SELECT service_type, SUM(credits_used), SUM(cost), COUNT(*)
                    FROM ai_usage 
                    WHERE client_id = ?
                    GROUP BY service_type
                ''', (client_id,))
                
                service_usage = []
                for row in cursor.fetchall():
                    service_usage.append({
                        'service': row[0],
                        'credits_used': row[1],
                        'cost': row[2],
                        'requests': row[3]
                    })
                
                # Uso diário (últimos 30 dias)
                cursor.execute('''
                    SELECT DATE(timestamp) as day, SUM(credits_used), SUM(cost)
                    FROM ai_usage 
                    WHERE client_id = ? AND timestamp >= datetime('now', '-30 days')
                    GROUP BY DATE(timestamp)
                    ORDER BY day
                ''', (client_id,))
                
                daily_usage = []
                for row in cursor.fetchall():
                    daily_usage.append({
                        'date': row[0],
                        'credits': row[1],
                        'cost': row[2]
                    })
                
        except Exception as e:
            service_usage = []
            daily_usage = []
        
        client_details = {
            **client,
            'usage_percentage': (client['credits_used'] / client['credits_total'] * 100) if client['credits_total'] > 0 else 0,
            'service_usage': service_usage,
            'daily_usage': daily_usage,
            'status_health': 'healthy' if client['status'] == 'active' else 'inactive'
        }
        
        return jsonify({
            'status': 'success',
            'timestamp': datetime.utcnow().isoformat(),
            'data': client_details
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

# ============================================================================
# 💰 MONITORAMENTO FINANCEIRO
# ============================================================================

@app.route('/api/monitoring/financial/overview')
def financial_overview():
    """Visão geral financeira"""
    try:
        financial_data = monitoring_cache.get('financial_metrics', {})
        if not financial_data:
            financial = system_monitor.get_financial_metrics()
            financial_data = financial.__dict__
        
        return jsonify({
            'status': 'success',
            'timestamp': datetime.utcnow().isoformat(),
            'data': financial_data
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

@app.route('/api/monitoring/financial/revenue')
def financial_revenue():
    """Análise detalhada de receita"""
    try:
        financial_data = monitoring_cache.get('financial_metrics', {})
        if not financial_data:
            financial = system_monitor.get_financial_metrics()
            financial_data = financial.__dict__
        
        # Análise de receita
        revenue_analysis = {
            'current_metrics': {
                'arr': financial_data.get('arr', 0),
                'mrr': financial_data.get('mrr', 0),
                'daily_revenue': financial_data.get('revenue_daily', 0),
                'growth_rate': financial_data.get('growth_rate', 0)
            },
            'projections': {
                'next_month_projection': financial_data.get('mrr', 0) * (1 + financial_data.get('growth_rate', 0) / 100),
                'next_quarter_projection': financial_data.get('mrr', 0) * 3 * (1 + financial_data.get('growth_rate', 0) / 100),
                'year_end_projection': financial_data.get('arr', 0) * (1 + financial_data.get('growth_rate', 0) / 100)
            },
            'health_indicators': {
                'profit_margin_status': 'excellent' if financial_data.get('profit_margin', 0) > 50 else 'good' if financial_data.get('profit_margin', 0) > 30 else 'needs_improvement',
                'growth_status': 'excellent' if financial_data.get('growth_rate', 0) > 20 else 'good' if financial_data.get('growth_rate', 0) > 10 else 'slow',
                'churn_status': 'excellent' if financial_data.get('churn_rate', 0) < 5 else 'acceptable' if financial_data.get('churn_rate', 0) < 10 else 'high'
            }
        }
        
        return jsonify({
            'status': 'success',
            'timestamp': datetime.utcnow().isoformat(),
            'data': revenue_analysis
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

@app.route('/api/monitoring/financial/costs')
def financial_costs():
    """Análise detalhada de custos"""
    try:
        financial_data = monitoring_cache.get('financial_metrics', {})
        if not financial_data:
            financial = system_monitor.get_financial_metrics()
            financial_data = financial.__dict__
        
        ai_credits_data = monitoring_cache.get('ai_credits_metrics', {})
        if not ai_credits_data:
            ai_credits = system_monitor.get_ai_credits_metrics()
            ai_credits_data = ai_credits.__dict__
        
        # Análise de custos
        costs_analysis = {
            'breakdown': {
                'ai_costs': financial_data.get('costs_ai', 0),
                'infrastructure_costs': financial_data.get('costs_infrastructure', 0),
                'total_costs': financial_data.get('costs_ai', 0) + financial_data.get('costs_infrastructure', 0)
            },
            'ai_costs_by_service': ai_credits_data.get('cost_per_service', {}),
            'cost_efficiency': {
                'revenue_to_cost_ratio': financial_data.get('revenue_monthly', 0) / (financial_data.get('costs_ai', 0) + financial_data.get('costs_infrastructure', 0)) if (financial_data.get('costs_ai', 0) + financial_data.get('costs_infrastructure', 0)) > 0 else 0,
                'ai_cost_percentage': (financial_data.get('costs_ai', 0) / financial_data.get('revenue_monthly', 0) * 100) if financial_data.get('revenue_monthly', 0) > 0 else 0,
                'infrastructure_cost_percentage': (financial_data.get('costs_infrastructure', 0) / financial_data.get('revenue_monthly', 0) * 100) if financial_data.get('revenue_monthly', 0) > 0 else 0
            },
            'optimization_opportunities': []
        }
        
        # Identificar oportunidades de otimização
        if costs_analysis['cost_efficiency']['ai_cost_percentage'] > 30:
            costs_analysis['optimization_opportunities'].append("Custos de IA muito altos - considerar otimização")
        
        if costs_analysis['cost_efficiency']['infrastructure_cost_percentage'] > 20:
            costs_analysis['optimization_opportunities'].append("Custos de infraestrutura elevados - revisar recursos")
        
        return jsonify({
            'status': 'success',
            'timestamp': datetime.utcnow().isoformat(),
            'data': costs_analysis
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

# ============================================================================
# 🤖 MONITORAMENTO DE IA E CRÉDITOS
# ============================================================================

@app.route('/api/monitoring/ai/credits/overview')
def ai_credits_overview():
    """Visão geral dos créditos de IA"""
    try:
        ai_credits_data = monitoring_cache.get('ai_credits_metrics', {})
        if not ai_credits_data:
            ai_credits = system_monitor.get_ai_credits_metrics()
            ai_credits_data = ai_credits.__dict__
        
        return jsonify({
            'status': 'success',
            'timestamp': datetime.utcnow().isoformat(),
            'data': ai_credits_data
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

@app.route('/api/monitoring/ai/credits/usage')
def ai_credits_usage():
    """Análise detalhada do uso de créditos de IA"""
    try:
        ai_credits_data = monitoring_cache.get('ai_credits_metrics', {})
        if not ai_credits_data:
            ai_credits = system_monitor.get_ai_credits_metrics()
            ai_credits_data = ai_credits.__dict__
        
        # Análise de uso
        usage_analysis = {
            'utilization_rate': (ai_credits_data.get('total_credits_used', 0) / ai_credits_data.get('total_credits_available', 1)) * 100,
            'service_efficiency': {},
            'client_distribution': ai_credits_data.get('usage_by_client', {}),
            'trending': {
                'daily_trend': ai_credits_data.get('daily_consumption', []),
                'monthly_trend': ai_credits_data.get('monthly_trend', [])
            },
            'recommendations': []
        }
        
        # Calcular eficiência por serviço
        for service, credits in ai_credits_data.get('credits_per_service', {}).items():
            cost = ai_credits_data.get('cost_per_service', {}).get(service, 0)
            if credits > 0:
                usage_analysis['service_efficiency'][service] = {
                    'credits_used': credits,
                    'cost': cost,
                    'cost_per_credit': cost / credits if credits > 0 else 0
                }
        
        # Gerar recomendações
        if usage_analysis['utilization_rate'] > 90:
            usage_analysis['recommendations'].append("Considerar aumentar pool de créditos")
        
        if usage_analysis['utilization_rate'] < 50:
            usage_analysis['recommendations'].append("Pool de créditos subutilizado - revisar alocação")
        
        return jsonify({
            'status': 'success',
            'timestamp': datetime.utcnow().isoformat(),
            'data': usage_analysis
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

@app.route('/api/monitoring/ai/services/performance')
def ai_services_performance():
    """Performance dos serviços de IA"""
    try:
        # Simular métricas de performance dos serviços
        services_performance = {
            'openai': {
                'status': 'operational',
                'response_time_avg': 0.8,
                'success_rate': 99.2,
                'requests_today': 1247,
                'cost_today': 89.45,
                'health_score': 98
            },
            'claude': {
                'status': 'operational',
                'response_time_avg': 1.2,
                'success_rate': 97.8,
                'requests_today': 892,
                'cost_today': 67.32,
                'health_score': 95
            },
            'groq': {
                'status': 'operational',
                'response_time_avg': 0.3,
                'success_rate': 99.8,
                'requests_today': 2105,
                'cost_today': 21.05,
                'health_score': 99
            }
        }
        
        # Métricas agregadas
        total_requests = sum(service['requests_today'] for service in services_performance.values())
        total_cost = sum(service['cost_today'] for service in services_performance.values())
        avg_response_time = sum(service['response_time_avg'] for service in services_performance.values()) / len(services_performance)
        avg_success_rate = sum(service['success_rate'] for service in services_performance.values()) / len(services_performance)
        
        return jsonify({
            'status': 'success',
            'timestamp': datetime.utcnow().isoformat(),
            'summary': {
                'total_requests_today': total_requests,
                'total_cost_today': round(total_cost, 2),
                'average_response_time': round(avg_response_time, 2),
                'average_success_rate': round(avg_success_rate, 2)
            },
            'services': services_performance
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

# ============================================================================
# ⚡ MONITORAMENTO EM TEMPO REAL
# ============================================================================

@app.route('/api/monitoring/realtime/dashboard')
def realtime_dashboard():
    """Dashboard em tempo real - TODOS os dados"""
    try:
        # Retornar TODOS os dados do cache
        dashboard_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'system_health': monitoring_cache.get('system_health', {}),
            'system_metrics': monitoring_cache.get('system_metrics', {}),
            'agents': {
                'metrics': monitoring_cache.get('agent_metrics', []),
                'summary': {
                    'total': len(monitoring_cache.get('agent_metrics', [])),
                    'active': len([a for a in monitoring_cache.get('agent_metrics', []) if a.get('status') == 'ativo']),
                    'average_performance': sum(a.get('performance_score', 0) for a in monitoring_cache.get('agent_metrics', [])) / len(monitoring_cache.get('agent_metrics', [])) if monitoring_cache.get('agent_metrics', []) else 0
                }
            },
            'clients': {
                'metrics': monitoring_cache.get('client_metrics', []),
                'summary': {
                    'total': len(monitoring_cache.get('client_metrics', [])),
                    'active': len([c for c in monitoring_cache.get('client_metrics', []) if c.get('status') == 'active']),
                    'total_credits': sum(c.get('credits_total', 0) for c in monitoring_cache.get('client_metrics', [])),
                    'used_credits': sum(c.get('credits_used', 0) for c in monitoring_cache.get('client_metrics', []))
                }
            },
            'financial': monitoring_cache.get('financial_metrics', {}),
            'ai_credits': monitoring_cache.get('ai_credits_metrics', {}),
            'cache_info': {
                'last_update': monitoring_cache.get('last_update', 'never'),
                'cache_age_seconds': (datetime.utcnow() - datetime.fromisoformat(monitoring_cache.get('last_update', datetime.utcnow().isoformat()).replace('Z', '+00:00'))).total_seconds() if monitoring_cache.get('last_update') else 0
            }
        }
        
        return jsonify({
            'status': 'success',
            'data': dashboard_data
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

@app.route('/api/monitoring/realtime/alerts')
def realtime_alerts():
    """Alertas em tempo real"""
    try:
        alerts = []
        
        # Verificar alertas do sistema
        system_health = monitoring_cache.get('system_health', {})
        if system_health.get('warnings'):
            for warning in system_health['warnings']:
                alerts.append({
                    'id': f"system_{hash(warning)}",
                    'type': 'system',
                    'level': 'warning',
                    'message': warning,
                    'timestamp': datetime.utcnow().isoformat(),
                    'component': 'system'
                })
        
        # Verificar alertas dos agentes
        agents = monitoring_cache.get('agent_metrics', [])
        for agent in agents:
            if agent.get('status') != 'ativo':
                alerts.append({
                    'id': f"agent_{agent.get('agent_id')}_status",
                    'type': 'agent',
                    'level': 'critical',
                    'message': f"Agente {agent.get('name')} está inativo",
                    'timestamp': datetime.utcnow().isoformat(),
                    'component': f"agent_{agent.get('agent_id')}"
                })
            
            if agent.get('performance_score', 0) < 70:
                alerts.append({
                    'id': f"agent_{agent.get('agent_id')}_performance",
                    'type': 'agent',
                    'level': 'warning',
                    'message': f"Performance baixa do agente {agent.get('name')}: {agent.get('performance_score')}%",
                    'timestamp': datetime.utcnow().isoformat(),
                    'component': f"agent_{agent.get('agent_id')}"
                })
        
        # Verificar alertas de créditos
        ai_credits = monitoring_cache.get('ai_credits_metrics', {})
        utilization = (ai_credits.get('total_credits_used', 0) / ai_credits.get('total_credits_available', 1)) * 100
        if utilization > 90:
            alerts.append({
                'id': 'credits_high_usage',
                'type': 'credits',
                'level': 'critical',
                'message': f"Uso de créditos muito alto: {utilization:.1f}%",
                'timestamp': datetime.utcnow().isoformat(),
                'component': 'ai_credits'
            })
        
        return jsonify({
            'status': 'success',
            'timestamp': datetime.utcnow().isoformat(),
            'alerts': alerts,
            'alert_counts': {
                'critical': len([a for a in alerts if a['level'] == 'critical']),
                'warning': len([a for a in alerts if a['level'] == 'warning']),
                'info': len([a for a in alerts if a['level'] == 'info'])
            }
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

# ============================================================================
# 🔧 UTILITÁRIOS E TESTES
# ============================================================================

@app.route('/api/monitoring/test/populate-data')
def populate_test_data():
    """Popular banco com dados de teste"""
    try:
        with system_monitor.get_database_connection() as conn:
            cursor = conn.cursor()
            
            # Criar agentes de teste
            agents = [
                ('Gabriel Silva', 'integrador', 'ativo', 1247, 12, 0.8, 15.2, 23.1, 72.5, 95.5),
                ('Humberto Silva', 'financeiro', 'ativo', 892, 8, 1.2, 12.8, 19.4, 72.5, 88.2),
                ('Luna Salles', 'planejadora', 'ativo', 1105, 15, 0.9, 18.1, 25.7, 72.5, 92.1),
                ('Iris Mendel', 'marketing', 'ativo', 956, 11, 1.1, 14.5, 21.3, 72.5, 89.7),
                ('Diego Martins', 'executor', 'ativo', 1389, 9, 0.7, 16.8, 28.2, 72.5, 91.3),
                ('Valen Torres', 'seguranca', 'ativo', 743, 6, 1.0, 13.2, 20.1, 72.5, 93.8)
            ]
            
            for agent in agents:
                cursor.execute('''
                    INSERT OR REPLACE INTO ai_agents 
                    (name, type, status, tasks_completed, tasks_failed, response_time_avg, 
                     cpu_usage, memory_usage, uptime_hours, performance_score)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', agent)
            
            # Criar clientes de teste
            clients = [
                ('client_001', 'Empresa Alpha', 'alpha@empresa.com', 'premium', 'active', 100000, 45230, 1250, 2847.50),
                ('client_002', 'Tech Beta', 'tech@beta.com', 'standard', 'active', 50000, 28940, 890, 1450.75),
                ('client_003', 'StartupGamma', 'startup@gamma.com', 'basic', 'active', 10000, 7820, 320, 245.80)
            ]
            
            for client in clients:
                cursor.execute('''
                    INSERT OR REPLACE INTO clients 
                    (id, name, email, plan_type, status, credits_total, credits_used, api_calls_today, monthly_spend)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', client)
            
            # Criar dados de uso de IA
            ai_usage = [
                ('client_001', 'openai', 25000, 1500.00),
                ('client_001', 'claude', 15000, 950.50),
                ('client_001', 'groq', 5230, 397.00),
                ('client_002', 'openai', 18000, 1100.00),
                ('client_002', 'claude', 8940, 580.25),
                ('client_002', 'groq', 2000, 150.50),
                ('client_003', 'openai', 5000, 320.00),
                ('client_003', 'claude', 2320, 156.80),
                ('client_003', 'groq', 500, 45.00)
            ]
            
            for usage in ai_usage:
                cursor.execute('''
                    INSERT INTO ai_usage (client_id, service_type, credits_used, cost)
                    VALUES (?, ?, ?, ?)
                ''', usage)
            
            conn.commit()
        
        return jsonify({
            'status': 'success',
            'message': 'Dados de teste criados com sucesso',
            'timestamp': datetime.utcnow().isoformat(),
            'data_created': {
                'agents': len(agents),
                'clients': len(clients),
                'ai_usage_records': len(ai_usage)
            }
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

if __name__ == '__main__':
    print("🔍 JGNEXT Monitoring System")
    print("=" * 50)
    print("📊 Dashboard completo: http://localhost:5001/")
    print("⚡ Tempo real: http://localhost:5001/api/monitoring/realtime/dashboard")
    print("🖥️ Sistema: http://localhost:5001/api/monitoring/system/health")
    print("🤖 Agentes: http://localhost:5001/api/monitoring/agents/status")
    print("👥 Clientes: http://localhost:5001/api/monitoring/clients/overview")
    print("💰 Financeiro: http://localhost:5001/api/monitoring/financial/overview")
    print("🧠 IA/Créditos: http://localhost:5001/api/monitoring/ai/credits/overview")
    print("🚨 Alertas: http://localhost:5001/api/monitoring/realtime/alerts")
    print("=" * 50)
    
    app.run(host='0.0.0.0', port=5001, debug=True)
