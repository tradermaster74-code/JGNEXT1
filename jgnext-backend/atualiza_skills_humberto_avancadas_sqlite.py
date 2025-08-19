import sqlite3
import json

skills = [
    {"name": "Autoaprendizado de Processos", "description": "Aprende e sugere melhorias em rotinas administrativas com base no uso.", "endpoint": "/api/humberto/auto-learning", "enabled": True},
    {"name": "Integração com BI e Analytics", "description": "Conecta e alimenta plataformas de BI (Power BI, Tableau, etc.) automaticamente.", "endpoint": "/api/humberto/bi-analytics", "enabled": True},
    {"name": "Gestão de Compliance e Auditoria", "description": "Monitora conformidade e gera alertas/auditorias automáticas.", "endpoint": "/api/humberto/compliance", "enabled": True},
    {"name": "Assistente de Agendamento Inteligente", "description": "Gerencia agendas, reuniões e reservas de recursos com IA.", "endpoint": "/api/humberto/smart-scheduling", "enabled": True},
    {"name": "Resolução Proativa de Incidentes", "description": "Detecta e resolve problemas administrativos antes que impactem o negócio.", "endpoint": "/api/humberto/proactive-incident", "enabled": True},
    {"name": "Integração com Chatbots e Voicebots", "description": "Atende solicitações por chat/voz em múltiplos canais.", "endpoint": "/api/humberto/chat-voicebot", "enabled": True},
    {"name": "Gestão de Contratos e Assinaturas Digitais", "description": "Automatiza controle, renovação e assinatura de contratos.", "endpoint": "/api/humberto/contracts", "enabled": True},
    {"name": "Otimização de Custos Operacionais", "description": "Analisa despesas e sugere otimizações automáticas.", "endpoint": "/api/humberto/cost-optimization", "enabled": True},
    {"name": "Central de Conhecimento Dinâmica", "description": "Organiza e sugere conteúdos úteis para dúvidas frequentes.", "endpoint": "/api/humberto/knowledge-base", "enabled": True},
    {"name": "Orquestração de Robôs de Software (RPA)", "description": "Executa tarefas repetitivas em sistemas legados ou sem API.", "endpoint": "/api/humberto/rpa-orchestration", "enabled": True}
]

conn = sqlite3.connect('instance/jgnext.db')
cursor = conn.cursor()

# Recupera as skills atuais
cursor.execute("SELECT skills FROM ai_agents WHERE name = ?", ("Humberto",))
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
""", (skills_json, "Humberto"))

conn.commit()
conn.close()
print("Novas skills avançadas adicionadas ao agente Humberto.")
