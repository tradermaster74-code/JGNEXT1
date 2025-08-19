from flask import Blueprint, request, jsonify
from extensions import db
from models.proposal import Proposal
from models.proposal import Installation
from models.agent import AIAgent
from models.user import User
from flask_jwt_extended import jwt_required, get_jwt_identity
import json

proposal_bp = Blueprint('proposal', __name__)

@proposal_bp.route('/proposals', methods=['POST'])
@jwt_required()
def create_proposal():
    data = request.json
    user_id = get_jwt_identity()
    requirements = json.dumps(data.get('requirements', {}))
    integrations = json.dumps(data.get('integrations', []))
    estimated_price = data.get('estimated_price', 0)
    agent_id = data.get('agent_id')
    proposal = Proposal(user_id=user_id, requirements=requirements, integrations=integrations, estimated_price=estimated_price, agent_id=agent_id)
    db.session.add(proposal)
    db.session.commit()
    return jsonify({'message': 'Proposal created', 'proposal_id': proposal.id}), 201

@proposal_bp.route('/proposals', methods=['GET'])
@jwt_required()
def list_proposals():
    user_id = get_jwt_identity()
    proposals = Proposal.query.filter_by(user_id=user_id).all()
    return jsonify([{
        'id': p.id,
        'requirements': json.loads(p.requirements),
        'integrations': json.loads(p.integrations),
        'estimated_price': p.estimated_price,
        'status': p.status,
        'created_at': p.created_at.isoformat()
    } for p in proposals])

@proposal_bp.route('/proposals/<int:proposal_id>/approve', methods=['POST'])
@jwt_required()
def approve_proposal(proposal_id):
    proposal = Proposal.query.get_or_404(proposal_id)
    proposal.status = 'approved'
    db.session.commit()
    return jsonify({'message': 'Proposal approved'})

@proposal_bp.route('/installations', methods=['POST'])
@jwt_required()
def create_installation():
    data = request.json
    user_id = get_jwt_identity()
    proposal_id = data.get('proposal_id')
    agent_id = data.get('agent_id')
    devices = data.get('devices', 1)
    install_link = data.get('install_link', '')
    installation = Installation(proposal_id=proposal_id, user_id=user_id, agent_id=agent_id, devices=devices, install_link=install_link)
    db.session.add(installation)
    db.session.commit()
    return jsonify({'message': 'Installation created', 'installation_id': installation.id}), 201

@proposal_bp.route('/installations', methods=['GET'])
@jwt_required()
def list_installations():
    user_id = get_jwt_identity()
    installations = Installation.query.filter_by(user_id=user_id).all()
    return jsonify([{
        'id': i.id,
        'proposal_id': i.proposal_id,
        'status': i.status,
        'devices': i.devices,
        'install_link': i.install_link,
        'created_at': i.created_at.isoformat()
    } for i in installations])
