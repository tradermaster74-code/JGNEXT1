from flask import Blueprint, request, jsonify, Response, stream_with_context
from models.agent import AIAgent
from models.nocode import NocodeMessage
from extensions import db
import re, json, time, threading, uuid

nocode_bp = Blueprint('nocode', __name__, url_prefix='/api/nocode')

# Regras simples de roteamento por intenção
INTENT_RULES = [
    (re.compile(r"venda|proposta|comercial|lead|crm|contato", re.I), 'Gabriel'),
    (re.compile(r"integra(ç|c)ão|api|webhook|stripe|pagamento|checkout", re.I), 'Humberto'),
    (re.compile(r"relat(ó|o)rio|kpi|gr(á|a)fico|analytics|m(é|e)trica", re.I), 'Diego'),
    (re.compile(r"conte(ú|u)do|copy|email|social|blog|landing", re.I), 'Luna'),
    (re.compile(r"\bnlp\b|\bia\b|modelo|classifica(ç|c)ão|previs(ã|a)o", re.I), 'Iris'),
    (re.compile(r"execu(ç|c)ão|implanta(ç|c)ão|orquestra(ç|c)ão|pipeline", re.I), 'Valen'),
]

def _route_by_skills(text: str):
    """Try routing by matching agent skills from DB."""
    text_l = (text or '').lower()
    agents = AIAgent.query.all()
    best = None
    best_score = 0
    for a in agents:
        skills = a.get_skills()
        # naive score: count of matches
        score = sum(1 for s in skills if isinstance(s, str) and s and s.lower() in text_l)
        if score > best_score:
            best, best_score = a, score
    return best

@nocode_bp.post('/route-agent')
def route_agent():
    data = request.get_json(force=True, silent=True) or {}
    text = (data.get('text') or '').strip()
    detected = None
    # 1) skills no banco
    by_skills = _route_by_skills(text)
    if by_skills:
        return jsonify({'agent': by_skills.to_dict(), 'matched_by': 'skills'})
    # 2) regras simples
    for pattern, agent_name in INTENT_RULES:
        if pattern.search(text):
            detected = agent_name
            break
    # Se houver agentes no banco com esses nomes, valida; caso contrário retorna o nome detectado mesmo.
    if detected:
        # Tenta achar agente por nome
        agent = AIAgent.query.filter(AIAgent.name.ilike(detected)).first()
        if agent:
            return jsonify({
                'agent': agent.to_dict(),
                'matched_by': 'rule',
            })
        else:
            return jsonify({
                'agent': {'id': None, 'name': detected, 'type': 'virtual'},
                'matched_by': 'rule',
            })
    # fallback: agente padrão
    default = AIAgent.query.first()
    if default:
        return jsonify({ 'agent': default.to_dict(), 'matched_by': 'default' })
    return jsonify({ 'agent': {'id': None, 'name': 'Gabriel', 'type': 'virtual'}, 'matched_by': 'fallback' })

@nocode_bp.post('/chat')
def nocode_chat():
    data = request.get_json(force=True, silent=True) or {}
    text = (data.get('text') or '').strip()
    agent_name = (data.get('agent') or '').strip() or 'Agente'
    session_id = data.get('session_id') or str(uuid.uuid4())

    # persiste mensagem do usuário
    db.session.add(NocodeMessage(session_id=session_id, role='user', kind='chat', agent_name=None, content=text))
    db.session.add(NocodeMessage(session_id=session_id, role='system', kind='status', agent_name=agent_name, content=f'{agent_name} está pensando...'))
    db.session.commit()

    # mock background processing that streams logs
    def _bg_process(sid: str, agent: str, prompt: str):
        steps = [
            f'Analisando requisição: "{prompt[:80]}"',
            'Planejando tarefas e dependências...',
            'Consultando integrações necessárias...',
            'Gerando código inicial...',
            'Validando e montando resposta final...'
        ]
        for s in steps:
            time.sleep(0.7)
            db.session.add(NocodeMessage(session_id=sid, role='agent', kind='log', agent_name=agent, content=s))
            db.session.commit()
        # final
        db.session.add(NocodeMessage(session_id=sid, role='agent', kind='chat', agent_name=agent, content='Tarefa concluída. O código foi gerado e está disponível no painel.'))
        db.session.add(NocodeMessage(session_id=sid, role='system', kind='status', agent_name=agent, content='Gerando código e recursos...'))
        db.session.commit()

    threading.Thread(target=_bg_process, args=(session_id, agent_name, text), daemon=True).start()
    return jsonify({'session_id': session_id, 'agent': agent_name, 'status': 'processing', 'next': 'stream'}), 202

@nocode_bp.get('/stream')
def nocode_stream():
    session_id = request.args.get('session_id')
    if not session_id:
        return jsonify({'error': 'missing session_id'}), 400
    last_id = int(request.args.get('last_id') or 0)

    @stream_with_context
    def event_stream():
        nonlocal last_id
        while True:
            time.sleep(0.5)
            rows = (NocodeMessage.query
                    .filter(NocodeMessage.session_id==session_id, NocodeMessage.id>last_id)
                    .order_by(NocodeMessage.id.asc()).all())
            if not rows:
                continue
            for r in rows:
                last_id = r.id
                yield f"id: {r.id}\n"
                yield f"event: {r.kind}\n"
                payload = json.dumps(r.to_dict(), ensure_ascii=False)
                yield f"data: {payload}\n\n"

    return Response(event_stream(), mimetype='text/event-stream')
