from flask import Blueprint, request, jsonify
from models.ia_tool import IATool
from extensions import db

ia_tool_bp = Blueprint('ia_tool', __name__, url_prefix='/api')

@ia_tool_bp.route('/ia-tools', methods=['POST'])
def create_tool():
    data = request.json
    tool = IATool(
        name=data.get('name'),
        description=data.get('description'),
        endpoint=data.get('endpoint'),
        enabled=data.get('enabled', True)
    )
    db.session.add(tool)
    db.session.commit()
    return jsonify({'id': tool.id, 'name': tool.name})

@ia_tool_bp.route('/ia-tools', methods=['GET'])
def list_tools():
    tools = IATool.query.all()
    return jsonify([
        {
            'id': t.id,
            'name': t.name,
            'description': t.description,
            'endpoint': t.endpoint,
            'enabled': t.enabled
        } for t in tools
    ])