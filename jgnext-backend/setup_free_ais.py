
"""
🤖 CONFIGURAÇÃO DE IAs GRATUITAS - JGNEXT
========================================
Script para configurar múltiplas IAs e maximizar lucro
"""

# 1. HUGGING FACE (Gratuito)
# Cadastre-se em: https://huggingface.co/
# Vá em: Settings > Access Tokens > New token
HUGGINGFACE_TOKEN = "hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

# 2. GROQ (6000 requests/dia GRATUITOS!)
# Cadastre-se em: https://console.groq.com/
# Muito rápido para LLMs (Llama2, Mixtral)
GROQ_API_KEY = "gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

# 3. TOGETHER AI ($25 créditos gratuitos)
# Cadastre-se em: https://api.together.xyz/
# Modelos open source hospedados
TOGETHER_API_KEY = "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

# 4. COHERE (1000 calls/mês gratuitos)
# Cadastre-se em: https://dashboard.cohere.ai/
# Bom para classificação e embeddings
COHERE_API_KEY = "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

# 5. OLLAMA (100% Local e Gratuito)
# Instale: https://ollama.ai/
# Execute: ollama pull llama2
# Execute: ollama serve

# 6. PERPLEXITY (Tier gratuito)
# Cadastre-se em: https://www.perplexity.ai/
PERPLEXITY_API_KEY = "pplx-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

# ESTRATÉGIA DE USO:
# Tarefas simples -> Groq/Hugging Face (GRATUITO)
# Tarefas médias -> Together AI/Cohere (GRATUITO até limite)
# Tarefas complexas -> Claude/OpenAI (PAGO)
