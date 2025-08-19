import sqlite3
import json

skills = [
    {"name": "Autoaprendizado de Inovação", "description": "Aprende padrões de sucesso e sugere melhorias em projetos inovadores.", "endpoint": "/api/valen/auto-learning", "enabled": True},
    {"name": "Integração com Plataformas de Patentes e Publicações", "description": "Monitora novas patentes e artigos relevantes.", "endpoint": "/api/valen/patents-publications", "enabled": True},
    {"name": "Análise Preditiva de Oportunidades", "description": "Identifica tendências e oportunidades antes do mercado.", "endpoint": "/api/valen/predictive-opportunities", "enabled": True},
    {"name": "Gestão de Propriedade Intelectual", "description": "Automatiza controle, renovação e proteção de patentes e marcas.", "endpoint": "/api/valen/intellectual-property", "enabled": True},
    {"name": "Orquestração de Hackathons e Desafios de Inovação", "description": "Organiza eventos para geração de ideias e soluções.", "endpoint": "/api/valen/hackathons", "enabled": True},
    {"name": "Integração com IA para Prototipagem Rápida", "description": "Usa IA para criar protótipos e simulações de projetos.", "endpoint": "/api/valen/ai-prototyping", "enabled": True},
    {"name": "Gestão de Orçamento e Financiamento de Inovação", "description": "Controla recursos, editais e incentivos fiscais.", "endpoint": "/api/valen/innovation-budget", "enabled": True},
    {"name": "Central de Insights de Mercado", "description": "Gera relatórios e insights sobre concorrentes e tendências globais.", "endpoint": "/api/valen/market-insights", "enabled": True},
    {"name": "Resolução Proativa de Riscos em Projetos", "description": "Detecta e mitiga riscos automaticamente.", "endpoint": "/api/valen/proactive-risk", "enabled": True},
    {"name": "Colaboração Multinível", "description": "Facilita colaboração entre equipes internas, parceiros e clientes.", "endpoint": "/api/valen/multilevel-collab", "enabled": True}
]

conn = sqlite3.connect('instance/jgnext.db')
cursor = conn.cursor()

# Recupera as skills atuais
cursor.execute("SELECT skills FROM ai_agents WHERE name = ?", ("Valen Torres",))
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
""", (skills_json, "Valen Torres"))

conn.commit()
conn.close()
print("Novas skills avançadas adicionadas ao agente Valen Torres.")
