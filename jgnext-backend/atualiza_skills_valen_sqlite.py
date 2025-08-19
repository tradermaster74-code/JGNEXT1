import sqlite3
import json

skills = [
    {"name": "Gestão de Inovação e Projetos Estratégicos", "description": "Gerencia iniciativas de inovação, P&D e projetos estratégicos.", "endpoint": "/api/valen/innovation-projects", "enabled": True},
    {"name": "Automação de Processos de Inovação", "description": "Automatiza fluxos de ideação, avaliação e implementação de ideias.", "endpoint": "/api/valen/innovation-automation", "enabled": True},
    {"name": "Integração com Plataformas de Inovação", "description": "Conecta com plataformas de inovação aberta, startups e hubs.", "endpoint": "/api/valen/innovation-platforms", "enabled": True},
    {"name": "Monitoramento de Tendências e Tecnologias", "description": "Acompanha tendências de mercado e novas tecnologias.", "endpoint": "/api/valen/trends-monitoring", "enabled": True},
    {"name": "Gestão de Parcerias Estratégicas", "description": "Gerencia parcerias com universidades, startups e empresas.", "endpoint": "/api/valen/partnerships", "enabled": True},
    {"name": "Geração de Relatórios de Inovação", "description": "Cria relatórios sobre iniciativas, resultados e oportunidades.", "endpoint": "/api/valen/innovation-reports", "enabled": True},
    {"name": "Notificações Inteligentes de Oportunidades", "description": "Envia alertas sobre editais, desafios e oportunidades de inovação.", "endpoint": "/api/valen/innovation-notifications", "enabled": True},
    {"name": "Central de Conhecimento em Inovação", "description": "Organiza conteúdos, cases e melhores práticas de inovação.", "endpoint": "/api/valen/innovation-knowledge", "enabled": True},
    {"name": "Orquestração Multiagente para Inovação", "description": "Coordena ações com outros agentes para projetos inovadores.", "endpoint": "/api/valen/multiagent", "enabled": True},
    {"name": "Análise de Impacto e Viabilidade", "description": "Avalia impacto, riscos e viabilidade de projetos inovadores.", "endpoint": "/api/valen/impact-analysis", "enabled": True}
]

conn = sqlite3.connect('instance/jgnext.db')
cursor = conn.cursor()

skills_json = json.dumps(skills, ensure_ascii=False)
cursor.execute("""
    UPDATE ai_agents
    SET skills = ?
    WHERE name = ?
""", (skills_json, "Valen Torres"))

conn.commit()
conn.close()
print("Skills do agente Valen Torres atualizadas no banco.")
