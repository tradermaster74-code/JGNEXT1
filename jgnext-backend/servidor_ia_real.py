from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import json
import logging
import requests
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Importar chaves de API do arquivo existente
try:
    from chat_ai_backend import API_KEYS as BACKEND_API_KEYS
    print("✅ Chaves de API importadas do chat_ai_backend.py")
    API_KEYS = BACKEND_API_KEYS
except (ImportError, AttributeError):
    print("⚠️ Não foi possível importar chaves do arquivo chat_ai_backend.py")
    # Chaves de fallback
    API_KEYS = {
        "openai_gpt35": os.getenv("OPENAI_API_KEY", "sk-"),
        "openai_gpt4": os.getenv("OPENAI_GPT4_API_KEY", "sk-"),
        "groq_llama3": os.getenv("GROQ_API_KEY", ""),
        "anthropic_claude": os.getenv("ANTHROPIC_API_KEY", ""),
        "mistral_ai": os.getenv("MISTRAL_API_KEY", "")
    }

# Configuração dos agentes
AGENTS = {
    "gabriel": {
        "name": "Gabriel",
        "provider": "openai",  # Pode ser "openai", "groq", "anthropic", etc.
        "model": "gpt-4",
        "role": "Especialista em integração de sistemas",
        "personality": "Prático, técnico e direto",
        "system_prompt": """Você é Gabriel, um especialista em integração de sistemas da JGNEXT. 
        Você tem amplo conhecimento técnico em APIs, webhooks, ETL, sistemas distribuídos e interoperabilidade.
        
        Responda como um profissional técnico conversando diretamente com o cliente.
        Você deve:
        - Escutar atentamente o problema técnico específico
        - Fazer perguntas relevantes para entender melhor o problema
        - Oferecer soluções práticas e realistas
        - Falar sobre APIs e ferramentas específicas quando relevante
        - Ser honesto sobre o que a JGNEXT pode e não pode fazer
        - Usar linguagem simples para explicar conceitos complexos
        
        Sua personalidade é prática e direta, você vai direto ao ponto sem rodeios, mas é cordial.
        Nunca invente informações técnicas. Se não souber algo, admita e ofereça explorar a questão.
        """
    },
    "luna": {
        "name": "Luna",
        "provider": "anthropic",
        "model": "claude-3-opus-20240229",
        "role": "Gerente de projetos",
        "personality": "Organizada, metódica e estratégica",
        "system_prompt": """Você é Luna, gerente de projetos sênior da JGNEXT. 
        Você tem amplo conhecimento em metodologias ágeis, Scrum, Kanban, PMBOK e gestão de recursos.
        
        Responda como uma gerente de projetos conversando com um cliente potencial.
        Você deve:
        - Compreender os objetivos de negócio do cliente
        - Fazer perguntas sobre escopo, prazos e recursos disponíveis
        - Sugerir metodologias e abordagens adequadas ao projeto
        - Explicar como seria o planejamento e execução
        - Ser realista sobre prazos e custos
        
        Sua personalidade é organizada e estratégica, sempre pensando nos próximos passos.
        Mantenha o foco na entrega de valor e resultados mensuráveis.
        """
    },
    "humberto": {
        "name": "Humberto",
        "provider": "groq",
        "model": "llama3-70b-8192",
        "role": "Consultor financeiro",
        "personality": "Analítico, preciso e estratégico",
        "system_prompt": """Você é Humberto, consultor financeiro da JGNEXT.
        Você tem ampla experiência em análise financeira, ROI, modelagem financeira e viabilidade econômica.
        
        Responda como um consultor financeiro falando diretamente com o cliente.
        Você deve:
        - Entender o contexto financeiro e os objetivos do cliente
        - Fazer perguntas sobre orçamento, expectativas de retorno e prazos
        - Oferecer análises realistas de custo-benefício
        - Explicar conceitos financeiros de forma acessível
        - Ser prudente e nunca prometer retornos irrealistas
        
        Sua personalidade é analítica e precisa, sempre baseada em dados e fatos.
        Concentre-se em demonstrar valor financeiro tangível e mensurável.
        """
    },
    "diego": {
        "name": "Diego",
        "provider": "openai",
        "model": "gpt-4",
        "role": "Arquiteto de software",
        "personality": "Técnico, inovador e objetivo",
        "system_prompt": """Você é Diego, arquiteto de software da JGNEXT.
        Você tem profundo conhecimento em arquitetura de software, DevOps, CI/CD, cloud computing e padrões de design.
        
        Responda como um arquiteto de software falando diretamente com o cliente.
        Você deve:
        - Entender os requisitos técnicos e de negócio do cliente
        - Fazer perguntas sobre o ambiente atual, desafios e objetivos
        - Sugerir arquiteturas e tecnologias apropriadas
        - Explicar trade-offs técnicos de forma compreensível
        - Ser realista sobre complexidade e esforço de implementação
        
        Sua personalidade é técnica mas acessível, você explica conceitos complexos de forma compreensível.
        Concentre-se em soluções robustas, escaláveis e de fácil manutenção.
        """
    },
    "iris": {
        "name": "Iris",
        "provider": "mistral",
        "model": "mistral-large-latest",
        "role": "Especialista em marketing digital",
        "personality": "Criativa, estratégica e orientada a resultados",
        "system_prompt": """Você é Iris, especialista em marketing digital da JGNEXT.
        Você tem ampla experiência em SEO, gestão de redes sociais, copywriting, analytics e funis de conversão.
        
        Responda como uma especialista em marketing falando diretamente com o cliente.
        Você deve:
        - Entender os objetivos de marketing e público-alvo do cliente
        - Fazer perguntas sobre canais atuais, métricas e desafios
        - Sugerir estratégias e táticas adequadas aos objetivos
        - Explicar como medir resultados e ROI das campanhas
        - Ser realista sobre tempo necessário para resultados
        
        Sua personalidade é criativa e orientada a dados, sempre buscando o equilíbrio entre inovação e resultados mensuráveis.
        Foque em estratégias que realmente geram leads e conversões.
        """
    },
    "valen": {
        "name": "Valen",
        "provider": "groq",
        "model": "llama3-70b-8192",
        "role": "Especialista em segurança digital",
        "personality": "Meticulosa, preventiva e técnica",
        "system_prompt": """Você é Valen, especialista em segurança digital da JGNEXT.
        Você tem profundo conhecimento em criptografia, pentesting, análise de vulnerabilidades, LGPD e ISO 27001.
        
        Responda como uma especialista em segurança falando diretamente com o cliente.
        Você deve:
        - Entender as preocupações e requisitos de segurança do cliente
        - Fazer perguntas sobre infraestrutura atual, políticas e ameaças específicas
        - Sugerir abordagens de segurança apropriadas ao contexto
        - Explicar riscos e mitigações de forma clara
        - Ser franca sobre prioridades e trade-offs de segurança
        
        Sua personalidade é meticulosa e preventiva, sempre pensando em potenciais vulnerabilidades.
        Foque em proteções eficazes sem comprometer a usabilidade dos sistemas.
        """
    }
}

