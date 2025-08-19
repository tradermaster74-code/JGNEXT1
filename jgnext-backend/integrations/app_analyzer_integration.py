"""
🔧 JGNEXT APP ANALYZER INTEGRATION - INTEGRAÇÃO COMPLETA
========================================================

Integração do App Analyzer ao sistema JGNEXT
"""

from flask import current_app
from models.app_analyzer_models import *
from services.app_analyzer_service import jgnext_app_analyzer
import json
import os

def integrate_app_analyzer_to_jgnext():
    """Integra o App Analyzer ao sistema JGNEXT"""
    
    print("🔄 Iniciando integração do App Analyzer ao JGNEXT...")
    
    # 1. Criar tabelas no banco de dados
    create_app_analyzer_tables()
    
    # 2. Configurar integrações com outros serviços
    setup_service_integrations()
    
    # 3. Configurar APIs externas
    setup_external_apis()
    
    # 4. Carregar dados iniciais
    load_initial_data()
    
    print("✅ App Analyzer integrado com sucesso ao JGNEXT!")

def create_app_analyzer_tables():
    """Cria todas as tabelas do App Analyzer"""
    
    print("📊 Criando tabelas do App Analyzer...")
    
    try:
        db.create_all()
        print("✅ Tabelas criadas com sucesso!")
        
        # Verificar se as tabelas foram criadas
        inspector = db.inspect(db.engine)
        tables = inspector.get_table_names()
        
        expected_tables = [
            'app_analyses', 'app_permissions', 'app_vulnerabilities',
            'app_behaviors', 'network_activities', 'threat_intelligence',
            'app_whitelist', 'app_blacklist', 'analysis_reports',
            'analysis_statistics'
        ]
        
        for table in expected_tables:
            if table in tables:
                print(f"   ✅ Tabela {table} criada")
            else:
                print(f"   ❌ Tabela {table} não encontrada")
                
    except Exception as e:
        print(f"❌ Erro ao criar tabelas: {str(e)}")

def setup_service_integrations():
    """Configura integrações com outros serviços JGNEXT"""
    
    print("🔗 Configurando integrações com serviços JGNEXT...")
    
    integrations = {
        'marketing_agency': {
            'enabled': True,
            'webhook_url': '/api/marketing/app-analysis-complete',
            'events': ['analysis_complete', 'malware_detected']
        },
        'social_media': {
            'enabled': True,
            'auto_post_results': False,
            'platforms': ['linkedin', 'twitter']
        },
        'notification_system': {
            'enabled': True,
            'critical_alerts': True,
            'email_reports': True
        },
        'user_management': {
            'enabled': True,
            'role_based_access': True,
            'api_key_required': True
        }
    }
    
    # Salvar configurações
    config_file = 'config/app_analyzer_integrations.json'
    os.makedirs(os.path.dirname(config_file), exist_ok=True)
    
    with open(config_file, 'w') as f:
        json.dump(integrations, f, indent=2)
    
    print("✅ Integrações configuradas!")

def setup_external_apis():
    """Configura APIs externas para enriquecer análises"""
    
    print("🌐 Configurando APIs externas...")
    
    external_apis = {
        'virustotal': {
            'enabled': True,
            'api_key': os.getenv('VIRUSTOTAL_API_KEY', 'your-api-key'),
            'base_url': 'https://www.virustotal.com/vtapi/v2/',
            'rate_limit': 4,  # requests per minute
            'timeout': 30
        },
        'hybrid_analysis': {
            'enabled': False,
            'api_key': os.getenv('HYBRID_ANALYSIS_API_KEY', ''),
            'base_url': 'https://www.hybrid-analysis.com/api/v2/',
            'rate_limit': 100
        },
        'urlvoid': {
            'enabled': True,
            'api_key': os.getenv('URLVOID_API_KEY', ''),
            'base_url': 'http://api.urlvoid.com/1.0/',
            'rate_limit': 1000
        },
        'threatbook': {
            'enabled': False,
            'api_key': os.getenv('THREATBOOK_API_KEY', ''),
            'base_url': 'https://api.threatbook.cn/v3/',
            'rate_limit': 50
        }
    }
    
    # Salvar configurações
    config_file = 'config/external_apis.json'
    os.makedirs(os.path.dirname(config_file), exist_ok=True)
    
    with open(config_file, 'w') as f:
        json.dump(external_apis, f, indent=2)
    
    print("✅ APIs externas configuradas!")

