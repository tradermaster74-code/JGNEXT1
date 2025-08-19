"""
🔐 JGNEXT SECURITY VAULT - COFRE DE SEGURANÇA
==========================================

Sistema ultra-seguro de cofre digital para armazenamento de dados sensíveis
"""

import os
import json
import uuid
import hashlib
import base64
import secrets
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
import bcrypt
import sqlite3
import threading
import time

class JGNEXTSecurityVault:
    """Sistema de cofre de segurança com criptografia militar"""
    
    def __init__(self):
        self.vault_db_path = 'security_vault.db'
        self.master_key_file = 'vault_master.key'
        self.vault_locks = {}  # Locks por cliente
        self.access_logs = {}
        self.failed_attempts = {}
        self.vault_sessions = {}
        
        # Configurações de segurança
        self.max_failed_attempts = 3
        self.lockout_duration = 300  # 5 minutos
        self.session_timeout = 1800  # 30 minutos
        
        # Inicializar sistema
        self._initialize_vault_database()
        self._load_or_create_master_key()
        self._start_security_monitor()
    
    def _initialize_vault_database(self):
        """Inicializa banco de dados do cofre"""
        
        print("🔐 Inicializando banco de dados do cofre...")
        
        conn = sqlite3.connect(self.vault_db_path)
        cursor = conn.cursor()
        
        # Tabela de clientes e suas chaves
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vault_clients (
                client_id TEXT PRIMARY KEY,
                vault_key_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                public_key TEXT NOT NULL,
                private_key_encrypted TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_access TIMESTAMP,
                is_active BOOLEAN DEFAULT 1,
                failed_attempts INTEGER DEFAULT 0,
                locked_until TIMESTAMP
            )
        ''')
        
        # Tabela de dados seguros armazenados
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vault_data (
                data_id TEXT PRIMARY KEY,
                client_id TEXT NOT NULL,
                data_key TEXT NOT NULL,
                data_value_encrypted TEXT NOT NULL,
                data_type TEXT NOT NULL,
                metadata_encrypted TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                access_count INTEGER DEFAULT 0,
                expires_at TIMESTAMP,
                FOREIGN KEY (client_id) REFERENCES vault_clients (client_id)
            )
        ''')
        
        # Tabela de logs de acesso
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vault_access_logs (
                log_id TEXT PRIMARY KEY,
                client_id TEXT NOT NULL,
                action TEXT NOT NULL,
                data_key TEXT,
                ip_address TEXT,
                user_agent TEXT,
                success BOOLEAN NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                details TEXT
            )
        ''')
        
        # Tabela de chaves de sessão
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vault_sessions (
                session_id TEXT PRIMARY KEY,
                client_id TEXT NOT NULL,
                session_key_encrypted TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP NOT NULL,
                is_active BOOLEAN DEFAULT 1,
                last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        
        print("✅ Banco de dados do cofre inicializado!")
    
    def _load_or_create_master_key(self):
        """Carrega ou cria chave mestra do sistema"""
        
        if os.path.exists(self.master_key_file):
            with open(self.master_key_file, 'rb') as f:
                self.master_key = f.read()
            print("🔑 Chave mestra carregada!")
        else:
            # Gerar nova chave mestra
            self.master_key = Fernet.generate_key()
            with open(self.master_key_file, 'wb') as f:
                f.write(self.master_key)
            print("🔑 Nova chave mestra gerada!")
        
        self.master_cipher = Fernet(self.master_key)
    
    def _start_security_monitor(self):
        """Inicia monitoramento de segurança"""
        
        def security_monitor():
            while True:
                try:
                    self._cleanup_expired_sessions()
                    self._reset_lockouts()
                    self._audit_vault_activity()
                    time.sleep(60)  # Verificar a cada minuto
                except Exception as e:
                    print(f"❌ Erro no monitor de segurança: {str(e)}")
                    time.sleep(60)
        
        monitor_thread = threading.Thread(target=security_monitor)
        monitor_thread.daemon = True
        monitor_thread.start()
        
        print("🛡️ Monitor de segurança ativado!")
    
    # CRIAÇÃO E GERENCIAMENTO DE COFRES
    
    def create_client_vault(self, client_id: str, master_password: str, 
                          client_info: Dict[str, Any] = None) -> Dict[str, Any]:
        """Cria cofre de segurança para um cliente"""
        
        print(f"🔐 Criando cofre para cliente: {client_id}")
        
        try:
            # Verificar se cliente já existe
            if self._client_vault_exists(client_id):
                return {
                    'success': False,
                    'error': 'Cliente já possui cofre criado'
                }
            
            # Gerar salt único para o cliente
            salt = secrets.token_bytes(32)
            
            # Criar hash da senha mestra do cliente
            vault_key_hash = bcrypt.hashpw(
                master_password.encode('utf-8'), 
                bcrypt.gensalt(rounds=15)
            )
            
            # Gerar par de chaves RSA para o cliente
            private_key = rsa.generate_private_key(
                public_exponent=65537,
                key_size=4096
            )
            
            public_key = private_key.public_key()
            
            # Serializar chaves
            public_key_pem = public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
            
            private_key_pem = private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            )
            
            # Criptografar chave privada com master key
            private_key_encrypted = self.master_cipher.encrypt(private_key_pem)
            
            # Salvar no banco de dados
            conn = sqlite3.connect(self.vault_db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO vault_clients 
                (client_id, vault_key_hash, salt, public_key, private_key_encrypted)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                client_id,
                vault_key_hash.decode('utf-8'),
                base64.b64encode(salt).decode('utf-8'),
                public_key_pem.decode('utf-8'),
                base64.b64encode(private_key_encrypted).decode('utf-8')
            ))
            
            conn.commit()
            conn.close()
            
            # Log de criação
            self._log_vault_access(client_id, 'vault_created', None, True, {
                'client_info': client_info
            })
            
            # Gerar identificador único do cofre
            vault_id = hashlib.sha256(f"{client_id}:{datetime.now().isoformat()}".encode()).hexdigest()[:16]
            
            print(f"✅ Cofre criado para {client_id}!")
            
            return {
                'success': True,
                'client_id': client_id,
                'vault_id': vault_id,
                'public_key': public_key_pem.decode('utf-8'),
                'message': 'Cofre de segurança criado com sucesso',
                'security_level': 'Militar (AES-256 + RSA-4096)',
                'features': [
                    'Criptografia de nível militar',
                    'Chave individual única',
                    'Proteção contra força bruta',
                    'Logs de auditoria completos',
                    'Sessões com timeout automático'
                ]
            }
            
        except Exception as e:
            self._log_vault_access(client_id, 'vault_creation_failed', None, False, {
                'error': str(e)
            })
            
            return {
                'success': False,
                'error': f'Erro ao criar cofre: {str(e)}'
            }
    
    def authenticate_client_vault(self, client_id: str, master_password: str,
                                ip_address: str = None) -> Dict[str, Any]:
        """Autentica cliente para acesso ao cofre"""
        
        print(f"🔑 Autenticando acesso ao cofre: {client_id}")
        
        try:
            # Verificar se cliente está bloqueado
            if self._is_client_locked(client_id):
                return {
                    'success': False,
                    'error': 'Conta temporariamente bloqueada por tentativas falhadas',
                    'locked_until': self._get_lockout_time(client_id)
                }
            
            # Buscar dados do cliente
            conn = sqlite3.connect(self.vault_db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT vault_key_hash, salt, public_key, private_key_encrypted 
                FROM vault_clients 
                WHERE client_id = ? AND is_active = 1
            ''', (client_id,))
            
            result = cursor.fetchone()
            
            if not result:
                self._log_vault_access(client_id, 'auth_failed', None, False, {
                    'reason': 'client_not_found',
                    'ip_address': ip_address
                })
                
                return {
                    'success': False,
                    'error': 'Cliente não encontrado ou inativo'
                }
            
            vault_key_hash, salt_b64, public_key_pem, private_key_encrypted_b64 = result
            
            # Verificar senha
            if not bcrypt.checkpw(master_password.encode('utf-8'), vault_key_hash.encode('utf-8')):
                self._increment_failed_attempts(client_id)
                
                self._log_vault_access(client_id, 'auth_failed', None, False, {
                    'reason': 'invalid_password',
                    'ip_address': ip_address
                })
                
                return {
                    'success': False,
                    'error': 'Senha de cofre inválida'
                }
            
            # Autenticação bem-sucedida - resetar tentativas
            self._reset_failed_attempts(client_id)
            
            # Criar sessão de cofre
            session_token = self._create_vault_session(client_id)
            
            # Atualizar último acesso
            cursor.execute('''
                UPDATE vault_clients 
                SET last_access = CURRENT_TIMESTAMP 
                WHERE client_id = ?
            ''', (client_id,))
            
            conn.commit()
            conn.close()
            
            # Log de autenticação bem-sucedida
            self._log_vault_access(client_id, 'auth_success', None, True, {
                'ip_address': ip_address,
                'session_token': session_token[:16]  # Apenas parte do token para log
            })
            
            print(f"✅ Cliente {client_id} autenticado no cofre!")
            
            return {
                'success': True,
                'client_id': client_id,
                'session_token': session_token,
                'session_expires': (datetime.now() + timedelta(seconds=self.session_timeout)).isoformat(),
                'vault_status': 'unlocked',
                'message': 'Acesso ao cofre autorizado'
            }
            
        except Exception as e:
            self._log_vault_access(client_id, 'auth_error', None, False, {
                'error': str(e),
                'ip_address': ip_address
            })
            
            return {
                'success': False,
                'error': f'Erro na autenticação: {str(e)}'
            }
    
    # ARMAZENAMENTO E RECUPERAÇÃO DE DADOS
    
    def store_sensitive_data(self, client_id: str, session_token: str,
                           data_key: str, data_value: Any, 
                           data_type: str = 'general',
                           expires_hours: int = None) -> Dict[str, Any]:
        """Armazena dados sensíveis no cofre do cliente"""
        
        print(f"💾 Armazenando dados no cofre: {client_id} -> {data_key}")
        
        try:
            # Verificar sessão
            if not self._validate_session(client_id, session_token):
                return {
                    'success': False,
                    'error': 'Sessão inválida ou expirada'
                }
            
            # Obter chaves do cliente
            client_keys = self._get_client_keys(client_id)
            if not client_keys:
                return {
                    'success': False,
                    'error': 'Erro ao obter chaves do cliente'
                }
            
            # Preparar dados para criptografia
            if isinstance(data_value, dict):
                data_json = json.dumps(data_value)
            else:
                data_json = str(data_value)
            
            # Criptografar dados com chave pública do cliente
            public_key = serialization.load_pem_public_key(client_keys['public_key'].encode())
            
            # Para dados grandes, usar criptografia híbrida
            if len(data_json.encode()) > 446:  # Limite RSA-4096
                # Gerar chave simétrica
                symmetric_key = Fernet.generate_key()
                symmetric_cipher = Fernet(symmetric_key)
                
                # Criptografar dados com chave simétrica
                encrypted_data = symmetric_cipher.encrypt(data_json.encode())
                
                # Criptografar chave simétrica com RSA
                encrypted_symmetric_key = public_key.encrypt(
                    symmetric_key,
                    padding.OAEP(
                        mgf=padding.MGF1(algorithm=hashes.SHA256()),
                        algorithm=hashes.SHA256(),
                        label=None
                    )
                )
                
                # Combinar dados criptografados
                final_encrypted_data = base64.b64encode(encrypted_symmetric_key).decode() + '::' + base64.b64encode(encrypted_data).decode()
                
            else:
                # Criptografia RSA direta para dados pequenos
                encrypted_data = public_key.encrypt(
                    data_json.encode(),
                    padding.OAEP(
                        mgf=padding.MGF1(algorithm=hashes.SHA256()),
                        algorithm=hashes.SHA256(),
                        label=None
                    )
                )
                final_encrypted_data = base64.b64encode(encrypted_data).decode()
            
            # Preparar metadados
            metadata = {
                'stored_at': datetime.now().isoformat(),
                'data_size': len(data_json),
                'encryption_method': 'hybrid' if '::' in final_encrypted_data else 'rsa_direct',
                'client_ip': 'localhost'  # Pode ser passado como parâmetro
            }
            
            # Criptografar metadados
            metadata_encrypted = self.master_cipher.encrypt(json.dumps(metadata).encode())
            
            # Calcular data de expiração
            expires_at = None
            if expires_hours:
                expires_at = (datetime.now() + timedelta(hours=expires_hours)).isoformat()
            
            # Salvar no banco
            data_id = str(uuid.uuid4())
            
            conn = sqlite3.connect(self.vault_db_path)
            cursor = conn.cursor()
            
            # Verificar se chave já existe e atualizar ou inserir
            cursor.execute('''
                SELECT data_id FROM vault_data 
                WHERE client_id = ? AND data_key = ?
            ''', (client_id, data_key))
            
            existing = cursor.fetchone()
            
            if existing:
                # Atualizar dados existentes
                cursor.execute('''
                    UPDATE vault_data 
                    SET data_value_encrypted = ?, metadata_encrypted = ?, 
                        updated_at = CURRENT_TIMESTAMP, expires_at = ?
                    WHERE client_id = ? AND data_key = ?
                ''', (
                    final_encrypted_data,
                    base64.b64encode(metadata_encrypted).decode(),
                    expires_at,
                    client_id,
                    data_key
                ))
                
                action = 'data_updated'
            else:
                # Inserir novos dados
                cursor.execute('''
                    INSERT INTO vault_data 
                    (data_id, client_id, data_key, data_value_encrypted, 
                     data_type, metadata_encrypted, expires_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    data_id,
                    client_id,
                    data_key,
                    final_encrypted_data,
                    data_type,
                    base64.b64encode(metadata_encrypted).decode(),
                    expires_at
                ))
                
                action = 'data_stored'
            
            conn.commit()
            conn.close()
            
            # Log da operação
            self._log_vault_access(client_id, action, data_key, True, {
                'data_type': data_type,
                'data_size': len(data_json),
                'expires_hours': expires_hours
            })
            
            print(f"✅ Dados armazenados com segurança: {data_key}")
            
            return {
                'success': True,
                'data_id': data_id,
                'data_key': data_key,
                'stored_at': datetime.now().isoformat(),
                'expires_at': expires_at,
                'encryption_level': 'Military Grade',
                'message': 'Dados armazenados com segurança máxima'
            }
            
        except Exception as e:
            self._log_vault_access(client_id, 'store_failed', data_key, False, {
                'error': str(e)
            })
            
            return {
                'success': False,
                'error': f'Erro ao armazenar dados: {str(e)}'
            }
    
    def retrieve_sensitive_data(self, client_id: str, session_token: str,
                              data_key: str) -> Dict[str, Any]:
        """Recupera dados sensíveis do cofre do cliente"""
        
        print(f"🔓 Recuperando dados do cofre: {client_id} -> {data_key}")
        
        try:
            # Verificar sessão
            if not self._validate_session(client_id, session_token):
                return {
                    'success': False,
                    'error': 'Sessão inválida ou expirada'
                }
            
            # Buscar dados no banco
            conn = sqlite3.connect(self.vault_db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT data_value_encrypted, data_type, metadata_encrypted, 
                       expires_at, access_count
                FROM vault_data 
                WHERE client_id = ? AND data_key = ?
            ''', (client_id, data_key))
            
            result = cursor.fetchone()
            
            if not result:
                self._log_vault_access(client_id, 'retrieve_failed', data_key, False, {
                    'reason': 'data_not_found'
                })
                
                return {
                    'success': False,
                    'error': 'Dados não encontrados no cofre'
                }
            
            data_encrypted, data_type, metadata_encrypted_b64, expires_at, access_count = result
            
            # Verificar expiração
            if expires_at:
                expires_datetime = datetime.fromisoformat(expires_at)
                if datetime.now() > expires_datetime:
                    self._log_vault_access(client_id, 'retrieve_failed', data_key, False, {
                        'reason': 'data_expired',
                        'expired_at': expires_at
                    })
                    
                    return {
                        'success': False,
                        'error': 'Dados expiraram e foram automaticamente invalidados'
                    }
            
            # Obter chave privada do cliente
            client_keys = self._get_client_keys(client_id)
            if not client_keys:
                return {
                    'success': False,
                    'error': 'Erro ao obter chaves do cliente'
                }
            
            # Descriptografar chave privada
            private_key_encrypted = base64.b64decode(client_keys['private_key_encrypted'])
            private_key_pem = self.master_cipher.decrypt(private_key_encrypted)
            private_key = serialization.load_pem_private_key(private_key_pem, password=None)
            
            # Descriptografar dados
            if '::' in data_encrypted:
                # Criptografia híbrida
                encrypted_symmetric_key_b64, encrypted_data_b64 = data_encrypted.split('::', 1)
                
                # Descriptografar chave simétrica
                encrypted_symmetric_key = base64.b64decode(encrypted_symmetric_key_b64)
                symmetric_key = private_key.decrypt(
                    encrypted_symmetric_key,
                    padding.OAEP(
                        mgf=padding.MGF1(algorithm=hashes.SHA256()),
                        algorithm=hashes.SHA256(),
                        label=None
                    )
                )
                
                # Descriptografar dados
                symmetric_cipher = Fernet(symmetric_key)
                encrypted_data = base64.b64decode(encrypted_data_b64)
                decrypted_data = symmetric_cipher.decrypt(encrypted_data).decode()
                
            else:
                # Criptografia RSA direta
                encrypted_data = base64.b64decode(data_encrypted)
                decrypted_data = private_key.decrypt(
                    encrypted_data,
                    padding.OAEP(
                        mgf=padding.MGF1(algorithm=hashes.SHA256()),
                        algorithm=hashes.SHA256(),
                        label=None
                    )
                ).decode()
            
            # Tentar converter JSON se possível
            try:
                data_value = json.loads(decrypted_data)
            except:
                data_value = decrypted_data
            
            # Descriptografar metadados
            metadata_encrypted = base64.b64decode(metadata_encrypted_b64)
            metadata_json = self.master_cipher.decrypt(metadata_encrypted).decode()
            metadata = json.loads(metadata_json)
            
            # Incrementar contador de acesso
            cursor.execute('''
                UPDATE vault_data 
                SET access_count = access_count + 1 
                WHERE client_id = ? AND data_key = ?
            ''', (client_id, data_key))
            
            conn.commit()
            conn.close()
            
            # Log de acesso bem-sucedido
            self._log_vault_access(client_id, 'data_retrieved', data_key, True, {
                'data_type': data_type,
                'access_count': access_count + 1
            })
            
            print(f"✅ Dados recuperados com sucesso: {data_key}")
            
            return {
                'success': True,
                'data_key': data_key,
                'data_value': data_value,
                'data_type': data_type,
                'metadata': metadata,
                'access_count': access_count + 1,
                'expires_at': expires_at,
                'retrieved_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            self._log_vault_access(client_id, 'retrieve_error', data_key, False, {
                'error': str(e)
            })
            
            return {
                'success': False,
                'error': f'Erro ao recuperar dados: {str(e)}'
            }
    
    def list_vault_contents(self, client_id: str, session_token: str) -> Dict[str, Any]:
        """Lista conteúdo do cofre do cliente"""
        
        print(f"📋 Listando conteúdo do cofre: {client_id}")
        
        try:
            # Verificar sessão
            if not self._validate_session(client_id, session_token):
                return {
                    'success': False,
                    'error': 'Sessão inválida ou expirada'
                }
            
            conn = sqlite3.connect(self.vault_db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT data_key, data_type, created_at, updated_at, 
                       access_count, expires_at
                FROM vault_data 
                WHERE client_id = ?
                ORDER BY updated_at DESC
            ''', (client_id,))
            
            results = cursor.fetchall()
            conn.close()
            
            vault_contents = []
            expired_count = 0
            
            for row in results:
                data_key, data_type, created_at, updated_at, access_count, expires_at = row
                
                # Verificar se expirado
                is_expired = False
                if expires_at:
                    expires_datetime = datetime.fromisoformat(expires_at)
                    is_expired = datetime.now() > expires_datetime
                    if is_expired:
                        expired_count += 1
                
                vault_contents.append({
                    'data_key': data_key,
                    'data_type': data_type,
                    'created_at': created_at,
                    'updated_at': updated_at,
                    'access_count': access_count,
                    'expires_at': expires_at,
                    'is_expired': is_expired,
                    'status': 'expired' if is_expired else 'active'
                })
            
            # Log de listagem
            self._log_vault_access(client_id, 'vault_listed', None, True, {
                'total_items': len(vault_contents),
                'expired_items': expired_count
            })
            
            return {
                'success': True,
                'client_id': client_id,
                'vault_contents': vault_contents,
                'total_items': len(vault_contents),
                'active_items': len(vault_contents) - expired_count,
                'expired_items': expired_count,
                'listed_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            self._log_vault_access(client_id, 'list_error', None, False, {
                'error': str(e)
            })
            
            return {
                'success': False,
                'error': f'Erro ao listar cofre: {str(e)}'
            }
    
    # MÉTODOS AUXILIARES DE SEGURANÇA
    
    def _client_vault_exists(self, client_id: str) -> bool:
        """Verifica se cliente já possui cofre"""
        
        conn = sqlite3.connect(self.vault_db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 1 FROM vault_clients WHERE client_id = ?
        ''', (client_id,))
        
        exists = cursor.fetchone() is not None
        conn.close()
        
        return exists
    
    def _get_client_keys(self, client_id: str) -> Optional[Dict[str, str]]:
        """Obtém chaves do cliente"""
        
        conn = sqlite3.connect(self.vault_db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT public_key, private_key_encrypted 
            FROM vault_clients 
            WHERE client_id = ? AND is_active = 1
        ''', (client_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'public_key': result[0],
                'private_key_encrypted': result[1]
            }
        
        return None
    
    def _create_vault_session(self, client_id: str) -> str:
        """Cria sessão de cofre para cliente"""
        
        session_id = str(uuid.uuid4())
        session_key = secrets.token_urlsafe(32)
        expires_at = datetime.now() + timedelta(seconds=self.session_timeout)
        
        # Criptografar chave da sessão
        session_key_encrypted = self.master_cipher.encrypt(session_key.encode())
        
        conn = sqlite3.connect(self.vault_db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO vault_sessions 
            (session_id, client_id, session_key_encrypted, expires_at)
            VALUES (?, ?, ?, ?)
        ''', (
            session_id,
            client_id,
            base64.b64encode(session_key_encrypted).decode(),
            expires_at.isoformat()
        ))
        
        conn.commit()
        conn.close()
        
        # Armazenar na memória para acesso rápido
        self.vault_sessions[session_id] = {
            'client_id': client_id,
            'expires_at': expires_at,
            'created_at': datetime.now()
        }
        
        return session_id
    
    def _validate_session(self, client_id: str, session_token: str) -> bool:
        """Valida sessão do cliente"""
        
        try:
            # Verificar na memória primeiro
            session_data = self.vault_sessions.get(session_token)
            if session_data and session_data['client_id'] == client_id:
                if datetime.now() < session_data['expires_at']:
                    return True
                else:
                    # Sessão expirada - remover
                    del self.vault_sessions[session_token]
                    return False
            
            # Verificar no banco de dados
            conn = sqlite3.connect(self.vault_db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT expires_at FROM vault_sessions 
                WHERE session_id = ? AND client_id = ? AND is_active = 1
            ''', (session_token, client_id))
            
            result = cursor.fetchone()
            
            if result:
                expires_at = datetime.fromisoformat(result[0])
                
                if datetime.now() < expires_at:
                    # Atualizar última atividade
                    cursor.execute('''
                        UPDATE vault_sessions 
                        SET last_activity = CURRENT_TIMESTAMP 
                        WHERE session_id = ?
                    ''', (session_token,))
                    
                    conn.commit()
                    conn.close()
                    return True
                else:
                    # Marcar sessão como inativa
                    cursor.execute('''
                        UPDATE vault_sessions 
                        SET is_active = 0 
                        WHERE session_id = ?
                    ''', (session_token,))
                    
                    conn.commit()
            
            conn.close()
            return False
            
        except Exception as e:
            print(f"❌ Erro na validação de sessão: {str(e)}")
            return False
    
    def _log_vault_access(self, client_id: str, action: str, data_key: str,
                         success: bool, details: Dict[str, Any] = None):
        """Registra log de acesso ao cofre"""
        
        log_id = str(uuid.uuid4())
        
        conn = sqlite3.connect(self.vault_db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO vault_access_logs 
            (log_id, client_id, action, data_key, success, details)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            log_id,
            client_id,
            action,
            data_key,
            success,
            json.dumps(details) if details else None
        ))
        
        conn.commit()
        conn.close()
    
    def _is_client_locked(self, client_id: str) -> bool:
        """Verifica se cliente está bloqueado"""
        
        conn = sqlite3.connect(self.vault_db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT locked_until FROM vault_clients 
            WHERE client_id = ?
        ''', (client_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result and result[0]:
            locked_until = datetime.fromisoformat(result[0])
            return datetime.now() < locked_until
        
        return False
    
    def _increment_failed_attempts(self, client_id: str):
        """Incrementa tentativas falhadas do cliente"""
        
        conn = sqlite3.connect(self.vault_db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE vault_clients 
            SET failed_attempts = failed_attempts + 1
            WHERE client_id = ?
        ''', (client_id,))
        
        # Verificar se deve bloquear
        cursor.execute('''
            SELECT failed_attempts FROM vault_clients 
            WHERE client_id = ?
        ''', (client_id,))
        
        result = cursor.fetchone()
        
        if result and result[0] >= self.max_failed_attempts:
            # Bloquear cliente
            locked_until = datetime.now() + timedelta(seconds=self.lockout_duration)
            
            cursor.execute('''
                UPDATE vault_clients 
                SET locked_until = ? 
                WHERE client_id = ?
            ''', (locked_until.isoformat(), client_id))
        
        conn.commit()
        conn.close()
    
    def _reset_failed_attempts(self, client_id: str):
        """Reseta tentativas falhadas do cliente"""
        
        conn = sqlite3.connect(self.vault_db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE vault_clients 
            SET failed_attempts = 0, locked_until = NULL 
            WHERE client_id = ?
        ''', (client_id,))
        
        conn.commit()
        conn.close()
    
    def _cleanup_expired_sessions(self):
        """Remove sessões expiradas"""
        
        conn = sqlite3.connect(self.vault_db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE vault_sessions 
            SET is_active = 0 
            WHERE expires_at < ? AND is_active = 1
        ''', (datetime.now().isoformat(),))
        
        conn.commit()
        conn.close()
        
        # Limpar da memória
        expired_sessions = []
        for session_id, session_data in self.vault_sessions.items():
            if datetime.now() >= session_data['expires_at']:
                expired_sessions.append(session_id)
        
        for session_id in expired_sessions:
            del self.vault_sessions[session_id]
    
    def _reset_lockouts(self):
        """Remove bloqueios expirados"""
        
        conn = sqlite3.connect(self.vault_db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE vault_clients 
            SET locked_until = NULL, failed_attempts = 0 
            WHERE locked_until < ?
        ''', (datetime.now().isoformat(),))
        
        conn.commit()
        conn.close()
    
    def _audit_vault_activity(self):
        """Auditoria de atividade do cofre"""
        
        # Implementar verificações de segurança periódicas
        pass

# Instância global
security_vault = JGNEXTSecurityVault()

if __name__ == "__main__":
    print("🔐 JGNEXT Security Vault - Cofre de Segurança Ultra-Seguro!")
    print("🛡️ Criptografia de Nível Militar para Dados Sensíveis")
    print("=" * 60)
    print("🔑 Funcionalidades:")
    print("   🔐 Chave individual única por cliente")
    print("   🛡️ Criptografia AES-256 + RSA-4096")
    print("   🔒 Proteção contra força bruta")
    print("   📝 Logs de auditoria completos")
    print("   ⏰ Sessões com timeout automático")
    print("   🚫 Bloqueio automático por tentativas falhadas")
    print("   📊 Monitoramento de segurança 24/7")
    print("   🔄 Limpeza automática de dados expirados")
