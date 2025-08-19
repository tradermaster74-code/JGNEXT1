import sqlite3
import json

name = "Luna Salles"
email = "luna.salles@jgnext.com"
senha = "Luna2025*"

config = {"email": email, "senha": senha}
config_json = json.dumps(config, ensure_ascii=False)

conn = sqlite3.connect('instance/jgnext.db')
cursor = conn.cursor()
cursor.execute("""
    UPDATE ai_agents
    SET config_params = ?
    WHERE name = ?
""", (config_json, name))
print(f"Configuração de e-mail e senha atualizada para {name}.")

conn.commit()
conn.close()
print("Luna Salles atualizada com e-mail e senha corrigidos.")
