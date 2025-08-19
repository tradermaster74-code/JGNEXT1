from extensions import db
from datetime import datetime
import json

class AIAgent(db.Model):
    __tablename__ = 'ai_agents'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(20), default='ativo')
    performance = db.Column(db.Float, default=0.0)
    tasks_processed = db.Column(db.Integer, default=0)
    cpu_usage = db.Column(db.Float, default=0.0)
    memory_usage = db.Column(db.Float, default=0.0)
    uptime_hours = db.Column(db.Float, default=0.0)
    last_activity = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    config_params = db.Column(db.Text, default='{}')
    skills = db.Column(db.Text, default='[]')  # Lista de habilidades/ferramentas (JSON)
    
    def __repr__(self):
        return f'<AIAgent {self.name}>'
    
    tenant_id = db.Column(db.String(64), default=None)  # Ambiente isolado por cliente
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'type': self.type,
            'status': self.status,
            'performance': self.performance,
            'tasks_processed': self.tasks_processed,
            'cpu_usage': self.cpu_usage,
            'memory_usage': self.memory_usage,
            'uptime_hours': self.uptime_hours,
            'last_activity': self.last_activity.isoformat() if self.last_activity else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'config_params': json.loads(self.config_params) if self.config_params else {},
            'skills': json.loads(self.skills) if self.skills else [],
            'tenant_id': self.tenant_id
        }

    def set_skills(self, skills_list):
        self.skills = json.dumps(skills_list)

    def get_skills(self):
        return json.loads(self.skills) if self.skills else []
    
    def set_config_params(self, params):
        self.config_params = json.dumps(params)
    
    def get_config_params(self):
        return json.loads(self.config_params) if self.config_params else {}

class AgentActivity(db.Model):
    id = db.Column(db.Integer, primary_key=True)

class AccessLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
class SystemMetrics(db.Model):
    __tablename__ = 'system_metrics'
    
    id = db.Column(db.Integer, primary_key=True)
    metric_name = db.Column(db.String(50), nullable=False)
    metric_value = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'metric_name': self.metric_name,
            'metric_value': self.metric_value,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }