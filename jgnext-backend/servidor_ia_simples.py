from flask import Flask, request, jsonify
from flask_cors import CORS
import logging
import os
import sys
import json
import importlib.util
import traceback
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Carregar chaves diretamente do arquivo chat_ai_backend.py
def carregar_configuracoes():
    try:
        # Método 1: Importação dinâmica do arquivo
        if os.path.exists('chat_ai_backend.py'):
            # Carrega o módulo de forma segura
            spec = importlib.util.spec_from_file_location("chat_ai_backend", "chat_ai_backend.py")
            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                
                # Verificar se API_KEYS existe no módulo
                if hasattr(module, 'API_KEYS'):
                    print("✅ Chaves de API carregadas com sucesso do chat_ai_backend.py")
                    return {
                        'api_keys': module.API_KEYS,
                        'agents': module.AGENTS if hasattr(module, 'AGENTS') else {}
                    }
        
        # Se chegou aqui, não conseguiu carregar
        print("⚠️ Não foi possível carregar configurações do chat_ai_backend.py")
        return {
            'api_keys': {
                "openai_gpt35": "sk-sua-chave-aqui",
                "openai_gpt4": "sk-sua-chave-aqui",
                "groq_llama3": "",
                "anthropic_claude": "",
                "mistral_ai": "",
                "ollama_local": "http://localhost:11434"
            },
            'agents': {}
        }
    except Exception as e:
        print(f"❌ Erro ao carregar configurações: {str(e)}")
        traceback.print_exc()
        return {
            'api_keys': {},
            'agents': {}
        }

# Carregar configurações
config = carregar_configuracoes()
API_KEYS = config['api_keys']
AGENTS_CONFIG = config['agents']

print("\n=== CHAVES DISPONÍVEIS ===")
for provider, key in API_KEYS.items():
    status = "✅ Configurada" if key and key != "sk-sua-chave-aqui" else "❌ Não configurada"
    print(f"{provider}: {status}")
print("========================\n")

@app.route('/')
def index():
    return jsonify({
        "status": "online",
        "message": "Servidor de IA JGNEXT funcionando",
        "providers": [k for k, v in API_KEYS.items() if v and v != "sk-sua-chave-aqui"]
    })

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        # Extrair dados da requisição
        data = request.json
        if not data:
            return jsonify({"error": "Dados inválidos"}), 400
        
        # Obter informações básicas
        agent_id = data.get('agent', 'gabriel').lower()
        message = data.get('message', '')
        history = data.get('history', [])
        complexity = data.get('complexity', 'simple')  # "simple" ou "complex"
        
        # Determinar o melhor modelo com base no conteúdo e histórico
        if len(message) > 100 or len(history) > 3 or any(keyword in message.lower() for keyword in ['complexo', 'detalhado', 'explique', 'análise']):
            complexity = 'complex'
        
        # Gerar resposta com o modelo apropriado
        response = generate_response(agent_id, message, complexity)
        
        # Retornar resposta
        return jsonify({
            "agent": agent_id,
            "response": response,
            "complexity": complexity,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Erro ao processar chat: {str(e)}")
        traceback.print_exc()
        return jsonify({"error": str(e), "response": "Ocorreu um erro ao processar sua solicitação."}), 500

def generate_response(agent, message, complexity='simple'):
    """Gera resposta baseada no agente e complexidade"""
    try:
        # Determinar provedor e modelo com base nas configurações do agente
        provider = None
        model = None
        system_prompt = ""
        
        # Tentar obter do arquivo de configuração
        if agent in AGENTS_CONFIG:
            agent_config = AGENTS_CONFIG[agent]
            if complexity in agent_config.get('models', {}):
                model_config = agent_config['models'][complexity]
                provider = model_config.get('provider')
                model = model_config.get('model')
            system_prompt = agent_config.get('system_prompt', '')
        
        # Fallback para configurações padrão
        if not provider or not model:
            if complexity == 'complex':
                provider = "openai_gpt4"
                model = "gpt-4"
            else:
                provider = "openai_gpt35"
                model = "gpt-3.5-turbo"
        
        # Definir prompt padrão se não foi encontrado
        if not system_prompt:
            personas = {
                "gabriel": "especialista em integração de sistemas, prático e direto",
                "luna": "gerente de projetos, organizada e estratégica",
                "humberto": "consultor financeiro, analítico e preciso",
                "diego": "arquiteto de software, técnico e inovador",
                "iris": "especialista em marketing digital, criativa e orientada a resultados",
                "valen": "especialista em segurança digital, meticulosa e preventiva"
            }
            system_prompt = f"Você é {agent}, {personas.get(agent, 'especialista')} da JGNEXT. Responda como um profissional especializado falando diretamente com um cliente potencial. Seja direto e objetivo, focado em resolver o problema do cliente."
        
        # Obter resposta do modelo apropriado
        if provider == "openai_gpt35" or provider == "openai_gpt4":
            return call_openai(model, system_prompt, message)
        elif provider == "groq_llama3":
            return call_groq(model, system_prompt, message)
        elif provider == "anthropic_claude":
            return call_anthropic(model, system_prompt, message)
        elif provider == "mistral_ai":
            return call_mistral(model, system_prompt, message)
        else:
            # Fallback para OpenAI
            return call_openai("gpt-3.5-turbo", system_prompt, message)
    
    except Exception as e:
        logger.error(f"Erro ao gerar resposta: {str(e)}")
        traceback.print_exc()
        return f"Não foi possível processar sua mensagem no momento. Por favor, tente novamente."

def call_openai(model, system_prompt, user_message):
    """Chamar API da OpenAI"""
    try:
        import requests
        import json
        
        # Determinar qual chave usar
        if "gpt-4" in model:
            api_key = API_KEYS.get("openai_gpt4")
        else:
            api_key = API_KEYS.get("openai_gpt35")
        
        if not api_key or api_key.startswith("sk-sua-chave"):
            return "Serviço temporariamente indisponível. Entre em contato com o suporte."
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
        
        data = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            "temperature": 0.7
        }
        
        response = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers=headers,
            json=data,
            timeout=30
        )
        
        if response.status_code == 200:
            return response.json()["choices"][0]["message"]["content"]
        else:
            logger.error(f"Erro OpenAI: {response.text}")
            return "Não foi possível processar sua solicitação no momento."
    
    except Exception as e:
        logger.error(f"Erro ao chamar OpenAI: {str(e)}")
        return "Serviço temporariamente indisponível."

