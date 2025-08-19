"""
🗄️ JGNEXT APP DEVELOPMENT MODELS - BANCO DE DADOS COMPLETO
==========================================================

Modelos de dados para o sistema de desenvolvimento de aplicativos
"""

from extensions import db
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSON
import enum

class ProjectPlatform(enum.Enum):
    ANDROID = "android"
    IOS = "ios"
    FLUTTER = "flutter"
    REACT_NATIVE = "react_native"
    XAMARIN = "xamarin"

class ProjectType(enum.Enum):
    NATIVE = "native"
    HYBRID = "hybrid"
    WEB_APP = "web_app"
    PWA = "pwa"

class ProjectStatus(enum.Enum):
    CREATED = "created"
    IN_DEVELOPMENT = "in_development"
    TESTING = "testing"
    READY_FOR_BUILD = "ready_for_build"
    BUILDING = "building"
    COMPLETED = "completed"
    DEPLOYED = "deployed"
    FAILED = "failed"

class BuildType(enum.Enum):
    DEBUG = "debug"
    RELEASE = "release"
    STAGING = "staging"

class TestType(enum.Enum):
    UNIT = "unit"
    INTEGRATION = "integration"
    UI = "ui"
    PERFORMANCE = "performance"
    SECURITY = "security"
    COMPATIBILITY = "compatibility"

class IssueType(enum.Enum):
    BUG = "bug"
    SECURITY = "security"
    PERFORMANCE = "performance"
    COMPATIBILITY = "compatibility"
    CODE_QUALITY = "code_quality"
    DEPENDENCY = "dependency"

