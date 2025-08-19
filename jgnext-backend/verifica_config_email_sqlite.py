import sqlite3
import json

agents = ["Humberto", "Diego Martins", "Luna Salles", "Iris Mendel", "Valen Torres"]

conn = sqlite3.connect('instance/jgnext.db')
cursor = conn.cursor()

for agent in agents:
    cursor.execute("SELECT config_params FROM ai_agents WHERE name = ?", (agent,))
    row = cursor.fetchone()
    if row and row[0]:
        try:
            params = json.loads(row[0])
            email = params.get('email')
            senha = params.get('senha')
            print(f"{agent}: email={email}, senha={'***' if senha else None}")
        except Exception as e:
            print(f"{agent}: Erro ao ler config_params - {e}")
    else:
        print(f"{agent}: config_params não encontrado.")

conn.close()
