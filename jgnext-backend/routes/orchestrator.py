"""
API de Orquestração Multi-Agente
Endpoints para coordenação de agentes como no MGX.dev
"""
from flask import Blueprint, request, jsonify
from services.agent_orchestrator import AgentOrchestrator
from models.agent_orchestrator import WorkflowTask, AgentCollaboration, TaskPriority
from models.agent import AIAgent
from extensions import db
import json

orchestrator_bp = Blueprint('orchestrator', __name__, url_prefix='/api/orchestrator')
orchestrator = AgentOrchestrator()

@orchestrator_bp.route('/projects', methods=['POST'])
def create_project():
    """
    Cria um novo projeto com workflow multi-agente
    Exemplo de uso como MGX.dev: "Crie um e-commerce de roupas"
    """
    data = request.json
    
    project_type = data.get('type', 'website')  # website, ecommerce, dashboard, app
    requirements = data.get('requirements', {})
    description = data.get('description', '')
    
    # Validação
    if not description:
        return jsonify({'error': 'Descrição do projeto é obrigatória'}), 400
    
    # Adiciona descrição aos requisitos
    requirements['description'] = description
    requirements['user_request'] = data.get('user_request', description)
    
    try:
        project_id = orchestrator.create_project_workflow(project_type, requirements)
        
        return jsonify({
            'success': True,
            'project_id': project_id,
            'message': f'Projeto {project_type} criado com sucesso',
            'status': 'iniciado'
        }), 201
        
    except Exception as e:
        return jsonify({'error': f'Erro ao criar projeto: {str(e)}'}), 500

@orchestrator_bp.route('/projects/<project_id>/status', methods=['GET'])
def get_project_status(project_id):
    """Retorna status detalhado do projeto"""
    try:
        status = orchestrator.get_project_status(project_id)
        return jsonify(status)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@orchestrator_bp.route('/projects/<project_id>/tasks', methods=['GET'])
def get_project_tasks(project_id):
    """Lista todas as tarefas de um projeto"""
    tasks = WorkflowTask.query.filter_by(project_id=project_id).all()
    return jsonify([task.to_dict() for task in tasks])

@orchestrator_bp.route('/tasks/<int:task_id>/assign', methods=['POST'])
def assign_task(task_id):
    """Atribui tarefa a um agente específico"""
    try:
        result = orchestrator.assign_task_to_agent(task_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@orchestrator_bp.route('/tasks/<int:task_id>/complete', methods=['POST'])
def complete_task(task_id):
    """Marca tarefa como completa"""
    data = request.json
    output_data = data.get('output', {})
    
    try:
        result = orchestrator.complete_task(task_id, output_data)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@orchestrator_bp.route('/tasks/<int:task_id>/progress', methods=['PUT'])
def update_task_progress(task_id):
    """Atualiza progresso da tarefa"""
    data = request.json
    
    task = WorkflowTask.query.get_or_404(task_id)
    
    if 'status' in data:
        task.status = data['status']
    
    if 'progress_data' in data:
        current_output = json.loads(task.output_data) if task.output_data else {}
        current_output.update(data['progress_data'])
        task.output_data = json.dumps(current_output)
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'task_id': task_id,
        'status': task.status
    })

@orchestrator_bp.route('/agents/collaborate', methods=['POST'])
def enable_collaboration():
    """Permite colaboração entre agentes"""
    data = request.json
    
    source_agent_id = data.get('source_agent_id')
    target_agent_id = data.get('target_agent_id')
    task_id = data.get('task_id')
    message = data.get('message')
    shared_data = data.get('data', {})
    
    try:
        collaboration_id = orchestrator.enable_agent_collaboration(
            source_agent_id, target_agent_id, task_id, message, shared_data
        )
        
        return jsonify({
            'success': True,
            'collaboration_id': collaboration_id,
            'message': 'Colaboração iniciada'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@orchestrator_bp.route('/agents/<int:agent_id>/workload', methods=['GET'])
def get_agent_workload(agent_id):
    """Retorna carga de trabalho do agente"""
    agent = AIAgent.query.get_or_404(agent_id)
    
    active_tasks = WorkflowTask.query.filter_by(
        assigned_agent_id=agent_id,
        status='in_progress'
    ).count()
    
    pending_tasks = WorkflowTask.query.filter_by(
        assigned_agent_id=agent_id,
        status='assigned'
    ).count()
    
    completed_today = db.session.query(WorkflowTask).filter(
        WorkflowTask.assigned_agent_id == agent_id,
        WorkflowTask.status == 'completed',
        db.func.date(WorkflowTask.completed_at) == db.func.current_date()
    ).count()
    
    return jsonify({
        'agent_id': agent_id,
        'agent_name': agent.name,
        'active_tasks': active_tasks,
        'pending_tasks': pending_tasks,
        'completed_today': completed_today,
        'workload_level': 'high' if active_tasks > 3 else 'medium' if active_tasks > 1 else 'low'
    })

@orchestrator_bp.route('/projects/types', methods=['GET'])
def get_project_types():
    """Retorna tipos de projeto disponíveis (como MGX.dev)"""
    return jsonify({
        'project_types': [
            {
                'id': 'website',
                'name': 'Website/Landing Page',
                'description': 'Sites corporativos, portfólios, blogs',
                'estimated_time': '2-4 horas',
                'agents_involved': ['Product Manager', 'System Architect', 'Software Engineer']
            },
            {
                'id': 'ecommerce',
                'name': 'E-commerce',
                'description': 'Lojas online completas com pagamento',
                'estimated_time': '4-8 horas',
                'agents_involved': ['Product Manager', 'Data Analyst', 'System Architect', 'Software Engineer']
            },
            {
                'id': 'dashboard',
                'name': 'Dashboard/Analytics',
                'description': 'Painéis de dados e visualizações',
                'estimated_time': '3-6 horas',
                'agents_involved': ['Data Analyst', 'System Architect', 'Software Engineer']
            },
            {
                'id': 'app',
                'name': 'Aplicação Web',
                'description': 'Aplicações web complexas',
                'estimated_time': '6-12 horas',
                'agents_involved': ['Product Manager', 'System Architect', 'Software Engineer', 'Data Analyst']
            },
            {
                'id': 'game',
                'name': 'Jogo Web',
                'description': 'Jogos interativos para web',
                'estimated_time': '4-8 horas',
                'agents_involved': ['System Architect', 'Software Engineer']
            }
        ]
    })

@orchestrator_bp.route('/workflow/templates', methods=['GET'])
def get_workflow_templates():
    """Retorna templates de workflow disponíveis"""
    return jsonify({
        'templates': {
            'website': {
                'steps': [
                    'Análise de requisitos',
                    'Design da arquitetura',
                    'Desenvolvimento',
                    'Testes e otimização',
                    'Deploy'
                ],
                'estimated_duration': '3-5 horas'
            },
            'ecommerce': {
                'steps': [
                    'Análise de requisitos',
                    'Pesquisa de mercado',
                    'Arquitetura de e-commerce',
                    'Desenvolvimento da loja',
                    'Integração de pagamentos',
                    'Testes completos',
                    'Deploy'
                ],
                'estimated_duration': '6-10 horas'
            },
            'dashboard': {
                'steps': [
                    'Análise de requisitos de dados',
                    'Modelagem de dados',
                    'Design da interface',
                    'Desenvolvimento',
                    'Implementação de visualizações',
                    'Testes e validação'
                ],
                'estimated_duration': '4-7 horas'
            }
        }
    })

@orchestrator_bp.route('/projects/active', methods=['GET'])
def get_active_projects():
    """Lista projetos ativos"""
    active_projects = db.session.query(WorkflowTask.project_id).filter(
        WorkflowTask.status.in_(['pending', 'assigned', 'in_progress'])
    ).distinct().all()
    
    projects = []
    for project_tuple in active_projects:
        project_id = project_tuple[0]
        status = orchestrator.get_project_status(project_id)
        projects.append(status)
    
    return jsonify({
        'active_projects': projects,
        'total_active': len(projects)
    })

@orchestrator_bp.route('/chat/process', methods=['POST'])
def process_natural_language():
    """
    Processa comandos em linguagem natural como MGX.dev
    Exemplo: "Crie um e-commerce de roupas com pagamento integrado"
    """
    data = request.json
    user_input = data.get('message', '')
    
    if not user_input:
        return jsonify({'error': 'Mensagem é obrigatória'}), 400
    
    # Aqui você pode implementar NLP para entender a intenção
    # Por enquanto, implementação básica
    
    project_type = 'website'  # default
    
    # Detecção simples de tipo de projeto
    if any(word in user_input.lower() for word in ['loja', 'ecommerce', 'e-commerce', 'venda']):
        project_type = 'ecommerce'
    elif any(word in user_input.lower() for word in ['dashboard', 'painel', 'gráfico', 'relatório']):
        project_type = 'dashboard'
    elif any(word in user_input.lower() for word in ['jogo', 'game']):
        project_type = 'game'
    elif any(word in user_input.lower() for word in ['app', 'aplicação']):
        project_type = 'app'
    
    # Cria o projeto
    requirements = {
        'description': user_input,
        'user_request': user_input,
        'source': 'natural_language'
    }
    
    try:
        project_id = orchestrator.create_project_workflow(project_type, requirements)
        
        return jsonify({
            'success': True,
            'project_id': project_id,
            'project_type': project_type,
            'message': f'Entendi! Vou criar um {project_type} para você.',
            'next_steps': 'Os agentes especializados já começaram a trabalhar no seu projeto.'
        })
        
    except Exception as e:
        return jsonify({'error': f'Erro ao processar solicitação: {str(e)}'}), 500
