import sqlite3
import json

multiagent_skill = {
    "name": "Comunicação e Orquestração Multiagente",
    "description": "Permite troca de mensagens, tarefas e eventos entre agentes para orquestrar fluxos complexos, como orçamento, pagamento, agendamento e suporte.",
    "endpoint": "/api/agent/multiagent-communication",
    "enabled": True,
    "scenarios_supported": [
        "Solicitação e montagem de orçamento",
        "Envio de orçamento ao cliente",
        "Criação e monitoramento de cobrança Stripe",
        "Confirmação de pagamento via webhook",
        "Liberação de processos após pagamento",
        "Agendamento de instalação e envio de e-mail",
        "Transferência de tarefas entre agentes",
        "Notificações de falhas ou pendências",
        "Escalonamento para suporte humano",
        "Compartilhamento de informações e logs entre agentes"
    ]
}

conn = sqlite3.connect('instance/jgnext.db')
cursor = conn.cursor()

# Aplica a todos os agentes
cursor.execute("SELECT name, skills FROM ai_agents")
agents = cursor.fetchall()

for agent_name, skills_json in agents:
    if skills_json:
        skills = json.loads(skills_json)
    else:
        skills = []
    # Evita duplicidade
    if not any(s.get('name') == multiagent_skill['name'] for s in skills):
        skills.append(multiagent_skill)
        new_skills_json = json.dumps(skills, ensure_ascii=False)
        cursor.execute("UPDATE ai_agents SET skills = ? WHERE name = ?", (new_skills_json, agent_name))
        print(f"Skill multiagente adicionada ao agente {agent_name}.")
    else:
        print(f"Skill multiagente já existe para o agente {agent_name}.")

conn.commit()
conn.close()
print("Skill de comunicação e orquestração multiagente aplicada a todos os agentes.")
