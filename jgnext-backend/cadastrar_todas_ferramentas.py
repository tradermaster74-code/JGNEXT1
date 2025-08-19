import requests

tools = [
    {"name": "Stripe Invoice Generator", "description": "Geração de cobranças Stripe.", "endpoint": "http://127.0.0.1:5200/api/stripe/create-invoice", "enabled": True},
    {"name": "Stripe Account Creator", "description": "Criação de contas Stripe.", "endpoint": "http://127.0.0.1:5200/api/stripe/create-account", "enabled": True},
    {"name": "OpenAI Text Generator", "description": "Geração de texto com IA OpenAI.", "endpoint": "http://127.0.0.1:5200/api/genai/text", "enabled": True},
    {"name": "OpenAI Image Generator", "description": "Geração de imagens com IA OpenAI.", "endpoint": "http://127.0.0.1:5200/api/genai/image", "enabled": True},
    {"name": "Claude Text Generator", "description": "Geração de texto com Claude.", "endpoint": "http://127.0.0.1:5200/api/claude/text", "enabled": True},
    {"name": "E-mail Sender", "description": "Envio de e-mails por agente.", "endpoint": "http://127.0.0.1:5200/api/email/send", "enabled": True},
    {"name": "PDF Generator", "description": "Geração de PDF.", "endpoint": "http://127.0.0.1:5200/api/pdf/generate", "enabled": True},
]

for tool in tools:
    r = requests.post("http://127.0.0.1:5000/api/ia-tools", json=tool)
    print(r.json())