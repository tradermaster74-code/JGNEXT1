#!/usr/bin/env python
# -*- coding: utf-8 -*-

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import sys
import json
import logging
import time
import random
import threading
from datetime import datetime
import traceback

# Importar o backend de IA que já existe
try:
    import chat_ai_backend
    print("✅ Módulo de IA carregado com sucesso!")
    IA_MODULE_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ Erro ao importar módulo de IA: {e}")
    print("⚠️ O sistema usará respostas de fallback")
    IA_MODULE_AVAILABLE = False

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("servidor_ai.log"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("JGNEXT-SERVER")

app = Flask(__name__, static_folder=".")
CORS(app)  # Habilitar CORS para desenvolvimento

# Configurações
SERVER_PORT = 5001
ALLOWED_AGENTS = ["gabriel", "luna", "humberto", "diego", "iris", "valen"]
DEBUG_MODE = True  # Ative para ver logs detalhados

# Histórico de sessões (simples, em memória)
chat_sessions = {}

# Contador de requisições e estatísticas
request_stats = {
    "total_requests": 0,
    "successful_requests": 0,
    "failed_requests": 0,
    "requests_by_agent": {agent: 0 for agent in ALLOWED_AGENTS}
}

@app.route('/')
def home():
    return jsonify({
        "status": "online",
        "name": "JGNEXT AI API Server",
        "version": "2.0.0",
        "endpoints": ["/api/chat", "/api/status", "/api/tools"],
        "uptime": "Servidor iniciado em " + datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        "ia_module": "Disponível" if IA_MODULE_AVAILABLE else "Indisponível (usando fallback)"
    })

@app.route('/api/status')
def status():
    return jsonify({
        "status": "online",
        "stats": request_stats,
        "ia_module": IA_MODULE_AVAILABLE,
        "agents_available": ALLOWED_AGENTS
    })

@app.route('/api/chat', methods=['POST'])
def chat():
    start_time = time.time()
    
    # Atualizar estatísticas
    request_stats["total_requests"] += 1
    
    try:
        # Obter dados da requisição
        data = request.json
        if not data:
            return jsonify({"error": "Dados inválidos"}), 400
        
        agent = data.get('agent', 'gabriel').lower()
        if agent not in ALLOWED_AGENTS:
            agent = 'gabriel'  # Default para agente válido
        
        message = data.get('message', '')
        if not message:
            return jsonify({"error": "Mensagem vazia"}), 400
        
        session_id = data.get('session_id', str(random.randint(10000, 99999)))
        history = data.get('history', [])
        
        # Atualizar estatísticas do agente
        request_stats["requests_by_agent"][agent] += 1
        
        # Logging
        logger.info(f"Requisição para agente {agent}: '{message[:30]}...' (session: {session_id})")
        
        # Processar com IA se disponível
        if IA_MODULE_AVAILABLE:
            try:
                # Chamar módulo de IA existente
                response_data = chat_ai_backend.process_message(
                    agent=agent,
                    message=message,
                    session_id=session_id,
                    history=history
                )
                
                # Adicionar timestamp e latência
                response_data["timestamp"] = datetime.now().isoformat()
                response_data["latency_ms"] = int((time.time() - start_time) * 1000)
                
                # Adicionar sugestões se não existirem
                if "suggestions" not in response_data:
                    response_data["suggestions"] = generate_suggestions(agent, message)
                
                # Atualizar estatísticas
                request_stats["successful_requests"] += 1
                
                return jsonify(response_data)
                
            except Exception as e:
                logger.error(f"Erro no módulo de IA: {str(e)}")
                logger.error(traceback.format_exc())
                # Fallback em caso de erro
                request_stats["failed_requests"] += 1
                return fallback_response(agent, message, session_id, str(e))
        else:
            # Usar fallback se módulo de IA não estiver disponível
            logger.warning(f"Usando resposta de fallback para {agent} (IA não disponível)")
            return fallback_response(agent, message, session_id)
            
    except Exception as e:
        logger.error(f"Erro no servidor: {str(e)}")
        logger.error(traceback.format_exc())
        request_stats["failed_requests"] += 1
        return jsonify({
            "error": f"Erro interno: {str(e)}",
            "agent": "sistema",
            "response": "Desculpe, ocorreu um erro ao processar sua mensagem. Por favor, tente novamente."
        }), 500

@app.route('/api/tools', methods=['GET'])
def get_tools():
    """Retorna as ferramentas disponíveis para os agentes"""
    tools_by_agent = {
        "gabriel": ["Integração de APIs", "Webhooks", "ETL", "Sistemas distribuídos"],
        "luna": ["Gerenciamento de projetos", "Metodologias ágeis", "Scrum", "Kanban"],
        "humberto": ["Análise financeira", "ROI", "Modelagem financeira", "Precificação"],
        "diego": ["Arquitetura de software", "DevOps", "CI/CD", "Cloud computing"],
        "iris": ["Marketing digital", "SEO", "Gestão de redes sociais", "Copywriting"],
        "valen": ["Segurança digital", "Criptografia", "Pentesting", "Análise de vulnerabilidades"]
    }
    
    return jsonify({
        "status": "success",
        "tools": tools_by_agent
    })

@app.route('/<path:path>')
def serve_static(path):
    """Serve arquivos estáticos para desenvolvimento"""
    return send_from_directory('.', path)

def generate_suggestions(agent, message):
    """Gera sugestões contextuais baseadas no agente e na mensagem"""
    suggestions = {
        "gabriel": [
            "Como posso integrar meu sistema com APIs externas?",
            "Quais são as melhores práticas para ETL?",
            "Vocês oferecem conectores prontos para sistemas populares?"
        ],
        "luna": [
            "Como a metodologia ágil pode ajudar meu projeto?",
            "Quais métricas devo monitorar no meu projeto?",
            "Como posso melhorar o gerenciamento de recursos?"
        ],
        "humberto": [
            "Como calcular o ROI da implementação?",
            "Quais são os custos típicos desse tipo de projeto?",
            "Como apresentar o valor financeiro para os stakeholders?"
        ],
        "diego": [
            "Quais tecnologias vocês recomendam para minha arquitetura?",
            "Como implementar CI/CD no meu projeto?",
            "Quais padrões de design são mais adequados?"
        ],
        "iris": [
            "Como aumentar a conversão no meu site?",
            "Quais estratégias de SEO são mais efetivas hoje?",
            "Como medir o ROI das campanhas de marketing?"
        ],
        "valen": [
            "Como proteger dados sensíveis no sistema?",
            "Quais são os requisitos da LGPD para nosso caso?",
            "Como implementar autenticação segura?"
        ]
    }
    
    # Retornar sugestões para o agente específico ou genéricas
    return suggestions.get(agent, ["Como posso ajudar?", "Pode explicar melhor?", "Precisa de exemplos?"])

def fallback_response(agent, message, session_id, error=None):
    """Gera uma resposta de fallback em caso de erro ou indisponibilidade da IA"""
    # Personalidades dos agentes para fallback
    personalities = {
        "gabriel": "Especialista em integração de sistemas, prático e direto",
        "luna": "Especialista em gestão de projetos, organizada e estratégica",
        "humberto": "Consultor financeiro, analítico e preciso",
        "diego": "Desenvolvedor de software, técnico e inovador",
        "iris": "Especialista em marketing, criativa e orientada a resultados",
        "valen": "Especialista em segurança, meticulosa e preventiva"
    }
    
    # Criar uma resposta que indique uso de fallback mas ainda seja útil
    return jsonify({
        "agent": agent,
        "message": message,
        "response": f"Olá! Sou {agent}, {personalities.get(agent, 'especialista')} da JGNEXT. " +
                    f"Entendi sua mensagem sobre '{message[:30]}{'...' if len(message) > 30 else ''}'. " +
                    "Estamos com grande demanda no momento, mas posso ajudar com informações iniciais " +
                    "enquanto nossos especialistas preparam uma resposta mais detalhada. " +
                    f"Por favor, poderia detalhar mais o que precisa sobre este assunto?",
        "session_id": session_id,
        "timestamp": datetime.now().isoformat(),
        "suggestions": generate_suggestions(agent, message),
        "fallback_used": True,
        "error_info": error if DEBUG_MODE else None
    })

def patch_chat_ai_backend():
    """Adiciona a função process_message ao módulo chat_ai_backend se não existir"""
    if IA_MODULE_AVAILABLE and not hasattr(chat_ai_backend, 'process_message'):
        logger.info("Adicionando função process_message ao módulo chat_ai_backend")
        
        def process_message(agent, message, session_id=None, history=None):
            """Função adaptadora para o formato do módulo existente"""
            try:
                # Tentar usar a função mais específica disponível
                if hasattr(chat_ai_backend, 'generate_response'):
                    response = chat_ai_backend.generate_response(agent, message, history)
                elif hasattr(chat_ai_backend, 'chat'):
                    response = chat_ai_backend.chat(message=message, agent=agent)
                else:
                    # Fallback para API simples
                    return {
                        "agent": agent,
                        "response": f"Estou processando sua mensagem: '{message}'",
                        "session_id": session_id
                    }
                
                # Padronizar formato da resposta
                if isinstance(response, str):
                    return {
                        "agent": agent,
                        "response": response,
                        "session_id": session_id
                    }
                elif isinstance(response, dict):
                    # Garantir campos mínimos
                    if "response" not in response:
                        response["response"] = f"[Resposta do agente {agent}]"
                    if "agent" not in response:
                        response["agent"] = agent
                    if "session_id" not in response:
                        response["session_id"] = session_id
                    return response
                else:
                    raise ValueError(f"Formato de resposta não suportado: {type(response)}")
                    
            except Exception as e:
                logger.error(f"Erro ao processar mensagem: {str(e)}")
                return {
                    "agent": agent,
                    "response": "Desculpe, ocorreu um erro ao processar sua mensagem.",
                    "error": str(e),
                    "session_id": session_id
                }
        
        # Adicionar a função ao módulo
        chat_ai_backend.process_message = process_message

# Inicialização
if __name__ == '__main__':
    try:
        # Tentar aplicar patch no módulo de IA se necessário
        if IA_MODULE_AVAILABLE:
            patch_chat_ai_backend()
            
        # Iniciar servidor
        print(f"🚀 JGNEXT AI Server iniciando na porta {SERVER_PORT}...")
        print(f"📝 Logs disponíveis em servidor_ai.log")
        print(f"🧠 Módulo de IA: {'✅ Disponível' if IA_MODULE_AVAILABLE else '❌ Indisponível (usando fallback)'}")
        print(f"👤 Agentes disponíveis: {', '.join(ALLOWED_AGENTS)}")
        print(f"🌐 Interface acessível em http://localhost:{SERVER_PORT}/")
        print(f"⚠️ Modo debug: {'Ativado' if DEBUG_MODE else 'Desativado'}")
        print("\nUse Ctrl+C para encerrar o servidor")
        
        # Iniciar servidor em thread separada para permitir logging contínuo
        threading.Thread(target=app.run, kwargs={
            'host': '0.0.0.0', 
            'port': SERVER_PORT, 
            'debug': False, 
            'use_reloader': False
        }).start()
        
        # Loop principal para manter servidor vivo e permitir estatísticas
        try:
            while True:
                time.sleep(60)
                logger.info(f"Servidor ativo: {request_stats['total_requests']} requisições processadas")
        except KeyboardInterrupt:
            print("\n⚠️ Encerrando servidor...")
            
    except Exception as e:
        logger.error(f"Erro fatal: {str(e)}")
        logger.error(traceback.format_exc())
        print(f"❌ Erro fatal ao iniciar servidor: {str(e)}")
        sys.exit(1)
