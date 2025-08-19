import sqlite3
import json

language_skill = {
    "name": "Multilíngue e Adaptação de Idioma",
    "description": "Suporte a 18 idiomas, com detecção automática por geolocalização ou seleção manual via painel.",
    "endpoint": "/api/agent/set-language",
    "enabled": True,
    "languages_supported": [
        "pt", "en", "es", "fr", "de", "it", "ru", "zh", "ja", "ko", "ar", "tr", "pl", "nl", "sv", "fi", "he", "hi"
    ]
}

conn = sqlite3.connect('instance/jgnext.db')
cursor = conn.cursor()

# Busca todos os agentes
cursor.execute("SELECT name, skills FROM ai_agents")
agents = cursor.fetchall()

for agent_name, skills_json in agents:
    if skills_json:
        skills = json.loads(skills_json)
    else:
        skills = []
    # Evita duplicidade
    if not any(s.get('name') == language_skill['name'] for s in skills):
        skills.append(language_skill)
        new_skills_json = json.dumps(skills, ensure_ascii=False)
        cursor.execute("UPDATE ai_agents SET skills = ? WHERE name = ?", (new_skills_json, agent_name))
        print(f"Skill multilíngue adicionada ao agente {agent_name}.")
    else:
        print(f"Skill multilíngue já existe para o agente {agent_name}.")

conn.commit()
conn.close()
print("Skill multilíngue aplicada a todos os agentes.")
