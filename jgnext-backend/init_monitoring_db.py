"""
🔧 Inicializador do Banco de Dados para Monitoramento
Cria todas as tabelas necessárias com dados de exemplo
"""

import sqlite3
import os
from datetime import datetime

def create_monitoring_database():
    """Cria banco de dados com todas as tabelas para monitoramento"""
    
    db_path = 'monitoring.db'
    
    # Remover banco existente se houver
    if os.path.exists(db_path):
        os.remove(db_path)
        print("🗑️ Banco anterior removido")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("📊 Criando estrutura do banco...")
    
    # Tabela de agentes
    cursor.execute('''
        CREATE TABLE ai_agents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            type TEXT NOT NULL,
            status TEXT NOT NULL,
            tasks_completed INTEGER DEFAULT 0,
            tasks_failed INTEGER DEFAULT 0,
            response_time_avg REAL DEFAULT 0.0,
            cpu_usage REAL DEFAULT 0.0,
            memory_usage REAL DEFAULT 0.0,
            uptime_hours REAL DEFAULT 0.0,
            performance_score REAL DEFAULT 0.0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tabela de clientes
    cursor.execute('''
        CREATE TABLE clients (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            plan_type TEXT NOT NULL,
            status TEXT NOT NULL,
            credits_total INTEGER DEFAULT 0,
            credits_used INTEGER DEFAULT 0,
            credits_remaining INTEGER DEFAULT 0,
            api_calls_today INTEGER DEFAULT 0,
            monthly_spend REAL DEFAULT 0.0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tabela de uso de IA
    cursor.execute('''
        CREATE TABLE ai_usage (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id TEXT NOT NULL,
            service_type TEXT NOT NULL,
            credits_used INTEGER NOT NULL,
            cost REAL NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (client_id) REFERENCES clients (id)
        )
    ''')
    
    # Tabela de métricas financeiras
    cursor.execute('''
        CREATE TABLE financial_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            revenue_monthly REAL DEFAULT 0.0,
            revenue_daily REAL DEFAULT 0.0,
            arr REAL DEFAULT 0.0,
            mrr REAL DEFAULT 0.0,
            costs_ai REAL DEFAULT 0.0,
            costs_infrastructure REAL DEFAULT 0.0,
            profit_margin REAL DEFAULT 0.0,
            growth_rate REAL DEFAULT 0.0,
            churn_rate REAL DEFAULT 0.0,
            cac REAL DEFAULT 0.0,
            ltv REAL DEFAULT 0.0,
            date DATE DEFAULT CURRENT_DATE,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tabela de system metrics
    cursor.execute('''
        CREATE TABLE system_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cpu_percent REAL NOT NULL,
            memory_percent REAL NOT NULL,
            disk_percent REAL NOT NULL,
            network_sent REAL DEFAULT 0.0,
            network_recv REAL DEFAULT 0.0,
            uptime_seconds REAL DEFAULT 0.0,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    print("✅ Estrutura criada! Inserindo dados de exemplo...")
    
    # Inserir agentes
    agents = [
        ('Gabriel Silva', 'integrador', 'ativo', 1247, 12, 0.8, 15.2, 23.1, 72.5, 95.5),
        ('Humberto Silva', 'financeiro', 'ativo', 892, 8, 1.2, 12.8, 19.4, 72.5, 88.2),
        ('Luna Salles', 'planejadora', 'ativo', 1105, 15, 0.9, 18.1, 25.7, 72.5, 92.1),
        ('Iris Mendel', 'marketing', 'ativo', 956, 11, 1.1, 14.5, 21.3, 72.5, 89.7),
        ('Diego Martins', 'executor', 'ativo', 1389, 9, 0.7, 16.8, 28.2, 72.5, 91.3),
        ('Valen Torres', 'seguranca', 'ativo', 743, 6, 1.0, 13.2, 20.1, 72.5, 93.8)
    ]
    
    for agent in agents:
        cursor.execute('''
            INSERT INTO ai_agents 
            (name, type, status, tasks_completed, tasks_failed, response_time_avg, 
             cpu_usage, memory_usage, uptime_hours, performance_score)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', agent)
    
    # Inserir clientes
    clients = [
        ('client_001', 'Empresa Alpha Ltda', 'contato@empresaalpha.com', 'premium', 'active', 100000, 45230, 54770, 1250, 2847.50),
        ('client_002', 'Tech Beta Solutions', 'tech@betasolutions.com', 'standard', 'active', 50000, 28940, 21060, 890, 1450.75),
        ('client_003', 'StartupGamma Inc', 'startup@gammainc.com', 'basic', 'active', 10000, 7820, 2180, 320, 245.80),
        ('client_004', 'Digital Delta Corp', 'info@deltacorp.com', 'premium', 'active', 75000, 32150, 42850, 945, 1980.25),
        ('client_005', 'Innovation Epsilon', 'hello@epsilon.com', 'standard', 'active', 30000, 18750, 11250, 580, 895.60)
    ]
    
    for client in clients:
        cursor.execute('''
            INSERT INTO clients 
            (id, name, email, plan_type, status, credits_total, credits_used, credits_remaining, api_calls_today, monthly_spend)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', client)
    
    # Inserir uso de IA
    ai_usage = [
        # Client 001
        ('client_001', 'openai', 25000, 1500.00),
        ('client_001', 'claude', 15000, 950.50),
        ('client_001', 'groq', 5230, 397.00),
        # Client 002
        ('client_002', 'openai', 18000, 1100.00),
        ('client_002', 'claude', 8940, 580.25),
        ('client_002', 'groq', 2000, 150.50),
        # Client 003
        ('client_003', 'openai', 5000, 320.00),
        ('client_003', 'claude', 2320, 156.80),
        ('client_003', 'groq', 500, 45.00),
        # Client 004
        ('client_004', 'openai', 20000, 1250.00),
        ('client_004', 'claude', 9500, 620.75),
        ('client_004', 'groq', 2650, 199.50),
        # Client 005
        ('client_005', 'openai', 12000, 780.00),
        ('client_005', 'claude', 5500, 367.50),
        ('client_005', 'groq', 1250, 115.10)
    ]
    
    for usage in ai_usage:
        cursor.execute('''
            INSERT INTO ai_usage (client_id, service_type, credits_used, cost)
            VALUES (?, ?, ?, ?)
        ''', usage)
    
    # Inserir métricas financeiras
    cursor.execute('''
        INSERT INTO financial_metrics 
        (revenue_monthly, revenue_daily, arr, mrr, costs_ai, costs_infrastructure, 
         profit_margin, growth_rate, churn_rate, cac, ltv)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (8419.90, 280.66, 101038.80, 8419.90, 2547.35, 1250.00, 68.5, 15.2, 3.8, 145.50, 2450.75))
    
    # Inserir métricas de sistema atuais
    import psutil
    cursor.execute('''
        INSERT INTO system_metrics 
        (cpu_percent, memory_percent, disk_percent, network_sent, network_recv, uptime_seconds)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (
        psutil.cpu_percent(interval=0.1),
        psutil.virtual_memory().percent,
        psutil.disk_usage('C:' if os.name == 'nt' else '/').percent,
        0.0,  # network_sent
        0.0,  # network_recv
        0.0   # uptime_seconds
    ))
    
    conn.commit()
    conn.close()
    
    print("✅ Banco de dados criado com sucesso!")
    print(f"📍 Localização: {os.path.abspath(db_path)}")
    print(f"📊 Agentes: {len(agents)}")
    print(f"👥 Clientes: {len(clients)}")
    print(f"🧠 Registros de IA: {len(ai_usage)}")
    print("💰 Métricas financeiras: 1 registro")
    print("🖥️ Métricas de sistema: 1 registro")

if __name__ == '__main__':
    create_monitoring_database()
