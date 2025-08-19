import sqlite3
import json

skills = [
    {"name": "Gestão de Usuários e Permissões", "description": "Cria, edita, remove usuários e gerencia permissões de acesso.", "endpoint": "/api/humberto/users", "enabled": True},
    {"name": "Monitoramento de Atividades", "description": "Acompanha e registra atividades dos usuários e sistemas.", "endpoint": "/api/humberto/monitoring", "enabled": True},
    {"name": "Automação de Rotinas Administrativas", "description": "Executa tarefas administrativas recorrentes automaticamente.", "endpoint": "/api/humberto/automation", "enabled": True},
    {"name": "Integração com Sistemas de RH", "description": "Sincroniza dados com sistemas de recursos humanos.", "endpoint": "/api/humberto/hr-integration", "enabled": True},
    {"name": "Geração de Relatórios Personalizados", "description": "Cria relatórios sob demanda com filtros avançados.", "endpoint": "/api/humberto/reports", "enabled": True},
    {"name": "Notificações Inteligentes", "description": "Envia alertas automáticos baseados em eventos críticos.", "endpoint": "/api/humberto/notifications", "enabled": True},
    {"name": "Análise de Produtividade", "description": "Avalia desempenho de equipes e processos.", "endpoint": "/api/humberto/productivity", "enabled": True},
    {"name": "Gestão de Documentos", "description": "Organiza, armazena e compartilha documentos de forma segura.", "endpoint": "/api/humberto/documents", "enabled": True},
    {"name": "Orquestração de Workflows", "description": "Automatiza fluxos de aprovação e processos internos.", "endpoint": "/api/humberto/workflows", "enabled": True},
    {"name": "Suporte Multicanal", "description": "Atende solicitações por e-mail, chat, painel e integrações externas.", "endpoint": "/api/humberto/multichannel-support", "enabled": True}
]

conn = sqlite3.connect('instance/jgnext.db')
cursor = conn.cursor()

skills_json = json.dumps(skills, ensure_ascii=False)
cursor.execute("""
    UPDATE ai_agents
    SET skills = ?
    WHERE name = ?
""", (skills_json, "Humberto"))

conn.commit()
conn.close()
print("Skills do agente Humberto atualizadas no banco.")
