"""
🤖 API REST - CHAT PROFISSIONAL JGNEXT
=====================================
Endpoints para chat estilo GitHub Copilot
"""

from flask import Blueprint, request, jsonify, session
from services.professional_chat_service import professional_chat_service
from services.ai_credits_manager import ai_credits_manager
from datetime import datetime
import asyncio
import json

# Blueprint para chat profissional
professional_chat_api = Blueprint('professional_chat_api', __name__)

@professional_chat_api.route('/api/chat/message', methods=['POST'])
def send_message():
    """Envia mensagem para chat profissional"""
    
    try:
        data = request.get_json()
        
        # Validar dados obrigatórios
        if not data or 'message' not in data:
            return jsonify({
                'success': False,
                'error': 'Mensagem é obrigatória'
            }), 400
        
        # Extrair dados
        user_id = data.get('user_id', session.get('user_id', 'anonymous'))
        agent_id = data.get('agent_id', 'gabriel')  # Padrão: Gabriel
        message = data.get('message', '').strip()
        context = data.get('context', {})
        
        if not message:
            return jsonify({
                'success': False,
                'error': 'Mensagem não pode estar vazia'
            }), 400
        
        # Verificar créditos de IA do usuário
        if user_id != 'anonymous':
            credits_available = ai_credits_manager.check_user_credits(user_id)
            if not credits_available:
                return jsonify({
                    'success': False,
                    'error': 'Créditos de IA insuficientes',
                    'require_credits': True
                }), 402
        
        # Processar mensagem usando asyncio
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        response = loop.run_until_complete(
            professional_chat_service.process_message_like_copilot(
                user_id, agent_id, message, context
            )
        )
        
        loop.close()
        
        # Adicionar informações extras
        response['timestamp'] = datetime.now().isoformat()
        response['credits_used'] = 1 if user_id != 'anonymous' else 0
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro interno: {str(e)}',
            'fallback_message': 'Desculpe, ocorreu um erro. Tente novamente.'
        }), 500

@professional_chat_api.route('/api/chat/agents', methods=['GET'])
def get_available_agents():
    """Lista agentes disponíveis"""
    
    agents = {
        'gabriel': {
            'name': 'Gabriel Silva',
            'role': 'Integrador',
            'specialty': 'Integração de Sistemas, APIs, Conectores',
            'description': 'Especialista em conectar sistemas e automatizar processos',
            'avatar': '🔧',
            'status': 'online'
        },
        'humberto': {
            'name': 'Humberto Silva', 
            'role': 'Financeiro',
            'specialty': 'Análise Financeira, ROI, Vendas',
            'description': 'Especialista em análise financeira e otimização de ROI',
            'avatar': '💰',
            'status': 'online'
        },
        'luna': {
            'name': 'Luna Salles',
            'role': 'Planejadora',
            'specialty': 'Estratégia, Planejamento, Roadmaps',
            'description': 'Especialista em planejamento estratégico e roadmaps',
            'avatar': '📋',
            'status': 'online'
        },
        'iris': {
            'name': 'Iris Mendel',
            'role': 'Marketing',
            'specialty': 'Marketing Digital, Conversão, Growth',
            'description': 'Especialista em marketing digital e growth hacking',
            'avatar': '🚀',
            'status': 'online'
        },
        'diego': {
            'name': 'Diego Martins',
            'role': 'Executor',
            'specialty': 'Desenvolvimento, Código, Implementação',
            'description': 'Especialista em desenvolvimento e execução técnica',
            'avatar': '💻',
            'status': 'online'
        },
        'valen': {
            'name': 'Valen Torres',
            'role': 'Segurança',
            'specialty': 'Segurança, Compliance, Monitoramento',
            'description': 'Especialista em segurança e compliance',
            'avatar': '🛡️',
            'status': 'online'
        }
    }
    
    return jsonify({
        'success': True,
        'agents': agents,
        'default_agent': 'gabriel'
    })

@professional_chat_api.route('/api/chat/history/<session_key>', methods=['GET'])
def get_chat_history(session_key):
    """Recupera histórico de conversa"""
    
    try:
        history = professional_chat_service.get_conversation_history(session_key)
        
        return jsonify({
            'success': True,
            'history': history,
            'session_key': session_key,
            'total_messages': len(history)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro ao recuperar histórico: {str(e)}'
        }), 500

