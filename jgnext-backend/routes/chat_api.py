"""
💬 ROTAS DO CHAT PROFISSIONAL - JGNEXT
=====================================
APIs para chat inteligente com agentes especializados
"""

from flask import Blueprint, request, jsonify, session
from services.professional_chat_service import professional_chat
from services.agent_personalities import AgentPersonalities
from functools import wraps
import asyncio

chat_bp = Blueprint('chat', __name__)

def async_route(f):
    """Decorator para rotas assíncronas"""
    @wraps(f)
    def wrapper(*args, **kwargs):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            return loop.run_until_complete(f(*args, **kwargs))
        finally:
            loop.close()
    return wrapper

def require_login(f):
    """Decorator para exigir login"""
    @wraps(f)
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Login necessário'}), 401
        return f(*args, **kwargs)
    return wrapper

@chat_bp.route('/agents', methods=['GET'])
@require_login
def get_available_agents():
    """Retorna lista de agentes disponíveis"""
    
    try:
        agents = AgentPersonalities.get_all_agents()
        
        return jsonify({
            'success': True,
            'agents': agents,
            'total_agents': len(agents)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro ao carregar agentes: {str(e)}'
        }), 500

@chat_bp.route('/agents/<agent_id>', methods=['GET'])
@require_login
def get_agent_details(agent_id):
    """Retorna detalhes de um agente específico"""
    
    try:
        agent_config = AgentPersonalities.get_agent_config(agent_id)
        
        if not agent_config:
            return jsonify({
                'success': False,
                'error': 'Agente não encontrado'
            }), 404
        
        return jsonify({
            'success': True,
            'agent': agent_config
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro ao carregar agente: {str(e)}'
        }), 500

@chat_bp.route('/message', methods=['POST'])
@require_login
@async_route
async def send_message():
    """Envia mensagem para um agente específico"""
    
    try:
        data = request.get_json()
        user_id = session['user_id']
        
        # Validação dos dados
        required_fields = ['agent_id', 'message']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Campo obrigatório: {field}'
                }), 400
        
        agent_id = data['agent_id']
        message = data['message'].strip()
        context = data.get('context', {})
        
        if not message:
            return jsonify({
                'success': False,
                'error': 'Mensagem não pode estar vazia'
            }), 400
        
        # Verificar se agente existe
        agent_config = AgentPersonalities.get_agent_config(agent_id)
        if not agent_config:
            return jsonify({
                'success': False,
                'error': 'Agente não encontrado'
            }), 404
        
        # Processar mensagem
        response = await professional_chat.process_message(
            user_id=user_id,
            agent_id=agent_id,
            message=message,
            context=context
        )
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro no processamento: {str(e)}'
        }), 500

@chat_bp.route('/conversation/<agent_id>/history', methods=['GET'])
@require_login
def get_conversation_history(agent_id):
    """Retorna histórico da conversa com um agente"""
    
    try:
        user_id = session['user_id']
        
        # Verificar se agente existe
        agent_config = AgentPersonalities.get_agent_config(agent_id)
        if not agent_config:
            return jsonify({
                'success': False,
                'error': 'Agente não encontrado'
            }), 404
        
        # Obter histórico
        conversation_key = f"{user_id}_{agent_id}"
        history = professional_chat.conversation_history.get(conversation_key, [])
        
        # Obter resumo
        summary = professional_chat.get_conversation_summary(user_id, agent_id)
        
        return jsonify({
            'success': True,
            'agent': agent_config,
            'history': history,
            'summary': summary
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro ao carregar histórico: {str(e)}'
        }), 500

@chat_bp.route('/conversation/<agent_id>/clear', methods=['DELETE'])
@require_login
def clear_conversation(agent_id):
    """Limpa o histórico da conversa com um agente"""
    
    try:
        user_id = session['user_id']
        
        # Verificar se agente existe
        agent_config = AgentPersonalities.get_agent_config(agent_id)
        if not agent_config:
            return jsonify({
                'success': False,
                'error': 'Agente não encontrado'
            }), 404
        
        # Limpar histórico
        conversation_key = f"{user_id}_{agent_id}"
        if conversation_key in professional_chat.conversation_history:
            del professional_chat.conversation_history[conversation_key]
        
        return jsonify({
            'success': True,
            'message': f'Histórico da conversa com {agent_config["name"]} foi limpo'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro ao limpar histórico: {str(e)}'
        }), 500

@chat_bp.route('/conversations/summary', methods=['GET'])
@require_login
def get_all_conversations_summary():
    """Retorna resumo de todas as conversas do usuário"""
    
    try:
        user_id = session['user_id']
        
        # Obter todos os agentes
        all_agents = AgentPersonalities.get_all_agents()
        
        conversations_summary = []
        total_credits_used = 0
        
        for agent in all_agents:
            agent_id = agent['id']
            summary = professional_chat.get_conversation_summary(user_id, agent_id)
            
            if summary['total_messages'] > 0:
                conversations_summary.append({
                    'agent': agent,
                    'summary': summary
                })
                total_credits_used += summary['total_credits_used']
        
        return jsonify({
            'success': True,
            'conversations': conversations_summary,
            'total_conversations': len(conversations_summary),
            'total_credits_used': total_credits_used,
            'available_agents': len(all_agents)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro ao carregar resumo: {str(e)}'
        }), 500

@chat_bp.route('/quick-chat', methods=['POST'])
@require_login
@async_route
async def quick_chat():
    """Chat rápido com seleção automática de agente"""
    
    try:
        data = request.get_json()
        user_id = session['user_id']
        
        if 'message' not in data:
            return jsonify({
                'success': False,
                'error': 'Campo obrigatório: message'
            }), 400
        
        message = data['message'].strip()
        
        if not message:
            return jsonify({
                'success': False,
                'error': 'Mensagem não pode estar vazia'
            }), 400
        
        # Seleção automática de agente baseada na mensagem
        recommended_agent = AgentPersonalities.recommend_agent_for_message(message)
        
        if not recommended_agent:
            # Fallback para Gabriel (agente geral)
            recommended_agent = 'gabriel'
        
        # Processar mensagem
        response = await professional_chat.process_message(
            user_id=user_id,
            agent_id=recommended_agent,
            message=message,
            context={'quick_chat': True, 'auto_selected': True}
        )
        
        # Adicionar informação sobre seleção automática
        response['auto_selected_agent'] = recommended_agent
        response['selection_reason'] = 'Agente selecionado automaticamente baseado no conteúdo'
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro no chat rápido: {str(e)}'
        }), 500

@chat_bp.route('/agents/recommend', methods=['POST'])
@require_login
def recommend_agent():
    """Recomenda o melhor agente para uma mensagem"""
    
    try:
        data = request.get_json()
        
        if 'message' not in data:
            return jsonify({
                'success': False,
                'error': 'Campo obrigatório: message'
            }), 400
        
        message = data['message'].strip()
        
        if not message:
            return jsonify({
                'success': False,
                'error': 'Mensagem não pode estar vazia'
            }), 400
        
        # Recomendar agente
        recommended_agent_id = AgentPersonalities.recommend_agent_for_message(message)
        
        if not recommended_agent_id:
            return jsonify({
                'success': False,
                'error': 'Não foi possível recomendar um agente'
            }), 404
        
        # Obter configuração do agente recomendado
        agent_config = AgentPersonalities.get_agent_config(recommended_agent_id)
        
        return jsonify({
            'success': True,
            'recommended_agent': agent_config,
            'recommendation_reason': f'Agente especializado em {agent_config["specialty"]}'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro na recomendação: {str(e)}'
        }), 500

@chat_bp.route('/health', methods=['GET'])
def chat_health():
    """Endpoint de saúde do serviço de chat"""
    
    try:
        # Verificar se todos os agentes estão carregados
        agents = AgentPersonalities.get_all_agents()
        
        return jsonify({
            'success': True,
            'status': 'healthy',
            'available_agents': len(agents),
            'service': 'Professional Chat Service',
            'version': '1.0.0'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'status': 'unhealthy',
            'error': str(e)
        }), 500
