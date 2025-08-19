import sqlite3
import json

agent_data = [
    ("Luna Salles", "luna.salles@jgnext.com", "luna2025*"),
    ("Valen Torres", "valen.torres@jgnext.com", "Valen2025*")
]

conn = sqlite3.connect('instance/jgnext.db')
cursor = conn.cursor()

for name, email, senha in agent_data:
    config = {"email": email, "senha": senha}
    config_json = json.dumps(config, ensure_ascii=False)
    cursor.execute("""
        UPDATE ai_agents
        SET config_params = ?
        WHERE name = ?
    """, (config_json, name))
    print(f"Configuração de e-mail e senha atualizada para {name}.")

conn.commit()
conn.close()
print("Luna Salles e Valen Torres atualizados com e-mail e senha corrigidos.")
