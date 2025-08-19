from extensions import db
from datetime import datetime
import json

class User(db.Model):
    """
    🧑‍💼 Modelo de Usuário JGNEXT
    Suporta roles hierárquicos e permissões granulares
    """
    # Permissões granulares (JSON: {"admin": true, "can_manage_agents": true, ...})
    permissions = db.Column(db.Text, default='{}')
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(128), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(50), default="cliente")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    tenant_id = db.Column(db.String(64), default=None)  # Ambiente isolado por cliente
    
    # Hierarquia de Roles
    ROLES = {
        'admin_master': {
            'level': 100,
            'description': 'Superadmin com acesso total ao sistema',
            'permissions': [
                'admin', 'can_manage_agents', 'can_access_security',
                'can_manage_users', 'can_access_master_control',
                'can_manage_system', 'can_view_logs', 'can_manage_backups',
                'can_manage_integrations', 'can_manage_apis'
            ]
        },
        'admin': {
            'level': 80,
            'description': 'Administrador com acesso amplo',
            'permissions': [
                'admin', 'can_manage_agents', 'can_manage_users',
                'can_view_analytics', 'can_manage_settings'
            ]
        },
        'manager': {
            'level': 60,
            'description': 'Gerente com acesso a recursos específicos',
            'permissions': [
                'can_manage_agents', 'can_view_analytics', 'can_create_tasks'
            ]
        },
        'user': {
            'level': 40,
            'description': 'Usuário padrão',
            'permissions': ['can_create_tasks', 'can_view_own_data']
        },
        'cliente': {
            'level': 20,
            'description': 'Cliente com acesso limitado',
            'permissions': ['can_view_own_data']
        }
    }
    
    def __repr__(self):
        return f'<User {self.email}>'
    
    def get_permissions(self):
        """Retorna permissões do usuário (role + personalizadas)"""
        try:
            # Permissões do role
            role_permissions = self.ROLES.get(self.role, {}).get('permissions', [])
            
            # Permissões personalizadas
            custom_permissions = json.loads(self.permissions or '{}')
            
            # Combinar permissões
            all_permissions = {}
            
            # Adicionar permissões do role
            for perm in role_permissions:
                all_permissions[perm] = True
            
            # Adicionar/sobrescrever permissões personalizadas
            all_permissions.update(custom_permissions)
            
            return all_permissions
            
        except Exception as e:
            print(f"Erro ao obter permissões: {e}")
            return {}
    
    def has_permission(self, permission):
        """Verifica se o usuário tem uma permissão específica"""
        permissions = self.get_permissions()
        return permissions.get(permission, False)
    
    def is_admin_master(self):
        """Verifica se é superadmin"""
        return self.role == 'admin_master'
    
    def is_admin(self):
        """Verifica se é admin (qualquer nível)"""
        return self.role in ['admin_master', 'admin']
    
    def get_role_level(self):
        """Retorna nível hierárquico do role"""
        return self.ROLES.get(self.role, {}).get('level', 0)
    
    def can_manage_user(self, target_user):
        """Verifica se pode gerenciar outro usuário"""
        return self.get_role_level() > target_user.get_role_level()
    
    def to_dict(self):
        """Converte para dicionário (para APIs)"""
        return {
            'id': self.id,
            'email': self.email,
            'name': self.name,
            'role': self.role,
            'role_description': self.ROLES.get(self.role, {}).get('description', ''),
            'permissions': self.get_permissions(),
            'tenant_id': self.tenant_id,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }