#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Modelos de banco de dados para sistema de integrações
"""

from extensions import db
from datetime import datetime
import json


class Integration(db.Model):
    """Modelo para armazenar configurações de integrações"""
    __tablename__ = 'integrations'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    type = db.Column(db.String(50), nullable=False)  # supabase, github, firebase, etc.
    status = db.Column(db.String(20), default='inactive')  # active, inactive, error
    config = db.Column(db.Text)  # JSON configuration
    api_key_encrypted = db.Column(db.Text)  # Encrypted API keys
    last_sync = db.Column(db.DateTime)
    error_count = db.Column(db.Integer, default=0)
    error_message = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relacionamentos
    webhooks = db.relationship('IntegrationWebhook', backref='integration', lazy=True, cascade='all, delete-orphan')
    logs = db.relationship('IntegrationLog', backref='integration', lazy=True, cascade='all, delete-orphan')
    
    def set_config(self, config_dict):
        """Define configuração como JSON"""
        self.config = json.dumps(config_dict)
    
    def get_config(self):
        """Obtém configuração como dicionário"""
        if self.config:
            return json.loads(self.config)
        return {}
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'type': self.type,
            'status': self.status,
            'config': self.get_config(),
            'last_sync': self.last_sync.isoformat() if self.last_sync else None,
            'error_count': self.error_count,
            'error_message': self.error_message,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }


class IntegrationWebhook(db.Model):
    """Modelo para webhooks de integrações"""
    __tablename__ = 'integration_webhooks'
    
    id = db.Column(db.Integer, primary_key=True)
    integration_id = db.Column(db.Integer, db.ForeignKey('integrations.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    url = db.Column(db.String(500), nullable=False)
    events = db.Column(db.Text)  # JSON array of events
    secret = db.Column(db.String(255))
    active = db.Column(db.Boolean, default=True)
    last_triggered = db.Column(db.DateTime)
    trigger_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_events(self, events_list):
        """Define eventos como JSON"""
        self.events = json.dumps(events_list)
    
    def get_events(self):
        """Obtém eventos como lista"""
        if self.events:
            return json.loads(self.events)
        return []
    
    def to_dict(self):
        return {
            'id': self.id,
            'integration_id': self.integration_id,
            'name': self.name,
            'url': self.url,
            'events': self.get_events(),
            'active': self.active,
            'last_triggered': self.last_triggered.isoformat() if self.last_triggered else None,
            'trigger_count': self.trigger_count,
            'created_at': self.created_at.isoformat()
        }


class IntegrationLog(db.Model):
    """Modelo para logs de integrações"""
    __tablename__ = 'integration_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    integration_id = db.Column(db.Integer, db.ForeignKey('integrations.id'), nullable=False)
    operation = db.Column(db.String(100), nullable=False)  # sync, webhook, api_call, etc.
    status = db.Column(db.String(20), nullable=False)  # success, error, warning
    message = db.Column(db.Text)
    request_data = db.Column(db.Text)  # JSON
    response_data = db.Column(db.Text)  # JSON
    execution_time = db.Column(db.Float)  # em segundos
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_request_data(self, data):
        """Define dados de request como JSON"""
        if data:
            self.request_data = json.dumps(data)
    
    def get_request_data(self):
        """Obtém dados de request como dicionário"""
        if self.request_data:
            return json.loads(self.request_data)
        return {}
    
    def set_response_data(self, data):
        """Define dados de response como JSON"""
        if data:
            self.response_data = json.dumps(data)
    
    def get_response_data(self):
        """Obtém dados de response como dicionário"""
        if self.response_data:
            return json.loads(self.response_data)
        return {}
    
    def to_dict(self):
        return {
            'id': self.id,
            'integration_id': self.integration_id,
            'operation': self.operation,
            'status': self.status,
            'message': self.message,
            'request_data': self.get_request_data(),
            'response_data': self.get_response_data(),
            'execution_time': self.execution_time,
            'created_at': self.created_at.isoformat()
        }


class IntegrationWorkflow(db.Model):
    """Modelo para workflows de automação entre integrações"""
    __tablename__ = 'integration_workflows'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    source_integration_id = db.Column(db.Integer, db.ForeignKey('integrations.id'), nullable=False)
    target_integration_id = db.Column(db.Integer, db.ForeignKey('integrations.id'), nullable=False)
    trigger_events = db.Column(db.Text)  # JSON array
    conditions = db.Column(db.Text)  # JSON conditions
    actions = db.Column(db.Text)  # JSON actions
    active = db.Column(db.Boolean, default=True)
    execution_count = db.Column(db.Integer, default=0)
    last_execution = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relacionamentos
    source_integration = db.relationship('Integration', foreign_keys=[source_integration_id], backref='source_workflows')
    target_integration = db.relationship('Integration', foreign_keys=[target_integration_id], backref='target_workflows')
    executions = db.relationship('WorkflowExecution', backref='workflow', lazy=True, cascade='all, delete-orphan')
    
    def set_trigger_events(self, events_list):
        """Define eventos de trigger como JSON"""
        self.trigger_events = json.dumps(events_list)
    
    def get_trigger_events(self):
        """Obtém eventos de trigger como lista"""
        if self.trigger_events:
            return json.loads(self.trigger_events)
        return []
    
    def set_conditions(self, conditions_dict):
        """Define condições como JSON"""
        self.conditions = json.dumps(conditions_dict)
    
    def get_conditions(self):
        """Obtém condições como dicionário"""
        if self.conditions:
            return json.loads(self.conditions)
        return {}
    
    def set_actions(self, actions_list):
        """Define ações como JSON"""
        self.actions = json.dumps(actions_list)
    
    def get_actions(self):
        """Obtém ações como lista"""
        if self.actions:
            return json.loads(self.actions)
        return []
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'source_integration_id': self.source_integration_id,
            'target_integration_id': self.target_integration_id,
            'trigger_events': self.get_trigger_events(),
            'conditions': self.get_conditions(),
            'actions': self.get_actions(),
            'active': self.active,
            'execution_count': self.execution_count,
            'last_execution': self.last_execution.isoformat() if self.last_execution else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }


class WorkflowExecution(db.Model):
    """Modelo para execuções de workflows"""
    __tablename__ = 'workflow_executions'
    
    id = db.Column(db.Integer, primary_key=True)
    workflow_id = db.Column(db.Integer, db.ForeignKey('integration_workflows.id'), nullable=False)
    trigger_event = db.Column(db.String(100), nullable=False)
    input_data = db.Column(db.Text)  # JSON
    output_data = db.Column(db.Text)  # JSON
    status = db.Column(db.String(20), nullable=False)  # success, error, pending
    error_message = db.Column(db.Text)
    execution_time = db.Column(db.Float)  # em segundos
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    
    def set_input_data(self, data):
        """Define dados de entrada como JSON"""
        if data:
            self.input_data = json.dumps(data)
    
    def get_input_data(self):
        """Obtém dados de entrada como dicionário"""
        if self.input_data:
            return json.loads(self.input_data)
        return {}
    
    def set_output_data(self, data):
        """Define dados de saída como JSON"""
        if data:
            self.output_data = json.dumps(data)
    
    def get_output_data(self):
        """Obtém dados de saída como dicionário"""
        if self.output_data:
            return json.loads(self.output_data)
        return {}
    
    def to_dict(self):
        return {
            'id': self.id,
            'workflow_id': self.workflow_id,
            'trigger_event': self.trigger_event,
            'input_data': self.get_input_data(),
            'output_data': self.get_output_data(),
            'status': self.status,
            'error_message': self.error_message,
            'execution_time': self.execution_time,
            'started_at': self.started_at.isoformat(),
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }


class APIUsage(db.Model):
    """Modelo para controlar uso de APIs das integrações"""
    __tablename__ = 'api_usage'
    
    id = db.Column(db.Integer, primary_key=True)
    integration_id = db.Column(db.Integer, db.ForeignKey('integrations.id'), nullable=False)
    endpoint = db.Column(db.String(200), nullable=False)
    method = db.Column(db.String(10), nullable=False)  # GET, POST, PUT, DELETE
    requests_count = db.Column(db.Integer, default=0)
    total_execution_time = db.Column(db.Float, default=0.0)
    success_count = db.Column(db.Integer, default=0)
    error_count = db.Column(db.Integer, default=0)
    last_request = db.Column(db.DateTime)
    date = db.Column(db.Date, default=datetime.utcnow().date())
    
    # Relacionamento
    integration = db.relationship('Integration', backref='api_usage_stats')
    
    def to_dict(self):
        return {
            'id': self.id,
            'integration_id': self.integration_id,
            'endpoint': self.endpoint,
            'method': self.method,
            'requests_count': self.requests_count,
            'total_execution_time': self.total_execution_time,
            'average_execution_time': self.total_execution_time / self.requests_count if self.requests_count > 0 else 0,
            'success_count': self.success_count,
            'error_count': self.error_count,
            'success_rate': (self.success_count / self.requests_count * 100) if self.requests_count > 0 else 0,
            'last_request': self.last_request.isoformat() if self.last_request else None,
            'date': self.date.isoformat()
        }


class IntegrationTemplate(db.Model):
    """Modelo para templates de integrações pré-configuradas"""
    __tablename__ = 'integration_templates'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)  # database, storage, communication, etc.
    integration_type = db.Column(db.String(50), nullable=False)  # supabase, github, etc.
    description = db.Column(db.Text)
    config_template = db.Column(db.Text)  # JSON template
    required_fields = db.Column(db.Text)  # JSON array
    optional_fields = db.Column(db.Text)  # JSON array
    example_config = db.Column(db.Text)  # JSON example
    documentation_url = db.Column(db.String(500))
    is_public = db.Column(db.Boolean, default=True)
    usage_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def set_config_template(self, template_dict):
        """Define template de configuração como JSON"""
        self.config_template = json.dumps(template_dict)
    
    def get_config_template(self):
        """Obtém template de configuração como dicionário"""
        if self.config_template:
            return json.loads(self.config_template)
        return {}
    
    def set_required_fields(self, fields_list):
        """Define campos obrigatórios como JSON"""
        self.required_fields = json.dumps(fields_list)
    
    def get_required_fields(self):
        """Obtém campos obrigatórios como lista"""
        if self.required_fields:
            return json.loads(self.required_fields)
        return []
    
    def set_optional_fields(self, fields_list):
        """Define campos opcionais como JSON"""
        self.optional_fields = json.dumps(fields_list)
    
    def get_optional_fields(self):
        """Obtém campos opcionais como lista"""
        if self.optional_fields:
            return json.loads(self.optional_fields)
        return []
    
    def set_example_config(self, example_dict):
        """Define exemplo de configuração como JSON"""
        self.example_config = json.dumps(example_dict)
    
    def get_example_config(self):
        """Obtém exemplo de configuração como dicionário"""
        if self.example_config:
            return json.loads(self.example_config)
        return {}
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category,
            'integration_type': self.integration_type,
            'description': self.description,
            'config_template': self.get_config_template(),
            'required_fields': self.get_required_fields(),
            'optional_fields': self.get_optional_fields(),
            'example_config': self.get_example_config(),
            'documentation_url': self.documentation_url,
            'is_public': self.is_public,
            'usage_count': self.usage_count,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
