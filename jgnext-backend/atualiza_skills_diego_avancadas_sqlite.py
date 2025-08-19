import sqlite3
import json

skills = [
    {"name": "Autoaprendizado de Processos Operacionais", "description": "Aprende padrões e sugere melhorias automáticas em fluxos de trabalho.", "endpoint": "/api/diego/auto-learning", "enabled": True},
    {"name": "Integração com BI e Analytics", "description": "Alimenta dashboards e gera insights automáticos para tomada de decisão.", "endpoint": "/api/diego/bi-analytics", "enabled": True},
    {"name": "Gestão de Compliance Operacional", "description": "Monitora conformidade e gera alertas de desvios em processos.", "endpoint": "/api/diego/compliance", "enabled": True},
    {"name": "Assistente de Agendamento Inteligente", "description": "Gerencia agendas, reuniões e reservas de recursos com IA.", "endpoint": "/api/diego/smart-scheduling", "enabled": True},
    {"name": "Resolução Proativa de Incidentes Operacionais", "description": "Detecta e resolve problemas antes que impactem a operação.", "endpoint": "/api/diego/proactive-incident", "enabled": True},
    {"name": "Integração com Chatbots e Voicebots", "description": "Atende solicitações por chat/voz em múltiplos canais.", "endpoint": "/api/diego/chat-voicebot", "enabled": True},
    {"name": "Gestão de Contratos e Documentos Operacionais", "description": "Automatiza controle, renovação e assinatura de documentos.", "endpoint": "/api/diego/contracts", "enabled": True},
    {"name": "Otimização de Custos Operacionais", "description": "Analisa despesas e sugere otimizações automáticas.", "endpoint": "/api/diego/cost-optimization", "enabled": True},
    {"name": "Central de Conhecimento Dinâmica", "description": "Organiza e sugere conteúdos úteis para dúvidas frequentes.", "endpoint": "/api/diego/knowledge-dynamic", "enabled": True},
    {"name": "Orquestração de Robôs de Software (RPA)", "description": "Executa tarefas repetitivas em sistemas legados ou sem API.", "endpoint": "/api/diego/rpa-orchestration", "enabled": True}
]

conn = sqlite3.connect('instance/jgnext.db')
cursor = conn.cursor()

# Recupera as skills atuais
cursor.execute("SELECT skills FROM ai_agents WHERE name = ?", ("Diego Martins",))
row = cursor.fetchone()
if row and row[0]:
    current_skills = json.loads(row[0])
else:
    current_skills = []

# Adiciona as novas skills
current_skills.extend(skills)

skills_json = json.dumps(current_skills, ensure_ascii=False)
cursor.execute("""
    UPDATE ai_agents
    SET skills = ?
    WHERE name = ?
""", (skills_json, "Diego Martins"))

conn.commit()
conn.close()
print("Novas skills avançadas adicionadas ao agente Diego Martins.")
