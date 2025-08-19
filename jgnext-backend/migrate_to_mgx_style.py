"""
Script de migração para novas tabelas do sistema multi-agente
Executa as migrations necessárias para o novo sistema
"""
import sqlite3
import json
from datetime import datetime

def create_new_tables():
    """Cria as novas tabelas necessárias"""
    
    conn = sqlite3.connect('instance/jgnext.db')
    cursor = conn.cursor()
    
    # Tabela de workflow_tasks
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS workflow_tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id VARCHAR(100) NOT NULL,
        task_type VARCHAR(50) NOT NULL,
        priority INTEGER DEFAULT 2,
        status VARCHAR(20) DEFAULT 'pending',
        assigned_agent_id INTEGER,
        parent_task_id INTEGER,
        description TEXT NOT NULL,
        input_data TEXT,
        output_data TEXT,
        estimated_duration INTEGER,
        actual_duration INTEGER,
        started_at DATETIME,
        completed_at DATETIME,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (assigned_agent_id) REFERENCES ai_agents (id),
        FOREIGN KEY (parent_task_id) REFERENCES workflow_tasks (id)
    )
    ''')
    
    # Tabela de colaborações entre agentes
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS agent_collaborations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source_agent_id INTEGER NOT NULL,
        target_agent_id INTEGER NOT NULL,
        task_id INTEGER,
        collaboration_type VARCHAR(50),
        message TEXT,
        data_shared TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        processed_at DATETIME,
        status VARCHAR(20) DEFAULT 'pending',
        FOREIGN KEY (source_agent_id) REFERENCES ai_agents (id),
        FOREIGN KEY (target_agent_id) REFERENCES ai_agents (id),
        FOREIGN KEY (task_id) REFERENCES workflow_tasks (id)
    )
    ''')
    
    # Tabela de workflows de projeto
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS project_workflows (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_type VARCHAR(50) NOT NULL,
        workflow_steps TEXT NOT NULL,
        estimated_total_time INTEGER,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Tabela de capacidades dos agentes
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS agent_capabilities (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        agent_id INTEGER NOT NULL,
        capability_name VARCHAR(100) NOT NULL,
        capability_type VARCHAR(50),
        proficiency_level INTEGER DEFAULT 1,
        description TEXT,
        parameters TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (agent_id) REFERENCES ai_agents (id)
    )
    ''')
    
    # Tabelas do sistema de créditos
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS credit_transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        transaction_type VARCHAR(20) NOT NULL,
        credits_amount INTEGER NOT NULL,
        description VARCHAR(255),
        project_id VARCHAR(100),
        task_id INTEGER,
        agent_id INTEGER,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        metadata TEXT,
        FOREIGN KEY (user_id) REFERENCES user (id),
        FOREIGN KEY (task_id) REFERENCES workflow_tasks (id),
        FOREIGN KEY (agent_id) REFERENCES ai_agents (id)
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS user_subscriptions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        plan_type VARCHAR(20) NOT NULL,
        monthly_credits INTEGER NOT NULL,
        daily_credits INTEGER NOT NULL,
        current_monthly_credits INTEGER DEFAULT 0,
        current_daily_credits INTEGER DEFAULT 0,
        start_date DATETIME DEFAULT CURRENT_TIMESTAMP,
        end_date DATETIME,
        last_daily_reset DATETIME DEFAULT CURRENT_TIMESTAMP,
        last_monthly_reset DATETIME DEFAULT CURRENT_TIMESTAMP,
        status VARCHAR(20) DEFAULT 'active',
        stripe_subscription_id VARCHAR(100),
        FOREIGN KEY (user_id) REFERENCES user (id)
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS credit_costs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        operation_type VARCHAR(50) NOT NULL,
        base_cost INTEGER NOT NULL,
        simple_multiplier REAL DEFAULT 1.0,
        medium_multiplier REAL DEFAULT 1.5,
        complex_multiplier REAL DEFAULT 2.0,
        description VARCHAR(255),
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    conn.commit()
    print("✅ Tabelas criadas com sucesso!")
    
    return conn, cursor

def update_existing_agents():
    """Atualiza agentes existentes com novos campos"""
    
    conn = sqlite3.connect('instance/jgnext.db')
    cursor = conn.cursor()
    
    # Verifica colunas existentes na tabela ai_agents
    cursor.execute("PRAGMA table_info(ai_agents)")
    columns = [column[1] for column in cursor.fetchall()]
    
    if 'type' not in columns:
        cursor.execute('ALTER TABLE ai_agents ADD COLUMN type VARCHAR(50)')
        print("✅ Coluna 'type' adicionada à tabela ai_agents")
    
    if 'email' not in columns:
        cursor.execute('ALTER TABLE ai_agents ADD COLUMN email VARCHAR(120)')
        print("✅ Coluna 'email' adicionada à tabela ai_agents")
    
    # Atualiza agentes existentes com tipos específicos
    cursor.execute("SELECT id, name FROM ai_agents")
    agents = cursor.fetchall()
    
    for agent_id, name in agents:
        if not name:
            continue
            
        # Determina o tipo baseado no nome
        agent_type = 'team_leader'  # default
        
        if 'marketing' in name.lower() or 'vendas' in name.lower():
            agent_type = 'marketing_specialist'
        elif 'dados' in name.lower() or 'analista' in name.lower():
            agent_type = 'data_analyst'
        elif 'desenvolvedor' in name.lower() or 'engenheiro' in name.lower():
            agent_type = 'software_engineer'
        elif 'arquiteto' in name.lower() or 'sistema' in name.lower():
            agent_type = 'system_architect'
        elif 'produto' in name.lower() or 'gerente' in name.lower():
            agent_type = 'product_manager'
        
        cursor.execute("UPDATE ai_agents SET type = ? WHERE id = ?", (agent_type, agent_id))
    
    conn.commit()
    print("✅ Agentes existentes atualizados com tipos!")
    
    return conn, cursor

def create_specialized_agents():
    """Cria agentes especializados como no MGX.dev"""
    
    conn = sqlite3.connect('instance/jgnext.db')
    cursor = conn.cursor()
    
    # Agentes especializados inspirados no MGX.dev
    specialized_agents = [
        {
            'name': 'Mike - Líder da Equipe',
            'type': 'team_leader',
            'email': 'mike@jgnext.com',
            'status': 'ativo',
            'skills': [
                {'name': 'Coordenação de Equipe', 'endpoint': '/api/orchestrator/coordinate'},
                {'name': 'Planejamento de Projetos', 'endpoint': '/api/orchestrator/plan'},
                {'name': 'Busca Inteligente', 'endpoint': '/api/tools/search'},
                {'name': 'Comunicação Multi-Agente', 'endpoint': '/api/orchestrator/communicate'}
            ]
        },
        {
            'name': 'Emma - Gerente de Produto',
            'type': 'product_manager',
            'email': 'emma@jgnext.com',
            'status': 'ativo',
            'skills': [
                {'name': 'Análise de Requisitos', 'endpoint': '/api/analysis/requirements'},
                {'name': 'Pesquisa de Mercado', 'endpoint': '/api/research/market'},
                {'name': 'Criação de PRD', 'endpoint': '/api/docs/prd'},
                {'name': 'Jornada do Usuário', 'endpoint': '/api/ux/journey'}
            ]
        },
        {
            'name': 'Bob - Arquiteto de Sistema',
            'type': 'system_architect',
            'email': 'bob@jgnext.com',
            'status': 'ativo',
            'skills': [
                {'name': 'Design de Arquitetura', 'endpoint': '/api/architecture/design'},
                {'name': 'Diagramas de Sistema', 'endpoint': '/api/diagrams/create'},
                {'name': 'Especificações Técnicas', 'endpoint': '/api/specs/technical'},
                {'name': 'Planejamento de Infraestrutura', 'endpoint': '/api/infrastructure/plan'}
            ]
        },
        {
            'name': 'Alex - Engenheiro de Software',
            'type': 'software_engineer',
            'email': 'alex@jgnext.com',
            'status': 'ativo',
            'skills': [
                {'name': 'Desenvolvimento Full-Stack', 'endpoint': '/api/development/fullstack'},
                {'name': 'Deploy Automático', 'endpoint': '/api/deploy/auto'},
                {'name': 'Integração de APIs', 'endpoint': '/api/integration/apis'},
                {'name': 'Geração de Código', 'endpoint': '/api/codegen/generate'},
                {'name': 'Testes Automatizados', 'endpoint': '/api/testing/auto'}
            ]
        },
        {
            'name': 'David - Analista de Dados',
            'type': 'data_analyst',
            'email': 'david@jgnext.com',
            'status': 'ativo',
            'skills': [
                {'name': 'Análise de Dados', 'endpoint': '/api/data/analyze'},
                {'name': 'Machine Learning', 'endpoint': '/api/ml/train'},
                {'name': 'Visualização de Dados', 'endpoint': '/api/visualization/create'},
                {'name': 'Web Scraping', 'endpoint': '/api/scraping/execute'},
                {'name': 'Processamento de Linguagem Natural', 'endpoint': '/api/nlp/process'}
            ]
        }
    ]
    
    for agent_data in specialized_agents:
        # Verifica se agente já existe
        cursor.execute("SELECT id FROM ai_agents WHERE name = ?", (agent_data['name'],))
        existing = cursor.fetchone()
        
        if not existing:
            cursor.execute('''
                INSERT INTO ai_agents (name, type, email, status, skills, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                agent_data['name'],
                agent_data['type'],
                agent_data['email'],
                agent_data['status'],
                json.dumps(agent_data['skills']),
                datetime.now().isoformat()
            ))
            print(f"✅ Agente criado: {agent_data['name']}")
        else:
            print(f"⚠️ Agente já existe: {agent_data['name']}")
    
    conn.commit()
    print("✅ Agentes especializados configurados!")
    
    return conn, cursor

