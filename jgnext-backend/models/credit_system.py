"""
Sistema de Créditos Avançado - Inspirado no MGX.dev
Gerencia créditos, planos e consumo como a plataforma de referência
"""
from extensions import db
from datetime import datetime, timedelta
from enum import Enum
import json

class PlanType(Enum):
    FREE = "free"
    PRO20 = "pro20"
    PRO70 = "pro70" 
    PRO200 = "pro200"
    PRO500 = "pro500"

class CreditTransaction(db.Model):
    """Histórico de transações de créditos"""
    __tablename__ = 'credit_transactions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    transaction_type = db.Column(db.String(20), nullable=False)  # 'purchase', 'usage', 'refund', 'bonus'
    credits_amount = db.Column(db.Integer, nullable=False)  # Positivo para adicionar, negativo para gastar
    
    # Contexto da transação
    description = db.Column(db.String(255))
    project_id = db.Column(db.String(100))  # Projeto relacionado (se aplicável)
    task_id = db.Column(db.Integer, db.ForeignKey('workflow_tasks.id'))  # Tarefa relacionada
    agent_id = db.Column(db.Integer, db.ForeignKey('ai_agents.id'))  # Agente que executou
    
    # Metadados
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    extra_data = db.Column(db.Text)  # JSON com dados adicionais
    
    # Relacionamentos
    user = db.relationship('User', backref='credit_transactions')
    task = db.relationship('WorkflowTask', backref='credit_transactions')
    agent = db.relationship('AIAgent', backref='credit_transactions')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'transaction_type': self.transaction_type,
            'credits_amount': self.credits_amount,
            'description': self.description,
            'project_id': self.project_id,
            'task_id': self.task_id,
            'agent_id': self.agent_id,
            'created_at': self.created_at.isoformat(),
            'metadata': json.loads(self.extra_data) if self.extra_data else {}
        }

class UserSubscription(db.Model):
    """Assinaturas de usuários"""
    __tablename__ = 'user_subscriptions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    plan_type = db.Column(db.Enum(PlanType), nullable=False)
    
    # Créditos do plano
    monthly_credits = db.Column(db.Integer, nullable=False)
    daily_credits = db.Column(db.Integer, nullable=False)
    current_monthly_credits = db.Column(db.Integer, default=0)
    current_daily_credits = db.Column(db.Integer, default=0)
    
    # Períodos
    start_date = db.Column(db.DateTime, default=datetime.utcnow)
    end_date = db.Column(db.DateTime)
    last_daily_reset = db.Column(db.DateTime, default=datetime.utcnow)
    last_monthly_reset = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Status
    status = db.Column(db.String(20), default='active')  # active, cancelled, expired
    stripe_subscription_id = db.Column(db.String(100))
    
    # Relacionamentos
    user = db.relationship('User', backref='subscriptions')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'plan_type': self.plan_type.value,
            'monthly_credits': self.monthly_credits,
            'daily_credits': self.daily_credits,
            'current_monthly_credits': self.current_monthly_credits,
            'current_daily_credits': self.current_daily_credits,
            'start_date': self.start_date.isoformat(),
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'status': self.status,
            'days_until_reset': self._days_until_monthly_reset(),
            'hours_until_daily_reset': self._hours_until_daily_reset()
        }
    
    def _days_until_monthly_reset(self):
        if self.last_monthly_reset:
            next_reset = self.last_monthly_reset + timedelta(days=30)
            return (next_reset - datetime.utcnow()).days
        return 0
    
    def _hours_until_daily_reset(self):
        if self.last_daily_reset:
            next_reset = self.last_daily_reset + timedelta(days=1)
            return (next_reset - datetime.utcnow()).total_seconds() / 3600
        return 0

