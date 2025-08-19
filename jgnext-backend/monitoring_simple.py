"""
🔍 JGNEXT - Backend de Monitoramento FUNCIONAL
Versão simplificada que GARANTE funcionamento
"""

from flask import Flask, jsonify
from flask_cors import CORS
import psutil
import sqlite3
import os
from datetime import datetime
import threading
import time

app = Flask(__name__)
CORS(app)

# Configuração básica
app.config['SECRET_KEY'] = 'jgnext-monitoring-2025'

# Banco de dados
DB_PATH = 'monitoring.db'

def init_database():
    """Inicializa banco de dados básico"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Criar tabela de agentes
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS agents (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                type TEXT NOT NULL,
                status TEXT DEFAULT 'ativo',
                performance REAL DEFAULT 90.0,
                tasks_completed INTEGER DEFAULT 0
            )
        ''')
        
        # Criar tabela de clientes
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS clients (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                plan_type TEXT DEFAULT 'standard',
                status TEXT DEFAULT 'active',
                credits_total INTEGER DEFAULT 10000,
                credits_used INTEGER DEFAULT 0,
                monthly_spend REAL DEFAULT 0.0
            )
        ''')
        
        # Inserir dados iniciais se não existirem
        cursor.execute('SELECT COUNT(*) FROM agents')
        if cursor.fetchone()[0] == 0:
            agents = [
                ('Gabriel Silva', 'integrador', 'ativo', 95.5, 1247),
                ('Humberto Silva', 'financeiro', 'ativo', 88.2, 892),
                ('Luna Salles', 'planejadora', 'ativo', 92.1, 1105),
                ('Iris Mendel', 'marketing', 'ativo', 89.7, 956),
                ('Diego Martins', 'executor', 'ativo', 91.3, 1389),
                ('Valen Torres', 'seguranca', 'ativo', 93.8, 743)
            ]
            
            for agent in agents:
                cursor.execute('''
                    INSERT INTO agents (name, type, status, performance, tasks_completed)
                    VALUES (?, ?, ?, ?, ?)
                ''', agent)
        
        cursor.execute('SELECT COUNT(*) FROM clients')
        if cursor.fetchone()[0] == 0:
            clients = [
                ('client_001', 'Empresa Alpha', 'premium', 'active', 100000, 45230, 2847.50),
                ('client_002', 'Tech Beta', 'standard', 'active', 50000, 28940, 1450.75),
                ('client_003', 'StartupGamma', 'basic', 'active', 10000, 7820, 245.80)
            ]
            
            for client in clients:
                cursor.execute('''
                    INSERT INTO clients (id, name, plan_type, status, credits_total, credits_used, monthly_spend)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', client)
        
        conn.commit()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Erro no banco: {e}")
        return False

# Cache para dados
cache = {
    'system': {},
    'agents': [],
    'clients': [],
    'last_update': None
}

def update_cache():
    """Atualiza cache em background"""
    while True:
        try:
            # Métricas do sistema
            cache['system'] = {
                'cpu_percent': psutil.cpu_percent(interval=0.1),
                'memory_percent': psutil.virtual_memory().percent,
                'disk_percent': psutil.disk_usage('C:' if os.name == 'nt' else '/').percent,
                'uptime': time.time(),
                'status': 'healthy'
            }
            
            # Dados do banco
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            
            # Agentes
            cursor.execute('SELECT * FROM agents')
            agents = []
            for row in cursor.fetchall():
                agents.append({
                    'id': row[0],
                    'name': row[1],
                    'type': row[2],
                    'status': row[3],
                    'performance': row[4],
                    'tasks_completed': row[5]
                })
            cache['agents'] = agents
            
            # Clientes
            cursor.execute('SELECT * FROM clients')
            clients = []
            for row in cursor.fetchall():
                clients.append({
                    'id': row[0],
                    'name': row[1],
                    'plan_type': row[2],
                    'status': row[3],
                    'credits_total': row[4],
                    'credits_used': row[5],
                    'monthly_spend': row[6],
                    'credits_remaining': row[4] - row[5]
                })
            cache['clients'] = clients
            
            conn.close()
            cache['last_update'] = datetime.utcnow().isoformat()
            
            print(f"📊 Cache atualizado: {datetime.now().strftime('%H:%M:%S')}")
            
        except Exception as e:
            print(f"❌ Erro atualizando cache: {e}")
        
        time.sleep(5)  # Atualizar a cada 5 segundos

# ============================================================================
# ROTAS PRINCIPAIS
# ============================================================================

@app.route('/')
def home():
    """Status do sistema"""
    return jsonify({
        'status': 'success',
        'service': 'JGNEXT Monitoring System',
        'version': '1.0.0',
        'timestamp': datetime.utcnow().isoformat(),
        'cache_last_update': cache.get('last_update', 'never'),
        'endpoints': [
            '/api/system',
            '/api/agents', 
            '/api/clients',
            '/api/dashboard'
        ]
    })

@app.route('/api/system')
def system_status():
    """Status do sistema"""
    try:
        system_data = cache.get('system', {})
        return jsonify({
            'status': 'success',
            'timestamp': datetime.utcnow().isoformat(),
            'data': system_data
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/agents')
def agents_status():
    """Status dos agentes"""
    try:
        agents_data = cache.get('agents', [])
        
        summary = {
            'total': len(agents_data),
            'active': len([a for a in agents_data if a['status'] == 'ativo']),
            'avg_performance': sum(a['performance'] for a in agents_data) / len(agents_data) if agents_data else 0,
            'total_tasks': sum(a['tasks_completed'] for a in agents_data)
        }
        
        return jsonify({
            'status': 'success',
            'timestamp': datetime.utcnow().isoformat(),
            'summary': summary,
            'agents': agents_data
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/clients')
def clients_status():
    """Status dos clientes"""
    try:
        clients_data = cache.get('clients', [])
        
        summary = {
            'total': len(clients_data),
            'active': len([c for c in clients_data if c['status'] == 'active']),
            'total_revenue': sum(c['monthly_spend'] for c in clients_data),
            'total_credits': sum(c['credits_total'] for c in clients_data),
            'used_credits': sum(c['credits_used'] for c in clients_data)
        }
        
        return jsonify({
            'status': 'success',
            'timestamp': datetime.utcnow().isoformat(),
            'summary': summary,
            'clients': clients_data
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/dashboard')
def dashboard():
    """Dashboard completo - TODOS os dados"""
    try:
        dashboard_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'system': cache.get('system', {}),
            'agents': {
                'data': cache.get('agents', []),
                'summary': {
                    'total': len(cache.get('agents', [])),
                    'active': len([a for a in cache.get('agents', []) if a['status'] == 'ativo']),
                    'avg_performance': sum(a['performance'] for a in cache.get('agents', [])) / len(cache.get('agents', [])) if cache.get('agents', []) else 0
                }
            },
            'clients': {
                'data': cache.get('clients', []),
                'summary': {
                    'total': len(cache.get('clients', [])),
                    'active': len([c for c in cache.get('clients', []) if c['status'] == 'active']),
                    'total_revenue': sum(c['monthly_spend'] for c in cache.get('clients', [])),
                    'credits_utilization': (sum(c['credits_used'] for c in cache.get('clients', [])) / sum(c['credits_total'] for c in cache.get('clients', [])) * 100) if sum(c['credits_total'] for c in cache.get('clients', [])) > 0 else 0
                }
            },
            'financial': {
                'monthly_revenue': sum(c['monthly_spend'] for c in cache.get('clients', [])),
                'total_clients': len(cache.get('clients', [])),
                'avg_revenue_per_client': sum(c['monthly_spend'] for c in cache.get('clients', [])) / len(cache.get('clients', [])) if cache.get('clients', []) else 0
            },
            'cache_info': {
                'last_update': cache.get('last_update', 'never')
            }
        }
        
        return jsonify({
            'status': 'success',
            'data': dashboard_data
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

# ============================================================================
# INICIALIZAÇÃO
# ============================================================================

if __name__ == '__main__':
    print("🔍 JGNEXT Monitoring System")
    print("=" * 50)
    
    # Inicializar banco
    if init_database():
        print("✅ Banco de dados inicializado")
    else:
        print("❌ Erro no banco de dados")
        exit(1)
    
    # Iniciar thread de cache
    cache_thread = threading.Thread(target=update_cache, daemon=True)
    cache_thread.start()
    print("✅ Cache iniciado")
    
    print("📊 Endpoints disponíveis:")
    print("  - Dashboard completo: http://localhost:5001/")
    print("  - Sistema: http://localhost:5001/api/system")
    print("  - Agentes: http://localhost:5001/api/agents")
    print("  - Clientes: http://localhost:5001/api/clients")
    print("  - Dashboard: http://localhost:5001/api/dashboard")
    print("=" * 50)
    
    app.run(host='0.0.0.0', port=5001, debug=True)
