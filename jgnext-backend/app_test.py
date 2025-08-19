"""
🚀 JGNEXT - App Simplificado para Testes
Versão mínima do backend para validação
"""

from flask import Flask, jsonify, request
from extensions import db, migrate, cors, jwt
from models.agent import AIAgent
from datetime import datetime
import psutil

# Criar aplicação Flask
app = Flask(__name__)

# Configurações básicas
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///jgnext.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'test-secret-key'
app.config['SECRET_KEY'] = 'test-secret'

# Inicializar extensões
db.init_app(app)
migrate.init_app(app, db)
cors.init_app(app)
jwt.init_app(app)

# ============================================================================
# ROTAS BÁSICAS PARA TESTE
# ============================================================================

@app.route('/')
def index():
    """Rota principal"""
    return jsonify({
        'message': 'JGNEXT Backend funcionando!',
        'version': '1.0.0',
        'timestamp': datetime.utcnow().isoformat(),
        'status': 'operational'
    })

@app.route('/health')
def health_check():
    """Verificação de saúde do sistema"""
    try:
        # Testar conexão com banco
        with app.app_context():
            agent_count = AIAgent.query.count()
        
        # Métricas do sistema
        cpu = psutil.cpu_percent(interval=0.1)
        memory = psutil.virtual_memory()
        
        return jsonify({
            'status': 'healthy',
            'database': 'connected',
            'agents_count': agent_count,
            'system': {
                'cpu_usage': cpu,
                'memory_usage': memory.percent,
                'memory_available': memory.available
            },
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

@app.route('/api/agents', methods=['GET'])
def get_agents():
    """Lista todos os agentes"""
    try:
        agents = AIAgent.query.all()
        return jsonify({
            'success': True,
            'count': len(agents),
            'agents': [agent.to_dict() for agent in agents]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/agents', methods=['POST'])
def create_agent():
    """Cria um novo agente"""
    try:
        data = request.get_json()
        
        agent = AIAgent(
            name=data.get('name'),
            type=data.get('type', 'assistant'),
            status='ativo'
        )
        
        db.session.add(agent)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'agent': agent.to_dict(),
            'message': 'Agente criado com sucesso'
        }), 201
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/agents/<int:agent_id>')
def get_agent(agent_id):
    """Obtém informações de um agente específico"""
    try:
        agent = AIAgent.query.get_or_404(agent_id)
        return jsonify({
            'success': True,
            'agent': agent.to_dict()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 404

@app.route('/api/metrics')
def get_metrics():
    """Métricas do sistema em tempo real"""
    try:
        # Métricas do sistema
        cpu = psutil.cpu_percent(interval=0.1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('.')
        
        # Métricas do banco
        agents_count = AIAgent.query.count()
        active_agents = AIAgent.query.filter_by(status='ativo').count()
        
        return jsonify({
            'success': True,
            'timestamp': datetime.utcnow().isoformat(),
            'system': {
                'cpu_usage': cpu,
                'memory_usage': memory.percent,
                'memory_total': memory.total,
                'memory_available': memory.available,
                'disk_usage': (disk.used / disk.total) * 100,
                'disk_free': disk.free
            },
            'database': {
                'total_agents': agents_count,
                'active_agents': active_agents
            }
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/test-ai')
def test_ai():
    """Testa funcionalidades básicas de IA"""
    try:
        # Importar serviços de IA
        try:
            from services.openai_service import openai_service
            openai_available = True
        except:
            openai_available = False
        
        try:
            from services.claude_service import claude_service
            claude_available = True
        except:
            claude_available = False
        
        try:
            from services.groq_service import groq_service
            groq_available = True
        except:
            groq_available = False
        
        return jsonify({
            'success': True,
            'ai_services': {
                'openai': openai_available,
                'claude': claude_available,
                'groq': groq_available
            },
            'message': 'Teste de IA concluído'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# INICIALIZAÇÃO DO BANCO
# ============================================================================

def init_database():
    """Inicializa o banco de dados"""
    with app.app_context():
        try:
            db.create_all()
            
            # Verificar se há agentes, se não, criar alguns padrão
            if AIAgent.query.count() == 0:
                default_agents = [
                    AIAgent(name='Gabriel Silva', type='integrador', status='ativo'),
                    AIAgent(name='Humberto Silva', type='financeiro', status='ativo'),
                    AIAgent(name='Luna Salles', type='planejadora', status='ativo'),
                    AIAgent(name='Iris Mendel', type='marketing', status='ativo'),
                    AIAgent(name='Diego Martins', type='executor', status='ativo'),
                    AIAgent(name='Valen Torres', type='seguranca', status='ativo')
                ]
                
                for agent in default_agents:
                    db.session.add(agent)
                
                db.session.commit()
                print(f"✅ {len(default_agents)} agentes padrão criados")
            
            print("✅ Banco de dados inicializado com sucesso")
            
        except Exception as e:
            print(f"❌ Erro na inicialização do banco: {e}")

# ============================================================================
# EXECUÇÃO PRINCIPAL
# ============================================================================

if __name__ == '__main__':
    print("🚀 Iniciando JGNEXT Backend (Versão de Teste)")
    print("=" * 50)
    
    # Inicializar banco
    init_database()
    
    print("\n🌐 URLs disponíveis:")
    print("   📊 Página inicial: http://localhost:5000/")
    print("   ❤️  Health check: http://localhost:5000/health")
    print("   🤖 Agentes: http://localhost:5000/api/agents")
    print("   📈 Métricas: http://localhost:5000/api/metrics")
    print("   🧠 Teste IA: http://localhost:5000/api/test-ai")
    
    print("\n🚀 Iniciando servidor...")
    print("💡 Para parar: Ctrl+C")
    print("=" * 50)
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )
