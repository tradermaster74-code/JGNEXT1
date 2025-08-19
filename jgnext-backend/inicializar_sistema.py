#!/usr/bin/env python3
"""
🚀 JGNEXT BACKEND - SCRIPT DE INICIALIZAÇÃO
==========================================

Script principal para inicializar todo o sistema JGNEXT Backend
com todas as funcionalidades integradas.
"""

import sys
import os
import subprocess
import sqlite3
from datetime import datetime

def print_header():
    """Imprime header do sistema"""
    print("=" * 80)
    print("🚀 JGNEXT ENTERPRISE BACKEND")
    print("   Inteligência, Automação e Resultados")
    print("=" * 80)
    print(f"⏰ Iniciando em {datetime.now().strftime('%d/%m/%Y às %H:%M:%S')}")
    print()

def check_python_version():
    """Verifica versão do Python"""
    print("🐍 Verificando versão do Python...")
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ é necessário")
        return False
    print(f"✅ Python {sys.version.split()[0]} detectado")
    return True

def install_dependencies():
    """Instala dependências necessárias"""
    print("\n📦 Verificando dependências...")
    
    requirements = [
        'flask>=2.3.0',
        'flask-cors>=4.0.0',
        'flask-session>=0.5.0',
        'requests>=2.31.0',
        'sqlite3',  # Built-in
        'python-dotenv>=1.0.0',
        'psutil>=5.9.0',  # Para monitoramento de sistema
        'openai>=1.0.0',
        'anthropic>=0.3.0',
        'groq>=0.4.0'
    ]
    
    try:
        # Tentar importar principais dependências
        import flask
        import flask_cors
        import requests
        print("✅ Dependências principais encontradas")
        
        # Verificar dependências opcionais
        optional_deps = []
        try:
            import openai
            print("✅ OpenAI SDK encontrado")
        except ImportError:
            optional_deps.append("openai")
            
        try:
            import anthropic
            print("✅ Anthropic SDK encontrado") 
        except ImportError:
            optional_deps.append("anthropic")
            
        try:
            import psutil
            print("✅ PSUtil encontrado")
        except ImportError:
            optional_deps.append("psutil")
        
        if optional_deps:
            print(f"⚠️ Dependências opcionais faltando: {', '.join(optional_deps)}")
            print("   Sistema funcionará com funcionalidades limitadas")
        
        return True
        
    except ImportError as e:
        print(f"❌ Dependência crítica faltando: {e}")
        print("\n📥 Para instalar dependências, execute:")
        print("   pip install flask flask-cors requests python-dotenv psutil")
        return False

def setup_directories():
    """Cria diretórios necessários"""
    print("\n📁 Configurando diretórios...")
    
    directories = [
        'logs',
        'temp', 
        'uploads',
        'backups',
        'flask_session',
        'static/avatars',
        'templates'
    ]
    
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)
            print(f"✅ Criado: {directory}")
        else:
            print(f"✅ Existe: {directory}")

