# --- LISTAR AGENTES CADASTRADOS ---
from models.agent import AIAgent

from flask import Blueprint, jsonify
installation_bp = Blueprint('installation', __name__, url_prefix='/api/installation')

@installation_bp.route('/agents', methods=['GET'])
def list_agents():
    agents = AIAgent.query.all()
    result = []
    for agent in agents:
        result.append({
            'id': agent.id,
            'name': agent.name,
            'email': agent.email,
            'role': getattr(agent, 'role', None)
        })
    return jsonify(result), 200

from flask import Blueprint, request, jsonify
from extensions import db
from models.proposal import Installation
from models.user import User
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from utils.email_utils import send_agent_email

installation_bp = Blueprint('installation', __name__)

@installation_bp.route('/installations/<int:installation_id>/send_link', methods=['POST'])
@jwt_required()
def send_install_link(installation_id):
    installation = Installation.query.get_or_404(installation_id)
    user_id = get_jwt_identity()
    if installation.user_id != user_id:
        return jsonify({'error': 'Unauthorized'}), 403
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'Usuário não encontrado'}), 404
    subject = 'Link de Instalação do Sistema JGNEXT'
    body = f"Olá,\n\nSegue o link para instalação do seu sistema: <a href='{installation.install_link}'>{installation.install_link}</a>\n\nEquipe JGNEXT"
    try:
        send_agent_email(None, user.email, subject, body)
        return jsonify({'message': f'Link enviado para {user.email} com sucesso!'}), 200
    except Exception as e:
        return jsonify({'error': f'Falha ao enviar e-mail: {str(e)}'}), 500

@installation_bp.route('/installations/<int:installation_id>/register', methods=['POST'])
def register_installation(installation_id):
    installation = Installation.query.get_or_404(installation_id)
    installation.status = 'completed'
    installation.installed_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'message': 'Instalação registrada com sucesso'})

@installation_bp.route('/installations/<int:installation_id>/status', methods=['GET'])
def get_installation_status(installation_id):
    installation = Installation.query.get_or_404(installation_id)
    return jsonify({
        'id': installation.id,
        'status': installation.status,
        'devices': installation.devices,
        'installed_at': installation.installed_at.isoformat() if installation.installed_at else None,
        'install_link': installation.install_link
    })
