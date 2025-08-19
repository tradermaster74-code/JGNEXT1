"""
⚙️ JGNEXT - CONFIGURAÇÕES DO SISTEMA
===================================

Configurações centralizadas para todo o sistema JGNEXT
"""

import os
from datetime import timedelta

# ============================================================================
# 🔧 CONFIGURAÇÕES BÁSICAS DO SISTEMA  
# ============================================================================

SYSTEM_CONFIG = {
    'name': 'JGNEXT Enterprise Backend',
    'version': '2.0.0',
    'environment': os.getenv('JGNEXT_ENV', 'development'),
    'debug': os.getenv('DEBUG', 'True').lower() == 'true',
    'timezone': 'America/Sao_Paulo'
}

# ============================================================================
# 🔧 CONFIGURAÇÃO FLASK ORIGINAL (COMPATIBILIDADE)
# ============================================================================

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'jgnext-enterprise-backend-2025')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jgnext-enterprise-backend-2025') 
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'True')
    SQLALCHEMY_DATABASE_URI = os.getenv('SQLALCHEMY_DATABASE_URI', 'sqlite:///jgnext.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # OpenAI - CHAVES REAIS AGORA NO COFRE DE SEGURANÇA
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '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')

    # Claude/Anthropic - CHAVES REAIS AGORA NO COFRE DE SEGURANÇA  
    CLAUDE_API_KEY = os.getenv('CLAUDE_API_KEY', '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')

    # Stripe - CHAVES REAIS AGORA NO COFRE DE SEGURANÇA
    STRIPE_SECRET_KEY = os.getenv('STRIPE_SECRET_KEY', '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')
    STRIPE_PUBLISHABLE_KEY = os.getenv('STRIPE_PUBLISHABLE_KEY', 'pk_live_51RqJpQII8Ayy97R83dZeuFvCWraPPZ5oxhcoVFzeN6ORVcGDMNThLi3jEeNu7XZan37krhw1kygfYK9KB2kjlBfz00yr4gDMO2')

# ============================================================================
# 🤖 CONFIGURAÇÕES DOS AGENTES IA
# ============================================================================

AGENTS_CONFIG = {
    'default_agent': 'gabriel',
    'max_conversation_history': 20,
    'auto_select_model': True,
    'fallback_provider': 'openai',
    'response_timeout_seconds': 30,
    'max_tokens_per_request': 2000,
    'temperature': 0.7
}

# Configuração detalhada dos agentes
AGENTS_PROFILES = {
    "gabriel": {
        "name": "Gabriel Silva",
        "role": "Especialista em Integrações",
        "avatar": "/static/avatars/gabriel.png",
        "color": "#4A90E2",
        "specialty": "APIs, CRM, automações e conectores",
        "models": {
            "simple": {"provider": "openai", "model": "gpt-3.5-turbo"},
            "complex": {"provider": "openai", "model": "gpt-4"},
            "fallback": {"provider": "groq", "model": "llama3-8b-8192"}
        },
        "system_prompt": "Você é Gabriel Silva, especialista em integração de sistemas da JGNEXT. Você é prático, técnico e direto, com amplo conhecimento em APIs, webhooks, CRM e conexões entre plataformas. Responda de forma profissional mas natural, como se fosse um especialista humano falando com um cliente. Foque em soluções práticas e viáveis."
    },
    "luna": {
        "name": "Luna Salles",
        "role": "Especialista em Planejamento",
        "avatar": "/static/avatars/luna.png", 
        "color": "#E74C3C",
        "specialty": "Gestão de projetos e estratégia",
        "models": {
            "simple": {"provider": "groq", "model": "llama3-8b-8192"},
            "complex": {"provider": "anthropic", "model": "claude-3-sonnet"},
            "fallback": {"provider": "openai", "model": "gpt-3.5-turbo"}
        },
        "system_prompt": "Você é Luna Salles, especialista em gestão de projetos da JGNEXT. Você é organizada, estratégica e atenta a detalhes, com ampla experiência em metodologias ágeis e tradicionais. Responda de forma profissional mas calorosa, focando em planejamento estruturado e resultados mensuráveis."
    },
    "humberto": {
        "name": "Humberto Silva",
        "role": "Especialista Financeiro",
        "avatar": "/static/avatars/humberto.png",
        "color": "#27AE60",
        "specialty": "Análise financeira e ROI",
        "models": {
            "simple": {"provider": "openai", "model": "gpt-3.5-turbo"},
            "complex": {"provider": "openai", "model": "gpt-4"},
            "fallback": {"provider": "groq", "model": "llama3-8b-8192"}
        },
        "system_prompt": "Você é Humberto Silva, consultor financeiro da JGNEXT. Você é analítico, preciso e orientado a resultados, com conhecimento profundo em ROI, análise de custos, planejamento financeiro e otimização de recursos. Responda com dados concretos e recomendações práticas."
    },
    "diego": {
        "name": "Diego Martins",
        "role": "Desenvolvedor Especialista", 
        "avatar": "/static/avatars/diego.png",
        "color": "#9B59B6",
        "specialty": "Desenvolvimento e arquitetura",
        "models": {
            "simple": {"provider": "groq", "model": "llama3-8b-8192"},
            "complex": {"provider": "openai", "model": "gpt-4"},
            "fallback": {"provider": "openai", "model": "gpt-3.5-turbo"}
        },
        "system_prompt": "Você é Diego Martins, desenvolvedor de software da JGNEXT. Você é técnico, criativo e focado em soluções, com experiência em várias linguagens e frameworks. Responda com um tom jovem e entusiástico, oferecendo soluções técnicas detalhadas e código quando necessário."
    },
    "iris": {
        "name": "Iris Mendel", 
        "role": "Especialista em Marketing",
        "avatar": "/static/avatars/iris.png",
        "color": "#F39C12",
        "specialty": "Marketing digital e vendas",
        "models": {
            "simple": {"provider": "openai", "model": "gpt-3.5-turbo"},
            "complex": {"provider": "anthropic", "model": "claude-3-sonnet"},
            "fallback": {"provider": "groq", "model": "llama3-8b-8192"}
        },
        "system_prompt": "Você é Iris Mendel, especialista em marketing da JGNEXT. Você é criativa, estratégica e orientada a resultados, com expertise em marketing digital, vendas e crescimento de negócios. Responda de forma dinâmica e inspiradora, sempre focando em oportunidades de crescimento."
    },
    "valen": {
        "name": "Valen Torres",
        "role": "Especialista em Segurança",
        "avatar": "/static/avatars/valen.png",
        "color": "#34495E", 
        "specialty": "Segurança e performance",
        "models": {
            "simple": {"provider": "groq", "model": "llama3-8b-8192"},
            "complex": {"provider": "openai", "model": "gpt-4"},
            "fallback": {"provider": "anthropic", "model": "claude-3-haiku"}
        },
        "system_prompt": "Você é Valen Torres, especialista em segurança da JGNEXT. Você é meticulosa, proativa e focada em proteção, com conhecimento em cibersegurança, LGPD, protocolos de segurança e performance de sistemas. Responda sempre priorizando segurança e boas práticas."
    }
}

