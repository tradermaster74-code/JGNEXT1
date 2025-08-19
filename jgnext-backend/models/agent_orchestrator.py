"""
Sistema de Orquestração Multi-Agente - Inspirado no MGX.dev
Implementa coordenação inteligente entre agentes especializados
"""
from extensions import db
from datetime import datetime
import json
from enum import Enum

class TaskPriority(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4

class AgentRole(Enum):
    TEAM_LEADER = "team_leader"      # Mike - Coordenação
    PRODUCT_MANAGER = "product_manager"  # Emma - Requisitos
    SYSTEM_ARCHITECT = "system_architect"  # Bob - Arquitetura
    SOFTWARE_ENGINEER = "software_engineer"  # Alex - Desenvolvimento
    DATA_ANALYST = "data_analyst"    # David - Análise de dados
    MARKETING_SPECIALIST = "marketing_specialist"  # Especialista adicional

class WorkflowTask(db.Model):
    """Tarefas no pipeline de desenvolvimento"""
    __tablename__ = 'workflow_tasks'
    
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.String(100), nullable=False)
    task_type = db.Column(db.String(50), nullable=False)  # 'analysis', 'design', 'development', 'testing'
    priority = db.Column(db.Enum(TaskPriority), default=TaskPriority.MEDIUM)
    status = db.Column(db.String(20), default='pending')  # pending, in_progress, completed, failed
    assigned_agent_id = db.Column(db.Integer, db.ForeignKey('ai_agents.id'))
    parent_task_id = db.Column(db.Integer, db.ForeignKey('workflow_tasks.id'))
    
    # Conteúdo da tarefa
    description = db.Column(db.Text, nullable=False)
    input_data = db.Column(db.Text)  # JSON com dados de entrada
    output_data = db.Column(db.Text)  # JSON com resultados
    
    # Metadados de execução
    estimated_duration = db.Column(db.Integer)  # em minutos
    actual_duration = db.Column(db.Integer)
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relacionamentos
    assigned_agent = db.relationship('AIAgent', backref='assigned_tasks')
    subtasks = db.relationship('WorkflowTask', backref='parent_task', remote_side=[id])
    
    def to_dict(self):
        return {
            'id': self.id,
            'project_id': self.project_id,
            'task_type': self.task_type,
            'priority': self.priority.name if self.priority else None,
            'status': self.status,
            'assigned_agent_id': self.assigned_agent_id,
            'description': self.description,
            'input_data': json.loads(self.input_data) if self.input_data else {},
            'output_data': json.loads(self.output_data) if self.output_data else {},
            'estimated_duration': self.estimated_duration,
            'actual_duration': self.actual_duration,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'created_at': self.created_at.isoformat()
        }

class AgentCollaboration(db.Model):
    """Registro de colaboração entre agentes"""
    __tablename__ = 'agent_collaborations'
    
    id = db.Column(db.Integer, primary_key=True)
    source_agent_id = db.Column(db.Integer, db.ForeignKey('ai_agents.id'))
    target_agent_id = db.Column(db.Integer, db.ForeignKey('ai_agents.id'))
    task_id = db.Column(db.Integer, db.ForeignKey('workflow_tasks.id'))
    
    collaboration_type = db.Column(db.String(50))  # 'handoff', 'consultation', 'review'
    message = db.Column(db.Text)
    data_shared = db.Column(db.Text)  # JSON
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    processed_at = db.Column(db.DateTime)
    status = db.Column(db.String(20), default='pending')
    
    source_agent = db.relationship('AIAgent', foreign_keys=[source_agent_id])
    target_agent = db.relationship('AIAgent', foreign_keys=[target_agent_id])
    task = db.relationship('WorkflowTask')

class ProjectWorkflow(db.Model):
    """Define workflows de projeto baseados no tipo"""
    __tablename__ = 'project_workflows'
    
    id = db.Column(db.Integer, primary_key=True)
    project_type = db.Column(db.String(50), nullable=False)  # 'website', 'ecommerce', 'dashboard', 'app'
    workflow_steps = db.Column(db.Text, nullable=False)  # JSON com sequência de tarefas
    estimated_total_time = db.Column(db.Integer)  # em minutos
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def get_workflow_steps(self):
        return json.loads(self.workflow_steps) if self.workflow_steps else []
    
    def set_workflow_steps(self, steps):
        self.workflow_steps = json.dumps(steps)

class AgentCapability(db.Model):
    """Define capacidades específicas de cada agente"""
    __tablename__ = 'agent_capabilities'
    
    id = db.Column(db.Integer, primary_key=True)
    agent_id = db.Column(db.Integer, db.ForeignKey('ai_agents.id'))
    capability_name = db.Column(db.String(100), nullable=False)
    capability_type = db.Column(db.String(50))  # 'tool', 'skill', 'knowledge'
    proficiency_level = db.Column(db.Integer, default=1)  # 1-10
    
    # Metadados
    description = db.Column(db.Text)
    parameters = db.Column(db.Text)  # JSON com parâmetros específicos
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    agent = db.relationship('AIAgent', backref='capabilities')
