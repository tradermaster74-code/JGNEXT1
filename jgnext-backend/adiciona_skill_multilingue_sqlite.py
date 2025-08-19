import sqlite3
import json

agents = ["Gabriel Silva", "Iris Mendel", "Suporte Remoto"]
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

for agent in agents:
    cursor.execute("SELECT skills FROM ai_agents WHERE name = ?", (agent,))
    row = cursor.fetchone()
    if row and row[0]:
        skills = json.loads(row[0])
    else:
        skills = []
    # Evita duplicidade
    if not any(s.get('name') == language_skill['name'] for s in skills):
        skills.append(language_skill)
        skills_json = json.dumps(skills, ensure_ascii=False)
        cursor.execute("UPDATE ai_agents SET skills = ? WHERE name = ?", (skills_json, agent))
        print(f"Skill multilíngue adicionada ao agente {agent}.")
    else:
        print(f"Skill multilíngue já existe para o agente {agent}.")

conn.commit()
conn.close()
print("Atualização multilíngue concluída para todos os agentes.")
