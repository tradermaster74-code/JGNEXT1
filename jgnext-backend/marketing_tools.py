# Ferramentas de marketing para agente Comunicador (Iris Mendel)
# Cada ferramenta é um IATool com endpoint (pode ser implementado ou mockado)
# Adicione endpoints reais conforme forem implementados

marketing_tools = [
    {
        "name": "Criar Página Web",
        "description": "Criação automática de páginas web e landing pages.",
        "endpoint": "/api/marketing/create-web-page",
        "enabled": True
    },
    {
        "name": "Criar Logotipo",
        "description": "Geração de logotipos personalizados.",
        "endpoint": "/api/marketing/create-logo",
        "enabled": True
    },
    {
        "name": "Gerar Conteúdo",
        "description": "Criação de textos, posts, artigos e roteiros.",
        "endpoint": "/api/marketing/generate-content",
        "enabled": True
    },
    {
        "name": "Gerenciar Redes Sociais",
        "description": "Postagem e agendamento em Facebook, Instagram, Twitter, LinkedIn.",
        "endpoint": "/api/social/post",
        "enabled": True
    },
    {
        "name": "Enviar E-mail Marketing",
        "description": "Envio de campanhas de e-mail marketing.",
        "endpoint": "/api/email/send",
        "enabled": True
    },
    {
        "name": "Enviar WhatsApp",
        "description": "Envio de mensagens e campanhas via WhatsApp.",
        "endpoint": "/api/whatsapp/send",
        "enabled": True
    },
    {
        "name": "Navegar na Internet",
        "description": "Acesso e extração de informações de sites externos.",
        "endpoint": "/api/marketing/web-browsing",
        "enabled": True
    }
]
