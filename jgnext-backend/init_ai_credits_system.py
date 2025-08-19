"""
🚀 INICIALIZADOR DO SISTEMA DE CRÉDITOS DE IA - JGNEXT
====================================================
Script para inicializar banco de dados e dados demo
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.ai_credits_manager import ai_credits_manager
import sqlite3
from datetime import datetime, timedelta
import random

def init_ai_credits_system():
    """Inicializa o sistema completo de créditos de IA"""
    
    print("🚀 INICIALIZANDO SISTEMA DE CRÉDITOS DE IA - JGNEXT")
    print("=" * 60)
    
    # 1. Inicializar banco de dados
    print("📦 Inicializando banco de dados...")
    ai_credits_manager.init_database()
    print("✅ Banco de dados inicializado!")
    
    # 2. Criar usuários de demonstração
    print("\n👥 Criando usuários de demonstração...")
    demo_users = [
        ("user_001", "basico"),
        ("user_002", "profissional"),
        ("user_003", "empresarial"),
        ("user_004", "premium"),
        ("user_005", "basico"),
        ("user_006", "profissional")
    ]
    
    for user_id, plan_id in demo_users:
        result = ai_credits_manager.create_user_credits(user_id, plan_id)
        if result.get('success'):
            print(f"   ✅ Usuário {user_id} criado com plano {plan_id}")
        else:
            print(f"   ⚠️ Erro ao criar usuário {user_id}: {result.get('error', 'Erro desconhecido')}")
    
    # 3. Simular uso histórico
    print("\n📊 Simulando dados históricos...")
    simulate_historical_usage()
    print("✅ Dados históricos gerados!")
    
    # 4. Mostrar estatísticas
    print("\n📈 Estatísticas do sistema:")
    dashboard_data = ai_credits_manager.get_ai_dashboard_data()
    
    print(f"   💰 Usuários ativos: {dashboard_data['business_metrics']['active_users']}")
    print(f"   💵 Receita total: R$ {dashboard_data['business_metrics']['total_revenue']:,.2f}")
    print(f"   🤖 Orçamento IA: R$ {dashboard_data['business_metrics']['ai_budget_total']:,.2f}")
    print(f"   📊 Margem de lucro: R$ {dashboard_data['business_metrics']['profit_margin']:,.2f}")
    print(f"   🆓 Requests gratuitos hoje: {dashboard_data['daily_summary']['free_requests']}")
    print(f"   💳 Requests pagos hoje: {dashboard_data['daily_summary']['paid_requests']}")
    print(f"   💚 Economia hoje: R$ {dashboard_data['daily_summary']['savings_brl']:,.2f}")
    
    print("\n🎉 SISTEMA DE CRÉDITOS DE IA INICIALIZADO COM SUCESSO!")
    print("🌐 Acesse o cockpit em: file:///C:/Projeto%20JGNEXT1/jgnext-backend/cockpit_dashboard_v3.html#ia-creditos")

def simulate_historical_usage():
    """Simula uso histórico para demonstração"""
    
    conn = sqlite3.connect(ai_credits_manager.db_path)
    cursor = conn.cursor()
    
    # Últimos 7 dias
    for i in range(7):
        date = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
        
        # Simular dados para cada provedor
        providers_data = {
            'groq': {
                'requests': random.randint(200, 600),
                'cost': 0.0,
                'is_free': True
            },
            'huggingface': {
                'requests': random.randint(50, 200),
                'cost': 0.0,
                'is_free': True
            },
            'cohere': {
                'requests': random.randint(10, 50),
                'cost': 0.0,
                'is_free': True
            },
            'together': {
                'requests': random.randint(100, 300),
                'cost': 0.0,
                'is_free': True
            },
            'ollama': {
                'requests': random.randint(300, 800),
                'cost': 0.0,
                'is_free': True
            },
            'claude': {
                'requests': random.randint(50, 200),
                'cost': random.uniform(10.0, 50.0),
                'is_free': False
            },
            'openai': {
                'requests': random.randint(30, 150),
                'cost': random.uniform(15.0, 80.0),
                'is_free': False
            }
        }
        
        for provider, data in providers_data.items():
            tokens = data['requests'] * random.randint(50, 200)
            cost_brl = data['cost'] * 5.5  # Conversão USD para BRL
            
            cursor.execute('''
                INSERT OR REPLACE INTO daily_stats 
                (date, ai_provider, total_requests, total_tokens, total_cost_usd, total_cost_brl,
                 free_requests, paid_requests)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                date, provider, data['requests'], tokens, data['cost'], cost_brl,
                data['requests'] if data['is_free'] else 0,
                0 if data['is_free'] else data['requests']
            ))
        
        # Simular uso individual dos usuários
        users = ['user_001', 'user_002', 'user_003', 'user_004', 'user_005', 'user_006']
        for user_id in users:
            for provider, data in providers_data.items():
                if random.random() < 0.7:  # 70% chance de usar cada provedor
                    user_requests = random.randint(1, data['requests'] // 10)
                    user_tokens = user_requests * random.randint(30, 150)
                    user_cost = (data['cost'] / data['requests']) * user_requests if data['requests'] > 0 else 0
                    
                    # Calcular créditos deduzidos
                    if data['is_free']:
                        credits_deducted = max(1, user_tokens // 100)
                    else:
                        credits_deducted = max(5, int(user_cost * 5.5 * 1000))
                    
                    cursor.execute('''
                        INSERT INTO ai_usage 
                        (user_id, ai_provider, task_type, tokens_used, cost_usd, cost_brl,
                         credits_deducted, timestamp, task_complexity)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        user_id, provider, 'demo_task', user_tokens, user_cost, 
                        user_cost * 5.5, credits_deducted, 
                        datetime.now() - timedelta(days=i, hours=random.randint(0, 23)),
                        random.choice(['simple', 'medium', 'complex'])
                    ))
    
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_ai_credits_system()
