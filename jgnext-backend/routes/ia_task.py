from flask import Blueprint, request, jsonify
from models.ia_task import IATask
from models.ia_tool import IATool
from extensions import db
import requests

ia_task_bp = Blueprint('ia_task', __name__, url_prefix='/api')

@ia_task_bp.route('/ia-tasks', methods=['POST'])
def create_task():
    data = request.json
    tool_ids = data.get('tool_ids', [])
    tools = IATool.query.filter(IATool.id.in_(tool_ids)).all() if tool_ids else []
    task = IATask(
        name=data.get('name'),
        description=data.get('description'),
        status='pending',
        tools=tools
    )
    db.session.add(task)
    db.session.commit()
    return jsonify({'id': task.id, 'status': task.status})

@ia_task_bp.route('/ia-tasks', methods=['GET'])
def list_tasks():
    tasks = IATask.query.all()
    return jsonify([
        {
            'id': t.id,
            'name': t.name,
            'description': t.description,
            'status': t.status,
            'created_at': t.created_at,
            'updated_at': t.updated_at,
            'result': t.result,
            'tools': [{'id': tool.id, 'name': tool.name} for tool in t.tools]
        } for t in tasks
    ])

@ia_task_bp.route('/ia-tasks/<int:task_id>/run', methods=['POST'])
def run_task(task_id):
    task = IATask.query.get_or_404(task_id)
    results = []
    for tool in task.tools:
        try:
            payload = {
                "task_id": task.id,
                "task_name": task.name,
                "task_description": task.description
            }
            resp = requests.post(tool.endpoint, json=payload, timeout=20)
            results.append({
                "tool": tool.name,
                "endpoint": tool.endpoint,
                "response": resp.json()
            })
        except Exception as e:
            results.append({
                "tool": tool.name,
                "endpoint": tool.endpoint,
                "error": str(e)
            })
    task.status = 'done'
    task.result = str(results)
    db.session.commit()
    return jsonify({
        'id': task.id,
        'status': task.status,
        'result': results,
        'tools': [{'id': tool.id, 'name': tool.name} for tool in task.tools]
    })