def init_databases():
    """Inicializa bancos de dados"""
    print("\n🗄️ Inicializando bancos de dados...")
    
    databases = [
        'jgnext_main.db',
        'ai_credits.db', 
        'monitoring.db'
    ]
    
    for db_name in databases:
        try:
            conn = sqlite3.connect(db_name)
            cursor = conn.cursor()
            
            if db_name == 'jgnext_main.db':
                # Tabela principal de sistema
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS system_status (
                        id INTEGER PRIMARY KEY,
                        component TEXT UNIQUE,
                        status TEXT,
                        last_update TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Inserir status inicial
                cursor.execute('''
                    INSERT OR REPLACE INTO system_status (component, status) 
                    VALUES ('backend', 'initializing')
                ''')
            
            elif db_name == 'ai_credits.db':
                # Tabela de créditos
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS user_credits (
                        session_id TEXT PRIMARY KEY,
                        credits INTEGER DEFAULT 100,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        last_used TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
            
            elif db_name == 'monitoring.db':
                # Tabela de monitoramento
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS system_metrics (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        metric_name TEXT,
                        metric_value REAL,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
            
            conn.commit()
            conn.close()
            print(f"✅ {db_name} inicializado")
            
        except Exception as e:
            print(f"❌ Erro ao inicializar {db_name}: {e}")

def create_config_files():
    """Cria arquivos de configuração se não existirem"""
    print("\n⚙️ Verificando arquivos de configuração...")
    
    # Criar ai_keys.json se não existir
    ai_keys_path = 'ai_keys.json'
    if not os.path.exists(ai_keys_path):
        default_keys = {
            "openai": "sua_chave_openai_aqui",
            "anthropic": "sua_chave_anthropic_aqui", 
            "groq": "sua_chave_groq_aqui",
            "openai_gpt35": "sua_chave_openai_aqui",
            "openai_gpt4": "sua_chave_openai_aqui",
            "anthropic_claude": "sua_chave_anthropic_aqui",
            "groq_llama3": "sua_chave_groq_aqui"
        }
        
        import json
        with open(ai_keys_path, 'w', encoding='utf-8') as f:
            json.dump(default_keys, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Criado {ai_keys_path} (configure suas chaves de API)")
    else:
        print(f"✅ {ai_keys_path} encontrado")
    
    # Criar .env se não existir
    env_path = '.env'
    if not os.path.exists(env_path):
        env_content = """# JGNEXT Backend Environment Variables
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=jgnext-enterprise-backend-2025
JGNEXT_ENV=development

# API Keys (opcional - usar ai_keys.json é preferível)
# OPENAI_API_KEY=sua_chave_aqui
# ANTHROPIC_API_KEY=sua_chave_aqui
# GROQ_API_KEY=sua_chave_aqui
"""
        
        with open(env_path, 'w', encoding='utf-8') as f:
            f.write(env_content)
        
        print(f"✅ Criado {env_path}")
    else:
        print(f"✅ {env_path} encontrado")

def check_ai_keys():
    """Verifica se chaves de IA estão configuradas"""
    print("\n🔑 Verificando chaves de API...")
    
    try:
        import json
        with open('ai_keys.json', 'r', encoding='utf-8') as f:
            keys = json.load(f)
        
        configured_keys = []
        for service, key in keys.items():
            if key and key != f"sua_chave_{service}_aqui":
                configured_keys.append(service)
        
        if configured_keys:
            print(f"✅ Chaves configuradas: {', '.join(configured_keys)}")
        else:
            print("⚠️ Nenhuma chave de API configurada")
            print("   Configure as chaves em ai_keys.json para usar IA")
        
        return len(configured_keys) > 0
        
    except FileNotFoundError:
        print("❌ Arquivo ai_keys.json não encontrado")
        return False
    except Exception as e:
        print(f"❌ Erro ao verificar chaves: {e}")
        return False

def run_backend():
    """Executa o backend principal"""
    print("\n🚀 Iniciando servidor JGNEXT...")
    
    try:
        # Definir o comando correto baseado no sistema
        if sys.platform.startswith('win'):
            python_cmd = 'python'
        else:
            python_cmd = 'python3'
        
        # Tentar executar o backend principal
        if os.path.exists('main_backend.py'):
            print("✅ Executando main_backend.py...")
            subprocess.run([python_cmd, 'main_backend.py'])
        elif os.path.exists('app.py'):
            print("✅ Executando app.py...")
            subprocess.run([python_cmd, 'app.py'])
        else:
            print("❌ Arquivo principal não encontrado (main_backend.py ou app.py)")
            return False
        
        return True
        
    except KeyboardInterrupt:
        print("\n\n⏹️ Sistema interrompido pelo usuário")
        return True
    except Exception as e:
        print(f"❌ Erro ao executar backend: {e}")
        return False

def show_summary():
    """Mostra resumo do sistema"""
    print("\n" + "=" * 80)
    print("📋 RESUMO DO SISTEMA JGNEXT")
    print("=" * 80)
    print("🌐 Endpoints principais:")
    print("   • Dashboard: http://localhost:5000/dashboard")
    print("   • Chat IA: http://localhost:5000/api/chat") 
    print("   • Monitoramento: http://localhost:5000/api/monitoring/overview")
    print("   • Health Check: http://localhost:5000/api/health")
    print()
    print("🤖 Agentes disponíveis:")
    print("   • Gabriel - Especialista em Integrações")
    print("   • Luna - Especialista em Planejamento") 
    print("   • Humberto - Especialista Financeiro")
    print("   • Diego - Desenvolvedor Especialista")
    print("   • Iris - Especialista em Marketing")
    print("   • Valen - Especialista em Segurança")
    print()
    print("📁 Arquivos importantes:")
    print("   • config.py - Configurações do sistema")
    print("   • ai_keys.json - Chaves das APIs de IA")
    print("   • .env - Variáveis de ambiente")
    print("=" * 80)

def main():
    """Função principal de inicialização"""
    print_header()
    
    # Verificações e configurações iniciais
    if not check_python_version():
        sys.exit(1)
    
    if not install_dependencies():
        print("\n⚠️ Sistema iniciará com funcionalidades limitadas")
        input("Pressione Enter para continuar ou Ctrl+C para cancelar...")
    
    setup_directories()
    init_databases()
    create_config_files()
    
    # Verificar chaves (opcional - sistema funciona sem)
    check_ai_keys()
    
    show_summary()
    
    print("\n🎯 Tudo pronto! Iniciando servidor...")
    input("Pressione Enter para continuar...")
    
    # Executar backend
    success = run_backend()
    
    if success:
        print("\n✅ JGNEXT Backend executado com sucesso!")
    else:
        print("\n❌ Erro ao executar JGNEXT Backend")
        sys.exit(1)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Sistema interrompido. Até logo!")
    except Exception as e:
        print(f"\n💥 Erro crítico: {e}")
        sys.exit(1)