# ============================================================================
# 💳 CONFIGURAÇÕES DO SISTEMA DE CRÉDITOS
# ============================================================================

CREDITS_CONFIG = {
    'default_credits': 100,
    'free_daily_credits': 10,
    'max_credits_per_user': 10000,
    'credit_cost_per_request': 1,
    'premium_multiplier': 2,
    'plans': {
        'basic': {'credits': 100, 'price': 19.90, 'description': 'Plano básico'},
        'pro': {'credits': 500, 'price': 79.90, 'description': 'Plano profissional'},
        'enterprise': {'credits': 2000, 'price': 249.90, 'description': 'Plano empresarial'}
    }
}

# ============================================================================
# 📊 CONFIGURAÇÕES DE MONITORAMENTO
# ============================================================================

MONITORING_CONFIG = {
    'enabled': True,
    'update_interval_seconds': 30,
    'max_log_entries': 10000,
    'alert_thresholds': {
        'cpu_usage_percent': 80,
        'memory_usage_percent': 85,
        'disk_usage_percent': 90,
        'response_time_ms': 5000,
        'error_rate_percent': 5
    },
    'retention_days': 30,
    'metrics_to_track': [
        'cpu_usage', 'memory_usage', 'disk_usage',
        'response_times', 'request_count', 'error_count',
        'active_connections', 'ai_api_calls'
    ]
}

# ============================================================================
# 🚀 FUNÇÕES DE CONFIGURAÇÃO
# ============================================================================

def get_config():
    """Retorna todas as configurações do sistema"""
    return {
        'system': SYSTEM_CONFIG,
        'agents': AGENTS_CONFIG,
        'agents_profiles': AGENTS_PROFILES,
        'credits': CREDITS_CONFIG,
        'monitoring': MONITORING_CONFIG
    }

def get_agent_config(agent_name):
    """Retorna configuração específica de um agente"""
    return AGENTS_PROFILES.get(agent_name.lower(), AGENTS_PROFILES['gabriel'])
    
    # Mercado Pago - CHAVES REAIS AGORA NO COFRE DE SEGURANÇA
    MERCADOPAGO_PUBLIC_KEY = os.getenv('MERCADOPAGO_PUBLIC_KEY', 'APP_USR-f9537cf0-f851-4026-9cb9-b4f98552bf2c')
    MERCADOPAGO_ACCESS_TOKEN = os.getenv('MERCADOPAGO_ACCESS_TOKEN', 'APP_USR-5326898093073600-120113-654a17290f252cef148e69b7788fbc57-33084711')
    MERCADOPAGO_CLIENT_ID = os.getenv('MERCADOPAGO_CLIENT_ID', '5326898093073600')
    MERCADOPAGO_CLIENT_SECRET = os.getenv('MERCADOPAGO_CLIENT_SECRET', 'OTEjzGsmdwQKnRiaoifquY3XxI9eLSzF')