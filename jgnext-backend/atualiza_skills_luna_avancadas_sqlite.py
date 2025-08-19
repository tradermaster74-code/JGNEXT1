import sqlite3
import json

skills = [
    {"name": "Autoaprendizado de Interações", "description": "Aprende padrões de atendimento e sugere melhorias automáticas.", "endpoint": "/api/luna/auto-learning", "enabled": True},
    {"name": "Atendimento com IA Generativa", "description": "Responde dúvidas complexas usando IA generativa (ex: GPT).", "endpoint": "/api/luna/generative-ai", "enabled": True},
    {"name": "Análise Preditiva de Satisfação", "description": "Prevê insatisfação e propõe ações preventivas.", "endpoint": "/api/luna/predictive-satisfaction", "enabled": True},
    {"name": "Gestão de Filas Inteligente", "description": "Prioriza atendimentos com base em urgência, perfil e histórico.", "endpoint": "/api/luna/smart-queue", "enabled": True},
    {"name": "Integração com Voicebots", "description": "Atende clientes por voz em múltiplos canais.", "endpoint": "/api/luna/voicebot", "enabled": True},
    {"name": "Resolução Proativa de Problemas", "description": "Detecta e resolve demandas antes do cliente perceber.", "endpoint": "/api/luna/proactive-resolution", "enabled": True},
    {"name": "Tradução Automática em Tempo Real", "description": "Atende clientes em diferentes idiomas instantaneamente.", "endpoint": "/api/luna/real-time-translation", "enabled": True},
    {"name": "Feedback em Tempo Real para Operadores", "description": "Sugere respostas e ações durante o atendimento.", "endpoint": "/api/luna/real-time-feedback", "enabled": True},
    {"name": "Orquestração de Workflows de Atendimento", "description": "Automatiza fluxos de aprovação e encaminhamento.", "endpoint": "/api/luna/workflow-orchestration", "enabled": True},
    {"name": "Central de Insights do Cliente", "description": "Gera relatórios e insights sobre comportamento e necessidades.", "endpoint": "/api/luna/customer-insights", "enabled": True}
]

conn = sqlite3.connect('instance/jgnext.db')
cursor = conn.cursor()

# Recupera as skills atuais
cursor.execute("SELECT skills FROM ai_agents WHERE name = ?", ("Luna Salles",))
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
""", (skills_json, "Luna Salles"))

conn.commit()
conn.close()
print("Novas skills avançadas adicionadas ao agente Luna Salles.")
