# Funções stub para provedores adicionais
def call_cohere_api(model, api_key, messages):
    # TODO: Implementar chamada real à API Cohere
    return "[Cohere] Função não implementada."

def call_huggingface_api(model, api_key, messages):
    # TODO: Implementar chamada real à API HuggingFace
    return "[HuggingFace] Função não implementada."

def call_together_api(model, api_key, messages):
    # TODO: Implementar chamada real à API Together
    return "[Together] Função não implementada."
from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import os
import json
import logging
from models.api_credential import APICredential

# Configuração de logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Permitir CORS para desenvolvimento

def get_api_key(service):
    # Primeiro tentar ler do banco via SQLAlchemy (se a tabela existir e o ORM estiver configurado)
    try:
        cred = APICredential.query.filter_by(service=service).first()
        if cred and cred.api_key:
            return cred.api_key
    except Exception:
        # Se ocorrer qualquer erro (ex: tabela não existe), cair para o fallback de arquivo
        pass

    # Fallback: ler arquivo local `ai_keys.json` (útil para testes locais)
    try:
        base = os.path.dirname(__file__)
        keys_path = os.path.join(base, 'ai_keys.json')
        if os.path.exists(keys_path):
            with open(keys_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # suportar chaves tanto por service exato quanto por alias comum
                if service in data and data[service]:
                    return data[service]
                # tentar aliases (ex: openai_gpt35, openai_gpt4 -> openai)
                for alias in [service, service.split('_')[0], service.replace('_gpt35','openai')]:
                    if alias in data and data[alias]:
                        return data[alias]
    except Exception:
        pass

    return None

# Mapeamento de agentes para modelos e personalidades
AGENTS = {
    "gabriel": {
        "provider": "auto_select",  # Sistema escolherá o provedor ideal automaticamente
        "models": {
            "simple": {"provider": "openai_gpt35", "model": "gpt-3.5-turbo"},
            "complex": {"provider": "openai_gpt4", "model": "gpt-4"},
            "fallback": {"provider": "groq_llama3", "model": "llama3-8b-8192"}
        },
        "system_prompt": "Você é Gabriel, especialista em integração de sistemas da JGNEXT. Você é prático, técnico e direto, com amplo conhecimento em APIs, webhooks, e conexões entre plataformas. Responda como se você fosse um especialista humano falando com um cliente, de forma profissional mas natural."
    },
    "luna": {
        "provider": "auto_select",
        "models": {
            "simple": {"provider": "groq_llama3", "model": "llama3-8b-8192"},
            "complex": {"provider": "anthropic_claude", "model": "claude-2.1"},
            "fallback": {"provider": "openai_gpt35", "model": "gpt-3.5-turbo"}
        },
        "system_prompt": "Você é Luna, especialista em gestão de projetos da JGNEXT. Você é organizada, estratégica e atenta a detalhes, com ampla experiência em metodologias ágeis e tradicionais. Responda como se fosse uma especialista humana falando com um cliente, de forma profissional mas calorosa."
    },
    "humberto": {
        "provider": "auto_select",
        "models": {
            "simple": {"provider": "mistral_ai", "model": "mistral-small"},
            "complex": {"provider": "openai_gpt4", "model": "gpt-4"},
            "fallback": {"provider": "openai_gpt35", "model": "gpt-3.5-turbo"}
        },
        "system_prompt": "Você é Humberto, consultor financeiro da JGNEXT. Você é analítico, preciso e orientado a resultados, com conhecimento profundo em ROI, análise de custos e planejamento financeiro. Responda como se fosse um especialista humano falando com um cliente."
    },
    "diego": {
        "provider": "auto_select",
        "models": {
            "simple": {"provider": "groq_llama3", "model": "llama3-8b-8192"},
            "complex": {"provider": "openai_gpt4", "model": "gpt-4"},
            "fallback": {"provider": "ollama_local", "model": "codellama:7b"}
        },
        "system_prompt": "Você é Diego, desenvolvedor de software da JGNEXT. Você é técnico, criativo e focado em soluções, com experiência em várias linguagens e frameworks. Responda como se fosse um especialista humano falando com um cliente, com um tom jovem e entusiástico."
    },
    "iris": {
        "provider": "auto_select",
        "models": {
            "simple": {"provider": "openai_gpt35", "model": "gpt-3.5-turbo"},
            "complex": {"provider": "anthropic_claude", "model": "claude-2.1"},
            "fallback": {"provider": "mistral_ai", "model": "mistral-small"}
        },
        "system_prompt": "Você é Iris, especialista em marketing digital da JGNEXT. Você é criativa, estratégica e orientada a dados, com conhecimento em SEO, mídias sociais e geração de leads. Responda como se fosse uma especialista humana falando com um cliente."
    },
    "valen": {
        "provider": "auto_select",
        "models": {
            "simple": {"provider": "groq_llama3", "model": "llama3-8b-8192"},
            "complex": {"provider": "openai_gpt4", "model": "gpt-4"},
            "fallback": {"provider": "openai_gpt35", "model": "gpt-3.5-turbo"}
        },
        "system_prompt": "Você é Valen, especialista em segurança de sistemas da JGNEXT. Você é meticulosa, proativa e focada em proteção, com conhecimento em cibersegurança, LGPD e protocolos de segurança. Responda como se fosse uma especialista humana falando com um cliente."
    }
}

# Armazenamento de conversas (em memória - em produção usar banco de dados)
conversations = {}

def call_ai_api(agent_for_api, messages):
    """
    Função central para chamada de IA, roteando para o provedor correto.
    Sempre garante que 'model' e 'provider' estejam presentes.
    """
    provider = agent_for_api.get('provider', 'openai_gpt35')
    model = agent_for_api.get('model', 'gpt-3.5-turbo')
    # Segurança extra: nunca permita valores vazios
    if not provider:
        provider = 'openai_gpt35'
    if not model:
        model = 'gpt-3.5-turbo'
    # Roteamento para provedores
    if provider.startswith('openai'):
        return call_openai_api(model, messages)
    elif provider.startswith('groq'):
        return call_groq_api(model, messages)
    elif provider.startswith('anthropic'):
        return call_anthropic_api(model, messages)
    elif provider == 'mistral_ai':
        # Fallback para OpenAI se não implementado
        return call_openai_api('gpt-3.5-turbo', messages)
    elif provider == 'ollama_local':
        return "Ollama local não implementado neste backend. Configure Ollama para uso local."
    elif provider == "cohere":
        api_key = get_api_key('cohere')
        return call_cohere_api(model, api_key, messages)
    elif provider == "huggingface":
        api_key = get_api_key('huggingface')
        return call_huggingface_api(model, api_key, messages)
    elif provider == "together":
        api_key = get_api_key('together')
        return call_together_api(model, api_key, messages)
    else:
        logger.error(f"Provedor não suportado: {provider}")
        return "Erro: Provedor de IA não configurado corretamente"

@app.route('/')
def home():
    return "API JGNEXT IA em execução"

@app.route('/api/chat', methods=['POST'])
def chat():
    # Não usar try sem except/finally, pois causa erro de sintaxe
        data = request.json
        agent_name = data.get('agent', 'gabriel')
        message = data.get('message', '')
        session_id = data.get('session_id', 'default')
        
        logger.info(f"Recebida mensagem para {agent_name}: {message[:30]}...")
        
        # Verificar se o agente existe
        if agent_name not in AGENTS:
            return jsonify({"error": f"Agente {agent_name} não encontrado"}), 404
        
        agent = AGENTS[agent_name]
        # Selecionar modelo correto para o agente
        if len(message) > 120 or any(word in message.lower() for word in ['análise', 'estratégia', 'planejamento', 'financeiro', 'segurança', 'implementação']):
            model_cfg = agent['models'].get('complex')
        else:
            model_cfg = agent['models'].get('simple')
        if not model_cfg:
            model_cfg = agent['models'].get('fallback')
        # Fallback global se não encontrar nenhum modelo ou campo 'model'
        if not model_cfg:
            model_cfg = {'provider': 'openai_gpt35', 'model': 'gpt-3.5-turbo'}
        if not model_cfg.get('model'):
            model_cfg['model'] = 'gpt-3.5-turbo'
        if not model_cfg.get('provider'):
            model_cfg['provider'] = 'openai_gpt35'
        agent_for_api = {
            'provider': model_cfg.get('provider', 'openai_gpt35'),
            'model': model_cfg.get('model', 'gpt-3.5-turbo'),
            'system_prompt': agent.get('system_prompt', 'Você é um agente JGNEXT. Responda de forma produtiva e proativa.')
        }
        print('[DEBUG] agent_for_api:', agent_for_api)
        if not agent_for_api['model'] or not agent_for_api['provider']:
            print('[ERROR] agent_for_api incompleto:', agent_for_api)
            return jsonify({'error': 'agent_for_api incompleto', 'agent_for_api': agent_for_api}), 500
        conversation_key = f"{session_id}_{agent_name}"
        if conversation_key not in conversations:
            conversations[conversation_key] = [
                {"role": "system", "content": agent_for_api['system_prompt']}
            ]
        conversations[conversation_key].append({"role": "user", "content": message})
        if len(conversations[conversation_key]) > 20:
            system_prompt = conversations[conversation_key][0]
            conversations[conversation_key] = [system_prompt] + conversations[conversation_key][-19:]
        response = call_ai_api(agent_for_api, conversations[conversation_key])
        if response:
            conversations[conversation_key].append({"role": "assistant", "content": response})
        return jsonify({
            "agent": agent_name,
            "response": response,
            "success": bool(response)
        })

def call_openai_api(model, messages):
    """
    Chama a API da OpenAI
    """
    if model == "gpt-4":
        api_key = get_api_key("openai_gpt4")
    else:
        api_key = get_api_key("openai_gpt35")
    if not api_key or api_key == "sk-":
        logger.warning("Chave da OpenAI não configurada, usando resposta simulada")
        return "Estou em modo de demonstração pois a chave da API não está configurada. Para ativar a IA real, adicione sua chave no arquivo chat_ai_backend.py."
    
    try:
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
        data = {
            "model": model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 1000
        }
        
        response = requests.post(url, headers=headers, json=data, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        return result["choices"][0]["message"]["content"]
    
    except Exception as e:
        logger.error(f"Erro ao chamar OpenAI API: {str(e)}")
        return f"Desculpe, tive um problema ao processar sua solicitação: {str(e)}"

def call_groq_api(model, messages):
    """
    Chama a API da Groq
    """
    api_key = get_api_key("groq_llama3")
    if not api_key:
        return call_openai_api("gpt-3.5-turbo", messages)  # Fallback para OpenAI
    
    try:
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
        data = {
            "model": model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 1000
        }
        
        response = requests.post(url, headers=headers, json=data, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        return result["choices"][0]["message"]["content"]
    
    except Exception as e:
        logger.error(f"Erro ao chamar Groq API: {str(e)}")
        return f"Desculpe, tive um problema ao processar sua solicitação: {str(e)}"

def call_anthropic_api(model, messages):
    """
    Chama a API da Anthropic
    """
    api_key = get_api_key("anthropic_claude")
    if not api_key:
        return call_openai_api("gpt-3.5-turbo", messages)  # Fallback para OpenAI
    
    try:
        # Converter formato de mensagens OpenAI para Anthropic
        anthropic_messages = []
        for msg in messages:
            if msg["role"] == "system":
                system_content = msg["content"]
                continue
            anthropic_messages.append({
                "role": "assistant" if msg["role"] == "assistant" else "user",
                "content": msg["content"]
            })
        
        url = "https://api.anthropic.com/v1/messages"
        headers = {
            "Content-Type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01"
        }
        data = {
            "model": model,
            "messages": anthropic_messages,
            "system": system_content,
            "max_tokens": 1000
        }
        
        response = requests.post(url, headers=headers, json=data, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        return result["content"][0]["text"]
    
    except Exception as e:
        logger.error(f"Erro ao chamar Anthropic API: {str(e)}")
        return f"Desculpe, tive um problema ao processar sua solicitação: {str(e)}"

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    print("=" * 80)
    print(" 🚀 JGNEXT IA BACKEND INICIADO")
    print("=" * 80)
    print(" Servidor rodando em http://localhost:5001")
    print(" Para conectar uma IA real, adicione sua chave OpenAI no arquivo")
    print(" ATENÇÃO: O servidor está configurado para desenvolvimento local apenas!")
    print("=" * 80)
    app.run(host='0.0.0.0', port=5001, debug=True)
