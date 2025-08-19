"""
🗄️ MODELOS DE DADOS - SISTEMAS EXTERNOS
====================================

Modelos SQLAlchemy para sistemas externos e automação
"""

from extensions import db
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSON
from sqlalchemy import Text, Float
import uuid

class ExternalSystem(db.Model):
    """Modelo para sistemas externos integrados"""
    __tablename__ = 'external_systems'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(50), nullable=False)  # payment, infrastructure, ai_credits, monitoring
    provider = db.Column(db.String(50), nullable=False)  # mercado_pago, stripe, aws, etc
    api_key = db.Column(Text)  # Criptografado
    secret_key = db.Column(Text)  # Criptografado
    base_url = db.Column(db.String(255))
    status = db.Column(db.String(20), default='unknown')  # healthy, warning, critical, unknown
    last_check = db.Column(db.DateTime, default=datetime.utcnow)
    configuration = db.Column(JSON)  # Configurações específicas do sistema
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relacionamentos
    health_checks = db.relationship('SystemHealthCheck', backref='system', lazy=True)
    integrations = db.relationship('SystemIntegration', backref='system', lazy=True)

class SystemHealthCheck(db.Model):
    """Modelo para verificações de saúde dos sistemas"""
    __tablename__ = 'system_health_checks'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    system_id = db.Column(db.String(36), db.ForeignKey('external_systems.id'), nullable=False)
    status = db.Column(db.String(20), nullable=False)  # healthy, warning, critical, error
    metrics = db.Column(JSON)  # Métricas coletadas
    alerts = db.Column(JSON)  # Alertas gerados
    actions_taken = db.Column(JSON)  # Ações automáticas tomadas
    response_time = db.Column(Float)  # Tempo de resposta em ms
    error_message = db.Column(Text)  # Mensagem de erro se houver
    checked_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<SystemHealthCheck {self.system_id}: {self.status}>'

class ClientSystem(db.Model):
    """Modelo para sistemas de clientes monitorados"""
    __tablename__ = 'client_systems'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    client_id = db.Column(db.String(36), nullable=False)  # ID do cliente
    system_name = db.Column(db.String(100), nullable=False)
    system_type = db.Column(db.String(50), nullable=False)  # vps, database, api, website
    provider = db.Column(db.String(50))  # aws, digitalocean, google, custom
    instance_id = db.Column(db.String(100))  # ID da instância no provedor
    connection_config = db.Column(JSON)  # Configurações de conexão
    monitoring_enabled = db.Column(db.Boolean, default=True)
    auto_actions_enabled = db.Column(db.Boolean, default=True)
    status = db.Column(db.String(20), default='unknown')
    last_monitored = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relacionamentos
    monitoring_results = db.relationship('ClientSystemMonitoring', backref='client_system', lazy=True)
    auto_actions = db.relationship('AutomatedAction', backref='client_system', lazy=True)

class ClientSystemMonitoring(db.Model):
    """Modelo para resultados de monitoramento de sistemas de clientes"""
    __tablename__ = 'client_system_monitoring'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    client_system_id = db.Column(db.String(36), db.ForeignKey('client_systems.id'), nullable=False)
    status = db.Column(db.String(20), nullable=False)
    metrics = db.Column(JSON)  # CPU, memória, disco, etc
    performance_data = db.Column(JSON)  # Dados de performance
    alerts = db.Column(JSON)  # Alertas gerados
    recommendations = db.Column(JSON)  # Recomendações automáticas
    monitored_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<ClientSystemMonitoring {self.client_system_id}: {self.status}>'

class SubscriptionPlan(db.Model):
    """Modelo para planos de assinatura criados automaticamente"""
    __tablename__ = 'subscription_plans'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    platform = db.Column(db.String(50), nullable=False)  # mercado_pago, stripe, paypal
    plan_type = db.Column(db.String(50), nullable=False)  # basic, premium, enterprise
    external_id = db.Column(db.String(100))  # ID do plano na plataforma externa
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(Text)
    amount = db.Column(Float, nullable=False)
    currency = db.Column(db.String(5), default='BRL')
    frequency = db.Column(db.String(20), default='monthly')  # monthly, yearly
    status = db.Column(db.String(20), default='active')  # active, inactive, suspended
    configuration = db.Column(JSON)  # Configurações específicas da plataforma
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relacionamentos
    subscriptions = db.relationship('ClientSubscription', backref='plan', lazy=True)

