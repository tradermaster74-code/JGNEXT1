from app import app
from models.agent import AIAgent
from extensions import db
import json

skills = [
    {
        "name": "Enviar Link de Instalação",
        "description": "Envia automaticamente o link de instalação para o cliente.",
        "endpoint": "/api/installation/send_link",
        "enabled": True
    },
    {
        "name": "Registrar Instalação",
        "description": "Registra a conclusão da instalação do sistema.",
        "endpoint": "/api/installation/register",
        "enabled": True
    },
    {
        "name": "Consultar Status de Instalação",
        "description": "Consulta o status da instalação do sistema.",
        "endpoint": "/api/installation/status",
        "enabled": True
    },
    {
        "name": "Diagnóstico Remoto",
        "description": "Executa diagnóstico remoto e monitora agentes.",
        "endpoint": "/api/agents/<id>/monitor",
        "enabled": True
    },
    {
        "name": "Notificação de Manutenção",
        "description": "Envia notificações automáticas sobre manutenções agendadas.",
        "endpoint": "/api/support/notify-maintenance",
        "enabled": True
    },
    {
        "name": "Integração com Ticket de Suporte",
        "description": "Abre e gerencia tickets de suporte técnico.",
        "endpoint": "/api/support/ticket",
        "enabled": True
    },
    {
        "name": "Relatório Técnico Automático",
        "description": "Gera e envia relatórios técnicos de manutenção e suporte.",
        "endpoint": "/api/support/tech-report",
        "enabled": True
    },
    {
        "name": "Atualização Remota",
        "description": "Executa scripts de atualização remota do sistema.",
        "endpoint": "/api/support/remote-update",
        "enabled": True
    },
    {
        "name": "Suporte via WhatsApp/Telegram",
        "description": "Comunica-se com clientes via WhatsApp ou Telegram para suporte rápido.",
        "endpoint": "/api/marketing/send-whatsapp",
        "enabled": True
    }
]

with app.app_context():
    suporte = AIAgent.query.filter_by(name="JGNEXT Suporte Remoto").first()
    if suporte:
        suporte.skills = json.dumps(skills)
        db.session.commit()
        print("Skills do agente de suporte remoto atualizadas.")
    else:
        print("Agente de suporte remoto não encontrado.")
