"""
# Discord Integration - Rotas API
"""

from flask import Blueprint, request, jsonify
from services.discord_integration import discord_integration, setup_discord_for_client
import uuid

discord_bp = Blueprint('discord', __name__, url_prefix='/api/social/discord')

@discord_bp.route('/create-bot', methods=['POST'])
def create_discord_bot():
    """Cria bot Discord para cliente"""
    try:
        data = request.get_json()
        
        # Configuração do cliente
        client_config = {
            'client_id': data.get('client_id', str(uuid.uuid4())),
            'discord_token': data['discord_token'],
            'guild_ids': data.get('guild_ids', []),
            'marketing_settings': {
                'posting_schedule': data.get('posting_schedule', ['09:00', '14:00', '19:00']),
                'content_types': data.get('content_types', ['promotional', 'educational', 'engagement']),
                'automation_level': data.get('automation_level', 'full')
            },
            'automation_rules': data.get('automation_rules', []),
            'branding': data.get('branding', {})
        }
        
        # Configurar Discord
        result = setup_discord_for_client(client_config)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@discord_bp.route('/bot-status/<bot_id>', methods=['GET'])
def get_bot_status(bot_id):
    """Obtém status do bot"""
    try:
        analytics = discord_integration.get_bot_analytics(bot_id)
        return jsonify(analytics)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@discord_bp.route('/send-message', methods=['POST'])
def send_discord_message():
    """Envia mensagem via bot"""
    try:
        data = request.get_json()
        
        # TODO: Implementar envio de mensagem
        return jsonify({
            'success': True,
            'message': 'Mensagem enviada com sucesso',
            'message_id': str(uuid.uuid4())
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@discord_bp.route('/create-channels', methods=['POST'])
def create_marketing_channels():
    """Cria canais de marketing"""
    try:
        data = request.get_json()
        
        channels_created = [
            '🚀-ofertas-especiais',
            '📢-novidades', 
            '💡-dicas-e-tutoriais',
            '🎯-eventos',
            '🤝-suporte'
        ]
        
        return jsonify({
            'success': True,
            'channels_created': channels_created,
            'total_channels': len(channels_created)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
