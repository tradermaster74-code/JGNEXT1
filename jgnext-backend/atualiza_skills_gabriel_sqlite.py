import sqlite3
import json

skills = [
    {"name": "Cadastro e Gerenciamento de Integrações", "description": "Cadastra, edita e remove integrações de APIs e webhooks.", "endpoint": "/api/integrations/manage", "enabled": True},
    {"name": "Teste e Validação de Integrações", "description": "Testa e valida integrações entre sistemas e serviços.", "endpoint": "/api/integrations/test", "enabled": True},
    {"name": "Monitoramento de Status de Integrações", "description": "Monitora o status e a saúde das integrações em tempo real.", "endpoint": "/api/integrations/monitor", "enabled": True},
    {"name": "Sincronização de Dados entre Sistemas", "description": "Sincroniza dados automaticamente entre sistemas (ex: CRM, ERP, marketing).", "endpoint": "/api/integrations/sync", "enabled": True},
    {"name": "Integração com Plataformas de Terceiros", "description": "Conecta e integra com Google, Facebook, HubSpot, etc.", "endpoint": "/api/integrations/third-party", "enabled": True},
    {"name": "Notificações de Falhas ou Sucesso de Integrações", "description": "Envia alertas automáticos sobre falhas ou sucesso nas integrações.", "endpoint": "/api/integrations/notify", "enabled": True},
    {"name": "Execução de Scripts de Integração sob Demanda", "description": "Executa scripts personalizados para integrações específicas.", "endpoint": "/api/integrations/run-script", "enabled": True},
    {"name": "Relatórios de Logs de Integração", "description": "Gera relatórios detalhados de logs e eventos de integração.", "endpoint": "/api/integrations/logs", "enabled": True},
    {"name": "Agendamento de Sincronizações Automáticas", "description": "Agenda sincronizações periódicas entre sistemas.", "endpoint": "/api/integrations/schedule-sync", "enabled": True},
    {"name": "Escalonamento para Suporte em Caso de Falha Crítica", "description": "Aciona suporte humano automaticamente em caso de falha crítica.", "endpoint": "/api/integrations/escalate", "enabled": True}
]

conn = sqlite3.connect('instance/jgnext.db')
cursor = conn.cursor()

skills_json = json.dumps(skills, ensure_ascii=False)
cursor.execute("""
    UPDATE ai_agents
    SET skills = ?
    WHERE name = ?
""", (skills_json, "Gabriel Silva"))

conn.commit()
conn.close()
print("Skills do agente Gabriel Silva atualizadas no banco.")
