"""
Adaptador para conectar chat_ai_backend.py ao servidor web
Este módulo facilita a integração do backend de IA existente
"""

import os
import json
import logging
from datetime import datetime

# Tentar importar o chat_ai_backend existente
try:
    import chat_ai_backend
    print("✅ Backend de IA carregado com sucesso")
    IA_DISPONIVEL = True
except ImportError as e:
    print(f"❌ Erro ao importar backend de IA: {str(e)}")
    IA_DISPONIVEL = False

def process_chat_request(agent, message, history=None):
    """
    Função principal que o servidor web chama
    Adapta a interface para o chat_ai_backend.py
    """
    try:
        if not IA_DISPONIVEL:
            return fallback_response(agent, message)
            
        # Verificar qual função usar do chat_ai_backend
        if hasattr(chat_ai_backend, 'process_message'):
            return chat_ai_backend.process_message(agent, message, history=history)
        
        elif hasattr(chat_ai_backend, 'generate_response'):
            response = chat_ai_backend.generate_response(
                agent=agent, 
                message=message, 
                conversation_history=history
            )
            
            # Formatar resposta
            return {
                "agent": agent,
                "response": response,
                "timestamp": datetime.now().isoformat()
            }
            
        elif hasattr(chat_ai_backend, 'get_ai_response'):
            response = chat_ai_backend.get_ai_response(
                agent_name=agent,
                prompt=message
            )
            
            # Formatar resposta
            return {
                "agent": agent,
                "response": response,
                "timestamp": datetime.now().isoformat()
            }
            
        else:
            # Tentar encontrar qualquer função que possa processar uma mensagem
            for func_name in dir(chat_ai_backend):
                if callable(getattr(chat_ai_backend, func_name)) and not func_name.startswith('_'):
                    try:
                        func = getattr(chat_ai_backend, func_name)
                        # Tentar chamar a função com diferentes combinações de parâmetros
                        try:
                            response = func(agent=agent, message=message)
                        except:
                            try:
                                response = func(message=message, agent=agent)
                            except:
                                try:
                                    response = func(message)
                                except:
                                    continue
                                    
                        # Se chegou aqui, uma função funcionou
                        return {
                            "agent": agent,
                            "response": response if isinstance(response, str) else str(response),
                            "timestamp": datetime.now().isoformat(),
                            "function_used": func_name
                        }
                    except:
                        continue
            
            # Se nenhuma função funcionou, usar fallback
            return fallback_response(agent, message, error="Nenhuma função compatível encontrada no backend")
    
    except Exception as e:
        print(f"Erro ao processar mensagem: {str(e)}")
        return fallback_response(agent, message, error=str(e))

def fallback_response(agent, message, error=None):
    """Gera resposta de fallback se o backend falhar"""
    responses = {
        "gabriel": f"Sou Gabriel, especialista em integração. Estou analisando sua mensagem sobre '{message[:30]}...'",
        "luna": f"Sou Luna, gerente de projetos. Estou avaliando sua solicitação sobre '{message[:30]}...'",
        "humberto": f"Sou Humberto, consultor financeiro. Estou analisando sua questão sobre '{message[:30]}...'",
        "diego": f"Sou Diego, arquiteto de software. Estou avaliando sua pergunta sobre '{message[:30]}...'",
        "iris": f"Sou Iris, especialista em marketing. Estou analisando sua consulta sobre '{message[:30]}...'",
        "valen": f"Sou Valen, especialista em segurança. Estou verificando sua questão sobre '{message[:30]}...'"
    }
    
    return {
        "agent": agent,
        "response": responses.get(agent, f"Sou o agente {agent}. Estou processando sua mensagem."),
        "timestamp": datetime.now().isoformat(),
        "fallback": True,
        "error": error
    }

# Exportar a função para o chat_ai_backend
if IA_DISPONIVEL:
    if not hasattr(chat_ai_backend, 'process_chat_request'):
        chat_ai_backend.process_chat_request = process_chat_request
