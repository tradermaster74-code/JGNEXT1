"""
🔐 API COFRE DE SEGURANÇA - ENDPOINTS REST
======================================

APIs para gerenciamento do cofre de segurança dos clientes
"""

from flask import Blueprint, request, jsonify
from services.security_vault import security_vault
import json
from datetime import datetime

# Blueprint para cofre de segurança
security_vault_bp = Blueprint('security_vault', __name__, url_prefix='/api/security-vault')

# ENDPOINT - CRIAÇÃO DE COFRE

@security_vault_bp.route('/create', methods=['POST'])
def create_vault():
    """Cria cofre de segurança para um cliente"""
    
    try:
        data = request.get_json()
        
        client_id = data.get('client_id')
        master_password = data.get('master_password')
        client_info = data.get('client_info', {})
        
        if not client_id or not master_password:
            return jsonify({
                'success': False,
                'error': 'client_id e master_password são obrigatórios'
            }), 400
        
        # Validar força da senha
        if len(master_password) < 12:
            return jsonify({
                'success': False,
                'error': 'Senha deve ter pelo menos 12 caracteres'
            }), 400
        
        result = security_vault.create_client_vault(client_id, master_password, client_info)
        
        if result.get('success'):
            return jsonify(result), 201
        else:
            return jsonify(result), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ENDPOINT - AUTENTICAÇÃO NO COFRE

@security_vault_bp.route('/authenticate', methods=['POST'])
def authenticate_vault():
    """Autentica cliente para acesso ao cofre"""
    
    try:
        data = request.get_json()
        
        client_id = data.get('client_id')
        master_password = data.get('master_password')
        ip_address = request.remote_addr
        
        if not client_id or not master_password:
            return jsonify({
                'success': False,
                'error': 'client_id e master_password são obrigatórios'
            }), 400
        
        result = security_vault.authenticate_client_vault(client_id, master_password, ip_address)
        
        if result.get('success'):
            return jsonify(result)
        else:
            return jsonify(result), 401
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ENDPOINT - ARMAZENAR DADOS SENSÍVEIS

@security_vault_bp.route('/store', methods=['POST'])
def store_data():
    """Armazena dados sensíveis no cofre"""
    
    try:
        data = request.get_json()
        
        client_id = data.get('client_id')
        session_token = data.get('session_token')
        data_key = data.get('data_key')
        data_value = data.get('data_value')
        data_type = data.get('data_type', 'general')
        expires_hours = data.get('expires_hours')
        
        if not all([client_id, session_token, data_key, data_value]):
            return jsonify({
                'success': False,
                'error': 'client_id, session_token, data_key e data_value são obrigatórios'
            }), 400
        
        result = security_vault.store_sensitive_data(
            client_id, session_token, data_key, data_value, data_type, expires_hours
        )
        
        if result.get('success'):
            return jsonify(result), 201
        else:
            return jsonify(result), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ENDPOINT - RECUPERAR DADOS SENSÍVEIS

@security_vault_bp.route('/retrieve', methods=['POST'])
def retrieve_data():
    """Recupera dados sensíveis do cofre"""
    
    try:
        data = request.get_json()
        
        client_id = data.get('client_id')
        session_token = data.get('session_token')
        data_key = data.get('data_key')
        
        if not all([client_id, session_token, data_key]):
            return jsonify({
                'success': False,
                'error': 'client_id, session_token e data_key são obrigatórios'
            }), 400
        
        result = security_vault.retrieve_sensitive_data(client_id, session_token, data_key)
        
        if result.get('success'):
            return jsonify(result)
        else:
            return jsonify(result), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ENDPOINT - LISTAR CONTEÚDO DO COFRE

@security_vault_bp.route('/list', methods=['POST'])
def list_vault_contents():
    """Lista conteúdo do cofre do cliente"""
    
    try:
        data = request.get_json()
        
        client_id = data.get('client_id')
        session_token = data.get('session_token')
        
        if not client_id or not session_token:
            return jsonify({
                'success': False,
                'error': 'client_id e session_token são obrigatórios'
            }), 400
        
        result = security_vault.list_vault_contents(client_id, session_token)
        
        if result.get('success'):
            return jsonify(result)
        else:
            return jsonify(result), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ENDPOINT - REMOVER DADOS DO COFRE

@security_vault_bp.route('/delete', methods=['DELETE'])
def delete_data():
    """Remove dados do cofre"""
    
    try:
        data = request.get_json()
        
        client_id = data.get('client_id')
        session_token = data.get('session_token')
        data_key = data.get('data_key')
        
        if not all([client_id, session_token, data_key]):
            return jsonify({
                'success': False,
                'error': 'client_id, session_token e data_key são obrigatórios'
            }), 400
        
        # Implementar remoção de dados
        # Por segurança, vamos apenas marcar como removido e não deletar fisicamente
        result = security_vault.delete_sensitive_data(client_id, session_token, data_key)
        
        if result.get('success'):
            return jsonify(result)
        else:
            return jsonify(result), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ENDPOINT - VALIDAR SESSÃO

