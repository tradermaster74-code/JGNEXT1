from flask import Blueprint, request, jsonify
from extensions import db
from models.agent import AgentActivity

variables_bp = Blueprint('variables', __name__, url_prefix='/api/variables')

# Variáveis globais (em produção, use banco ou cache)
global_vars = {}

@variables_bp.route('/global', methods=['GET', 'POST'])
def global_variables():
    if request.method == 'POST':
        data = request.json
        global_vars.update(data)
        return jsonify({'msg': 'Variáveis globais atualizadas', 'vars': global_vars})
    return jsonify(global_vars)

@variables_bp.route('/client/<tenant_id>', methods=['GET', 'POST'])
def client_variables(tenant_id):
    if not hasattr(client_variables, 'vars'):
        client_variables.vars = {}
    if tenant_id not in client_variables.vars:
        client_variables.vars[tenant_id] = {}
    if request.method == 'POST':
        data = request.json
        client_variables.vars[tenant_id].update(data)
        return jsonify({'msg': f'Variáveis do cliente {tenant_id} atualizadas', 'vars': client_variables.vars[tenant_id]})
    return jsonify(client_variables.vars[tenant_id])

@variables_bp.route('/agent/<int:agent_id>/logs', methods=['GET'])
def agent_logs(agent_id):
    logs = AgentActivity.query.filter_by(agent_id=agent_id).order_by(AgentActivity.timestamp.desc()).limit(100).all()
    return jsonify([l.to_dict() for l in logs])
