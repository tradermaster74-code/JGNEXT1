import requests
import os

BACKEND_URL = "http://localhost:5001"
NOCODE_URL = "http://localhost:5001/api/nocode"
UPLOAD_URL = "http://localhost:5001/api/upload"

# Teste /api/chat
print("Testando /api/chat...")
resp = requests.post(f"{BACKEND_URL}/api/chat", json={"message": "Teste de integração de IA para vendas"})
print("Status:", resp.status_code)
print("Resposta:", resp.json())
assert resp.status_code == 200
assert "response" in resp.json()

# Teste /api/nocode/chat
print("Testando /api/nocode/chat...")
resp = requests.post(f"{NOCODE_URL}/chat", json={"text": "Crie um dashboard de vendas"})
print("Status:", resp.status_code)
print("Resposta:", resp.json())
assert resp.status_code in [200, 202]
assert "session_id" in resp.json()

# Teste upload de arquivo
print("Testando /api/upload...")
with open(__file__, "rb") as f:
    files = {"file": ("test_backend.py", f)}
    resp = requests.post(UPLOAD_URL, files=files)
    print("Status:", resp.status_code)
    print("Resposta:", resp.json())
    assert resp.status_code == 200
    assert "filename" in resp.json()

print("Todos os testes básicos do backend passaram!")
"""
🚀 JGNEXT Backend - Versão de Teste
Sistema simplificado para validar todas as integrações
"""

from flask import Flask, jsonify, request
import os
import sys

# Configuração básica
app = Flask(__name__)
app.config['SECRET_KEY'] = 'jgnext-test-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///jgnext_test.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

print("🚀 Iniciando JGNEXT Backend (Teste)...")

# Testar importações básicas
try:
    from flask_sqlalchemy import SQLAlchemy
    from flask_migrate import Migrate
    from flask_cors import CORS
    print("✅ Flask extensions OK")
except ImportError as e:
    print(f"❌ Erro Flask extensions: {e}")

# Configurar extensões
try:
    from extensions import db, migrate, cors
    db.init_app(app)
    migrate.init_app(app, db)
    cors.init_app(app)
    print("✅ Extensions configuradas")
except Exception as e:
    print(f"❌ Erro configurando extensions: {e}")

# Testar modelo AIAgent
try:
    from models.agent import AIAgent
    print("✅ Modelo AIAgent importado")
except Exception as e:
    print(f"❌ Erro importando AIAgent: {e}")

# Testar serviços de IA
try:
    from services.openai_service import openai_service
    print("✅ OpenAI service OK")
except Exception as e:
    print(f"⚠️ OpenAI service: {e}")

try:
    from services.claude_service import claude_service
    print("✅ Claude service OK")
except Exception as e:
    print(f"⚠️ Claude service: {e}")

try:
    from services.groq_service import groq_service
    print("✅ Groq service OK")
except Exception as e:
    print(f"⚠️ Groq service: {e}")

# ============================================================================
# ROTAS DE TESTE
# ============================================================================

@app.route('/')
def home():
    """Rota principal de teste"""
    return jsonify({
        'status': 'success',
        'message': 'JGNEXT Backend funcionando!',
        'version': '1.0.0-test',
        'routes': [
            '/api/test/database',
            '/api/test/agents',
            '/api/test/ai-services',
            '/api/test/system-info'
        ]
    })

@app.route('/api/test/database')
def test_database():
    """Testa conexão com banco de dados"""
    try:
        with app.app_context():
            db.create_all()
            
            # Verificar se tabela existe
            result = db.engine.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in result]
            
            return jsonify({
                'status': 'success',
                'message': 'Banco de dados conectado',
                'tables': tables,
                'database_url': app.config['SQLALCHEMY_DATABASE_URI']
            })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Erro no banco: {str(e)}'
        }), 500

@app.route('/api/test/agents')
def test_agents():
    """Testa operações com agentes"""
    try:
        with app.app_context():
            # Contar agentes
            try:
                agent_count = AIAgent.query.count()
                agents = AIAgent.query.all()
                agents_data = [agent.to_dict() for agent in agents]
            except Exception as e:
                # Se tabela não existe, criar
                db.create_all()
                agent_count = 0
                agents_data = []
            
            return jsonify({
                'status': 'success',
                'message': 'Agentes testados',
                'agent_count': agent_count,
                'agents': agents_data[:5]  # Primeiros 5
            })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Erro nos agentes: {str(e)}'
        }), 500

