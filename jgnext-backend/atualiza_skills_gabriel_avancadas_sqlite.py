import sqlite3
import json

skills = [
    {"name": "Auto-descoberta de APIs e Serviços", "description": "Detecta automaticamente novos serviços e APIs disponíveis na rede.", "endpoint": "/api/integrations/discover", "enabled": True},
    {"name": "Autocorreção de Integrações", "description": "Identifica e corrige automaticamente erros comuns de integração.", "endpoint": "/api/integrations/autofix", "enabled": True},
    {"name": "Aprendizado de Fluxos", "description": "Aprende padrões de integração e sugere automações baseadas em uso recorrente.", "endpoint": "/api/integrations/learn-flows", "enabled": True},
    {"name": "Integração com Ferramentas de RPA", "description": "Orquestra robôs de automação para tarefas repetitivas entre sistemas.", "endpoint": "/api/integrations/rpa", "enabled": True},
    {"name": "Gestão de Versionamento de Integrações", "description": "Controla versões de scripts e configurações de integração.", "endpoint": "/api/integrations/versioning", "enabled": True},
    {"name": "Sandbox de Testes", "description": "Executa integrações em ambiente isolado antes de aplicar em produção.", "endpoint": "/api/integrations/sandbox", "enabled": True},
    {"name": "Sugestão Proativa de Integrações", "description": "Analisa sistemas conectados e sugere novas integrações possíveis.", "endpoint": "/api/integrations/suggest", "enabled": True},
    {"name": "Integração com IA para Mapeamento de Dados", "description": "Usa IA para mapear e transformar dados entre sistemas diferentes.", "endpoint": "/api/integrations/ai-mapping", "enabled": True},
    {"name": "Orquestração Multiagente", "description": "Coordena múltiplos agentes para integrações complexas.", "endpoint": "/api/integrations/multiagent", "enabled": True},
    {"name": "Análise de Impacto de Integrações", "description": "Avalia riscos e impactos antes de aplicar mudanças.", "endpoint": "/api/integrations/impact-analysis", "enabled": True}
]

conn = sqlite3.connect('instance/jgnext.db')
cursor = conn.cursor()

# Recupera as skills atuais
cursor.execute("SELECT skills FROM ai_agents WHERE name = ?", ("Gabriel Silva",))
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
""", (skills_json, "Gabriel Silva"))

conn.commit()
conn.close()
print("Novas skills avançadas adicionadas ao agente Gabriel Silva.")