@security_vault_bp.route('/validate-session', methods=['POST'])
def validate_session():
    """Valida se sessão do cofre ainda está ativa"""
    
    try:
        data = request.get_json()
        
        client_id = data.get('client_id')
        session_token = data.get('session_token')
        
        if not client_id or not session_token:
            return jsonify({
                'success': False,
                'error': 'client_id e session_token são obrigatórios'
            }), 400
        
        is_valid = security_vault._validate_session(client_id, session_token)
        
        return jsonify({
            'success': True,
            'session_valid': is_valid,
            'client_id': client_id,
            'checked_at': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ENDPOINT - LOGOUT/INVALIDAR SESSÃO

@security_vault_bp.route('/logout', methods=['POST'])
def logout_vault():
    """Invalida sessão do cofre"""
    
    try:
        data = request.get_json()
        
        client_id = data.get('client_id')
        session_token = data.get('session_token')
        
        if not client_id or not session_token:
            return jsonify({
                'success': False,
                'error': 'client_id e session_token são obrigatórios'
            }), 400
        
        # Invalidar sessão no banco
        import sqlite3
        conn = sqlite3.connect(security_vault.vault_db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE vault_sessions 
            SET is_active = 0 
            WHERE session_id = ? AND client_id = ?
        ''', (session_token, client_id))
        
        conn.commit()
        conn.close()
        
        # Remover da memória
        if session_token in security_vault.vault_sessions:
            del security_vault.vault_sessions[session_token]
        
        # Log de logout
        security_vault._log_vault_access(client_id, 'logout', None, True, {
            'session_token': session_token[:16],
            'ip_address': request.remote_addr
        })
        
        return jsonify({
            'success': True,
            'message': 'Sessão do cofre invalidada com sucesso',
            'client_id': client_id,
            'logout_at': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ENDPOINT - ESTATÍSTICAS DO COFRE

@security_vault_bp.route('/stats/<client_id>', methods=['GET'])
def get_vault_stats(client_id):
    """Retorna estatísticas do cofre do cliente"""
    
    try:
        # Verificar autenticação via header
        session_token = request.headers.get('X-Vault-Session')
        
        if not session_token:
            return jsonify({
                'success': False,
                'error': 'Token de sessão necessário no header X-Vault-Session'
            }), 401
        
        if not security_vault._validate_session(client_id, session_token):
            return jsonify({
                'success': False,
                'error': 'Sessão inválida ou expirada'
            }), 401
        
        # Buscar estatísticas
        import sqlite3
        conn = sqlite3.connect(security_vault.vault_db_path)
        cursor = conn.cursor()
        
        # Estatísticas dos dados
        cursor.execute('''
            SELECT 
                COUNT(*) as total_items,
                COUNT(CASE WHEN expires_at IS NULL OR expires_at > ? THEN 1 END) as active_items,
                COUNT(CASE WHEN expires_at IS NOT NULL AND expires_at <= ? THEN 1 END) as expired_items,
                SUM(access_count) as total_accesses,
                MAX(updated_at) as last_update
            FROM vault_data 
            WHERE client_id = ?
        ''', (datetime.now().isoformat(), datetime.now().isoformat(), client_id))
        
        data_stats = cursor.fetchone()
        
        # Estatísticas de acesso
        cursor.execute('''
            SELECT 
                COUNT(*) as total_logs,
                COUNT(CASE WHEN success = 1 THEN 1 END) as successful_actions,
                COUNT(CASE WHEN success = 0 THEN 1 END) as failed_actions,
                MAX(timestamp) as last_activity
            FROM vault_access_logs 
            WHERE client_id = ?
        ''', (client_id,))
        
        access_stats = cursor.fetchone()
        
        # Informações do cliente
        cursor.execute('''
            SELECT created_at, last_access, failed_attempts 
            FROM vault_clients 
            WHERE client_id = ?
        ''', (client_id,))
        
        client_info = cursor.fetchone()
        
        conn.close()
        
        stats = {
            'client_id': client_id,
            'vault_data': {
                'total_items': data_stats[0] or 0,
                'active_items': data_stats[1] or 0,
                'expired_items': data_stats[2] or 0,
                'total_accesses': data_stats[3] or 0,
                'last_update': data_stats[4]
            },
            'access_logs': {
                'total_logs': access_stats[0] or 0,
                'successful_actions': access_stats[1] or 0,
                'failed_actions': access_stats[2] or 0,
                'last_activity': access_stats[3]
            },
            'client_info': {
                'vault_created': client_info[0] if client_info else None,
                'last_access': client_info[1] if client_info else None,
                'failed_attempts': client_info[2] if client_info else 0
            },
            'security_level': 'Military Grade (AES-256 + RSA-4096)',
            'generated_at': datetime.now().isoformat()
        }
        
        return jsonify({
            'success': True,
            'stats': stats
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ENDPOINT - EXPORTAR LOGS DE AUDITORIA

@security_vault_bp.route('/audit-logs/<client_id>', methods=['GET'])
def get_audit_logs(client_id):
    """Retorna logs de auditoria do cofre do cliente"""
    
    try:
        # Verificar autenticação
        session_token = request.headers.get('X-Vault-Session')
        
        if not session_token:
            return jsonify({
                'success': False,
                'error': 'Token de sessão necessário no header X-Vault-Session'
            }), 401
        
        if not security_vault._validate_session(client_id, session_token):
            return jsonify({
                'success': False,
                'error': 'Sessão inválida ou expirada'
            }), 401
        
        # Parâmetros de filtro
        limit = request.args.get('limit', 100, type=int)
        action_filter = request.args.get('action')
        success_filter = request.args.get('success')
        
        # Buscar logs
        import sqlite3
        conn = sqlite3.connect(security_vault.vault_db_path)
        cursor = conn.cursor()
        
        query = '''
            SELECT log_id, action, data_key, ip_address, success, timestamp, details
            FROM vault_access_logs 
            WHERE client_id = ?
        '''
        params = [client_id]
        
        if action_filter:
            query += ' AND action = ?'
            params.append(action_filter)
        
        if success_filter is not None:
            query += ' AND success = ?'
            params.append(1 if success_filter.lower() == 'true' else 0)
        
        query += ' ORDER BY timestamp DESC LIMIT ?'
        params.append(limit)
        
        cursor.execute(query, params)
        results = cursor.fetchall()
        conn.close()
        
        logs = []
        for row in results:
            log_entry = {
                'log_id': row[0],
                'action': row[1],
                'data_key': row[2],
                'ip_address': row[3],
                'success': bool(row[4]),
                'timestamp': row[5],
                'details': json.loads(row[6]) if row[6] else None
            }
            logs.append(log_entry)
        
        return jsonify({
            'success': True,
            'client_id': client_id,
            'audit_logs': logs,
            'total_logs': len(logs),
            'filters_applied': {
                'limit': limit,
                'action': action_filter,
                'success': success_filter
            },
            'exported_at': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ENDPOINT - TEMPLATES DE DADOS COMUNS

@security_vault_bp.route('/templates', methods=['GET'])
def get_data_templates():
    """Retorna templates para tipos comuns de dados sensíveis"""
    
    templates = {
        'api_credentials': {
            'description': 'Credenciais de API',
            'fields': {
                'api_key': 'string',
                'secret_key': 'string',
                'base_url': 'string',
                'provider': 'string'
            },
            'data_type': 'api_credentials'
        },
        'database_connection': {
            'description': 'Conexão com banco de dados',
            'fields': {
                'host': 'string',
                'port': 'number',
                'database': 'string',
                'username': 'string',
                'password': 'string',
                'connection_string': 'string'
            },
            'data_type': 'database_connection'
        },
        'payment_gateway': {
            'description': 'Gateway de pagamento',
            'fields': {
                'merchant_id': 'string',
                'api_key': 'string',
                'secret_key': 'string',
                'webhook_secret': 'string',
                'environment': 'string'
            },
            'data_type': 'payment_gateway'
        },
        'oauth_tokens': {
            'description': 'Tokens OAuth',
            'fields': {
                'access_token': 'string',
                'refresh_token': 'string',
                'expires_at': 'datetime',
                'scope': 'string',
                'token_type': 'string'
            },
            'data_type': 'oauth_tokens'
        },
        'server_credentials': {
            'description': 'Credenciais de servidor',
            'fields': {
                'hostname': 'string',
                'username': 'string',
                'password': 'string',
                'private_key': 'string',
                'port': 'number'
            },
            'data_type': 'server_credentials'
        },
        'encryption_keys': {
            'description': 'Chaves de criptografia',
            'fields': {
                'key_id': 'string',
                'algorithm': 'string',
                'key_value': 'string',
                'iv': 'string',
                'purpose': 'string'
            },
            'data_type': 'encryption_keys'
        }
    }
    
    return jsonify({
        'success': True,
        'templates': templates,
        'total_templates': len(templates),
        'usage_note': 'Use estes templates como guia para estruturar seus dados sensíveis'
    })

if __name__ == "__main__":
    print("🔐 JGNEXT Security Vault API - Endpoints Configurados!")
    print("🛡️ Cofre de Segurança para Dados Sensíveis")
    print("=" * 50)
    print("📊 Endpoints Disponíveis:")
    print("   🔐 POST /api/security-vault/create - Criar cofre")
    print("   🔑 POST /api/security-vault/authenticate - Autenticar cofre")
    print("   💾 POST /api/security-vault/store - Armazenar dados")
    print("   🔓 POST /api/security-vault/retrieve - Recuperar dados")
    print("   📋 POST /api/security-vault/list - Listar conteúdo")
    print("   🗑️ DELETE /api/security-vault/delete - Remover dados")
    print("   ✅ POST /api/security-vault/validate-session - Validar sessão")
    print("   🚪 POST /api/security-vault/logout - Logout")
    print("   📊 GET /api/security-vault/stats/<client_id> - Estatísticas")
    print("   📝 GET /api/security-vault/audit-logs/<client_id> - Logs auditoria")
    print("   📄 GET /api/security-vault/templates - Templates de dados")
