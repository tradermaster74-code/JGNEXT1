import sqlite3
import json

# Skills extras para cobrir todos os cenários sugeridos
skills = [
    {"name": "Gestão e Dimensionamento de Planos", "description": "Analisa perfil do cliente e sugere planos sob medida.", "endpoint": "/api/planos/dimensionamento", "enabled": True},
    {"name": "Representação Personalizada do Cliente", "description": "Responde e interage como se fosse o cliente, com IA generativa e integração CRM.", "endpoint": "/api/cliente/representacao", "enabled": True},
    {"name": "Administração de E-mails Personalizados", "description": "Gerencia e automatiza e-mails de clientes, incluindo múltiplos domínios.", "endpoint": "/api/email/admin", "enabled": True},
    {"name": "Gerenciamento de Programas e Dados de Terceiros", "description": "Administra programas, dados e marketing de clientes com total autonomia.", "endpoint": "/api/terceiros/gerenciamento", "enabled": True},
    {"name": "Personalização e Automação de Sites", "description": "Modifica sites, direciona botões, cria chats internos e personaliza visual.", "endpoint": "/api/site/personalizacao", "enabled": True},
    {"name": "Integração com Sistemas Internos e Equipamentos", "description": "Integra com ERPs, RH, contábil, estoque, vendas e equipamentos (impressora fiscal, câmaras, etc).", "endpoint": "/api/integracao/equipamentos", "enabled": True},
    {"name": "Integração com Órgãos Externos", "description": "Conecta com bancos, Receita Federal, Sefaz, Anvisa, Procon, Serasa, etc.", "endpoint": "/api/integracao/externos", "enabled": True},
    {"name": "Personalização Visual de Sistemas", "description": "Altera cores, logos, dashboards e temas conforme identidade do cliente.", "endpoint": "/api/sistema/personalizacao-visual", "enabled": True},
    {"name": "Criação Autônoma de Soluções para Novas Situações", "description": "Detecta situações inéditas e cria/integra soluções automaticamente, sempre com aviso sincero e respeitando ética e honestidade.", "endpoint": "/api/solucoes/autonomas", "enabled": True, "policy": "Nunca realizar tarefas com objetivos obscuros, falta de respeito ou honestidade. Sempre avisar o usuário com sinceridade, lealdade e entrega."}
]

conn = sqlite3.connect('instance/jgnext.db')
cursor = conn.cursor()

# Aplica a todos os agentes
cursor.execute("SELECT name, skills FROM ai_agents")
agents = cursor.fetchall()

for agent_name, skills_json in agents:
    if skills_json:
        current_skills = json.loads(skills_json)
    else:
        current_skills = []
    # Adiciona as novas skills se não existirem
    for skill in skills:
        if not any(s.get('name') == skill['name'] for s in current_skills):
            current_skills.append(skill)
    new_skills_json = json.dumps(current_skills, ensure_ascii=False)
    cursor.execute("UPDATE ai_agents SET skills = ? WHERE name = ?", (new_skills_json, agent_name))
    print(f"Skills extras aplicadas ao agente {agent_name}.")

conn.commit()
conn.close()
print("Skills para todos os cenários aplicadas a todos os agentes.")
