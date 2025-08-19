import sqlite3
import json

conn = sqlite3.connect('instance/jgnext.db')
cursor = conn.cursor()

cursor.execute("SELECT name, skills FROM ai_agents")
agents = cursor.fetchall()

for agent_name, skills_json in agents:
    print(f"\nAgente: {agent_name}")
    if skills_json:
        skills = json.loads(skills_json)
        for idx, skill in enumerate(skills, 1):
            name = skill.get('name', '')
            desc = skill.get('description', '')
            endpoint = skill.get('endpoint', '')
            policy = skill.get('policy', '')
            print(f"{idx}. {name} - {desc}")
            if endpoint:
                print(f"   Endpoint: {endpoint}")
            if policy:
                print(f"   Política: {policy}")
    else:
        print("Nenhuma skill cadastrada.")

conn.close()
