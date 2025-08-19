import sqlite3
import json

agent_data = [
    ("Humberto", "humberto@jgnext.com", "Lolipe00*"),
    ("Iris Mendel", "iris.mendel@jgnext.com", "Iris2025*"),
    ("Luna Salles", "luna.sallel@jgnext.com", "Luna2025*"),
    ("Diego Martins", "diego.martins@jgnext.com", "Diego2025*"),
    ("Valen Torres", "valen.torresl@jgnext.com", "Valen2025*")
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
print("Todos os agentes atualizados com e-mail e senha.")
