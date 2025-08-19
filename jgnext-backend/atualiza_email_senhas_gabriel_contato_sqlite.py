import sqlite3
import json

agent_data = [
    ("Gabriel Silva", "gabriel.silva@jgnext.com", "Lolipe00*"),
    ("Contato", "contato@jgnext.com", "Lolipe00*")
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
print("Gabriel Silva e Contato atualizados com e-mail e senha.")
