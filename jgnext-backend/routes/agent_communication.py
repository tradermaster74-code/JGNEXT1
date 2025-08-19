# Estrutura de endpoints internos para comunicação multiagente
# Sugestão para routes/agent_communication.py
from flask import Blueprint, request, jsonify
from models import db
import datetime

bp = Blueprint('agent_communication', __name__)

# Modelo de tabela para o bus de eventos (event_bus)
# Sugestão: criar migration ou tabela manualmente
# Campos: id, event_type, payload, source_agent, target_agent, status, created_at, processed_at

@bp.route('/api/agent/event', methods=['POST'])
def publish_event():
    """Publica um evento no bus para um ou mais agentes."""
    data = request.json
    event = {
        'event_type': data.get('event_type'),
        'payload': data.get('payload'),
        'source_agent': data.get('source_agent'),
        'target_agent': data.get('target_agent'),
        'status': 'pending',
        'created_at': datetime.datetime.utcnow(),
        'processed_at': None
    }
    db.event_bus.insert(event)  # Exemplo, ajuste conforme ORM
    return jsonify({'message': 'Evento publicado', 'event': event}), 201

@bp.route('/api/agent/event/pending', methods=['GET'])
def get_pending_events():
    """Recupera eventos pendentes para um agente."""
    agent = request.args.get('agent')
    events = db.event_bus.find({'target_agent': agent, 'status': 'pending'})
    return jsonify([e for e in events])

@bp.route('/api/agent/event/<int:event_id>/ack', methods=['POST'])
def acknowledge_event(event_id):
    """Marca evento como processado."""
    db.event_bus.update({'id': event_id}, {'$set': {'status': 'processed', 'processed_at': datetime.datetime.utcnow()}})
    return jsonify({'message': 'Evento processado'})

# Exemplos de event_type:
# - request_quote (solicitação de orçamento)
# - quote_ready (orçamento montado)
# - payment_created (guia Stripe criada)
# - payment_confirmed (pagamento confirmado)
# - schedule_installation (agendamento de instalação)
# - support_escalation (escalonamento de suporte)
# - task_transfer (transferência de tarefa)
# - notify_failure (notificação de falha)
# - share_log (compartilhamento de log)

# Para uso: agentes publicam eventos, consultam eventos pendentes e dão ack após processar.

# Para integrar: importar e registrar blueprint no app principal.
