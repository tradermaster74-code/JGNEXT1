# JGNEXT AI CHAT API - VERSÃO COM ROTEAMENTO INTELIGENTE E SELEÇÃO DE AGENTES
# API REST para chat conversacional com seleção automática de IA por complexidade
# Sistema integrado de especialistas que seleciona agente pelo teor da conversa
# Prioriza sempre serviços gratuitos/baratos para tarefas básicas
# Data: 2025-08-16

from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import logging
from datetime import datetime
from jgnext_ai_chat_completo import JGNEXTAIChat
from jgnext_agent_selector import JGNEXTAgentSelector

# Configuração
app = Flask(__name__)
CORS(app)  # Permitir CORS para frontend

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Instância do chat AI com roteamento inteligente
ai_chat = JGNEXTAIChat()
agent_selector = JGNEXTAgentSelector()

@app.route('/api/chat', methods=['POST'])
def chat_endpoint():
    """
    Endpoint principal de chat com roteamento inteligente
    POST /api/chat
    {
        "message": "Sua mensagem aqui",
        "conversation_id": "opcional",
        "provider": "auto" (ou específico: groq, cohere, etc.),
        "force_free": true (opcional - priorizar gratuitos)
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
        provider = data.get('provider', 'auto')  # Auto = roteamento inteligente
        force_free = data.get('force_free', True)  # Sempre priorizar gratuitos
        
        # Análise prévia da complexidade
        if provider == "auto":
            analysis = ai_chat.get_complexity_analysis(user_message)
            complexity_info = {
                "detected_complexity": analysis["detected_complexity"],
                "recommended_provider": analysis["recommended_provider"],
                "estimated_cost": analysis["cost"],
                "routing_reason": analysis["reason"]
            }
        else:
            complexity_info = {
                "detected_complexity": "manual",
                "recommended_provider": provider,
                "estimated_cost": "manual",
                "routing_reason": "Seleção manual"
            }
        
        # Processar mensagem
        response = ai_chat.chat_with_ai(
            user_message=user_message,
            conversation_id=conversation_id,
            provider=provider
        )
        
        # Obter estatísticas atualizadas
        stats = ai_chat.get_router_stats()
        
        return jsonify({
            "response": response,
            "conversation_id": conversation_id,
            "routing_info": complexity_info,
            "timestamp": datetime.now().isoformat(),
            "session_stats": {
                "total_requests": stats["total_requests"],
                "free_percentage": stats["free_percentage"],
                "money_saved": stats["money_saved_session"],
                "projected_annual_savings": stats["projected_annual_savings"]
            },
            "status": "success"
        })
        
    except Exception as e:
        logger.error(f"Erro no chat endpoint: {e}")
        return jsonify({
            "error": f"Erro interno: {str(e)}",
            "status": "error"
        }), 500

@app.route('/api/analyze', methods=['POST'])
def analyze_complexity():
    """
    Analisa complexidade de uma mensagem sem processar
    POST /api/analyze
    {
        "message": "Mensagem para análise"
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'message' not in data:
            return jsonify({
                "error": "Campo 'message' é obrigatório",
                "status": "error"
            }), 400
        
        analysis = ai_chat.get_complexity_analysis(data['message'])
        
        return jsonify({
            "analysis": analysis,
            "status": "success"
        })
        
    except Exception as e:
        logger.error(f"Erro na análise: {e}")
        return jsonify({
            "error": f"Erro interno: {str(e)}",
            "status": "error"
        }), 500

@app.route('/api/stats', methods=['GET'])
def get_statistics():
    """
    Obter estatísticas completas de uso e economia
    GET /api/stats
    """
    try:
        stats = ai_chat.get_router_stats()
        
        # Informações adicionais sobre economia
        economy_details = {
            "annual_savings": 4416.00,  # Economia base anual
            "current_session": stats["money_saved_session"],
            "projected_annual": stats["projected_annual_savings"],
            "free_providers_count": 4,
            "total_providers": 6,
            "efficiency_score": stats["free_percentage"]
        }
        
        return jsonify({
            "usage_stats": stats,
            "economy_details": economy_details,
            "recommendations": {
                "continue_free_usage": stats["free_percentage"] >= 80,
                "suggested_upgrade": stats["free_percentage"] < 50,
                "optimization_level": "EXCELENTE" if stats["free_percentage"] >= 80 else "BOA"
            },
            "status": "success"
        })
        
    except Exception as e:
        logger.error(f"Erro ao obter estatísticas: {e}")
        return jsonify({
            "error": f"Erro interno: {str(e)}",
            "status": "error"
        }), 500

@app.route('/api/providers/smart', methods=['GET'])
def get_smart_providers():
    """
    Listar providers com informações de roteamento inteligente
    GET /api/providers/smart
    """
    try:
        providers_info = {
            "basic_tasks": {
                "recommended": ["groq", "huggingface", "cohere"],
                "description": "Conversas simples, perguntas diretas",
                "cost": "GRÁTIS",
                "examples": ["Oi, como vai?", "Que horas são?", "Obrigado"]
            },
            "intermediate_tasks": {
                "recommended": ["groq", "cohere", "together"],
                "description": "Explicações, tutoriais, códigos simples",
                "cost": "GRÁTIS / BAIXO",
                "examples": ["Explique machine learning", "Lista de passos", "Tutorial Python"]
            },
            "advanced_tasks": {
                "recommended": ["together", "groq", "openai"],
                "description": "Estratégias, análises, códigos complexos",
                "cost": "BAIXO / MÉDIO",
                "examples": ["Estratégia marketing", "Análise SWOT", "Algoritmos avançados"]
            },
            "expert_tasks": {
                "recommended": ["openai", "anthropic", "together"],
                "description": "Arquiteturas, sistemas complexos, pesquisa",
                "cost": "MÉDIO / ALTO",
                "examples": ["Arquitetura microserviços", "Machine learning avançado", "Análise profunda"]
            },
            "premium_tasks": {
                "recommended": ["anthropic", "openai"],
                "description": "Consultoria estratégica, máxima qualidade",
                "cost": "ALTO",
                "examples": ["Consultoria estratégica", "Transformação digital", "Due diligence"]
            }
        }
        
        return jsonify({
            "smart_routing": providers_info,
            "total_complexity_levels": 5,
            "default_strategy": "Sempre priorizar gratuitos quando possível",
            "annual_savings_target": "$4,416.00",
            "status": "success"
        })
        
    except Exception as e:
        logger.error(f"Erro ao listar providers: {e}")
        return jsonify({
            "error": f"Erro interno: {str(e)}",
            "status": "error"
        }), 500

@app.route('/api/health/smart', methods=['GET'])
def smart_health_check():
    """
    Verificar saúde da API com informações de roteamento
    GET /api/health/smart
    """
    try:
        stats = ai_chat.get_router_stats()
        
        return jsonify({
            "status": "online",
            "service": "JGNEXT AI Chat API - Smart Routing",
            "version": "2.0.0",
            "timestamp": datetime.now().isoformat(),
            "smart_routing": {
                "enabled": True,
                "complexity_levels": 5,
                "auto_fallback": True,
                "free_priority": True
            },
            "session_performance": {
                "total_requests": stats["total_requests"],
                "free_usage_percentage": stats["free_percentage"],
                "money_saved": stats["money_saved_session"],
                "efficiency_rating": "EXCELENTE" if stats["free_percentage"] >= 80 else "BOA"
            },
            "economy_projection": {
                "annual_target": "$4,416.00",
                "current_trajectory": f"${stats['projected_annual_savings']}"
            }
        })
        
    except Exception as e:
        logger.error(f"Erro no health check: {e}")
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500

@app.route('/', methods=['GET'])
def home():
    """Página inicial da API com informações de roteamento"""
    return jsonify({
        "message": "🤖 JGNEXT AI Chat API - Smart Routing v2.0",
        "description": "Sistema de chat conversacional com roteamento inteligente por complexidade",
        "features": [
            "🎯 Roteamento automático por complexidade",
            "💰 Priorização de providers gratuitos",
            "🔄 Sistema de fallback inteligente",
            "📊 Estatísticas de economia em tempo real",
            "⚡ 6 providers de IA integrados"
        ],
        "endpoints": {
            "chat": "POST /api/chat (com provider='auto' para roteamento inteligente)",
            "analyze": "POST /api/analyze (análise de complexidade)",
            "stats": "GET /api/stats (estatísticas completas)",
            "providers": "GET /api/providers/smart (roteamento por complexidade)",
            "health": "GET /api/health/smart (status avançado)",
            "agents": "GET /api/agents (todos os agentes disponíveis)",
            "agent_select": "POST /api/agents/select (selecionar agente para mensagem)",
            "agent_stats": "GET /api/agents/stats (estatísticas de uso dos agentes)"
        },
        "economy": {
            "target_savings": "$4,416.00/ano",
            "free_providers": 4,
            "paid_providers": 2,
            "strategy": "Usar gratuitos para 80%+ das tarefas"
        },
        "complexity_levels": [
            "BASIC: Conversas simples → Groq (GRÁTIS)",
            "INTERMEDIATE: Explicações → Groq/Cohere (GRÁTIS)", 
            "ADVANCED: Estratégias → Together AI/Groq",
            "EXPERT: Sistemas complexos → OpenAI/Anthropic",
            "PREMIUM: Consultoria estratégica → Anthropic (máxima qualidade)"
        ],
        "agents_available": {
            "total": 6,
            "specialties": ["Marketing", "Development", "Security", "Support", "Business", "General"],
            "auto_selection": "Baseada no teor da conversa",
            "personalities": "Cada agente tem personalidade e expertise específica"
        },
        "status": "ATIVO - Smart Routing + Agent Selection Habilitado"
    })

@app.route('/api/agents', methods=['GET'])
def get_all_agents():
    """
    Endpoint para listar todos os agentes especialistas disponíveis
    GET /api/agents
    """
    try:
        agents = agent_selector.get_all_agents()
        return jsonify({
            "success": True,
            "timestamp": datetime.now().isoformat(),
            "total_agents": len(agents),
            "agents": agents,
            "message": "Lista de todos os agentes especialistas JGNEXT"
        })
    except Exception as e:
        logger.error(f"Erro ao buscar agentes: {e}")
        return jsonify({
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500

@app.route('/api/agents/select', methods=['POST'])
def select_agent_for_message():
    """
    Endpoint para selecionar agente especialista baseado na mensagem
    POST /api/agents/select
    Body: {"message": "texto da mensagem"}
    """
    try:
        data = request.get_json()
        
        if not data or 'message' not in data:
            return jsonify({
                "success": False,
                "error": "Parâmetro 'message' é obrigatório",
                "timestamp": datetime.now().isoformat()
            }), 400
        
        message = data['message']
        selection_result = agent_selector.select_agent(message)
        
        return jsonify({
            "success": True,
            "timestamp": datetime.now().isoformat(),
            "selection": selection_result,
            "message": f"Agente selecionado: {selection_result['selected_agent']['name']}"
        })
        
    except Exception as e:
        logger.error(f"Erro na seleção de agente: {e}")
        return jsonify({
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500

@app.route('/api/agents/stats', methods=['GET'])
def get_agent_statistics():
    """
    Endpoint para estatísticas de uso dos agentes
    GET /api/agents/stats
    """
    try:
        stats = agent_selector.get_usage_statistics()
        return jsonify({
            "success": True,
            "timestamp": datetime.now().isoformat(),
            "statistics": stats,
            "message": "Estatísticas de uso dos agentes especialistas"
        })
    except Exception as e:
        logger.error(f"Erro ao buscar estatísticas: {e}")
        return jsonify({
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500

if __name__ == '__main__':
    print("🚀 Iniciando JGNEXT AI Chat API - Smart Routing v2.0...")
    print("🎯 Roteamento inteligente por complexidade HABILITADO")
    print("💰 Economia anual alvo: $4,416.00")
    print("🆓 Priorizando providers gratuitos: Groq, Cohere, HuggingFace")
    print("📊 Sistema de análise de complexidade ATIVO")
    print("📡 API rodando em: http://localhost:5000")
    print("-" * 60)
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )
