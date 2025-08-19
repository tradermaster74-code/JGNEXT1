import sqlite3
import json

skills = [
    {"name": "Atendimento Omnicanal", "description": "Atende clientes por e-mail, chat, WhatsApp, telefone e redes sociais.", "endpoint": "/api/luna/omnichannel", "enabled": True},
    {"name": "Gestão de Tickets e Chamados", "description": "Abre, acompanha e resolve tickets de atendimento.", "endpoint": "/api/luna/tickets", "enabled": True},
    {"name": "Automação de Respostas e FAQ", "description": "Responde automaticamente dúvidas frequentes e solicitações simples.", "endpoint": "/api/luna/faq", "enabled": True},
    {"name": "Pesquisa de Satisfação e Feedback", "description": "Envia pesquisas e coleta feedback dos clientes.", "endpoint": "/api/luna/feedback", "enabled": True},
    {"name": "Análise de Sentimento do Cliente", "description": "Analisa o sentimento das interações para identificar oportunidades e riscos.", "endpoint": "/api/luna/sentiment", "enabled": True},
    {"name": "Gestão de SLA e Prioridades", "description": "Gerencia prazos e prioridades de atendimento conforme SLA.", "endpoint": "/api/luna/sla", "enabled": True},
    {"name": "Notificações Proativas ao Cliente", "description": "Envia alertas e atualizações automáticas sobre o status do atendimento.", "endpoint": "/api/luna/notifications", "enabled": True},
    {"name": "Central de Conhecimento para Clientes", "description": "Disponibiliza artigos, tutoriais e vídeos para autoatendimento.", "endpoint": "/api/luna/knowledge-base", "enabled": True},
    {"name": "Integração com CRM e Histórico do Cliente", "description": "Consulta e atualiza dados do cliente em sistemas de CRM.", "endpoint": "/api/luna/crm", "enabled": True},
    {"name": "Orquestração Multiagente para Atendimento", "description": "Coordena ações com outros agentes para resolver demandas complexas.", "endpoint": "/api/luna/multiagent", "enabled": True}
]

conn = sqlite3.connect('instance/jgnext.db')
cursor = conn.cursor()

skills_json = json.dumps(skills, ensure_ascii=False)
cursor.execute("""
    UPDATE ai_agents
    SET skills = ?
    WHERE name = ?
""", (skills_json, "Luna Salles"))

conn.commit()
conn.close()
print("Skills do agente Luna Salles atualizadas no banco.")
