import sqlite3
import json

# Verifica se o agente 'Contato' existe, se não existir, cria
conn = sqlite3.connect('instance/jgnext.db')
cursor = conn.cursor()

name = "Contato"
email = "contato@jgnext.com"
senha = "Lolipe00*"

cursor.execute("SELECT id FROM ai_agents WHERE name = ?", (name,))
row = cursor.fetchone()

if not row:
    # Cria o agente Contato se não existir
    cursor.execute("""
        INSERT INTO ai_agents (name, type, status, config_params, skills)
        VALUES (?, ?, ?, ?, ?)
    """, (name, "email", "ativo", json.dumps({"email": email, "senha": senha}, ensure_ascii=False), "[]"))
    print("Agente Contato criado e configurado.")
else:
    # Atualiza config_params se já existir
    config = {"email": email, "senha": senha}
    config_json = json.dumps(config, ensure_ascii=False)
    cursor.execute("""
        UPDATE ai_agents
        SET config_params = ?
        WHERE name = ?
    """, (config_json, name))
    print("Configuração de e-mail e senha atualizada para Contato.")

conn.commit()
conn.close()
print("Agente Contato pronto para integração.")