class ClientSubscription(db.Model):
    """Modelo para assinaturas de clientes"""
    __tablename__ = 'client_subscriptions'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    client_id = db.Column(db.String(36), nullable=False)
    plan_id = db.Column(db.String(36), db.ForeignKey('subscription_plans.id'), nullable=False)
    platform = db.Column(db.String(50), nullable=False)
    external_subscription_id = db.Column(db.String(100))  # ID da assinatura na plataforma
    external_customer_id = db.Column(db.String(100))  # ID do cliente na plataforma
    status = db.Column(db.String(20), default='pending')  # pending, active, suspended, cancelled
    start_date = db.Column(db.DateTime)
    end_date = db.Column(db.DateTime)
    auto_renew = db.Column(db.Boolean, default=True)
    payment_method = db.Column(JSON)  # Dados do método de pagamento
    metadata = db.Column(JSON)  # Metadados adicionais
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relacionamentos
    payments = db.relationship('SubscriptionPayment', backref='subscription', lazy=True)

class SubscriptionPayment(db.Model):
    """Modelo para pagamentos de assinaturas"""
    __tablename__ = 'subscription_payments'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    subscription_id = db.Column(db.String(36), db.ForeignKey('client_subscriptions.id'), nullable=False)
    platform = db.Column(db.String(50), nullable=False)
    external_payment_id = db.Column(db.String(100))  # ID do pagamento na plataforma
    amount = db.Column(Float, nullable=False)
    currency = db.Column(db.String(5), default='BRL')
    status = db.Column(db.String(20), nullable=False)  # pending, approved, rejected, refunded
    payment_date = db.Column(db.DateTime)
    due_date = db.Column(db.DateTime)
    payment_method = db.Column(db.String(50))  # credit_card, debit_card, pix, etc
    transaction_data = db.Column(JSON)  # Dados completos da transação
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class AICreditsManager(db.Model):
    """Modelo para gerenciamento de créditos de IA"""
    __tablename__ = 'ai_credits_manager'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    client_id = db.Column(db.String(36), nullable=False)
    provider = db.Column(db.String(50), nullable=False)  # openai, anthropic, google
    current_credits = db.Column(Float, default=0)
    monthly_usage = db.Column(Float, default=0)
    monthly_limit = db.Column(Float, default=1000)
    auto_purchase_enabled = db.Column(db.Boolean, default=True)
    auto_purchase_threshold = db.Column(Float, default=20)  # Porcentagem para compra automática
    auto_purchase_amount = db.Column(Float, default=100)  # Quantidade a comprar automaticamente
    total_spent = db.Column(Float, default=0)
    api_key = db.Column(Text)  # Criptografado
    metadata = db.Column(JSON)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relacionamentos
    purchases = db.relationship('AICreditsPurchase', backref='credits_manager', lazy=True)
    usage_logs = db.relationship('AICreditsUsage', backref='credits_manager', lazy=True)

class AICreditsUsage(db.Model):
    """Modelo para registro de uso de créditos de IA"""
    __tablename__ = 'ai_credits_usage'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    credits_manager_id = db.Column(db.String(36), db.ForeignKey('ai_credits_manager.id'), nullable=False)
    provider = db.Column(db.String(50), nullable=False)
    service = db.Column(db.String(50))  # gpt-4, claude-3, gemini-pro
    tokens_used = db.Column(db.Integer, default=0)
    credits_consumed = db.Column(Float, default=0)
    cost = db.Column(Float, default=0)
    request_type = db.Column(db.String(50))  # completion, embedding, fine-tuning
    metadata = db.Column(JSON)
    used_at = db.Column(db.DateTime, default=datetime.utcnow)

class AICreditsP­urchase(db.Model):
    """Modelo para compras de créditos de IA"""
    __tablename__ = 'ai_credits_purchases'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    credits_manager_id = db.Column(db.String(36), db.ForeignKey('ai_credits_manager.id'), nullable=False)
    provider = db.Column(db.String(50), nullable=False)
    amount = db.Column(Float, nullable=False)  # Valor em dólares
    credits_purchased = db.Column(Float, nullable=False)
    transaction_id = db.Column(db.String(100))
    payment_method = db.Column(db.String(50))
    status = db.Column(db.String(20), default='pending')  # pending, completed, failed
    auto_purchase = db.Column(db.Boolean, default=False)  # Se foi compra automática
    transaction_data = db.Column(JSON)
    purchased_at = db.Column(db.DateTime, default=datetime.utcnow)