class CreditCost(db.Model):
    """Custos em créditos por tipo de operação"""
    __tablename__ = 'credit_costs'
    
    id = db.Column(db.Integer, primary_key=True)
    operation_type = db.Column(db.String(50), nullable=False)  # 'task_execution', 'agent_communication', etc.
    base_cost = db.Column(db.Integer, nullable=False)  # Custo base em créditos
    
    # Multiplicadores por complexidade
    simple_multiplier = db.Column(db.Float, default=1.0)
    medium_multiplier = db.Column(db.Float, default=1.5)
    complex_multiplier = db.Column(db.Float, default=2.0)
    
    # Metadados
    description = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class CreditManager:
    """Gerenciador de créditos do sistema"""
    
    # Configuração de planos (como MGX.dev)
    PLAN_CONFIGS = {
        PlanType.FREE: {
            'monthly_credits': 2500000,  # 2.5M
            'daily_credits': 750000,     # 750K
            'price': 0,
            'name': 'Gratuito'
        },
        PlanType.PRO20: {
            'monthly_credits': 10000000,  # 10M
            'daily_credits': 350000,      # 350K
            'price': 20,
            'name': 'Pro $20'
        },
        PlanType.PRO70: {
            'monthly_credits': 35000000,  # 35M
            'daily_credits': 1200000,     # 1.2M
            'price': 70,
            'name': 'Pro $70'
        },
        PlanType.PRO200: {
            'monthly_credits': 100000000, # 100M
            'daily_credits': 3500000,     # 3.5M
            'price': 200,
            'name': 'Pro $200'
        },
        PlanType.PRO500: {
            'monthly_credits': 250000000, # 250M
            'daily_credits': 8500000,     # 8.5M
            'price': 500,
            'name': 'Pro $500'
        }
    }
    
    # Custos base por operação
    OPERATION_COSTS = {
        'create_website': 50000,       # 50K créditos
        'create_ecommerce': 150000,    # 150K créditos
        'create_dashboard': 100000,    # 100K créditos
        'analyze_requirements': 25000,  # 25K créditos
        'generate_code': 75000,        # 75K créditos
        'deploy_application': 30000,   # 30K créditos
        'data_analysis': 40000,        # 40K créditos
        'ai_communication': 5000,      # 5K créditos
        'file_generation': 20000,      # 20K créditos
        'image_processing': 35000      # 35K créditos
    }
    
    @classmethod
    def get_user_subscription(cls, user_id: int) -> UserSubscription:
        """Retorna assinatura ativa do usuário"""
        subscription = UserSubscription.query.filter_by(
            user_id=user_id,
            status='active'
        ).first()
        
        if not subscription:
            # Cria assinatura gratuita se não existir
            subscription = cls.create_free_subscription(user_id)
            
        # Verifica se precisa resetar créditos
        cls._check_and_reset_credits(subscription)
        
        return subscription
    
    @classmethod
    def create_free_subscription(cls, user_id: int) -> UserSubscription:
        """Cria assinatura gratuita para novo usuário"""
        config = cls.PLAN_CONFIGS[PlanType.FREE]
        
        subscription = UserSubscription(
            user_id=user_id,
            plan_type=PlanType.FREE,
            monthly_credits=config['monthly_credits'],
            daily_credits=config['daily_credits'],
            current_monthly_credits=config['monthly_credits'],
            current_daily_credits=config['daily_credits']
        )
        
        db.session.add(subscription)
        db.session.commit()
        
        return subscription
    
    @classmethod
    def _check_and_reset_credits(cls, subscription: UserSubscription):
        """Verifica e reseta créditos se necessário"""
        now = datetime.utcnow()
        
        # Reset diário
        if subscription.last_daily_reset and \
           (now - subscription.last_daily_reset).total_seconds() >= 86400:  # 24 horas
            subscription.current_daily_credits = subscription.daily_credits
            subscription.last_daily_reset = now
            
        # Reset mensal
        if subscription.last_monthly_reset and \
           (now - subscription.last_monthly_reset).days >= 30:
            subscription.current_monthly_credits = subscription.monthly_credits
            subscription.last_monthly_reset = now
            
        db.session.commit()
    
    @classmethod
    def can_execute_operation(cls, user_id: int, operation_type: str, complexity: str = 'simple') -> tuple[bool, str]:
        """Verifica se usuário tem créditos suficientes"""
        subscription = cls.get_user_subscription(user_id)
        
        cost = cls.calculate_operation_cost(operation_type, complexity)
        
        if subscription.current_daily_credits < cost:
            return False, "Créditos diários insuficientes"
            
        if subscription.current_monthly_credits < cost:
            return False, "Créditos mensais insuficientes"
            
        return True, "OK"
    
    @classmethod
    def calculate_operation_cost(cls, operation_type: str, complexity: str = 'simple') -> int:
        """Calcula custo da operação baseado na complexidade"""
        base_cost = cls.OPERATION_COSTS.get(operation_type, 10000)
        
        multipliers = {
            'simple': 1.0,
            'medium': 1.5,
            'complex': 2.0,
            'enterprise': 3.0
        }
        
        multiplier = multipliers.get(complexity, 1.0)
        return int(base_cost * multiplier)
    
    @classmethod
    def deduct_credits(cls, user_id: int, operation_type: str, complexity: str = 'simple', 
                      description: str = None, project_id: str = None, task_id: int = None, 
                      agent_id: int = None) -> bool:
        """Deduz créditos do usuário"""
        subscription = cls.get_user_subscription(user_id)
        cost = cls.calculate_operation_cost(operation_type, complexity)
        
        # Verifica se tem créditos suficientes
        can_execute, reason = cls.can_execute_operation(user_id, operation_type, complexity)
        if not can_execute:
            return False
            
        # Deduz créditos
        subscription.current_daily_credits -= cost
        subscription.current_monthly_credits -= cost
        
        # Registra transação
        transaction = CreditTransaction(
            user_id=user_id,
            transaction_type='usage',
            credits_amount=-cost,
            description=description or f'{operation_type} ({complexity})',
            project_id=project_id,
            task_id=task_id,
            agent_id=agent_id,
            extra_data=json.dumps({
                'operation_type': operation_type,
                'complexity': complexity,
                'cost': cost
            })
        )
        
        db.session.add(transaction)
        db.session.commit()
        
        return True
    
    @classmethod
    def add_credits(cls, user_id: int, amount: int, description: str = "Créditos adicionados"):
        """Adiciona créditos ao usuário"""
        subscription = cls.get_user_subscription(user_id)
        
        # Adiciona aos créditos mensais
        subscription.current_monthly_credits += amount
        
        # Registra transação
        transaction = CreditTransaction(
            user_id=user_id,
            transaction_type='purchase',
            credits_amount=amount,
            description=description
        )
        
        db.session.add(transaction)
        db.session.commit()
    
    @classmethod
    def get_user_credit_summary(cls, user_id: int) -> dict:
        """Retorna resumo de créditos do usuário"""
        subscription = cls.get_user_subscription(user_id)
        
        # Estatísticas de uso
        total_used_today = db.session.query(db.func.sum(-CreditTransaction.credits_amount)).filter(
            CreditTransaction.user_id == user_id,
            CreditTransaction.transaction_type == 'usage',
            db.func.date(CreditTransaction.created_at) == db.func.current_date()
        ).scalar() or 0
        
        total_used_month = db.session.query(db.func.sum(-CreditTransaction.credits_amount)).filter(
            CreditTransaction.user_id == user_id,
            CreditTransaction.transaction_type == 'usage',
            db.func.extract('month', CreditTransaction.created_at) == datetime.now().month,
            db.func.extract('year', CreditTransaction.created_at) == datetime.now().year
        ).scalar() or 0
        
        return {
            'subscription': subscription.to_dict(),
            'usage_today': total_used_today,
            'usage_month': total_used_month,
            'usage_percentage_daily': (total_used_today / subscription.daily_credits * 100) if subscription.daily_credits else 0,
            'usage_percentage_monthly': (total_used_month / subscription.monthly_credits * 100) if subscription.monthly_credits else 0
        }
