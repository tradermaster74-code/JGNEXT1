from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from models.user import User
from services.ia_service import ask_openai_agent, ask_claude_agent

agents_bp = Blueprint('agents', __name__, url_prefix='/api')

@agents_bp.route('/agents', methods=['GET'])
@jwt_required()
def listar_agentes():
    agentes = User.query.all()
    return jsonify([{
        "id": a.id,
        "name": a.name,
        "role": a.role,
        "email": a.email
    } for a in agentes])

@agents_bp.route('/agent/<int:agent_id>/ask', methods=['POST'])
@jwt_required()
def perguntar_agente(agent_id):
    data = request.json
    pergunta = data.get('question')
    ia_type = data.get('ia_type', 'openai')  # 'openai' ou 'claude'
    agent = User.query.get(agent_id)
    if not agent:
        return jsonify({"error": "Agente não encontrado"}), 404

    if ia_type == 'claude':
        resposta = ask_claude_agent(pergunta, agent_name=agent.name)
    else:
        resposta = ask_openai_agent(pergunta, agent_name=agent.name)

    return jsonify({
        "agent": agent.name,
        "role": agent.role,
        "response": resposta
    })