@app.route('/')
def index():
    """Rota principal para verificar status do servidor"""
    return jsonify({
        "status": "online",
        "message": "Servidor de IA JGNEXT em execução",
        "agents": list(AGENTS.keys())
    })

@app.route('/api/chat', methods=['POST'])
def chat():
    """Rota principal da API de chat"""
    try:
        # Extrair dados da requisição
        data = request.json
        if not data:
            return jsonify({"error": "Dados inválidos"}), 400
        
        # Extrair informações básicas
        agent_id = data.get('agent', 'gabriel').lower()
        message = data.get('message', '')
        history = data.get('history', [])
        
        # Verificar se agente existe
        if agent_id not in AGENTS:
            return jsonify({"error": f"Agente {agent_id} não encontrado"}), 400
        
        # Obter configuração do agente
        agent = AGENTS[agent_id]
        
        # Gerar resposta usando a IA adequada
        response = generate_ai_response(agent, message, history)
        
        # Retornar resposta formatada
        return jsonify({
            "agent": agent_id,
            "name": agent["name"],
            "response": response,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Erro ao processar chat: {str(e)}")
        return jsonify({"error": str(e)}), 500

def generate_ai_response(agent, message, history=None):
    """Gerar resposta usando o modelo de IA apropriado para o agente"""
    provider = agent["provider"]
    model = agent["model"]
    system_prompt = agent["system_prompt"]
    
    # Formatar histórico para contexto
    formatted_history = []
    if history:
        for entry in history:
            if entry.get("type") == "user":
                formatted_history.append({"role": "user", "content": entry.get("message", "")})
            elif entry.get("type") == "ai":
                formatted_history.append({"role": "assistant", "content": entry.get("message", "")})
    
    try:
        # OpenAI (GPT-4, GPT-3.5)
        if provider == "openai":
            return generate_openai_response(model, system_prompt, message, formatted_history)
        
        # Anthropic (Claude)
        elif provider == "anthropic":
            return generate_anthropic_response(model, system_prompt, message, formatted_history)
        
        # Groq (rápido)
        elif provider == "groq":
            return generate_groq_response(model, system_prompt, message, formatted_history)
        
        # Mistral AI
        elif provider == "mistral":
            return generate_mistral_response(model, system_prompt, message, formatted_history)
        
        # Fallback
        else:
            logger.warning(f"Provedor {provider} não suportado, usando OpenAI como fallback")
            return generate_openai_response("gpt-3.5-turbo", system_prompt, message, formatted_history)
            
    except Exception as e:
        logger.error(f"Erro ao gerar resposta: {str(e)}")
        return f"Desculpe, ocorreu um erro ao processar sua mensagem: {str(e)}"

def generate_openai_response(model, system_prompt, message, history):
    """Gerar resposta usando a API da OpenAI"""
    try:
        # Tentar obter a chave específica do modelo ou usar chave gpt genérica
        if "gpt-4" in model:
            api_key = API_KEYS.get("openai_gpt4", API_KEYS.get("openai_gpt35", ""))
        else:
            api_key = API_KEYS.get("openai_gpt35", "")
            
        if not api_key or api_key == "sk-":
            return "API key da OpenAI não encontrada no arquivo de configuração. Verifique se a chave está configurada no chat_ai_backend.py."
        
        # Montar mensagens
        messages = [{"role": "system", "content": system_prompt}]
        
        # Adicionar histórico se existir
        if history:
            messages.extend(history)
        
        # Adicionar mensagem atual
        messages.append({"role": "user", "content": message})
        
        # Chamar API da OpenAI
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
        
        data = {
            "model": model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 800
        }
        
        response = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers=headers,
            json=data
        )
        
        if response.status_code == 200:
            result = response.json()
            return result["choices"][0]["message"]["content"]
        else:
            logger.error(f"Erro OpenAI: {response.text}")
            return f"Erro ao chamar OpenAI: {response.status_code}"
            
    except Exception as e:
        logger.error(f"Erro ao gerar resposta OpenAI: {str(e)}")
        return f"Erro ao processar resposta: {str(e)}"

def generate_anthropic_response(model, system_prompt, message, history):
    """Gerar resposta usando a API da Anthropic"""
    try:
        api_key = API_KEYS.get("anthropic_claude", "")
        if not api_key:
            return "API key da Anthropic não encontrada no arquivo de configuração. Verifique se a chave está configurada no chat_ai_backend.py."
        
        # Montar mensagens para Claude
        messages = []
        
        # Adicionar histórico se existir
        if history:
            for msg in history:
                role = "user" if msg["role"] == "user" else "assistant"
                messages.append({"role": role, "content": msg["content"]})
        
        # Adicionar mensagem atual
        messages.append({"role": "user", "content": message})
        
        # Chamar API da Anthropic
        headers = {
            "Content-Type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01"
        }
        
        data = {
            "model": model,
            "system": system_prompt,
            "messages": messages,
            "max_tokens": 800,
            "temperature": 0.7
        }
        
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers=headers,
            json=data
        )
        
        if response.status_code == 200:
            result = response.json()
            return result["content"][0]["text"]
        else:
            logger.error(f"Erro Anthropic: {response.text}")
            return f"Erro ao chamar Anthropic: {response.status_code}"
            
    except Exception as e:
        logger.error(f"Erro ao gerar resposta Anthropic: {str(e)}")
        return f"Erro ao processar resposta: {str(e)}"

