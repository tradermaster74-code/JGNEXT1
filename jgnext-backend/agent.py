from flask import Blueprint, jsonify, request
from models.agent import AIAgent, AgentActivity, SystemMetrics
from extensions import db

agent_bp = Blueprint('agent', __name__, url_prefix='/api')

@agent_bp.route('/agents', methods=['GET'])
def list_agents():
    agents = AIAgent.query.all()
    return jsonify([a.to_dict() for a in agents])

@agent_bp.route('/agents', methods=['POST'])
def create_agent():
    data = request.json
    agent = AIAgent(
        name=data.get('name'),
        type=data.get('type'),
        status=data.get('status', 'ativo'),
        performance=data.get('performance', 0.0),
        tasks_processed=data.get('tasks_processed', 0),
        cpu_usage=data.get('cpu_usage', 0.0),
        memory_usage=data.get('memory_usage', 0.0),
        uptime_hours=data.get('uptime_hours', 0.0),
    )
    agent.set_config_params(data.get('config_params', {}))
    db.session.add(agent)
    db.session.commit()
    return jsonify(agent.to_dict()), 201

@agent_bp.route('/agents/<int:agent_id>/activities', methods=['GET'])
def list_agent_activities(agent_id):
    activities = AgentActivity.query.filter_by(agent_id=agent_id).all()
    return jsonify([a.to_dict() for a in activities])

@agent_bp.route('/system-metrics', methods=['GET'])
def list_system_metrics():
    metrics = SystemMetrics.query.all()
    return jsonify([m.to_dict() for m in metrics])