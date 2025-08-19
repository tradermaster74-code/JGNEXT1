from flask import Blueprint, jsonify
from models import db
from models.plan import Plan
from models.agent import AIAgent
from models.user import User
import psutil
import datetime

bp = Blueprint('dashboard_modular', __name__)

# Métricas de agentes
@bp.route('/api/dashboard/agents', methods=['GET'])
def dashboard_agents():
    total = db.session.query(AIAgent).count()
    online = db.session.query(AIAgent).filter_by(status='ativo').count()
    by_type = db.session.query(AIAgent.type, db.func.count(AIAgent.id)).group_by(AIAgent.type).all()
    return jsonify({
        'total': total,
        'online': online,
        'by_type': [{ 'type': t, 'count': c } for t, c in by_type]
    })

# Métricas de clientes
@bp.route('/api/dashboard/clients', methods=['GET'])
def dashboard_clients():
    total = db.session.query(User).count()
    now = datetime.datetime.utcnow()
    first_day = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    new_this_month = db.session.query(User).filter(User.created_at >= first_day).count()
    return jsonify({
        'total': total,
        'new_this_month': new_this_month
    })

# Métricas de planos
@bp.route('/api/dashboard/plans', methods=['GET'])
def dashboard_plans():
    total = db.session.query(Plan).count()
    plans = Plan.query.all()
    plans_list = [{ 'name': p.name, 'value': p.value, 'created_at': p.created_at.isoformat() } for p in plans]
    return jsonify({
        'total': total,
        'plans': plans_list
    })

# Saúde do sistema/VPS
@bp.route('/api/dashboard/system', methods=['GET'])
def dashboard_system():
    cpu = psutil.cpu_percent()
    ram = psutil.virtual_memory().percent
    disk = psutil.disk_usage('/').percent
    return jsonify({
        'cpu_percent': cpu,
        'ram_percent': ram,
        'disk_percent': disk
    })

# Saúde financeira
@bp.route('/api/dashboard/finance', methods=['GET'])
def dashboard_finance():
    receita_total = 0.0
    receita_reservada = 0.0
    receita_tokens = 0.0
    plans = Plan.query.all()
    for plan in plans:
        receita_total += plan.value
        receita_reservada += plan.value * 0.35
        receita_tokens += plan.value * 0.31
    tokens_por_plano = { 'plano_basico': 50000 }
    return jsonify({
        'receita_total': receita_total,
        'receita_reservada': receita_reservada,
        'receita_tokens': receita_tokens,
        'tokens_por_plano': tokens_por_plano
    })

# Sessões ativas (placeholder)
@bp.route('/api/dashboard/sessions', methods=['GET'])
def dashboard_sessions():
    active_sessions = 0
    return jsonify({ 'active_sessions': active_sessions })

# Tickets, alertas, logs, auditoria (placeholders)
@bp.route('/api/dashboard/tickets', methods=['GET'])
def dashboard_tickets():
    return jsonify({ 'open': 0, 'closed': 0 })

@bp.route('/api/dashboard/alerts', methods=['GET'])
def dashboard_alerts():
    return jsonify({ 'active': 0 })

@bp.route('/api/dashboard/logs', methods=['GET'])
def dashboard_logs():
    return jsonify({ 'count': 0 })

@bp.route('/api/dashboard/audit', methods=['GET'])
def dashboard_audit():
    return jsonify({ 'count': 0 })
