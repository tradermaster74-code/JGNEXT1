#!/usr/bin/env python3
"""
🛡️ JGNEXT - Criação do Superadmin
Cria o usuário superadmin com credenciais específicas
"""

import os
import sys
import hashlib
from app import app, db
from models.user import User
from datetime import datetime

def hash_password(password):
    """Hash da senha usando SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def create_superadmin():
    """Cria o usuário superadmin do JGNEXT"""
    
    with app.app_context():
        # Verificar se já existe
        existing_user = User.query.filter_by(email="humberto@jgnext.com").first()
        
        if existing_user:
            print(f"✅ Superadmin já existe: {existing_user.email}")
            print(f"   Role atual: {existing_user.role}")
            
            # Atualizar se necessário
            if existing_user.role != "admin_master":
                existing_user.role = "admin_master"
                existing_user.password = hash_password("superdmin-090478")
                db.session.commit()
                print("✅ Superadmin atualizado com role admin_master")
            
            return existing_user
        
        # Criar novo superadmin
        superadmin = User(
            email="humberto@jgnext.com",
            password=hash_password("superdmin-090478"),
            name="Humberto - JGNEXT Master Admin",
            role="admin_master",
            permissions='{"admin": true, "can_manage_agents": true, "can_access_security": true, "can_manage_users": true, "can_access_master_control": true, "can_manage_system": true}',
            tenant_id="master_tenant",
            created_at=datetime.utcnow()
        )
        
        try:
            db.session.add(superadmin)
            db.session.commit()
            
            print("🎉 SUPERADMIN CRIADO COM SUCESSO!")
            print("=" * 50)
            print(f"📧 Email: {superadmin.email}")
            print(f"🔑 Senha: superdmin-090478")
            print(f"👑 Role: {superadmin.role}")
            print(f"🆔 ID: {superadmin.id}")
            print(f"📅 Criado em: {superadmin.created_at}")
            print("=" * 50)
            
            return superadmin
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ Erro ao criar superadmin: {e}")
            return None

def verify_superadmin():
    """Verifica se o superadmin existe e está configurado corretamente"""
    
    with app.app_context():
        superadmin = User.query.filter_by(email="humberto@jgnext.com").first()
        
        if not superadmin:
            print("❌ Superadmin não encontrado")
            return False
        
        print("✅ SUPERADMIN VERIFICADO")
        print("=" * 30)
        print(f"📧 Email: {superadmin.email}")
        print(f"👑 Role: {superadmin.role}")
        print(f"🔐 Permissões: {superadmin.permissions}")
        print(f"🏢 Tenant: {superadmin.tenant_id}")
        print("=" * 30)
        
        # Verificar senha
        expected_hash = hash_password("superdmin-090478")
        if superadmin.password == expected_hash:
            print("✅ Senha correta")
        else:
            print("❌ Senha incorreta")
            return False
        
        return True

if __name__ == "__main__":
    print("🚀 JGNEXT - Configuração do Superadmin")
    print("=" * 40)
    
    if len(sys.argv) > 1 and sys.argv[1] == "verify":
        verify_superadmin()
    else:
        create_superadmin()
        verify_superadmin()