@app.route('/api/test/ai-services')
def test_ai_services():
    """Testa serviços de IA"""
    results = {}
    
    # Testar OpenAI
    try:
        test_message = "Hello, this is a test"
        result = openai_service.count_tokens(test_message)
        results['openai'] = {
            'status': 'success',
            'test_tokens': result,
            'message': 'OpenAI service funcionando'
        }
    except Exception as e:
        results['openai'] = {
            'status': 'error',
            'message': str(e)
        }
    
    # Testar Claude
    try:
        test_message = "Hello, this is a test"
        result = claude_service.count_tokens(test_message)
        results['claude'] = {
            'status': 'success',
            'test_tokens': result,
            'message': 'Claude service funcionando'
        }
    except Exception as e:
        results['claude'] = {
            'status': 'error',
            'message': str(e)
        }
    
    # Testar Groq
    try:
        test_message = "Hello, this is a test"
        result = groq_service.count_tokens(test_message)
        results['groq'] = {
            'status': 'success',
            'test_tokens': result,
            'message': 'Groq service funcionando'
        }
    except Exception as e:
        results['groq'] = {
            'status': 'error',
            'message': str(e)
        }
    
    return jsonify({
        'status': 'success',
        'message': 'Testes de IA executados',
        'results': results
    })

@app.route('/api/test/system-info')
def test_system_info():
    """Informações do sistema"""
    try:
        import psutil
        
        system_info = {
            'cpu_percent': psutil.cpu_percent(),
            'memory_percent': psutil.virtual_memory().percent,
            'disk_usage': psutil.disk_usage('/').percent if os.name != 'nt' else psutil.disk_usage('C:').percent,
            'python_version': sys.version,
            'platform': sys.platform
        }
        
        return jsonify({
            'status': 'success',
            'message': 'Informações do sistema',
            'system': system_info
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Erro sistema: {str(e)}'
        }), 500

@app.route('/api/test/create-sample-agents')
def create_sample_agents():
    """Cria agentes de exemplo para teste"""
    try:
        with app.app_context():
            db.create_all()
            
            # Verificar se já existem agentes
            existing_count = AIAgent.query.count()
            if existing_count > 0:
                return jsonify({
                    'status': 'info',
                    'message': f'Já existem {existing_count} agentes no banco'
                })
            
            # Criar agentes de exemplo
            sample_agents = [
                {
                    'name': 'Gabriel Silva',
                    'type': 'integrador',
                    'status': 'ativo',
                    'performance': 95.5
                },
                {
                    'name': 'Humberto Silva',
                    'type': 'financeiro',
                    'status': 'ativo',
                    'performance': 88.2
                },
                {
                    'name': 'Luna Salles',
                    'type': 'planejadora',
                    'status': 'ativo',
                    'performance': 92.1
                },
                {
                    'name': 'Iris Mendel',
                    'type': 'marketing',
                    'status': 'ativo',
                    'performance': 89.7
                },
                {
                    'name': 'Diego Martins',
                    'type': 'executor',
                    'status': 'ativo',
                    'performance': 91.3
                },
                {
                    'name': 'Valen Torres',
                    'type': 'seguranca',
                    'status': 'ativo',
                    'performance': 93.8
                }
            ]
            
            created_agents = []
            for agent_data in sample_agents:
                agent = AIAgent(**agent_data)
                db.session.add(agent)
                created_agents.append(agent_data['name'])
            
            db.session.commit()
            
            return jsonify({
                'status': 'success',
                'message': f'Criados {len(created_agents)} agentes',
                'agents': created_agents
            })
            
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Erro criando agentes: {str(e)}'
        }), 500

# ============================================================================
# COCKPIT API SIMPLIFICADA
# ============================================================================

@app.route('/api/cockpit/status')
def cockpit_status():
    """Status geral do cockpit"""
    try:
        with app.app_context():
            # Métricas básicas
            agent_count = AIAgent.query.count() if AIAgent.query.first() else 0
            
            return jsonify({
                'status': 'success',
                'cockpit': {
                    'agents_total': agent_count,
                    'services_active': ['database', 'api'],
                    'system_health': 'good'
                },
                'timestamp': '2025-08-14T15:30:00Z'
            })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/cockpit/agents')
def cockpit_agents():
    """Lista todos os agentes"""
    try:
        with app.app_context():
            agents = AIAgent.query.all()
            agents_data = [agent.to_dict() for agent in agents]
            
            return jsonify({
                'status': 'success',
                'agents': agents_data,
                'total': len(agents_data)
            })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 JGNEXT Backend - Servidor de Teste")
    print("="*60)
    print("📍 URLs de Teste:")
    print("   http://localhost:5000/")
    print("   http://localhost:5000/api/test/database")
    print("   http://localhost:5000/api/test/agents")  
    print("   http://localhost:5000/api/test/ai-services")
    print("   http://localhost:5000/api/test/system-info")
    print("   http://localhost:5000/api/test/create-sample-agents")
    print("   http://localhost:5000/api/cockpit/status")
    print("   http://localhost:5000/api/cockpit/agents")
    print("="*60)
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )
