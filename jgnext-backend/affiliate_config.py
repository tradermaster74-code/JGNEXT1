"""
🛍️ JGNEXT - CONFIGURAÇÃO DO SISTEMA DE AFILIADOS
================================================

Template de configuração para credenciais de afiliados
"""

# MERCADO LIVRE
# Para obter credenciais: https://developers.mercadolibre.com.ar/
MERCADOLIVRE_CONFIG = {
    "app_id": "",  # Seu App ID do Mercado Livre
    "secret_key": ""  # Sua Secret Key do Mercado Livre
}

# AMAZON ASSOCIATES  
# Para obter credenciais: https://affiliate-program.amazon.com.br/
AMAZON_CONFIG = {
    "access_key": "",  # Sua Access Key da Amazon
    "secret_key": "",  # Sua Secret Key da Amazon
    "associate_tag": ""  # Sua Associate Tag da Amazon
}

# SHOPEE AFFILIATE
# Para obter credenciais: https://affiliate.shopee.com.br/
SHOPEE_CONFIG = {
    "partner_id": "",  # Seu Partner ID do Shopee
    "partner_key": ""  # Sua Partner Key do Shopee
}

# HOTMART
# Para obter credenciais: https://developers.hotmart.com/
HOTMART_CONFIG = {
    "client_id": "",  # Seu Client ID do Hotmart
    "client_secret": "",  # Seu Client Secret do Hotmart
    "basic_token": ""  # Seu Basic Token do Hotmart
}

# EDUZZ
# Para obter credenciais: https://www.eduzz.com/
EDUZZ_CONFIG = {
    "email": "",  # Seu email no Eduzz
    "public_key": "",  # Sua Public Key do Eduzz
    "api_key": ""  # Sua API Key do Eduzz
}

# MONETIZZE
# Para obter credenciais: https://www.monetizze.com.br/
MONETIZZE_CONFIG = {
    "token": "",  # Seu Token do Monetizze
    "email": ""  # Seu email no Monetizze
}

# KIWIFY
# Para obter credenciais: https://dashboard.kiwify.com.br/
KIWIFY_CONFIG = {
    "api_key": "",  # Sua API Key do Kiwify
    "secret_key": ""  # Sua Secret Key do Kiwify
}

# BRAIP
# Para obter credenciais: https://www.braip.com/
BRAIP_CONFIG = {
    "email": "",  # Seu email no Braip
    "token": "",  # Seu Token do Braip
    "secret_key": ""  # Sua Secret Key do Braip
}

# KIRVANO
# Para obter credenciais: https://kirvano.com/
KIRVANO_CONFIG = {
    "api_key": "",  # Sua API Key do Kirvano
    "secret": ""  # Seu Secret do Kirvano
}

# CONFIGURAÇÕES GERAIS
AFFILIATE_SETTINGS = {
    "default_commission_rate": 0.05,  # 5% padrão
    "cookie_duration_days": 30,  # 30 dias padrão
    "fraud_detection_enabled": True,
    "analytics_enabled": True,
    "webhook_secret": "jgnext_webhook_secret_2024",
    "rate_limit_per_minute": 60,
    "cache_duration_hours": 1
}

# URLs DE CALLBACK
CALLBACK_URLS = {
    "success_url": "https://jgnext.com/affiliate/success",
    "cancel_url": "https://jgnext.com/affiliate/cancel", 
    "webhook_base_url": "https://jgnext.com/affiliate/webhook"
}