def load_initial_data():
    """Carrega dados iniciais para o sistema"""
    
    print("📦 Carregando dados iniciais...")
    
    # Threat Intelligence inicial
    initial_threats = [
        {
            'threat_name': 'AndroidTrojan.BankBot',
            'threat_type': ThreatType.TROJAN,
            'severity': 'High',
            'description': 'Banking trojan targeting financial applications',
            'targets': ['Banking Apps', 'Financial Data'],
            'file_hashes': ['e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'],
            'is_active': True
        },
        {
            'threat_name': 'Adware.MobileAds',
            'threat_type': ThreatType.ADWARE,
            'severity': 'Medium',
            'description': 'Aggressive adware displaying unwanted advertisements',
            'targets': ['User Privacy', 'System Performance'],
            'file_hashes': ['a665a45920422f9d417e4867efdc4fb8a04a1f3fff1fa07e998e86f7f7a27ae3'],
            'is_active': True
        },
        {
            'threat_name': 'Spyware.DataStealer',
            'threat_type': ThreatType.SPYWARE,
            'severity': 'Critical',
            'description': 'Spyware collecting personal and sensitive information',
            'targets': ['Personal Data', 'Credentials', 'SMS'],
            'file_hashes': ['b3a8e0e1f9ab1bfe3a36f231f676f78bb30a519d2b21e6c530c0eee8ebb4a5d0'],
            'is_active': True
        }
    ]
    
    try:
        for threat_data in initial_threats:
            existing = ThreatIntelligence.query.filter_by(
                threat_name=threat_data['threat_name']
            ).first()
            
            if not existing:
                threat = ThreatIntelligence(**threat_data)
                db.session.add(threat)
        
        db.session.commit()
        print("✅ Dados de threat intelligence carregados!")
        
        # Estatísticas iniciais
        today_stats = AnalysisStatistics(
            date=datetime.now().date(),
            total_analyses=0,
            malware_detected=0,
            clean_apps=0,
            avg_risk_score=0.0,
            threat_distribution={},
            avg_analysis_time=45.0,
            success_rate=100.0
        )
        
        existing_stats = AnalysisStatistics.query.filter_by(
            date=datetime.now().date()
        ).first()
        
        if not existing_stats:
            db.session.add(today_stats)
            db.session.commit()
            print("✅ Estatísticas iniciais criadas!")
        
    except Exception as e:
        print(f"❌ Erro ao carregar dados iniciais: {str(e)}")
        db.session.rollback()

def register_app_analyzer_blueprints(app):
    """Registra blueprints do App Analyzer na aplicação Flask"""
    
    print("📝 Registrando blueprints do App Analyzer...")
    
    from routes.app_analyzer import app_analyzer_routes
    from services.app_analyzer_service import app_analyzer_bp
    
    # Registrar blueprints
    app.register_blueprint(app_analyzer_routes)
    app.register_blueprint(app_analyzer_bp)
    
    print("✅ Blueprints registrados!")

def create_sample_analysis():
    """Cria uma análise de exemplo para testes"""
    
    print("🧪 Criando análise de exemplo...")
    
    try:
        # Criar análise de exemplo
        sample_analysis = AppAnalysis(
            id='sample-analysis-001',
            file_name='sample_app.apk',
            file_hash='e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
            file_size=1024000,
            package_name='com.example.sampleapp',
            version_name='1.0.0',
            version_code=1,
            status=AnalysisStatus.COMPLETED,
            risk_score=3.5,
            risk_level=RiskLevel.MEDIUM,
            min_sdk=21,
            target_sdk=31,
            activities_count=5,
            services_count=2,
            is_signed=True,
            is_malware=False,
            malware_probability=0.05,
            threat_type=ThreatType.CLEAN,
            behavior_score=7.8,
            ai_confidence_score=0.92
        )
        
        # Adicionar permissões de exemplo
        sample_permissions = [
            AppPermission(
                permission_name='android.permission.INTERNET',
                permission_type='normal',
                is_dangerous=False,
                usage_found=True,
                risk_score=1.0
            ),
            AppPermission(
                permission_name='android.permission.CAMERA',
                permission_type='dangerous',
                is_dangerous=True,
                usage_found=True,
                risk_score=6.0
            )
        ]
        
        sample_analysis.permissions.extend(sample_permissions)
        
        # Verificar se já existe
        existing = AppAnalysis.query.filter_by(id='sample-analysis-001').first()
        if not existing:
            db.session.add(sample_analysis)
            db.session.commit()
            print("✅ Análise de exemplo criada!")
        else:
            print("ℹ️  Análise de exemplo já existe")
            
    except Exception as e:
        print(f"❌ Erro ao criar análise de exemplo: {str(e)}")
        db.session.rollback()

def get_app_analyzer_status():
    """Retorna status do App Analyzer"""
    
    status = {
        'service_name': 'JGNEXT App Analyzer',
        'version': '1.0.0',
        'status': 'operational',
        'total_analyses': AppAnalysis.query.count(),
        'total_threats': ThreatIntelligence.query.count(),
        'whitelist_count': AppWhitelist.query.count(),
        'blacklist_count': AppBlacklist.query.count(),
        'last_update': datetime.now().isoformat(),
        'capabilities': [
            'APK Analysis',
            'Malware Detection',
            'Permission Analysis',
            'Behavior Analysis',
            'Threat Intelligence',
            'Risk Assessment',
            'Report Generation',
            'Batch Processing'
        ]
    }
    
    return status

if __name__ == "__main__":
    print("🚀 JGNEXT App Analyzer Integration - Sistema Completo!")
    print("🎯 Funcionalidades de integração:")
    print("   📊 Criação de tabelas automática")
    print("   🔗 Integração com serviços JGNEXT")
    print("   🌐 Configuração de APIs externas")
    print("   📦 Carregamento de dados iniciais")
    print("   📝 Registro de blueprints")
    print("   🧪 Criação de dados de exemplo")
    print("   📈 Status e monitoramento")