def setup_credit_system():
    """Configura sistema de créditos inicial"""
    
    conn = sqlite3.connect('instance/jgnext.db')
    cursor = conn.cursor()
    
    # Custos base das operações
    operation_costs = [
        ('create_website', 50000, 1.0, 1.5, 2.0, 'Criação de website'),
        ('create_ecommerce', 150000, 1.0, 1.5, 2.0, 'Criação de e-commerce'),
        ('create_dashboard', 100000, 1.0, 1.5, 2.0, 'Criação de dashboard'),
        ('analyze_requirements', 25000, 1.0, 1.5, 2.0, 'Análise de requisitos'),
        ('generate_code', 75000, 1.0, 1.5, 2.0, 'Geração de código'),
        ('deploy_application', 30000, 1.0, 1.5, 2.0, 'Deploy de aplicação'),
        ('data_analysis', 40000, 1.0, 1.5, 2.0, 'Análise de dados'),
        ('ai_communication', 5000, 1.0, 1.0, 1.0, 'Comunicação com IA'),
        ('file_generation', 20000, 1.0, 1.5, 2.0, 'Geração de arquivos'),
        ('image_processing', 35000, 1.0, 1.5, 2.0, 'Processamento de imagens')
    ]
    
    for cost_data in operation_costs:
        cursor.execute('''
            INSERT OR REPLACE INTO credit_costs 
            (operation_type, base_cost, simple_multiplier, medium_multiplier, complex_multiplier, description)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', cost_data)
    
    print("✅ Sistema de créditos configurado!")
    
    conn.commit()
    conn.close()

def main():
    """Executa todas as migrações"""
    print("🚀 Iniciando migração do banco de dados...")
    
    # Cria novas tabelas
    conn, cursor = create_new_tables()
    
    # Atualiza agentes existentes
    update_existing_agents()
    
    # Cria agentes especializados
    create_specialized_agents()
    
    # Configura sistema de créditos
    setup_credit_system()
    
    conn.close()
    
    print("\n🎉 Migração concluída com sucesso!")
    print("\n📋 Resumo das implementações:")
    print("   ✅ Sistema multi-agente avançado")
    print("   ✅ Orquestração inteligente de tarefas")
    print("   ✅ Sistema de créditos como MGX.dev")
    print("   ✅ API de desenvolvimento natural")
    print("   ✅ Colaboração entre agentes")
    print("   ✅ Workflows personalizados")
    
    print("\n🔧 Próximos passos:")
    print("   1. Configurar chaves API (OpenAI, Anthropic)")
    print("   2. Testar endpoints de orquestração")
    print("   3. Implementar frontend conversacional")
    print("   4. Configurar deploy automático")

if __name__ == "__main__":
    main()