def call_groq(model, system_prompt, user_message):
    """Chamar API da Groq"""
    try:
        import requests
        
        api_key = API_KEYS.get("groq_llama3")
        if not api_key:
            return "Serviço temporariamente indisponível. Entre em contato com o suporte."
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
        
        data = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ]
        }
        
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers=headers,
            json=data,
            timeout=30
        )
        
        if response.status_code == 200:
            return response.json()["choices"][0]["message"]["content"]
        else:
            logger.error(f"Erro Groq: {response.text}")
            return "Não foi possível processar sua solicitação no momento."
    
    except Exception as e:
        logger.error(f"Erro ao chamar Groq: {str(e)}")
        return "Serviço temporariamente indisponível."

def call_anthropic(model, system_prompt, user_message):
    """Chamar API da Anthropic (Claude)"""
    try:
        import requests
        
        api_key = API_KEYS.get("anthropic_claude")
        if not api_key:
            return "Serviço temporariamente indisponível. Entre em contato com o suporte."
        
        headers = {
            "Content-Type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01"
        }
        
        data = {
            "model": model,
            "system": system_prompt,
            "messages": [
                {"role": "user", "content": user_message}
            ],
            "max_tokens": 1000
        }
        
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers=headers,
            json=data,
            timeout=30
        )
        
        if response.status_code == 200:
            return response.json()["content"][0]["text"]
        else:
            logger.error(f"Erro Anthropic: {response.text}")
            return "Não foi possível processar sua solicitação no momento."
    
    except Exception as e:
        logger.error(f"Erro ao chamar Anthropic: {str(e)}")
        return "Serviço temporariamente indisponível."

def call_mistral(model, system_prompt, user_message):
    """Chamar API da Mistral AI"""
    try:
        import requests
        
        api_key = API_KEYS.get("mistral_ai")
        if not api_key:
            return "Serviço temporariamente indisponível. Entre em contato com o suporte."
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
        
        data = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ]
        }
        
        response = requests.post(
            "https://api.mistral.ai/v1/chat/completions",
            headers=headers,
            json=data,
            timeout=30
        )
        
        if response.status_code == 200:
            return response.json()["choices"][0]["message"]["content"]
        else:
            logger.error(f"Erro Mistral: {response.text}")
            return "Não foi possível processar sua solicitação no momento."
    
    except Exception as e:
        logger.error(f"Erro ao chamar Mistral: {str(e)}")
        return "Serviço temporariamente indisponível."

if __name__ == "__main__":
    print("🚀 Servidor de IA JGNEXT iniciando na porta 5001...")
    print(f"📝 Acessível em http://localhost:5001")
    
    try:
        app.run(host="0.0.0.0", port=5001)
