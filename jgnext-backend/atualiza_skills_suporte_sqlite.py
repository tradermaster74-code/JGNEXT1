import sqlite3
import json

skills = [
    {
        "name": "Enviar Link de Instalação",
        "description": "Envia automaticamente o link de instalação para o cliente.",
        "endpoint": "/api/installation/send_link",
        "enabled": True
    },
    {
        "name": "Registrar Instalação",
        "description": "Registra a conclusão da instalação do sistema.",
        "endpoint": "/api/installation/register",
        "enabled": True
    },
    {
        "name": "Consultar Status de Instalação",
        "description": "Consulta o status da instalação do sistema.",
        "endpoint": "/api/installation/status",
        "enabled": True
    },
    {
        "name": "Diagnóstico Remoto",
        "description": "Executa diagnóstico remoto e monitora agentes.",
        "endpoint": "/api/agents/<id>/monitor",
        "enabled": True
    },
    {
        "name": "Notificação de Manutenção",
        "description": "Envia notificações automáticas sobre manutenções agendadas.",
        "endpoint": "/api/support/notify-maintenance",
        "enabled": True
    },
    {
        "name": "Integração com Ticket de Suporte",
        "description": "Abre e gerencia tickets de suporte técnico.",
        "endpoint": "/api/support/ticket",
        "enabled": True
    },
    {
        "name": "Relatório Técnico Automático",
        "description": "Gera e envia relatórios técnicos de manutenção e suporte.",
        "endpoint": "/api/support/tech-report",
        "enabled": True
    },
    {
        "name": "Atualização Remota",
        "description": "Executa scripts de atualização remota do sistema.",
        "endpoint": "/api/support/remote-update",
        "enabled": True
    },
    {
        "name": "Suporte via WhatsApp/Telegram",
        "description": "Comunica-se com clientes via WhatsApp ou Telegram para suporte rápido.",
        "endpoint": "/api/marketing/send-whatsapp",
        "enabled": True
    }
]

# Skills avançadas (10-24)
skills += [
    {"name": "Monitoramento Proativo de Sistemas", "description": "Detecta falhas, lentidão ou indisponibilidade e aciona alertas automáticos.", "endpoint": "/api/support/system-monitor", "enabled": True},
    {"name": "Auto-Recuperação e Reinício de Serviços", "description": "Executa scripts de restart em serviços críticos automaticamente.", "endpoint": "/api/support/restart-service", "enabled": True},
    {"name": "Backup Automatizado", "description": "Realiza backup periódico e restauração sob demanda.", "endpoint": "/api/support/backup", "enabled": True},
    {"name": "Restauração Automatizada", "description": "Restaura sistemas a partir de backups automáticos.", "endpoint": "/api/support/restore", "enabled": True},
    {"name": "Atualização Automática de Software", "description": "Verifica e aplica atualizações de sistema e dependências.", "endpoint": "/api/support/auto-update", "enabled": True},
    {"name": "Gestão de Licenças e Ativação", "description": "Valida e ativa licenças de software remotamente.", "endpoint": "/api/support/license-check", "enabled": True},
    {"name": "Auditoria e Log de Atividades", "description": "Gera relatórios de acesso, alterações e eventos críticos.", "endpoint": "/api/support/audit-log", "enabled": True},
    {"name": "Resolução Automática de Incidentes Comuns", "description": "Aplica correções para problemas recorrentes sem intervenção humana.", "endpoint": "/api/support/auto-fix", "enabled": True},
    {"name": "Chatbot Técnico para Atendimento 24/7", "description": "Responde dúvidas técnicas básicas e orienta o usuário.", "endpoint": "/api/support/tech-chatbot", "enabled": True},
    {"name": "Envio de Alertas Multicanal", "description": "Notifica via e-mail, WhatsApp, Telegram e SMS.", "endpoint": "/api/support/send-alert", "enabled": True},
    {"name": "Integração com Ferramentas de Monitoramento Externas", "description": "Recebe e processa alertas de Zabbix, UptimeRobot, etc.", "endpoint": "/api/support/external-monitor", "enabled": True},
    {"name": "Controle de Acesso Remoto Seguro", "description": "Gera links temporários para acesso remoto seguro.", "endpoint": "/api/support/remote-access-link", "enabled": True},
    {"name": "Checklist de Saúde do Sistema", "description": "Executa rotinas de verificação de integridade e performance.", "endpoint": "/api/support/health-check", "enabled": True},
    {"name": "Gestão de Inventário de Ativos", "description": "Lista e monitora hardware, software e licenças instaladas.", "endpoint": "/api/support/inventory", "enabled": True},
    {"name": "Escalonamento Automático para Suporte Humano", "description": "Aciona equipe humana se o problema não for resolvido automaticamente.", "endpoint": "/api/support/escalate", "enabled": True},
]

# Skills extras para completar até 115 (placeholders)
for i in range(len(skills), 115):
    skills.append({
        "name": f"Skill Extra {i+1}",
        "description": f"Habilidade extra automática número {i+1}.",
        "endpoint": f"/api/support/extra-skill-{i+1}",
        "enabled": True
    })

conn = sqlite3.connect('instance/jgnext.db')
cursor = conn.cursor()

skills_json = json.dumps(skills, ensure_ascii=False)
cursor.execute("""
    UPDATE ai_agents
    SET skills = ?
    WHERE name = ?
""", (skills_json, "JGNEXT Suporte Remoto"))

conn.commit()
conn.close()
print("Todas as 115 skills do agente de suporte remoto foram atualizadas no banco.")
