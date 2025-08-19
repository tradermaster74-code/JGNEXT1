import sqlite3
import json

skills = [
    {"name": "Gestão de Projetos e Tarefas", "description": "Cria, organiza e acompanha projetos e tarefas de equipes.", "endpoint": "/api/diego/projects", "enabled": True},
    {"name": "Automação de Processos Operacionais", "description": "Automatiza fluxos operacionais e reduz tarefas manuais.", "endpoint": "/api/diego/automation", "enabled": True},
    {"name": "Integração com Ferramentas de Colaboração", "description": "Conecta com Slack, Teams, Trello, Asana, etc.", "endpoint": "/api/diego/collaboration", "enabled": True},
    {"name": "Monitoramento de Indicadores de Performance", "description": "Acompanha KPIs e gera alertas de performance.", "endpoint": "/api/diego/kpi-monitoring", "enabled": True},
    {"name": "Geração de Relatórios Operacionais", "description": "Cria relatórios detalhados sobre operações e produtividade.", "endpoint": "/api/diego/reports", "enabled": True},
    {"name": "Gestão de Recursos e Alocação", "description": "Gerencia recursos, alocação e disponibilidade de equipes.", "endpoint": "/api/diego/resources", "enabled": True},
    {"name": "Notificações Inteligentes e Proativas", "description": "Envia alertas automáticos sobre prazos, riscos e oportunidades.", "endpoint": "/api/diego/notifications", "enabled": True},
    {"name": "Análise de Gargalos e Otimização", "description": "Identifica gargalos e sugere otimizações em processos.", "endpoint": "/api/diego/bottleneck-analysis", "enabled": True},
    {"name": "Orquestração Multiagente", "description": "Coordena ações com outros agentes para fluxos integrados.", "endpoint": "/api/diego/multiagent", "enabled": True},
    {"name": "Central de Conhecimento Operacional", "description": "Organiza e sugere conteúdos úteis para dúvidas operacionais.", "endpoint": "/api/diego/knowledge-base", "enabled": True}
]

conn = sqlite3.connect('instance/jgnext.db')
cursor = conn.cursor()

skills_json = json.dumps(skills, ensure_ascii=False)
cursor.execute("""
    UPDATE ai_agents
    SET skills = ?
    WHERE name = ?
""", (skills_json, "Diego Martins"))

conn.commit()
conn.close()
print("Skills do agente Diego Martins atualizadas no banco.")
