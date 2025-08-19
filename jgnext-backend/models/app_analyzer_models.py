"""
📊 JGNEXT APP ANALYZER MODELS - BANCO DE DADOS COMPLETO
======================================================

Modelos de dados para o sistema de análise de aplicativos
"""

from extensions import db
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSON
import enum

class AnalysisStatus(enum.Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"

class RiskLevel(enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class ThreatType(enum.Enum):
    MALWARE = "malware"
    ADWARE = "adware"
    SPYWARE = "spyware"
    TROJAN = "trojan"
    RANSOMWARE = "ransomware"
    PHISHING = "phishing"
    CLEAN = "clean"

class AppAnalysis(db.Model):
    """Análise completa de aplicativo"""
    __tablename__ = 'app_analyses'
    
    id = db.Column(db.String(36), primary_key=True)
    file_name = db.Column(db.String(255), nullable=False)
    file_hash = db.Column(db.String(64), nullable=False, unique=True)
    file_size = db.Column(db.BigInteger, nullable=False)
    package_name = db.Column(db.String(255))
    version_name = db.Column(db.String(100))
    version_code = db.Column(db.Integer)
    
    # Status da análise
    status = db.Column(db.Enum(AnalysisStatus), default=AnalysisStatus.PENDING)
    risk_score = db.Column(db.Float, default=0.0)
    risk_level = db.Column(db.Enum(RiskLevel), default=RiskLevel.LOW)
    
    # Informações básicas
    min_sdk = db.Column(db.Integer)
    target_sdk = db.Column(db.Integer)
    activities_count = db.Column(db.Integer, default=0)
    services_count = db.Column(db.Integer, default=0)
    receivers_count = db.Column(db.Integer, default=0)
    providers_count = db.Column(db.Integer, default=0)
    
    # Análise de segurança
    is_signed = db.Column(db.Boolean, default=False)
    signer_info = db.Column(JSON)
    is_obfuscated = db.Column(db.Boolean, default=False)
    obfuscation_level = db.Column(db.String(50))
    has_anti_debugging = db.Column(db.Boolean, default=False)
    has_encrypted_strings = db.Column(db.Boolean, default=False)
    
    # Detecção de malware
    is_malware = db.Column(db.Boolean, default=False)
    malware_probability = db.Column(db.Float, default=0.0)
    threat_type = db.Column(db.Enum(ThreatType), default=ThreatType.CLEAN)
    malware_family = db.Column(db.String(100))
    
    # Análise de comportamento
    behavior_score = db.Column(db.Float, default=0.0)
    ai_confidence_score = db.Column(db.Float, default=0.0)
    
    # Metadados
    analysis_config = db.Column(JSON)
    analysis_results = db.Column(JSON)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relacionamentos
    permissions = db.relationship('AppPermission', backref='analysis', lazy=True, cascade='all, delete-orphan')
    vulnerabilities = db.relationship('AppVulnerability', backref='analysis', lazy=True, cascade='all, delete-orphan')
    behaviors = db.relationship('AppBehavior', backref='analysis', lazy=True, cascade='all, delete-orphan')
    network_activities = db.relationship('NetworkActivity', backref='analysis', lazy=True, cascade='all, delete-orphan')

class AppPermission(db.Model):
    """Permissões do aplicativo"""
    __tablename__ = 'app_permissions'
    
    id = db.Column(db.Integer, primary_key=True)
    analysis_id = db.Column(db.String(36), db.ForeignKey('app_analyses.id'), nullable=False)
    
    permission_name = db.Column(db.String(255), nullable=False)
    permission_type = db.Column(db.String(50))  # normal, dangerous, signature, etc.
    is_dangerous = db.Column(db.Boolean, default=False)
    is_unnecessary = db.Column(db.Boolean, default=False)
    usage_found = db.Column(db.Boolean, default=False)
    usage_locations = db.Column(JSON)
    risk_score = db.Column(db.Float, default=0.0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class AppVulnerability(db.Model):
    """Vulnerabilidades encontradas"""
    __tablename__ = 'app_vulnerabilities'
    
    id = db.Column(db.Integer, primary_key=True)
    analysis_id = db.Column(db.String(36), db.ForeignKey('app_analyses.id'), nullable=False)
    
    vulnerability_type = db.Column(db.String(100), nullable=False)
    severity = db.Column(db.String(50))  # Low, Medium, High, Critical
    description = db.Column(db.Text)
    cve_id = db.Column(db.String(20))
    cvss_score = db.Column(db.Float)
    
    # Localização da vulnerabilidade
    file_location = db.Column(db.String(500))
    line_number = db.Column(db.Integer)
    code_snippet = db.Column(db.Text)
    
    # Remediação
    remediation = db.Column(db.Text)
    is_fixed = db.Column(db.Boolean, default=False)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class AppBehavior(db.Model):
    """Padrões de comportamento detectados"""
    __tablename__ = 'app_behaviors'
    
    id = db.Column(db.Integer, primary_key=True)
    analysis_id = db.Column(db.String(36), db.ForeignKey('app_analyses.id'), nullable=False)
    
    behavior_pattern = db.Column(db.String(100), nullable=False)
    confidence = db.Column(db.Float, nullable=False)
    evidence = db.Column(JSON)
    is_suspicious = db.Column(db.Boolean, default=False)
    severity = db.Column(db.String(50))
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class NetworkActivity(db.Model):
    """Atividades de rede detectadas"""
    __tablename__ = 'network_activities'
    
    id = db.Column(db.Integer, primary_key=True)
    analysis_id = db.Column(db.String(36), db.ForeignKey('app_analyses.id'), nullable=False)
    
    domain = db.Column(db.String(255), nullable=False)
    ip_address = db.Column(db.String(45))
    port = db.Column(db.Integer)
    protocol = db.Column(db.String(10))
    
    is_suspicious = db.Column(db.Boolean, default=False)
    is_encrypted = db.Column(db.Boolean, default=False)
    data_type = db.Column(db.String(100))  # Analytics, User Data, etc.
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class ThreatIntelligence(db.Model):
    """Base de dados de threat intelligence"""
    __tablename__ = 'threat_intelligence'
    
    id = db.Column(db.Integer, primary_key=True)
    
    threat_name = db.Column(db.String(100), nullable=False)
    threat_type = db.Column(db.Enum(ThreatType), nullable=False)
    severity = db.Column(db.String(50), nullable=False)
    
    # Assinaturas
    file_hashes = db.Column(JSON)  # Lista de hashes conhecidos
    domains = db.Column(JSON)      # Domínios maliciosos
    ip_addresses = db.Column(JSON) # IPs maliciosos
    signatures = db.Column(JSON)   # Outras assinaturas
    
    # Informações adicionais
    description = db.Column(db.Text)
    first_seen = db.Column(db.DateTime)
    last_seen = db.Column(db.DateTime)
    targets = db.Column(JSON)
    geographic_distribution = db.Column(JSON)
    
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class AppWhitelist(db.Model):
    """Apps aprovados (whitelist)"""
    __tablename__ = 'app_whitelist'
    
    id = db.Column(db.Integer, primary_key=True)
    
    file_hash = db.Column(db.String(64), nullable=False, unique=True)
    package_name = db.Column(db.String(255))
    app_name = db.Column(db.String(255))
    reason = db.Column(db.Text)
    approved_by = db.Column(db.String(100))
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class AppBlacklist(db.Model):
    """Apps bloqueados (blacklist)"""
    __tablename__ = 'app_blacklist'
    
    id = db.Column(db.Integer, primary_key=True)
    
    file_hash = db.Column(db.String(64), nullable=False, unique=True)
    package_name = db.Column(db.String(255))
    app_name = db.Column(db.String(255))
    reason = db.Column(db.Text)
    threat_type = db.Column(db.Enum(ThreatType))
    blocked_by = db.Column(db.String(100))
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class AnalysisReport(db.Model):
    """Relatórios de análise gerados"""
    __tablename__ = 'analysis_reports'
    
    id = db.Column(db.String(36), primary_key=True)
    analysis_id = db.Column(db.String(36), db.ForeignKey('app_analyses.id'), nullable=False)
    
    report_type = db.Column(db.String(50), nullable=False)  # PDF, JSON, CSV
    file_path = db.Column(db.String(500))
    download_count = db.Column(db.Integer, default=0)
    
    generated_by = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class AnalysisStatistics(db.Model):
    """Estatísticas agregadas"""
    __tablename__ = 'analysis_statistics'
    
    id = db.Column(db.Integer, primary_key=True)
    
    date = db.Column(db.Date, nullable=False)
    total_analyses = db.Column(db.Integer, default=0)
    malware_detected = db.Column(db.Integer, default=0)
    clean_apps = db.Column(db.Integer, default=0)
    avg_risk_score = db.Column(db.Float, default=0.0)
    
    # Distribuição por tipo de ameaça
    threat_distribution = db.Column(JSON)
    
    # Performance metrics
    avg_analysis_time = db.Column(db.Float, default=0.0)
    success_rate = db.Column(db.Float, default=100.0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

if __name__ == "__main__":
    print("📊 JGNEXT App Analyzer Models - Base de Dados Completa!")
    print("🗄️  Tabelas criadas:")
    print("   📱 app_analyses - Análises de aplicativos")
    print("   🔐 app_permissions - Permissões detalhadas")
    print("   🚨 app_vulnerabilities - Vulnerabilidades encontradas")
    print("   🤖 app_behaviors - Padrões de comportamento")
    print("   🌐 network_activities - Atividades de rede")
    print("   🛡️  threat_intelligence - Base de ameaças")
    print("   ✅ app_whitelist - Apps aprovados")
    print("   ❌ app_blacklist - Apps bloqueados")
    print("   📄 analysis_reports - Relatórios gerados")
    print("   📈 analysis_statistics - Estatísticas agregadas")
