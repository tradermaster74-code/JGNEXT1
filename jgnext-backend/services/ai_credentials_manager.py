"""
🔐 JGNEXT AI CREDENTIALS MANAGER
===============================

Gerenciador seguro de credenciais para compra automática de créditos IA
"""

import os
import json
import uuid
import hashlib
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional

# Import relativo dentro do diretório services
try:
    from .security_vault import JGNEXTSecurityVault
except ImportError:
    # Fallback para import absoluto
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    from security_vault import JGNEXTSecurityVault

class AICredentialsManager:
    """Gerenciador de credenciais para compra automática de créditos IA"""
    
    def __init__(self):
        self.vault = JGNEXTSecurityVault()
        self.system_client_id = "JGNEXT_AI_SYSTEM"
        self.master_password = "JGNEXT_AI_MASTER_2025!"
        
        # Inicializar cofre do sistema se não existir
        self._initialize_system_vault()
        
        # Credenciais fornecidas pelo usuário
        self.ai_credentials = {
            'openai_claude_account': {
                'email': 'tradermaster74@gmail.com',
                'password': 'Lolipe00*',
                'provider': 'shared_account',
                'services': ['openai', 'claude'],
                'purpose': 'automatic_credit_purchase'
            }
        }
        
        # Armazenar credenciais no cofre
        self._store_ai_credentials()
    
    def _initialize_system_vault(self):
        """Inicializa cofre do sistema para credenciais IA"""
        
        print("🔐 Inicializando cofre de credenciais IA...")
        
        try:
            # Criar cofre do sistema
            result = self.vault.create_client_vault(
                client_id=self.system_client_id,
                master_password=self.master_password,
                client_info={
                    'type': 'system_ai_credentials',
                    'purpose': 'automatic_credit_management',
                    'created_at': datetime.now().isoformat()
                }
            )
            
            if result['success'] or 'já possui cofre' in str(result.get('error', '')):
                print("✅ Cofre de credenciais IA inicializado!")
                return True
            else:
                print(f"❌ Erro ao criar cofre: {result.get('error')}")
                return False
                
        except Exception as e:
            print(f"❌ Erro na inicialização do cofre: {str(e)}")
            return False
    
    def _store_ai_credentials(self):
        """Armazena credenciais IA no cofre seguro"""
        
        print("💾 Armazenando credenciais IA no cofre...")
        
        try:
            # Autenticar no cofre
            auth_result = self.vault.authenticate_client(
                client_id=self.system_client_id,
                master_password=self.master_password
            )
            
            if not auth_result['success']:
                print(f"❌ Erro na autenticação: {auth_result.get('error')}")
                return False
            
            session_token = auth_result['session_token']
            
            # Armazenar cada credencial
            for cred_name, cred_data in self.ai_credentials.items():
                result = self.vault.store_sensitive_data(
                    client_id=self.system_client_id,
                    session_token=session_token,
                    data_key=f"ai_credentials_{cred_name}",
                    data_value=cred_data,
                    data_type='ai_credentials'
                )
                
                if result['success']:
                    print(f"✅ Credencial {cred_name} armazenada com segurança!")
                else:
                    print(f"❌ Erro ao armazenar {cred_name}: {result.get('error')}")
            
            # Armazenar configurações adicionais
            ai_config = {
                'auto_purchase_enabled': True,
                'credit_thresholds': {
                    'openai': 1000,  # Comprar quando < 1000 créditos
                    'claude': 1000,
                    'groq': 500,
                    'together': 500
                },
                'purchase_amounts': {
                    'openai': 5000,  # Comprar 5000 créditos por vez
                    'claude': 5000,
                    'groq': 2500,
                    'together': 2500
                },
                'max_daily_purchases': 10,
                'alert_emails': ['suporte@jgnext.com'],
                'last_updated': datetime.now().isoformat()
            }
            
            config_result = self.vault.store_sensitive_data(
                client_id=self.system_client_id,
                session_token=session_token,
                data_key="ai_auto_purchase_config",
                data_value=ai_config,
                data_type='system_config'
            )
            
            if config_result['success']:
                print("✅ Configurações de compra automática armazenadas!")
            
            return True
            
        except Exception as e:
            print(f"❌ Erro ao armazenar credenciais: {str(e)}")
            return False
    
    def get_ai_credentials(self, service: str = None) -> Dict[str, Any]:
        """Recupera credenciais IA do cofre"""
        
        try:
            # Autenticar no cofre
            auth_result = self.vault.authenticate_client(
                client_id=self.system_client_id,
                master_password=self.master_password
            )
            
            if not auth_result['success']:
                return {'success': False, 'error': 'Erro na autenticação do cofre'}
            
            session_token = auth_result['session_token']
            
            # Recuperar credenciais
            cred_result = self.vault.retrieve_sensitive_data(
                client_id=self.system_client_id,
                session_token=session_token,
                data_key="ai_credentials_openai_claude_account"
            )
            
            if cred_result['success']:
                credentials = cred_result['data']
                
                if service and service in credentials.get('services', []):
                    return {
                        'success': True,
                        'credentials': credentials,
                        'service': service
                    }
                elif not service:
                    return {
                        'success': True,
                        'credentials': credentials
                    }
                else:
                    return {
                        'success': False,
                        'error': f'Serviço {service} não disponível'
                    }
            else:
                return {
                    'success': False,
                    'error': f'Erro ao recuperar credenciais: {cred_result.get("error")}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro no gerenciador de credenciais: {str(e)}'
            }
    
    def get_auto_purchase_config(self) -> Dict[str, Any]:
        """Recupera configurações de compra automática"""
        
        try:
            # Autenticar no cofre
            auth_result = self.vault.authenticate_client(
                client_id=self.system_client_id,
                master_password=self.master_password
            )
            
            if not auth_result['success']:
                return {'success': False, 'error': 'Erro na autenticação'}
            
            session_token = auth_result['session_token']
            
            # Recuperar configurações
            config_result = self.vault.retrieve_sensitive_data(
                client_id=self.system_client_id,
                session_token=session_token,
                data_key="ai_auto_purchase_config"
            )
            
            if config_result['success']:
                return {
                    'success': True,
                    'config': config_result['data']
                }
            else:
                return {
                    'success': False,
                    'error': f'Erro ao recuperar configurações: {config_result.get("error")}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro ao recuperar configurações: {str(e)}'
            }
    
    def update_purchase_config(self, new_config: Dict[str, Any]) -> Dict[str, Any]:
        """Atualiza configurações de compra automática"""
        
        try:
            # Autenticar no cofre
            auth_result = self.vault.authenticate_client(
                client_id=self.system_client_id,
                master_password=self.master_password
            )
            
            if not auth_result['success']:
                return {'success': False, 'error': 'Erro na autenticação'}
            
            session_token = auth_result['session_token']
            
            # Recuperar configuração atual
            current_config_result = self.get_auto_purchase_config()
            
            if current_config_result['success']:
                current_config = current_config_result['config']
                current_config.update(new_config)
                current_config['last_updated'] = datetime.now().isoformat()
            else:
                current_config = new_config
                current_config['last_updated'] = datetime.now().isoformat()
            
            # Armazenar configuração atualizada
            update_result = self.vault.store_sensitive_data(
                client_id=self.system_client_id,
                session_token=session_token,
                data_key="ai_auto_purchase_config",
                data_value=current_config,
                data_type='system_config'
            )
            
            if update_result['success']:
                return {
                    'success': True,
                    'message': 'Configurações atualizadas com sucesso!'
                }
            else:
                return {
                    'success': False,
                    'error': f'Erro ao atualizar: {update_result.get("error")}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro na atualização: {str(e)}'
            }
    
    def purchase_credits_with_stored_credentials(self, service: str, amount: int) -> Dict[str, Any]:
        """Compra créditos usando credenciais armazenadas"""
        
        print(f"💳 Iniciando compra automática de créditos {service}: {amount}")
        
        try:
            # Recuperar credenciais
            cred_result = self.get_ai_credentials(service)
            
            if not cred_result['success']:
                return {
                    'success': False,
                    'error': f'Erro ao obter credenciais: {cred_result.get("error")}'
                }
            
            credentials = cred_result['credentials']
            
            # Simulação de compra (aqui você implementaria a lógica real)
            if service == 'openai':
                result = self._purchase_openai_credits(credentials, amount)
            elif service == 'claude':
                result = self._purchase_claude_credits(credentials, amount)
            else:
                return {
                    'success': False,
                    'error': f'Serviço {service} não suportado para compra automática'
                }
            
            # Log da transação
            self._log_credit_purchase(service, amount, result)
            
            return result
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro na compra automática: {str(e)}'
            }
    
    def _purchase_openai_credits(self, credentials: Dict[str, Any], amount: int) -> Dict[str, Any]:
        """Compra créditos OpenAI usando credenciais armazenadas"""
        
        try:
            # Aqui você implementaria a lógica real de compra da OpenAI
            # Por agora, simulo o processo
            
            print(f"🤖 Processando compra OpenAI com conta: {credentials['email']}")
            
            # Simulação de sucesso
            transaction_id = f"openai_tx_{uuid.uuid4().hex[:8]}"
            
            return {
                'success': True,
                'service': 'openai',
                'amount': amount,
                'transaction_id': transaction_id,
                'cost_usd': amount * 0.001,  # Exemplo: $0.001 por crédito
                'timestamp': datetime.now().isoformat(),
                'account_used': credentials['email']
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro na compra OpenAI: {str(e)}'
            }
    
    def _purchase_claude_credits(self, credentials: Dict[str, Any], amount: int) -> Dict[str, Any]:
        """Compra créditos Claude usando credenciais armazenadas"""
        
        try:
            # Aqui você implementaria a lógica real de compra da Claude/Anthropic
            # Por agora, simulo o processo
            
            print(f"🧠 Processando compra Claude com conta: {credentials['email']}")
            
            # Simulação de sucesso
            transaction_id = f"claude_tx_{uuid.uuid4().hex[:8]}"
            
            return {
                'success': True,
                'service': 'claude',
                'amount': amount,
                'transaction_id': transaction_id,
                'cost_usd': amount * 0.0015,  # Exemplo: $0.0015 por crédito
                'timestamp': datetime.now().isoformat(),
                'account_used': credentials['email']
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro na compra Claude: {str(e)}'
            }
    
    def _log_credit_purchase(self, service: str, amount: int, result: Dict[str, Any]):
        """Registra log da compra de créditos"""
        
        try:
            # Autenticar no cofre
            auth_result = self.vault.authenticate_client(
                client_id=self.system_client_id,
                master_password=self.master_password
            )
            
            if not auth_result['success']:
                return
            
            session_token = auth_result['session_token']
            
            # Criar log da transação
            log_entry = {
                'service': service,
                'amount': amount,
                'result': result,
                'timestamp': datetime.now().isoformat(),
                'type': 'automatic_credit_purchase'
            }
            
            log_key = f"purchase_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
            
            # Armazenar log
            self.vault.store_sensitive_data(
                client_id=self.system_client_id,
                session_token=session_token,
                data_key=log_key,
                data_value=log_entry,
                data_type='purchase_log'
            )
            
            print(f"📝 Log de compra registrado: {log_key}")
            
        except Exception as e:
            print(f"❌ Erro ao registrar log: {str(e)}")
    
    def get_purchase_history(self, days: int = 30) -> Dict[str, Any]:
        """Recupera histórico de compras dos últimos dias"""
        
        try:
            # Autenticar no cofre
            auth_result = self.vault.authenticate_client(
                client_id=self.system_client_id,
                master_password=self.master_password
            )
            
            if not auth_result['success']:
                return {'success': False, 'error': 'Erro na autenticação'}
            
            session_token = auth_result['session_token']
            
            # Aqui você implementaria a recuperação dos logs
            # Por agora, retorno um exemplo
            
            return {
                'success': True,
                'history': [],
                'total_purchases': 0,
                'total_cost': 0.0,
                'period_days': days
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro ao recuperar histórico: {str(e)}'
            }

# Instância global do gerenciador
ai_credentials_manager = AICredentialsManager()

def get_ai_credentials_manager():
    """Retorna instância do gerenciador de credenciais IA"""
    return ai_credentials_manager