# INSTRUÇÕES DE CONFIGURAÇÃO
SETUP_INSTRUCTIONS = """
🛍️ COMO CONFIGURAR CADA PLATAFORMA:

1️⃣ MERCADO LIVRE:
   • Acesse: https://developers.mercadolibre.com.ar/
   • Registre sua aplicação
   • Obtenha App ID e Secret Key
   • Configure redirect URI: {callback_urls[success_url]}

2️⃣ AMAZON ASSOCIATES:
   • Acesse: https://affiliate-program.amazon.com.br/
   • Solicite acesso ao PA-API 5.0
   • Obtenha Access Key, Secret Key e Associate Tag
   • Configure webhooks para comissões

3️⃣ SHOPEE AFFILIATE:
   • Acesse: https://affiliate.shopee.com.br/
   • Registre-se como afiliado
   • Obtenha Partner ID e Partner Key
   • Configure callback URLs

4️⃣ HOTMART:
   • Acesse: https://developers.hotmart.com/
   • Crie uma aplicação OAuth
   • Obtenha Client ID, Client Secret e Basic Token
   • Configure webhook: {callback_urls[webhook_base_url]}/hotmart

5️⃣ EDUZZ:
   • Acesse sua conta no Eduzz
   • Vá em Configurações > API
   • Obtenha Public Key e API Key
   • Configure webhook: {callback_urls[webhook_base_url]}/eduzz

6️⃣ MONETIZZE:
   • Acesse sua conta no Monetizze
   • Vá em Configurações > Integrações
   • Obtenha Token de API
   • Configure webhook: {callback_urls[webhook_base_url]}/monetizze

7️⃣ KIWIFY:
   • Acesse: https://dashboard.kiwify.com.br/
   • Vá em Integrações > API
   • Obtenha API Key e Secret Key
   • Configure webhooks para vendas

8️⃣ BRAIP:
   • Acesse sua conta no Braip
   • Vá em Configurações > API
   • Obtenha Token e Secret Key
   • Configure notificações de venda

9️⃣ KIRVANO:
   • Acesse sua conta no Kirvano
   • Vá em Integrações > API
   • Obtenha API Key e Secret
   • Configure webhooks de conversão

🔧 APÓS CONFIGURAR:
   • Teste cada integração individualmente
   • Configure os webhooks de cada plataforma
   • Monitore os logs para verificar se está funcionando
   • Use o dashboard em /affiliate/dashboard para gerenciar
""".format(callback_urls=CALLBACK_URLS)

def load_affiliate_configs():
    """Carrega configurações de afiliados"""
    
    configs = {
        'mercadolivre': MERCADOLIVRE_CONFIG,
        'amazon': AMAZON_CONFIG,
        'shopee': SHOPEE_CONFIG,
        'hotmart': HOTMART_CONFIG,
        'eduzz': EDUZZ_CONFIG,
        'monetizze': MONETIZZE_CONFIG,
        'kiwify': KIWIFY_CONFIG,
        'braip': BRAIP_CONFIG,
        'kirvano': KIRVANO_CONFIG
    }
    
    return configs

def validate_config(platform: str, config: dict) -> bool:
    """Valida se uma configuração está completa"""
    
    required_fields = {
        'mercadolivre': ['app_id', 'secret_key'],
        'amazon': ['access_key', 'secret_key', 'associate_tag'],
        'shopee': ['partner_id', 'partner_key'],
        'hotmart': ['client_id', 'client_secret', 'basic_token'],
        'eduzz': ['email', 'public_key', 'api_key'],
        'monetizze': ['token', 'email'],
        'kiwify': ['api_key', 'secret_key'],
        'braip': ['email', 'token', 'secret_key'],
        'kirvano': ['api_key', 'secret']
    }
    
    if platform not in required_fields:
        return False
    
    for field in required_fields[platform]:
        if not config.get(field):
            return False
    
    return True

def setup_all_affiliates():
    """Configura todos os afiliados de uma vez"""
    
    from services.affiliate_marketing import get_affiliate_system
    
    affiliate_system = get_affiliate_system()
    configs = load_affiliate_configs()
    
    results = {}
    
    for platform, config in configs.items():
        if validate_config(platform, config):
            result = affiliate_system.configure_platform(platform, config)
            results[platform] = result
        else:
            results[platform] = {
                'success': False,
                'error': 'Configuração incompleta'
            }
    
    return results

if __name__ == "__main__":
    print("🛍️ JGNEXT - Configuração do Sistema de Afiliados")
    print("=" * 60)
    print()
    print("📋 INSTRUÇÕES DE CONFIGURAÇÃO:")
    print(SETUP_INSTRUCTIONS)
    print()
    print("💡 DICA: Preencha as credenciais neste arquivo e execute:")
    print("   python affiliate_config.py")
    print("   ou use o dashboard em /affiliate/dashboard")