class AutomatedAction(db.Model):
    """Modelo para ações automáticas realizadas pelo sistema"""
    __tablename__ = 'automated_actions'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    client_system_id = db.Column(db.String(36), db.ForeignKey('client_systems.id'))
    action_type = db.Column(db.String(50), nullable=False)  # auto_scale, auto_restart, auto_backup
    trigger_type = db.Column(db.String(50), nullable=False)  # threshold, schedule, alert
    trigger_data = db.Column(JSON)  # Dados que dispararam a ação
    action_config = db.Column(JSON)  # Configuração da ação executada
    status = db.Column(db.String(20), nullable=False)  # pending, executing, completed, failed
    result = db.Column(JSON)  # Resultado da ação
    error_message = db.Column(Text)
    execution_time = db.Column(Float)  # Tempo de execução em segundos
    executed_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)

class SystemIntegration(db.Model):
    """Modelo para integrações ativas com sistemas externos"""
    __tablename__ = 'system_integrations'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    system_id = db.Column(db.String(36), db.ForeignKey('external_systems.id'), nullable=False)
    integration_type = db.Column(db.String(50), nullable=False)  # webhook, api_polling, event_stream
    endpoint = db.Column(db.String(255))
    method = db.Column(db.String(10), default='POST')
    headers = db.Column(JSON)
    authentication = db.Column(JSON)  # Configurações de autenticação
    active = db.Column(db.Boolean, default=True)
    last_activity = db.Column(db.DateTime)
    total_requests = db.Column(db.Integer, default=0)
    successful_requests = db.Column(db.Integer, default=0)
    failed_requests = db.Column(db.Integer, default=0)
    configuration = db.Column(JSON)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relacionamentos
    logs = db.relationship('IntegrationLog', backref='integration', lazy=True)

class IntegrationLog(db.Model):
    """Modelo para logs de integrações"""
    __tablename__ = 'integration_logs'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    integration_id = db.Column(db.String(36), db.ForeignKey('system_integrations.id'), nullable=False)
    event_type = db.Column(db.String(50), nullable=False)  # request, response, error, webhook
    status_code = db.Column(db.Integer)
    request_data = db.Column(JSON)
    response_data = db.Column(JSON)
    error_message = db.Column(Text)
    execution_time = db.Column(Float)  # Tempo em ms
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class MonitoringAlert(db.Model):
    """Modelo para alertas de monitoramento"""
    __tablename__ = 'monitoring_alerts'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    alert_type = db.Column(db.String(50), nullable=False)  # system_down, high_cpu, low_credits
    severity = db.Column(db.String(20), nullable=False)  # info, warning, critical
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(Text, nullable=False)
    source_type = db.Column(db.String(50))  # external_system, client_system, ai_credits
    source_id = db.Column(db.String(36))  # ID da fonte do alerta
    client_id = db.Column(db.String(36))  # Cliente afetado (se aplicável)
    status = db.Column(db.String(20), default='active')  # active, acknowledged, resolved
    auto_resolved = db.Column(db.Boolean, default=False)
    resolution_actions = db.Column(JSON)  # Ações tomadas para resolver
    metadata = db.Column(JSON)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    acknowledged_at = db.Column(db.DateTime)
    resolved_at = db.Column(db.DateTime)

if __name__ == "__main__":
    print("🗄️ JGNEXT External Systems Models - Estrutura de Dados Completa!")
    print("📊 Modelos Criados:")
    print("   🌐 ExternalSystem - Sistemas externos integrados")
    print("   💓 SystemHealthCheck - Verificações de saúde")
    print("   👤 ClientSystem - Sistemas de clientes")
    print("   📈 ClientSystemMonitoring - Monitoramento de clientes")
    print("   💰 SubscriptionPlan - Planos de assinatura")
    print("   📋 ClientSubscription - Assinaturas de clientes")
    print("   💳 SubscriptionPayment - Pagamentos")
    print("   🤖 AICreditsManager - Gestão de créditos IA")
    print("   📊 AICreditsUsage - Uso de créditos")
    print("   🛒 AICreditsPurchase - Compras de créditos")
    print("   ⚡ AutomatedAction - Ações automáticas")
    print("   🔗 SystemIntegration - Integrações ativas")
    print("   📝 IntegrationLog - Logs de integração")
    print("   🚨 MonitoringAlert - Alertas de monitoramento")
