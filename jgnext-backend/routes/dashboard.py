from flask import Blueprint, jsonify
from models import db
from models.plan import Plan
from models.agent import AIAgent
from models.user import User
import psutil
import os
import datetime

bp = Blueprint('dashboard', __name__)

@bp.route('/api/dashboard/metrics', methods=['GET'])
def get_dashboard_metrics():
    # Métricas de agentes
    total_agents = db.session.query(AIAgent).count()
    online_agents = db.session.query(AIAgent).filter_by(status='ativo').count()
    # Métricas de clientes
    total_clients = db.session.query(User).count()
    # Novos clientes no mês
    now = datetime.datetime.utcnow()
    first_day = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    new_clients = db.session.query(User).filter(User.created_at >= first_day).count()
    # Métricas de planos
    total_plans = db.session.query(Plan).count()
    # Sessões ativas (placeholder, depende de implementação de sessão)
    active_sessions = 0
    # Saúde do sistema/VPS
    cpu = psutil.cpu_percent()
    ram = psutil.virtual_memory().percent
    disk = psutil.disk_usage('/').percent
    # Saúde financeira
    receita_total = 0.0
    receita_reservada = 0.0
    receita_tokens = 0.0
    plans = Plan.query.all()
    for plan in plans:
        receita_total += plan.value
        receita_reservada += plan.value * 0.35
        receita_tokens += plan.value * 0.31
    # Exemplo de tokens por plano básico
    tokens_por_plano = { 'plano_basico': 50000 }
    # Placeholder para logs, auditoria, integrações, tickets, alertas
    logs_count = 0
    auditoria_count = 0
    integracoes_ativas = 0
    tickets_abertos = 0
    tickets_fechados = 0
    alertas_ativos = 0
    return jsonify({
        'total_agents': total_agents,
        'online_agents': online_agents,
        'total_clients': total_clients,
        'new_clients_this_month': new_clients,
        'total_plans': total_plans,
        'active_sessions': active_sessions,
        'cpu_percent': cpu,
        'ram_percent': ram,
        'disk_percent': disk,
        'receita_total': receita_total,
        'receita_reservada': receita_reservada,
        'receita_tokens': receita_tokens,
        'tokens_por_plano': tokens_por_plano,
        'logs_count': logs_count,
        'auditoria_count': auditoria_count,
        'integracoes_ativas': integracoes_ativas,
        'tickets_abertos': tickets_abertos,
        'tickets_fechados': tickets_fechados,
        'alertas_ativos': alertas_ativos
    })

# Endpoint para logs e auditoria pode ser criado em seguida
