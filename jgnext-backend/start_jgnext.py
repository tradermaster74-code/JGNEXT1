"""
🚀 JGNEXT - Script de Inicialização Completa
Configura e inicializa todo o sistema integrado
"""

import os
import sys
import subprocess
from datetime import datetime

def print_banner():
    """Exibe banner do sistema"""
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                            🚀 JGNEXT COCKPIT                                 ║
║                     Sistema Integrado de IA e Relatórios                     ║
║                                                                              ║
║  ✨ Frontend Otimizado    🤖 6 Agentes Especializados                        ║
║  📊 Relatórios em Tempo Real    🔗 WebSocket Ativo                           ║
║  ⚡ APIs Múltiplas (OpenAI + Claude + Groq)                                  ║
╚══════════════════════════════════════════════════════════════════════════════╝
    """)

def check_dependencies():
    """Verifica dependências necessárias"""
    required_packages = [
        'flask',
        'flask-socketio',
        'openai',
        'anthropic',
        'requests',
        'psutil',
        'flask-babel',
        'flask-sqlalchemy',
        'flask-migrate',
        'flask-cors',
        'flask-jwt-extended'
    ]
    
    print("🔍 Verificando dependências...")
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} - FALTANDO")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n⚠️  Instalando pacotes faltantes: {', '.join(missing_packages)}")
        subprocess.run([sys.executable, '-m', 'pip', 'install'] + missing_packages)
        print("✅ Dependências instaladas!")
    else:
        print("✅ Todas as dependências estão instaladas!")

def check_config():
    """Verifica configuração"""
    print("\n🔧 Verificando configuração...")
    
    # Verificar arquivo de config
    if os.path.exists('config.py'):
        print("  ✅ config.py encontrado")
    else:
        print("  ⚠️  config.py não encontrado - usando configuração padrão")
    
    # Verificar chaves de API
    config_vars = [
        'OPENAI_API_KEY',
        'CLAUDE_API_KEY',
        'GROQ_API_KEY'
    ]
    
    for var in config_vars:
        if os.getenv(var):
            print(f"  ✅ {var} configurada")
        else:
            print(f"  ⚠️  {var} não configurada - usando padrão")

def setup_database():
    """Configura banco de dados"""
    print("\n🗄️  Configurando banco de dados...")
    
    try:
        from flask import Flask
        from extensions import db, migrate
        from models.agent import AIAgent
        from models.user import User
        
        app = Flask(__name__)
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///jgnext.db'
        app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        
        db.init_app(app)
        migrate.init_app(app, db)
        
        with app.app_context():
            db.create_all()
            
            # Verificar se agentes existem
            agents_count = AIAgent.query.count()
            if agents_count == 0:
                print("  📝 Criando agentes padrão...")
                create_default_agents()
            
        print("  ✅ Banco de dados configurado!")
        
    except Exception as e:
        print(f"  ⚠️  Erro na configuração do banco: {e}")
        print("  ℹ️  Sistema funcionará em modo demonstração")

def create_default_agents():
    """Cria agentes padrão"""
    from extensions import db
    from models.agent import AIAgent
    
    default_agents = [
        {
            'name': 'Gabriel Silva',
            'specialty': 'Integração de Sistemas',
            'description': 'Especialista em APIs, webhooks e integração de sistemas',
            'status': 'ativo',
            'created_at': datetime.utcnow()
        },
        {
            'name': 'Humberto Silva',
            'specialty': 'Análise Financeira',
            'description': 'Especialista em finanças, fluxo de caixa e investimentos',
            'status': 'ativo',
            'created_at': datetime.utcnow()
        },
        {
            'name': 'Luna Salles',
            'specialty': 'Planejamento Estratégico',
            'description': 'Especialista em gestão de projetos e otimização de processos',
            'status': 'ativo',
            'created_at': datetime.utcnow()
        },
        {
            'name': 'Iris Mendel',
            'specialty': 'Marketing Digital',
            'description': 'Especialista em marketing digital e growth hacking',
            'status': 'ativo',
            'created_at': datetime.utcnow()
        },
        {
            'name': 'Diego Martins',
            'specialty': 'Desenvolvimento',
            'description': 'Especialista em desenvolvimento e implementação de soluções',
            'status': 'ativo',
            'created_at': datetime.utcnow()
        },
        {
            'name': 'Valen Torres',
            'specialty': 'Segurança',
            'description': 'Especialista em cybersecurity e proteção de dados',
            'status': 'ativo',
            'created_at': datetime.utcnow()
        }
    ]
    
    for agent_data in default_agents:
        agent = AIAgent(**agent_data)
        db.session.add(agent)
    
    db.session.commit()
    print(f"  ✅ {len(default_agents)} agentes criados!")

def check_static_files():
    """Verifica arquivos estáticos"""
    print("\n📁 Verificando arquivos estáticos...")
    
    static_dirs = ['static', 'static/js', 'static/css', 'static/images']
    
    for dir_path in static_dirs:
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)
            print(f"  📁 Criado diretório: {dir_path}")
        else:
            print(f"  ✅ {dir_path}")
    
    # Verificar arquivo JavaScript do cockpit
    if os.path.exists('static/js/cockpit.js'):
        print("  ✅ cockpit.js encontrado")
    else:
        print("  ⚠️  cockpit.js não encontrado")

def start_server():
    """Inicia o servidor"""
    print("\n🚀 Iniciando servidor JGNEXT...")
    print(f"⏰ Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    print("🌐 URLs Disponíveis:")
    print("   📊 Dashboard Cockpit: http://localhost:5000/cockpit")
    print("   🔧 API Principal: http://localhost:5000/api/")
    print("   📈 Métricas: http://localhost:5000/api/cockpit/metrics/realtime")
    print("   🤖 Agentes: http://localhost:5000/api/cockpit/agents/status")
    print()
    print("💡 Para parar o servidor: Ctrl+C")
    print("=" * 80)
    
    try:
        from app import app
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=True,
            threaded=True
        )
    except KeyboardInterrupt:
        print("\n👋 Servidor JGNEXT finalizado!")
    except Exception as e:
        print(f"\n❌ Erro ao iniciar servidor: {e}")

def main():
    """Função principal"""
    print_banner()
    
    # Verificações
    check_dependencies()
    check_config()
    setup_database()
    check_static_files()
    
    print("\n" + "=" * 80)
    print("🎯 Sistema JGNEXT configurado e pronto!")
    print("=" * 80)
    
    # Iniciar servidor
    start_server()

if __name__ == "__main__":
    main()
