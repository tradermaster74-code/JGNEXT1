from flask import Blueprint, jsonify, request
from models.agent import AIAgent, AgentActivity, SystemMetrics, AccessLog
from extensions import db
import requests

agent_bp = Blueprint('agent', __name__, url_prefix='/api')

# Webhooks registry (em produção, use banco de dados)
webhooks_registry = []

def trigger_webhook(event, payload):
    for wh in webhooks_registry:
        if wh['event'] == event:
            try:
                requests.post(wh['url'], json=payload, timeout=10)
            except Exception:
                pass

@agent_bp.route('/webhooks/register', methods=['POST'])
def register_webhook():
    data = request.json
    event = data.get('event')
    url = data.get('url')
    if not event or not url:
        return jsonify({'error': 'event e url são obrigatórios'}), 400
    webhooks_registry.append({'event': event, 'url': url})
    return jsonify({'msg': 'Webhook registrado', 'event': event, 'url': url})

@agent_bp.route('/audit/access-logs', methods=['GET'])
def access_logs():
    logs = AccessLog.query.order_by(AccessLog.timestamp.desc()).limit(100).all()
    return jsonify([
        {
            'id': l.id,
            'user_id': l.user_id,
            'action': l.action,
            'timestamp': l.timestamp.isoformat() if l.timestamp else None,
            'details': l.details
        } for l in logs
    ])

@agent_bp.route('/agents/<int:agent_id>/monitor', methods=['POST'])
def agent_monitor(agent_id):
    agent = AIAgent.query.get_or_404(agent_id)
    data = request.json
    system_status = data.get('system_status')
    if system_status == 'falha':
        AgentActivity.log(agent_id, 'auto_correction', 'Detectou falha e sugeriu/implementou correção')
        return jsonify({'msg': 'Falha detectada, correção sugerida/implementada'}), 200
    AgentActivity.log(agent_id, 'monitor', f'Status monitorado: {system_status}')
    return jsonify({'msg': 'Status monitorado', 'status': system_status})

@agent_bp.route('/agents', methods=['GET'])
def list_agents():
    tenant_id = request.args.get('tenant_id')
    if tenant_id:
        agents = AIAgent.query.filter_by(tenant_id=tenant_id).all()
    else:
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

@agent_bp.route('/agents/<int:agent_id>/skills', methods=['POST'])
def set_agent_skills(agent_id):
    agent = AIAgent.query.get_or_404(agent_id)
    data = request.json
    skills = data.get('skills', [])
    agent.set_skills(skills)
    db.session.commit()
    return jsonify({'msg': 'Habilidades/ferramentas atualizadas', 'skills': agent.get_skills()})

@agent_bp.route('/agents/<int:agent_id>/activities', methods=['GET'])
def list_agent_activities(agent_id):
    activities = AgentActivity.query.filter_by(agent_id=agent_id).order_by(AgentActivity.id.desc()).limit(20).all()
    # Exemplo: cada atividade deve ter tipo, status, código (se aplicável), timestamps e descrição
    def activity_to_dict(a):
        return {
            'id': a.id,
            'type': getattr(a, 'activity_type', None),
            'status': getattr(a, 'status', None),
            'code': getattr(a, 'code', None),
            'timestamp': getattr(a, 'timestamp', None).isoformat() if getattr(a, 'timestamp', None) else None,
            'description': getattr(a, 'description', None)
        }
    return jsonify([activity_to_dict(a) for a in activities])

@agent_bp.route('/agents/<int:agent_id>/execute', methods=['POST'])
def execute_agent_skill(agent_id):
    agent = AIAgent.query.get_or_404(agent_id)
    data = request.json
    skill_name = data.get('skill_name')
    params = data.get('params', {})
    skills = agent.get_skills()
    skill = next((s for s in skills if s.get('name') == skill_name), None)
    if not skill:
        AgentActivity.log(agent_id, 'execute_failed', f'Habilidade {skill_name} não encontrada')
        return jsonify({'error': 'Habilidade/ferramenta não encontrada para este agente'}), 404
    endpoint = skill.get('endpoint')
    if not endpoint:
        AgentActivity.log(agent_id, 'execute_failed', f'Endpoint não definido para {skill_name}')
        return jsonify({'error': 'Endpoint não definido para a habilidade'}), 400
    try:
        response = requests.post(endpoint, json=params, timeout=30)
        AgentActivity.log(agent_id, 'execute', f'Executou {skill_name} com params {params}')
        return jsonify({'status': 'executado', 'skill': skill_name, 'result': response.json()})
    except Exception as e:
        AgentActivity.log(agent_id, 'execute_failed', f'Erro ao executar {skill_name}: {str(e)}')
        return jsonify({'error': str(e)}), 500

@agent_bp.route('/agents/<int:agent_id>/skills/suggest', methods=['POST'])
def suggest_agent_skill(agent_id):
    agent = AIAgent.query.get_or_404(agent_id)
    data = request.json
    new_skill = data.get('skill')
    if not new_skill or not isinstance(new_skill, dict):
        return jsonify({'error': 'Skill inválida'}), 400
    skills = agent.get_skills()
    skills.append(new_skill)
    agent.set_skills(skills)
    db.session.commit()
    AgentActivity.log(agent_id, 'skill_suggested', f'Sugeriu/adicionou skill: {new_skill}')
    return jsonify({'msg': 'Nova habilidade/ferramenta sugerida/adicionada', 'skills': agent.get_skills()})