@professional_chat_api.route('/api/chat/sessions', methods=['GET'])
def get_active_sessions():
    """Lista sessões ativas de chat"""
    
    try:
        user_id = request.args.get('user_id', session.get('user_id', 'anonymous'))
        
        all_sessions = professional_chat_service.get_active_sessions()
        
        # Filtrar sessões do usuário
        user_sessions = {}
        for session_key, session_data in all_sessions.items():
            if session_key.startswith(f"{user_id}_"):
                agent_id = session_key.split('_')[1]
                user_sessions[agent_id] = {
                    'session_key': session_key,
                    'agent_id': agent_id,
                    'started_at': session_data['started_at'].isoformat(),
                    'message_count': session_data['message_count'],
                    'workspace_state': session_data['workspace_state']
                }
        
        return jsonify({
            'success': True,
            'sessions': user_sessions,
            'total_sessions': len(user_sessions)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro ao listar sessões: {str(e)}'
        }), 500

@professional_chat_api.route('/api/chat/suggestions', methods=['POST'])
def get_suggestions():
    """Obtém sugestões de mensagens baseadas no contexto"""
    
    try:
        data = request.get_json()
        agent_id = data.get('agent_id', 'gabriel')
        context = data.get('context', '')
        
        # Sugestões baseadas no agente
        suggestions_by_agent = {
            'gabriel': [
                "Integrar meu CRM com sistema de vendas",
                "Conectar WhatsApp Business com atendimento",
                "Sincronizar dados entre plataformas",
                "Criar webhook para automação de processos",
                "Configurar API para integração personalizada"
            ],
            'humberto': [
                "Calcular ROI desta implementação",
                "Analisar redução de custos operacionais", 
                "Projetar receita dos próximos 12 meses",
                "Otimizar margem de lucro do projeto",
                "Comparar cenários de investimento"
            ],
            'luna': [
                "Criar roadmap de 90 dias",
                "Planejar expansão para novos mercados",
                "Definir estratégia de crescimento",
                "Mapear jornada do cliente",
                "Estabelecer marcos de projeto"
            ],
            'iris': [
                "Criar campanha de lançamento",
                "Implementar funil de conversão",
                "Configurar automação de marketing",
                "Desenvolver estratégia de conteúdo",
                "Otimizar conversão de leads"
            ],
            'diego': [
                "Desenvolver API completa",
                "Criar dashboard administrativo",
                "Implementar sistema de automação",
                "Configurar ambiente de produção",
                "Otimizar performance do sistema"
            ],
            'valen': [
                "Executar auditoria de segurança",
                "Implementar firewall avançado",
                "Configurar monitoramento 24/7",
                "Estabelecer compliance LGPD",
                "Criar plano de backup seguro"
            ]
        }
        
        suggestions = suggestions_by_agent.get(agent_id, suggestions_by_agent['gabriel'])
        
        return jsonify({
            'success': True,
            'suggestions': suggestions,
            'agent_id': agent_id
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro ao obter sugestões: {str(e)}'
        }), 500

@professional_chat_api.route('/api/chat/workspace/status', methods=['GET'])
def get_workspace_status():
    """Obtém status atual do workspace"""
    
    try:
        user_id = request.args.get('user_id', session.get('user_id', 'anonymous'))
        
        # Status simulado do workspace
        workspace_status = {
            'active_projects': [
                {
                    'name': 'Integração CRM',
                    'status': 'in_progress',
                    'progress': 75,
                    'agent': 'gabriel'
                },
                {
                    'name': 'Análise ROI',
                    'status': 'completed',
                    'progress': 100,
                    'agent': 'humberto'
                },
                {
                    'name': 'Roadmap Q1',
                    'status': 'pending',
                    'progress': 0,
                    'agent': 'luna'
                }
            ],
            'recent_actions': [
                'API endpoint criado',
                'Database schema atualizado',
                'Testes automatizados configurados',
                'Dashboard de monitoramento ativo'
            ],
            'system_health': {
                'status': 'healthy',
                'uptime': '99.9%',
                'response_time': '145ms',
                'active_connections': 23
            }
        }
        
        return jsonify({
            'success': True,
            'workspace': workspace_status,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro ao obter status: {str(e)}'
        }), 500

# Função para registrar blueprint
def register_professional_chat_api(app):
    """Registra API de chat profissional na aplicação Flask"""
    app.register_blueprint(professional_chat_api)
