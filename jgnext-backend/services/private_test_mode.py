#!/usr/bin/env python3
"""
🛡️ JGNEXT - Sistema de Modo Teste Privado
Controla acesso durante fase de testes privados
"""

import os
import json
import logging
from datetime import datetime
from functools import wraps
from flask import request, jsonify, render_template_string, abort
from extensions import db

class PrivateTestMode:
    """Gerenciador do modo de teste privado"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.is_private_mode = os.getenv('JGNEXT_PRIVATE_MODE', 'true').lower() == 'true'
        self.test_tenant_prefix = 'jgtest'
        self.master_bypass_key = os.getenv('JGNEXT_MASTER_KEY', 'JGN3xt@M4st3r2024!TestKey')
        
        # Lista de IPs permitidos (opcional)
        self.allowed_ips = os.getenv('JGNEXT_ALLOWED_IPS', '').split(',') if os.getenv('JGNEXT_ALLOWED_IPS') else []
        
        # Tenants de teste permitidos
        self.test_tenants = [
            'jgtest001',
            'jgtest002', 
            'jgtest003',
            'jgtestdev',
            'jgtestdemo'
        ]
        
        self.logger.info(f"🛡️ Modo privado: {'ATIVO' if self.is_private_mode else 'INATIVO'}")
        
    def is_test_tenant(self, tenant_id: str) -> bool:
        """Verifica se é um tenant de teste autorizado"""
        
        if not tenant_id:
            return False
            
        # Verificar se começa com prefixo de teste
        if tenant_id.startswith(self.test_tenant_prefix):
            return True
            
        # Verificar lista específica
        return tenant_id in self.test_tenants
    
    def is_authorized_access(self, tenant_id: str = None, master_key: str = None, 
                           ip_address: str = None) -> Dict:
        """Verifica se o acesso é autorizado"""
        
        # Se modo privado está desativado, liberar tudo
        if not self.is_private_mode:
            return {
                'authorized': True,
                'reason': 'private_mode_disabled',
                'access_type': 'public'
            }
        
        # Verificar chave master (bypass total)
        if master_key and master_key == self.master_bypass_key:
            self.logger.info(f"🔓 Acesso liberado via chave master: {ip_address}")
            return {
                'authorized': True,
                'reason': 'master_key_provided',
                'access_type': 'master'
            }
        
        # Verificar IP permitido
        if self.allowed_ips and ip_address in self.allowed_ips:
            return {
                'authorized': True,
                'reason': 'ip_whitelisted',
                'access_type': 'whitelisted_ip'
            }
        
        # Verificar tenant de teste
        if tenant_id and self.is_test_tenant(tenant_id):
            return {
                'authorized': True,
                'reason': 'test_tenant',
                'access_type': 'test_tenant'
            }
        
        # Acesso negado
        return {
            'authorized': False,
            'reason': 'private_mode_active',
            'access_type': 'restricted'
        }
    
    def get_restriction_page(self) -> str:
        """Retorna página de restrição para usuários não autorizados"""
        
        return render_template_string("""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>JGNEXT - Sistema em Testes Privados</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
        }
        
        .container {
            text-align: center;
            max-width: 600px;
            padding: 40px;
            background: rgba(255, 255, 255, 0.1);
            border-radius: 20px;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.2);
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
        }
        
        .logo {
            font-size: 3em;
            margin-bottom: 20px;
            background: linear-gradient(45deg, #fff, #f0f0f0);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            font-weight: bold;
        }
        
        .icon {
            font-size: 4em;
            margin-bottom: 30px;
            animation: pulse 2s infinite;
        }
        
        @keyframes pulse {
            0% { transform: scale(1); }
            50% { transform: scale(1.1); }
            100% { transform: scale(1); }
        }
        
        h1 {
            font-size: 2.5em;
            margin-bottom: 20px;
            font-weight: 300;
        }
        
        .subtitle {
            font-size: 1.2em;
            margin-bottom: 30px;
            opacity: 0.9;
            line-height: 1.6;
        }
        
        .features {
            margin: 30px 0;
            text-align: left;
        }
        
        .feature {
            margin: 15px 0;
            padding: 15px;
            background: rgba(255, 255, 255, 0.1);
            border-radius: 10px;
            border-left: 4px solid #4CAF50;
        }
        
        .contact {
            margin-top: 40px;
            padding: 20px;
            background: rgba(255, 255, 255, 0.15);
            border-radius: 15px;
        }
        
        .contact h3 {
            margin-bottom: 15px;
            color: #FFD700;
        }
        
        .contact-info {
            font-size: 1.1em;
            margin: 10px 0;
        }
        
        .beta-badge {
            display: inline-block;
            background: linear-gradient(45deg, #FF6B6B, #4ECDC4);
            padding: 8px 20px;
            border-radius: 25px;
            font-weight: bold;
            margin: 20px 0;
            animation: glow 2s ease-in-out infinite alternate;
        }
        
        @keyframes glow {
            from { box-shadow: 0 0 20px rgba(255, 107, 107, 0.5); }
            to { box-shadow: 0 0 30px rgba(78, 205, 196, 0.8); }
        }
        
        .status {
            margin-top: 30px;
            font-size: 0.9em;
            opacity: 0.7;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="icon">🛡️</div>
        <div class="logo">JGNEXT</div>
        <h1>Sistema em Fase Privada</h1>
        <div class="subtitle">
            Nosso sistema está atualmente em <strong>testes privados</strong> com clientes selecionados.
            <br>O acesso público será liberado em breve!
        </div>
        
        <div class="beta-badge">BETA PRIVADO</div>
        
        <div class="features">
            <div class="feature">
                🤖 <strong>Agentes IA Avançados</strong> - Sistema inteligente de automação
            </div>
            <div class="feature">
                🌐 <strong>Integração Completa</strong> - APIs e webhooks profissionais
            </div>
            <div class="feature">
                📊 <strong>Analytics em Tempo Real</strong> - Monitoramento e insights
            </div>
            <div class="feature">
                🔒 <strong>Segurança Enterprise</strong> - Proteção multicamadas
            </div>
        </div>
        
        <div class="contact">
            <h3>📞 Interessado em participar dos testes?</h3>
            <div class="contact-info">
                📧 Email: <strong>contato@jgnext.com</strong>
            </div>
            <div class="contact-info">
                💬 WhatsApp: <strong>+55 (11) 99999-9999</strong>
            </div>
            <div class="contact-info">
                🌐 Site: <strong>www.jgnext.com</strong>
            </div>
        </div>
        
        <div class="status">
            Status: Modo Privado Ativo • {{ timestamp }}
        </div>
    </div>
</body>
</html>
        """, timestamp=datetime.utcnow().strftime('%d/%m/%Y %H:%M UTC'))

# Instância global
private_test_mode = PrivateTestMode()

def require_test_access(f):
    """Decorator para proteger rotas em modo de teste privado"""
    
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Obter informações da requisição
        tenant_id = request.args.get('tenant_id') or request.json.get('tenant_id') if request.is_json else None
        master_key = request.headers.get('X-JGNEXT-Master-Key') or request.args.get('master_key')
        ip_address = request.environ.get('HTTP_X_FORWARDED_FOR', request.environ.get('REMOTE_ADDR'))
        
        # Verificar autorização
        auth_result = private_test_mode.is_authorized_access(
            tenant_id=tenant_id,
            master_key=master_key, 
            ip_address=ip_address
        )
        
        if auth_result['authorized']:
            # Logar acesso autorizado
            private_test_mode.logger.info(
                f"✅ Acesso autorizado: {auth_result['access_type']} - "
                f"IP: {ip_address} - Tenant: {tenant_id}"
            )
            return f(*args, **kwargs)
        else:
            # Acesso negado - retornar página de restrição
            private_test_mode.logger.warning(
                f"🚫 Acesso negado: {auth_result['reason']} - "
                f"IP: {ip_address} - Tenant: {tenant_id}"
            )
            
            # Se for uma requisição AJAX/API, retornar JSON
            if request.is_json or 'application/json' in request.headers.get('Accept', ''):
                return jsonify({
                    'error': 'Acesso restrito - sistema em fase privada de testes',
                    'status': 'private_mode_active',
                    'contact': 'contato@jgnext.com'
                }), 403
            
            # Senão, retornar página HTML
            return private_test_mode.get_restriction_page(), 403
    
    return decorated_function

def api_require_test_access(f):
    """Decorator específico para APIs - retorna sempre JSON"""
    
    @wraps(f)
    def decorated_function(*args, **kwargs):
        tenant_id = request.args.get('tenant_id') or (request.json.get('tenant_id') if request.is_json else None)
        master_key = request.headers.get('X-JGNEXT-Master-Key') or request.args.get('master_key')
        ip_address = request.environ.get('HTTP_X_FORWARDED_FOR', request.environ.get('REMOTE_ADDR'))
        
        auth_result = private_test_mode.is_authorized_access(
            tenant_id=tenant_id,
            master_key=master_key,
            ip_address=ip_address
        )
        
        if auth_result['authorized']:
            return f(*args, **kwargs)
        else:
            return jsonify({
                'success': False,
                'error': 'Acesso restrito - sistema em fase privada de testes',
                'status': 'private_mode_active',
                'reason': auth_result['reason'],
                'contact': {
                    'email': 'contato@jgnext.com',
                    'whatsapp': '+55 (11) 99999-9999',
                    'website': 'www.jgnext.com'
                }
            }), 403
    
    return decorated_function

def check_tenant_access(tenant_id: str) -> bool:
    """Função utilitária para verificar acesso de tenant"""
    
    return private_test_mode.is_authorized_access(tenant_id=tenant_id)['authorized']

def bypass_private_mode(master_key: str) -> bool:
    """Função utilitária para bypass com chave master"""
    
    return private_test_mode.is_authorized_access(master_key=master_key)['authorized']