class IssueSeverity(enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class AppProject(db.Model):
    """Projeto de desenvolvimento de aplicativo"""
    __tablename__ = 'app_projects'
    
    id = db.Column(db.String(36), primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    
    # Configurações do projeto
    platform = db.Column(db.Enum(ProjectPlatform), nullable=False)
    project_type = db.Column(db.Enum(ProjectType), nullable=False)
    status = db.Column(db.Enum(ProjectStatus), default=ProjectStatus.CREATED)
    
    # Informações técnicas
    package_name = db.Column(db.String(255))
    version_name = db.Column(db.String(50))
    version_code = db.Column(db.Integer, default=1)
    min_sdk_version = db.Column(db.Integer)
    target_sdk_version = db.Column(db.Integer)
    
    # Paths e configurações
    project_path = db.Column(db.String(500))
    source_uploaded = db.Column(db.Boolean, default=False)
    config_data = db.Column(JSON)
    features = db.Column(JSON)  # Lista de features solicitadas
    
    # Estimativas e métricas
    estimated_hours = db.Column(db.Float)
    estimated_cost = db.Column(db.Float)
    actual_hours = db.Column(db.Float, default=0.0)
    complexity_score = db.Column(db.Float, default=0.0)
    
    # Cliente e projeto
    client_name = db.Column(db.String(255))
    client_email = db.Column(db.String(255))
    deadline = db.Column(db.DateTime)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    
    # Relacionamentos
    analyses = db.relationship('ProjectAnalysis', backref='project', lazy=True, cascade='all, delete-orphan')
    test_sessions = db.relationship('TestSession', backref='project', lazy=True, cascade='all, delete-orphan')
    builds = db.relationship('ProjectBuild', backref='project', lazy=True, cascade='all, delete-orphan')
    issues = db.relationship('ProjectIssue', backref='project', lazy=True, cascade='all, delete-orphan')
    deployments = db.relationship('ProjectDeployment', backref='project', lazy=True, cascade='all, delete-orphan')

class ProjectAnalysis(db.Model):
    """Análise de projeto"""
    __tablename__ = 'project_analyses'
    
    id = db.Column(db.String(36), primary_key=True)
    project_id = db.Column(db.String(36), db.ForeignKey('app_projects.id'), nullable=False)
    
    # Resultados da análise
    structure_score = db.Column(db.Float, default=0.0)
    code_quality_score = db.Column(db.Float, default=0.0)
    security_score = db.Column(db.Float, default=0.0)
    performance_score = db.Column(db.Float, default=0.0)
    overall_score = db.Column(db.Float, default=0.0)
    
    # Contadores
    files_analyzed = db.Column(db.Integer, default=0)
    lines_of_code = db.Column(db.Integer, default=0)
    issues_found = db.Column(db.Integer, default=0)
    warnings_found = db.Column(db.Integer, default=0)
    
    # Detalhes da análise
    analysis_data = db.Column(JSON)
    recommendations = db.Column(JSON)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class TestSession(db.Model):
    """Sessão de testes"""
    __tablename__ = 'test_sessions'
    
    id = db.Column(db.String(36), primary_key=True)
    project_id = db.Column(db.String(36), db.ForeignKey('app_projects.id'), nullable=False)
    
    # Configuração dos testes
    test_types = db.Column(JSON)  # Lista de tipos de teste executados
    test_environment = db.Column(db.String(100))
    
    # Resultados gerais
    total_tests = db.Column(db.Integer, default=0)
    tests_passed = db.Column(db.Integer, default=0)
    tests_failed = db.Column(db.Integer, default=0)
    tests_skipped = db.Column(db.Integer, default=0)
    
    # Métricas
    execution_time = db.Column(db.Float, default=0.0)  # em segundos
    code_coverage = db.Column(db.Float, default=0.0)  # percentual
    success_rate = db.Column(db.Float, default=0.0)  # percentual
    
    # Detalhes
    test_results = db.Column(JSON)
    failure_details = db.Column(JSON)
    
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    
    # Relacionamentos
    test_cases = db.relationship('TestCase', backref='session', lazy=True, cascade='all, delete-orphan')

class TestCase(db.Model):
    """Caso de teste individual"""
    __tablename__ = 'test_cases'
    
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(36), db.ForeignKey('test_sessions.id'), nullable=False)
    
    test_name = db.Column(db.String(255), nullable=False)
    test_type = db.Column(db.Enum(TestType), nullable=False)
    test_description = db.Column(db.Text)
    
    # Resultado
    status = db.Column(db.String(20))  # passed, failed, skipped
    execution_time = db.Column(db.Float, default=0.0)
    error_message = db.Column(db.Text)
    stack_trace = db.Column(db.Text)
    
    # Detalhes específicos
    assertions_made = db.Column(db.Integer, default=0)
    assertions_passed = db.Column(db.Integer, default=0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class ProjectBuild(db.Model):
    """Build do projeto"""
    __tablename__ = 'project_builds'
    
    id = db.Column(db.String(36), primary_key=True)
    project_id = db.Column(db.String(36), db.ForeignKey('app_projects.id'), nullable=False)
    
    # Configuração do build
    build_type = db.Column(db.Enum(BuildType), nullable=False)
    build_number = db.Column(db.Integer, nullable=False)
    version_name = db.Column(db.String(50))
    
    # Status e resultados
    status = db.Column(db.String(20))  # success, failed, in_progress
    output_file_path = db.Column(db.String(500))
    file_size = db.Column(db.BigInteger)
    
    # Métricas
    build_duration = db.Column(db.Float, default=0.0)  # em segundos
    optimization_level = db.Column(db.String(20))
    is_signed = db.Column(db.Boolean, default=False)
    
    # Logs e detalhes
    build_logs = db.Column(db.Text)
    error_logs = db.Column(db.Text)
    warnings = db.Column(JSON)
    
    # Configurações específicas
    build_config = db.Column(JSON)
    environment_info = db.Column(JSON)
    
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)

class ProjectIssue(db.Model):
    """Issues encontrados no projeto"""
    __tablename__ = 'project_issues'
    
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.String(36), db.ForeignKey('app_projects.id'), nullable=False)
    
    # Classificação do issue
    issue_type = db.Column(db.Enum(IssueType), nullable=False)
    severity = db.Column(db.Enum(IssueSeverity), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    
    # Localização
    file_path = db.Column(db.String(500))
    line_number = db.Column(db.Integer)
    function_name = db.Column(db.String(100))
    
    # Status e resolução
    status = db.Column(db.String(20), default='open')  # open, fixed, ignored, wont_fix
    is_auto_fixable = db.Column(db.Boolean, default=False)
    fix_applied = db.Column(db.Boolean, default=False)
    fix_description = db.Column(db.Text)
    
    # Detalhes técnicos
    rule_violated = db.Column(db.String(100))
    suggestion = db.Column(db.Text)
    code_snippet = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    fixed_at = db.Column(db.DateTime)

class ProjectDeployment(db.Model):
    """Deploy do projeto para lojas"""
    __tablename__ = 'project_deployments'
    
    id = db.Column(db.String(36), primary_key=True)
    project_id = db.Column(db.String(36), db.ForeignKey('app_projects.id'), nullable=False)
    build_id = db.Column(db.String(36), db.ForeignKey('project_builds.id'), nullable=False)
    
    # Configuração do deploy
    target_store = db.Column(db.String(50))  # play_store, app_store, internal
    deployment_type = db.Column(db.String(20))  # production, staging, beta
    
    # Status
    status = db.Column(db.String(20))  # preparing, submitted, approved, rejected, published
    submission_id = db.Column(db.String(100))  # ID na loja
    
    # Metadados da loja
    app_title = db.Column(db.String(255))
    app_description = db.Column(db.Text)
    keywords = db.Column(db.String(500))
    category = db.Column(db.String(100))
    age_rating = db.Column(db.String(20))
    
    # Recursos visuais
    screenshots_uploaded = db.Column(db.Boolean, default=False)
    icon_uploaded = db.Column(db.Boolean, default=False)
    feature_graphic_uploaded = db.Column(db.Boolean, default=False)
    
    # Datas importantes
    submitted_at = db.Column(db.DateTime)
    approved_at = db.Column(db.DateTime)
    published_at = db.Column(db.DateTime)
    
    # Logs e feedback
    review_feedback = db.Column(db.Text)
    rejection_reason = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relacionamento com build
    build = db.relationship('ProjectBuild', backref='deployments')

class ProjectTemplate(db.Model):
    """Templates de projeto"""
    __tablename__ = 'project_templates'
    
    id = db.Column(db.String(36), primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    
    # Configurações do template
    platform = db.Column(db.Enum(ProjectPlatform), nullable=False)
    project_type = db.Column(db.Enum(ProjectType), nullable=False)
    category = db.Column(db.String(100))
    
    # Estrutura e configurações
    template_path = db.Column(db.String(500))
    default_features = db.Column(JSON)
    estimated_hours = db.Column(db.Float)
    complexity_level = db.Column(db.String(20))
    
    # Metadados
    is_active = db.Column(db.Boolean, default=True)
    usage_count = db.Column(db.Integer, default=0)
    rating = db.Column(db.Float, default=0.0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class DevelopmentStatistics(db.Model):
    """Estatísticas de desenvolvimento"""
    __tablename__ = 'development_statistics'
    
    id = db.Column(db.Integer, primary_key=True)
    
    date = db.Column(db.Date, nullable=False)
    
    # Estatísticas de projetos
    projects_created = db.Column(db.Integer, default=0)
    projects_completed = db.Column(db.Integer, default=0)
    projects_in_progress = db.Column(db.Integer, default=0)
    
    # Estatísticas de builds
    builds_created = db.Column(db.Integer, default=0)
    builds_successful = db.Column(db.Integer, default=0)
    builds_failed = db.Column(db.Integer, default=0)
    avg_build_time = db.Column(db.Float, default=0.0)
    
    # Estatísticas de testes
    test_sessions = db.Column(db.Integer, default=0)
    total_tests_run = db.Column(db.Integer, default=0)
    test_success_rate = db.Column(db.Float, default=0.0)
    avg_test_time = db.Column(db.Float, default=0.0)
    
    # Estatísticas de issues
    issues_found = db.Column(db.Integer, default=0)
    issues_fixed = db.Column(db.Integer, default=0)
    auto_fixes_applied = db.Column(db.Integer, default=0)
    
    # Distribuição por plataforma
    platform_distribution = db.Column(JSON)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

if __name__ == "__main__":
    print("🗄️ JGNEXT App Development Models - Base de Dados Completa!")
    print("📊 Tabelas criadas:")
    print("   📱 app_projects - Projetos de desenvolvimento")
    print("   🔍 project_analyses - Análises de projetos")
    print("   🧪 test_sessions - Sessões de teste")
    print("   📋 test_cases - Casos de teste individuais")
    print("   📦 project_builds - Builds e compilações")
    print("   🚨 project_issues - Issues e problemas")
    print("   🚀 project_deployments - Deploys para lojas")
    print("   📐 project_templates - Templates de projeto")
    print("   📈 development_statistics - Estatísticas agregadas")