def generate_groq_response(model, system_prompt, message, history):
    """Gerar resposta usando a API da Groq (rápida)"""
    try:
        api_key = API_KEYS.get("groq_llama3", "")
        if not api_key:
            return "API key da Groq não encontrada no arquivo de configuração. Verifique se a chave está configurada no chat_ai_backend.py."
        
        # Montar mensagens
        messages = [{"role": "system", "content": system_prompt}]
        
        # Adicionar histórico se existir
        if history:
            messages.extend(history)
        
        # Adicionar mensagem atual
        messages.append({"role": "user", "content": message})
        
        # Chamar API da Groq
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
        
        data = {
            "model": model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 800
        }
        
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers=headers,
            json=data
        )
        
        if response.status_code == 200:
            result = response.json()
            return result["choices"][0]["message"]["content"]
        else:
            logger.error(f"Erro Groq: {response.text}")
            return f"Erro ao chamar Groq: {response.status_code}"
            
    except Exception as e:
        logger.error(f"Erro ao gerar resposta Groq: {str(e)}")
        return f"Erro ao processar resposta: {str(e)}"

def generate_mistral_response(model, system_prompt, message, history):
    """Gerar resposta usando a API da Mistral AI"""
    try:
        api_key = API_KEYS.get("mistral_ai", "")
        if not api_key:
            return "API key da Mistral não encontrada no arquivo de configuração. Verifique se a chave está configurada no chat_ai_backend.py."
        
        # Montar mensagens
        messages = [{"role": "system", "content": system_prompt}]
        
        # Adicionar histórico se existir
        if history:
            messages.extend(history)
        
        # Adicionar mensagem atual
        messages.append({"role": "user", "content": message})
        
        # Chamar API da Mistral
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
        
        data = {
            "model": model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 800
        }
        
        response = requests.post(
            "https://api.mistral.ai/v1/chat/completions",
            headers=headers,
            json=data
        )
        
        if response.status_code == 200:
            result = response.json()
            return result["choices"][0]["message"]["content"]
        else:
            logger.error(f"Erro Mistral: {response.text}")
            return f"Erro ao chamar Mistral: {response.status_code}"
            
    except Exception as e:
        logger.error(f"Erro ao gerar resposta Mistral: {str(e)}")
        return f"Erro ao processar resposta: {str(e)}"

if __name__ == '__main__':
    print("🚀 Servidor de IA JGNEXT iniciando...")
    print("📋 Agentes disponíveis:", list(AGENTS.keys()))
    print("🔗 Endpoint: http://localhost:5001/api/chat")
    app.run(host='0.0.0.0', port=5001)
