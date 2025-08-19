# JGNEXT AI CHAT API - FLASK BACKEND
# API REST para chat conversacional igual este site
# Data: 2025-08-16

from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import logging
from datetime import datetime
from jgnext_ai_chat_completo import JGNEXTAIChat

# Configuração
app = Flask(__name__)
CORS(app)  # Permitir CORS para frontend

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Instância do chat AI
ai_chat = JGNEXTAIChat()

@app.route('/api/chat', methods=['POST'])
def chat_endpoint():
    """
    Endpoint principal de chat
    POST /api/chat
    {
        "message": "Sua mensagem aqui",
        "conversation_id": "opcional",
        "provider": "groq" (opcional)
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'message' not in data:
            return jsonify({
                "error": "Campo 'message' é obrigatório",
                "status": "error"
            }), 400
        
        user_message = data['message']
        conversation_id = data.get('conversation_id', 'default')
        provider = data.get('provider', 'groq')  # Groq como padrão (gratuito)
        
        # Processar mensagem
        response = ai_chat.chat_with_ai(
            user_message=user_message,
            conversation_id=conversation_id,
            provider=provider
        )
        
        return jsonify({
            "response": response,
            "conversation_id": conversation_id,
            "provider_used": provider,
            "timestamp": datetime.now().isoformat(),
            "status": "success"
        })
        
    except Exception as e:
        logger.error(f"Erro no chat endpoint: {e}")
        return jsonify({
            "error": f"Erro interno: {str(e)}",
            "status": "error"
        }), 500

@app.route('/api/chat/history/<conversation_id>', methods=['GET'])
def get_history(conversation_id):
    """
    Buscar histórico de conversa
    GET /api/chat/history/{conversation_id}
    """
    try:
        history = ai_chat.get_conversation_history(conversation_id)
        return jsonify({
            "history": history,
            "conversation_id": conversation_id,
            "total_messages": len(history),
            "status": "success"
        })
    except Exception as e:
        logger.error(f"Erro ao buscar histórico: {e}")
        return jsonify({
            "error": f"Erro interno: {str(e)}",
            "status": "error"
        }), 500

@app.route('/api/chat/clear/<conversation_id>', methods=['DELETE'])
def clear_history(conversation_id):
    """
    Limpar histórico de conversa
    DELETE /api/chat/clear/{conversation_id}
    """
    try:
        success = ai_chat.clear_conversation(conversation_id)
        return jsonify({
            "cleared": success,
            "conversation_id": conversation_id,
            "status": "success"
        })
    except Exception as e:
        logger.error(f"Erro ao limpar histórico: {e}")
        return jsonify({
            "error": f"Erro interno: {str(e)}",
            "status": "error"
        }), 500

@app.route('/api/providers', methods=['GET'])
def get_providers():
    """
    Listar providers disponíveis
    GET /api/providers
    """
    try:
        providers_info = {
            "groq": {
                "name": "Groq Llama3",
                "status": "ATIVO",
                "cost": "GRATUITO",
                "limit": "6000/dia",
                "priority": "CRÍTICA",
                "speed": "RÁPIDO"
            },
            "cohere": {
                "name": "Cohere Command",
                "status": "ATIVO", 
                "cost": "GRATUITO",
                "limit": "1000/mês",
                "priority": "ALTA",
                "speed": "MÉDIO"
            },
            "huggingface": {
                "name": "HuggingFace",
                "status": "ATIVO",
                "cost": "GRATUITO",
                "limit": "ILIMITADO",
                "priority": "ALTA",
                "speed": "LENTO"
            },
            "together": {
                "name": "Together AI",
                "status": "ATIVO",
                "cost": "$25 CRÉDITOS",
                "limit": "Conforme créditos",
                "priority": "ALTA",
                "speed": "MÉDIO"
            },
            "openai": {
                "name": "OpenAI GPT-4",
                "status": "ATIVO",
                "cost": "PAGO",
                "limit": "Conforme plano",
                "priority": "PREMIUM",
                "speed": "RÁPIDO"
            },
            "anthropic": {
                "name": "Anthropic Claude",
                "status": "ATIVO",
                "cost": "PAGO", 
                "limit": "Conforme plano",
                "priority": "PREMIUM",
                "speed": "RÁPIDO"
            }
        }
        
        return jsonify({
            "providers": providers_info,
            "total_providers": len(providers_info),
            "free_providers": 4,
            "paid_providers": 2,
            "recommended": "groq",
            "status": "success"
        })
        
    except Exception as e:
        logger.error(f"Erro ao listar providers: {e}")
        return jsonify({
            "error": f"Erro interno: {str(e)}",
            "status": "error"
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """
    Verificar saúde da API
    GET /api/health
    """
    return jsonify({
        "status": "online",
        "service": "JGNEXT AI Chat API",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "providers_loaded": len(ai_chat.api_keys),
        "economy_annual": "$4,416.00"
    })

@app.route('/', methods=['GET'])
def home():
    """Página inicial da API"""
    return jsonify({
        "message": "🤖 JGNEXT AI Chat API",
        "description": "Sistema de chat conversacional como ChatGPT",
        "endpoints": {
            "chat": "POST /api/chat",
            "history": "GET /api/chat/history/{id}",
            "clear": "DELETE /api/chat/clear/{id}",
            "providers": "GET /api/providers",
            "health": "GET /api/health"
        },
        "economy": "$4,416.00/ano usando providers gratuitos",
        "status": "ATIVO"
    })

if __name__ == '__main__':
    print("🚀 Iniciando JGNEXT AI Chat API...")
    print("💰 Economia anual: $4,416.00")
    print("🆓 Providers gratuitos: Groq, Cohere, HuggingFace")
    print("📡 API rodando em: http://localhost:5000")
    print("-" * 50)
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )
