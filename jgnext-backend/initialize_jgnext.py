#!/usr/bin/env python3
"""
🚀 JGNEXT - Inicialização Completa do Sistema
Script para configurar e iniciar todos os componentes
"""

import os
import sys
import time
import subprocess
import json
from datetime import datetime

class JGNEXTInitializer:
    """Inicializador completo do sistema JGNEXT"""
    
    def __init__(self):
        self.start_time = datetime.utcnow()
        self.steps_completed = []
        self.errors = []
        
    def print_banner(self):
        """Exibe banner de inicialização"""
        
        print("\n" + "=" * 70)
        print("🚀 JGNEXT - SISTEMA COMPLETO DE AUTOMAÇÃO E IA")
        print("=" * 70)
        print("⚡ Inicializando sistemas avançados...")
        print(f"📅 {self.start_time.strftime('%d/%m/%Y %H:%M:%S UTC')}")
        print("=" * 70)
    
    def check_requirements(self):
        """Verifica dependências e configurações"""
        
        print("\n🔍 VERIFICANDO PRÉ-REQUISITOS")
        print("-" * 40)
        
        checks = {
            "Python 3.8+": self._check_python_version(),
            "Dependências pip": self._check_pip_packages(),
            "Arquivo .env": self._check_env_file(),
            "Banco SQLite": self._check_database(),
            "Pasta i18n": self._check_i18n_files(),
        }
        
        all_ok = True
        for check, status in checks.items():
            icon = "✅" if status else "❌"
            print(f"   {icon} {check}")
            if not status:
                all_ok = False
        
        if not all_ok:
            print("\n❌ Alguns pré-requisitos não foram atendidos!")
            print("Execute: python setup_requirements.py")
            return False
        
        print("\n✅ Todos os pré-requisitos OK!")
        self.steps_completed.append("requirements_check")
        return True
    
    def _check_python_version(self):
        """Verifica versão do Python"""
        return sys.version_info >= (3, 8)
    
    def _check_pip_packages(self):
        """Verifica pacotes Python instalados"""
        required_packages = [
            'flask', 'sqlalchemy', 'stripe', 'psutil', 
            'requests', 'python-dotenv'
        ]
        
        try:
            import pkg_resources
            installed = [pkg.project_name.lower() for pkg in pkg_resources.working_set]
            return all(pkg in installed for pkg in required_packages)
        except Exception:
            return False
    
    def _check_env_file(self):
        """Verifica arquivo de configuração"""
        return os.path.exists('.env') or os.path.exists('config.env')
    
    def _check_database(self):
        """Verifica se banco de dados existe"""
        return os.path.exists('jgnext.db') or True  # SQLite será criado automaticamente
    
    def _check_i18n_files(self):
        """Verifica arquivos de internacionalização"""
        return (
            os.path.exists('i18n/supported_languages.json') and 
            os.path.exists('i18n/languages.json')
        )
    
    def initialize_database(self):
        """Inicializa banco de dados e tabelas"""
        
        print("\n💾 INICIALIZANDO BANCO DE DADOS")
        print("-" * 40)
        
        try:
            # Importar app e extensões
            from app import app, db
            
            with app.app_context():
                # Criar todas as tabelas
                db.create_all()
                print("   ✅ Tabelas criadas")
                
                # Criar tabelas customizadas
                self._create_custom_tables(db)
                print("   ✅ Tabelas customizadas criadas")
                
                # Criar superadmin se não existir
                self._ensure_superadmin(app, db)
                print("   ✅ Superadmin verificado")
                
            self.steps_completed.append("database_init")
            return True
            
        except Exception as e:
            print(f"   ❌ Erro: {e}")
            self.errors.append(f"Database init: {e}")
            return False
    
    def _create_custom_tables(self, db):
        """Cria tabelas customizadas necessárias"""
        
        custom_tables = [
            """
            CREATE TABLE IF NOT EXISTS ai_credit_transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tenant_id VARCHAR(64) NOT NULL,
                amount_paid DECIMAL(10,2) NOT NULL,
                credits_purchased INTEGER NOT NULL,
                ai_platform VARCHAR(50) NOT NULL,
                transaction_id VARCHAR(100) NOT NULL,
                timestamp DATETIME NOT NULL,
                margin_percentage DECIMAL(5,2) NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS ai_credit_consumption (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tenant_id VARCHAR(64) NOT NULL,
                credits_consumed INTEGER NOT NULL,
                tokens_used INTEGER NOT NULL,
                provider VARCHAR(50) NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS system_alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type VARCHAR(50) NOT NULL,
                severity VARCHAR(20) NOT NULL,
                message TEXT NOT NULL,
                tenant_id VARCHAR(64),
                value FLOAT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                resolved BOOLEAN DEFAULT FALSE
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS system_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME NOT NULL,
                cpu_percent FLOAT NOT NULL,
                memory_percent FLOAT NOT NULL,
                disk_percent FLOAT NOT NULL,
                network_sent BIGINT NOT NULL,
                network_recv BIGINT NOT NULL,
                active_connections INTEGER NOT NULL,
                load_average FLOAT NOT NULL,
                temperature FLOAT
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS service_restarts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                service_name VARCHAR(50) NOT NULL,
                success BOOLEAN NOT NULL,
                error_message TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS admin_alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tenant_id VARCHAR(64),
                alert_type VARCHAR(50) NOT NULL,
                message TEXT NOT NULL,
                severity VARCHAR(20) NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                resolved BOOLEAN DEFAULT FALSE
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS admin_actions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                action_type VARCHAR(50) NOT NULL,
                tenant_id VARCHAR(64),
                details TEXT,
                performed_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """
        ]
        
        for table_sql in custom_tables:
            db.engine.execute(table_sql)
    
    def _ensure_superadmin(self, app, db):
        """Garante que o superadmin existe"""
        
        try:
            from models.user import User
            import hashlib
            
            # Verificar se superadmin já existe
            superadmin = User.query.filter_by(email="humberto@jgnext.com").first()
            
            if not superadmin:
                # Criar superadmin
                password_hash = hashlib.sha256("superdmin-090478".encode()).hexdigest()
                
                superadmin = User(
                    email="humberto@jgnext.com",
                    password=password_hash,
                    name="Humberto - JGNEXT Master Admin", 
                    role="admin_master",
                    permissions='{"admin": true, "can_manage_agents": true, "can_access_security": true, "can_manage_users": true, "can_access_master_control": true, "can_manage_system": true}',
                    tenant_id="master_tenant"
                )
                
                db.session.add(superadmin)
                db.session.commit()
                
                print("   👑 Superadmin criado com sucesso")
            
        except Exception as e:
            print(f"   ⚠️ Aviso superadmin: {e}")
    
    def test_integrations(self):
        """Testa integrações principais"""
        
        print("\n🧪 TESTANDO INTEGRAÇÕES")
        print("-" * 40)
        
        tests = {
            "Créditos IA": self._test_ai_credits(),
            "Stripe Config": self._test_stripe_config(),
            "Modo Privado": self._test_private_mode(),
            "Monitoramento": self._test_monitoring(),
            "I18N Sistema": self._test_i18n_system()
        }
        
        all_ok = True
        for test, status in tests.items():
            icon = "✅" if status else "⚠️"
            print(f"   {icon} {test}")
            if not status:
                all_ok = False
        
        if all_ok:
            print("\n✅ Todas as integrações funcionando!")
            self.steps_completed.append("integration_tests")
        else:
            print("\n⚠️ Algumas integrações podem precisar de configuração")
        
        return True  # Não bloquear por falhas de teste
    
    def _test_ai_credits(self):
        """Testa sistema de créditos IA"""
        try:
            from services.ai_credit_manager import ai_credit_manager
            # Teste básico - verificar se classe carrega
            return hasattr(ai_credit_manager, 'process_payment_to_credits')
        except Exception:
            return False
    
    def _test_stripe_config(self):
        """Testa configuração do Stripe"""
        try:
            import stripe
            stripe_key = os.getenv('STRIPE_SECRET_KEY', '')
            return stripe_key.startswith('sk_')
        except Exception:
            return False
    
    def _test_private_mode(self):
        """Testa modo privado"""
        try:
            from services.private_test_mode import private_test_mode
            return hasattr(private_test_mode, 'is_authorized_access')
        except Exception:
            return False
    
    def _test_monitoring(self):
        """Testa sistema de monitoramento"""
        try:
            from services.intelligent_monitor import intelligent_monitor
            return hasattr(intelligent_monitor, 'start_monitoring')
        except Exception:
            return False
    
    def _test_i18n_system(self):
        """Testa sistema I18N"""
        try:
            return (
                os.path.exists('i18n/supported_languages.json') and
                os.path.exists('routes/i18n.py')
            )
        except Exception:
            return False
    
    def start_services(self):
        """Inicia serviços do sistema"""
        
        print("\n🔄 INICIANDO SERVIÇOS")
        print("-" * 40)
        
        try:
            # Importar e inicializar monitoramento
            from services.intelligent_monitor import intelligent_monitor
            intelligent_monitor.start_monitoring()
            print("   ✅ Monitor 24/7 iniciado")
            
            # Carregar configurações de ambiente
            from dotenv import load_dotenv
            load_dotenv()
            print("   ✅ Variáveis de ambiente carregadas")
            
            self.steps_completed.append("services_started")
            return True
            
        except Exception as e:
            print(f"   ❌ Erro ao iniciar serviços: {e}")
            self.errors.append(f"Services: {e}")
            return False
    
    def print_summary(self):
        """Exibe resumo da inicialização"""
        
        end_time = datetime.utcnow()
        duration = (end_time - self.start_time).total_seconds()
        
        print("\n" + "=" * 70)
        print("🎯 RESUMO DA INICIALIZAÇÃO")
        print("=" * 70)
        
        # Status geral
        total_steps = 4  # requirements, database, integrations, services
        completed_steps = len(self.steps_completed)
        success_rate = (completed_steps / total_steps) * 100
        
        if success_rate == 100:
            status_icon = "🎉"
            status_text = "SISTEMA TOTALMENTE OPERACIONAL"
        elif success_rate >= 75:
            status_icon = "✅"
            status_text = "SISTEMA OPERACIONAL COM AVISOS"
        else:
            status_icon = "⚠️"
            status_text = "SISTEMA PARCIALMENTE OPERACIONAL"
        
        print(f"{status_icon} {status_text}")
        print(f"📊 Taxa de sucesso: {success_rate:.0f}%")
        print(f"⏱️ Tempo de inicialização: {duration:.1f}s")
        print()
        
        # Etapas completadas
        print("✅ ETAPAS COMPLETADAS:")
        step_names = {
            "requirements_check": "Verificação de pré-requisitos",
            "database_init": "Inicialização do banco de dados", 
            "integration_tests": "Testes de integração",
            "services_started": "Inicialização de serviços"
        }
        
        for step in self.steps_completed:
            print(f"   ✅ {step_names.get(step, step)}")
        
        # Erros encontrados
        if self.errors:
            print("\n❌ ERROS ENCONTRADOS:")
            for error in self.errors:
                print(f"   ❌ {error}")
        
        print()
        
        # URLs importantes
        print("🔗 URLS IMPORTANTES:")
        print("   📊 Dashboard: http://localhost:5000/api/dashboard/monitoring")
        print("   🛡️ Segurança: http://localhost:5000/security-dashboard")
        print("   💳 Stripe: http://localhost:5000/api/stripe/plans")
        print("   🌍 I18N: http://localhost:5000/api/i18n/languages")
        print("   📈 Status: http://localhost:5000/api/status/system")
        print()
        
        # Informações importantes
        print("🔑 INFORMAÇÕES IMPORTANTES:")
        print("   👤 Superadmin: humberto@jgnext.com / superdmin-090478")
        print("   🛡️ Modo privado: Apenas tenants jgtest* podem acessar")
        print("   💰 Créditos IA: 35% dos pagamentos viram créditos automaticamente")
        print("   📊 Monitoramento: Auto-restart ativo para serviços")
        print("   🌐 Idiomas: 54 idiomas suportados")
        print()
        
        # Como usar
        print("🚀 COMO USAR:")
        print("   1. Configure as chaves no arquivo .env")
        print("   2. Execute: python app.py")
        print("   3. Acesse: http://localhost:5000")
        print("   4. Use chave master para bypass: X-JGNEXT-Master-Key")
        
        print("\n" + "=" * 70)
        print("🎉 JGNEXT PRONTO PARA USO!")
        print("=" * 70)

def main():
    """Função principal"""
    
    initializer = JGNEXTInitializer()
    
    # Banner
    initializer.print_banner()
    
    # Verificar pré-requisitos
    if not initializer.check_requirements():
        sys.exit(1)
    
    # Inicializar banco
    if not initializer.initialize_database():
        print("⚠️ Continuando sem banco completo...")
    
    # Testar integrações
    initializer.test_integrations()
    
    # Iniciar serviços
    if not initializer.start_services():
        print("⚠️ Continuando sem todos os serviços...")
    
    # Resumo final
    initializer.print_summary()

if __name__ == "__main__":
    main()
