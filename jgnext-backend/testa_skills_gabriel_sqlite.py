import sqlite3
import json

conn = sqlite3.connect('instance/jgnext.db')
cursor = conn.cursor()

cursor.execute("SELECT skills FROM ai_agents WHERE name = ?", ("Gabriel Silva",))
row = cursor.fetchone()

if row and row[0]:
    skills = json.loads(row[0])
    print(f"Total de skills: {len(skills)}\n")
    for idx, skill in enumerate(skills, 1):
        print(f"{idx}. {skill['name']} - {skill.get('description', '')}")
else:
    print("Nenhuma skill encontrada para Gabriel Silva.")

conn.close()