@agent_bp.route('/system-metrics', methods=['GET'])
def list_system_metrics():
    metrics = SystemMetrics.query.order_by(SystemMetrics.timestamp.desc()).limit(100).all()
    return jsonify([m.to_dict() for m in metrics])

@agent_bp.route('/agents/metrics', methods=['GET'])
def agents_metrics():
    agents = AIAgent.query.all()
    return jsonify([
        {
            'id': a.id,
            'name': a.name,
            'performance': a.performance,
            'tasks_processed': a.tasks_processed,
            'cpu_usage': a.cpu_usage,
            'memory_usage': a.memory_usage,
            'uptime_hours': a.uptime_hours,
            'status': a.status,
            'last_activity': a.last_activity.isoformat() if a.last_activity else None
        } for a in agents
    ])

@agent_bp.route('/agents/ia-usage', methods=['GET'])
def agents_ia_usage():
    total = AgentActivity.query.count()
    success = AgentActivity.query.filter(AgentActivity.activity_type == 'execute').count()
    failed = AgentActivity.query.filter(AgentActivity.activity_type == 'execute_failed').count()
    return jsonify({
        'total_executions': total,
        'success': success,
        'failed': failed,
        'success_rate': (success / total * 100) if total else 0
    })

@agent_bp.route('/clients/credits-metrics', methods=['GET'])
def credits_metrics():
    from models.credit import Credit
    from models.user import User
    credits = Credit.query.all()
    total_credits = sum(c.credits for c in credits)
    users = User.query.count()
    return jsonify({
        'total_credits': total_credits,
        'users': users,
        'avg_credits_per_user': (total_credits / users) if users else 0
    })

@agent_bp.route('/ia-tasks/metrics', methods=['GET'])
def ia_tasks_metrics():
    from models.ia_task import IATask
    total = IATask.query.count()
    done = IATask.query.filter(IATask.status == 'done').count()
    pending = IATask.query.filter(IATask.status == 'pending').count()
    return jsonify({
        'total_tasks': total,
        'done': done,
        'pending': pending,
        'completion_rate': (done / total * 100) if total else 0
    })

# --- UX: Onboarding, tutoriais e feedback ---
@agent_bp.route('/onboarding/info', methods=['GET'])
def onboarding_info():
    return jsonify({
        'steps': [
            'Bem-vindo à plataforma JGNEXT!',
            'Crie seu agente IA personalizado.',
            'Adicione habilidades/ferramentas.',
            'Execute automações e monitore resultados.',
            'Acompanhe métricas e conquistas no painel.'
        ],
        'tutorial_url': 'https://seuprojeto.com/tutorial'
    })

@agent_bp.route('/feedback', methods=['POST'])
def user_feedback():
    data = request.json
    # Em produção, salve em banco ou envie para análise
    print('Feedback recebido:', data)
    return jsonify({'msg': 'Feedback recebido! Obrigado.'})

# --- IA Explicável ---
@agent_bp.route('/agents/<int:agent_id>/explain', methods=['GET'])
def explain_agent_decisions(agent_id):
    logs = AgentActivity.query.filter_by(agent_id=agent_id).order_by(AgentActivity.timestamp.desc()).limit(20).all()
    explicacoes = []
    for log in logs:
        explicacoes.append({
            'timestamp': log.timestamp.isoformat() if log.timestamp else None,
            'tipo': log.activity_type,
            'descricao': log.description
        })
    return jsonify({'explicacoes': explicacoes})

# --- Marketplace de integrações ---
@agent_bp.route('/marketplace/skills', methods=['GET', 'POST'])
def marketplace_skills():
    # Em produção, use banco de dados
    if not hasattr(marketplace_skills, 'skills'):
        marketplace_skills.skills = []
    if request.method == 'POST':
        skill = request.json.get('skill')
        if skill:
            marketplace_skills.skills.append(skill)
            return jsonify({'msg': 'Skill cadastrada no marketplace', 'skill': skill})
        return jsonify({'error': 'Skill inválida'}), 400
    return jsonify({'skills': marketplace_skills.skills})

# --- Gamificação: conquistas e pontuação ---
@agent_bp.route('/gamification/achievements', methods=['GET', 'POST'])
def gamification_achievements():
    # Em produção, use banco de dados
    if not hasattr(gamification_achievements, 'achievements'):
        gamification_achievements.achievements = []
    if request.method == 'POST':
        ach = request.json.get('achievement')
        if ach:
            gamification_achievements.achievements.append(ach)
            return jsonify({'msg': 'Conquista registrada', 'achievement': ach})
        return jsonify({'error': 'Conquista inválida'}), 400
    return jsonify({'achievements': gamification_achievements.achievements})

@agent_bp.route('/gamification/score/<int:user_id>', methods=['GET'])
def gamification_score(user_id):
    # Exemplo: pontuação fictícia baseada em atividades
    total_exec = AgentActivity.query.filter_by(agent_id=user_id).count()
    total_sucesso = AgentActivity.query.filter_by(agent_id=user_id, activity_type='execute').count()
    score = total_exec + (2 * total_sucesso)
    return jsonify({'user_id': user_id, 'score': score})