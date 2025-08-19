"""
🔐 EXEMPLO DE INTEGRAÇÃO - COFRE DE SEGURANÇA
============================================

Este arquivo demonstra como integrar o sistema de cofre de segurança
com outras partes do sistema JGNEXT
"""

from services.security_vault import security_vault
from services.external_systems_manager import external_systems_manager
import json
from datetime import datetime

class JGNEXTSecurityIntegration:
    """Integração entre sistemas JGNEXT e cofre de segurança"""
    
    def __init__(self):
        self.vault = security_vault
        self.external_manager = external_systems_manager
    
    def setup_client_security(self, client_id, master_password, integrations_data):
        """
        Configura segurança completa para um cliente
        
        Args:
            client_id: ID único do cliente
            master_password: Senha master do cofre
            integrations_data: Dados das integrações necessárias
        """
        
        print(f"🔐 Configurando segurança para cliente: {client_id}")
        
        # 1. Criar cofre de segurança
        vault_result = self.vault.create_client_vault(
            client_id=client_id,
            master_password=master_password,
            client_info={
                "setup_date": datetime.now().isoformat(),
                "integration_type": "full_ecosystem",
                "security_level": "enterprise"
            }
        )
        
        if not vault_result.get('success'):
            return {"success": False, "error": f"Falha ao criar cofre: {vault_result.get('error')}"}
        
        print("✅ Cofre de segurança criado")
        
        # 2. Autenticar no cofre
        auth_result = self.vault.authenticate_client_vault(
            client_id=client_id,
            master_password=master_password,
            ip_address="127.0.0.1"
        )
        
        if not auth_result.get('success'):
            return {"success": False, "error": f"Falha na autenticação: {auth_result.get('error')}"}
        
        session_token = auth_result['session_token']
        print("✅ Autenticação realizada")
        
        # 3. Armazenar credenciais das integrações
        stored_items = []
        
        for integration_name, credentials in integrations_data.items():
            store_result = self.vault.store_sensitive_data(
                client_id=client_id,
                session_token=session_token,
                data_key=f"{integration_name}_credentials",
                data_value=credentials,
                data_type="integration_credentials"
            )
            
            if store_result.get('success'):
                stored_items.append(integration_name)
                print(f"✅ Credenciais {integration_name} armazenadas")
            else:
                print(f"❌ Erro ao armazenar {integration_name}: {store_result.get('error')}")
        
        return {
            "success": True,
            "vault_created": True,
            "session_token": session_token,
            "stored_integrations": stored_items,
            "vault_id": vault_result.get('vault_id')
        }
    
    def get_integration_credentials(self, client_id, session_token, integration_name):
        """
        Recupera credenciais de integração do cofre
        
        Args:
            client_id: ID do cliente
            session_token: Token de sessão válido
            integration_name: Nome da integração
        """
        
        data_key = f"{integration_name}_credentials"
        
        result = self.vault.retrieve_sensitive_data(
            client_id=client_id,
            session_token=session_token,
            data_key=data_key
        )
        
        if result.get('success'):
            return result['data']
        else:
            print(f"❌ Erro ao recuperar credenciais {integration_name}: {result.get('error')}")
            return None
    
    def create_payment_gateway_with_vault(self, client_id, session_token, gateway_type):
        """
        Cria gateway de pagamento usando credenciais do cofre
        
        Args:
            client_id: ID do cliente
            session_token: Token de sessão do cofre
            gateway_type: 'mercadopago' ou 'stripe'
        """
        
        # Recuperar credenciais do cofre
        credentials = self.get_integration_credentials(
            client_id=client_id,
            session_token=session_token,
            integration_name=gateway_type
        )
        
        if not credentials:
            return {"success": False, "error": "Credenciais não encontradas no cofre"}
        
        # Configurar gateway no external systems manager
        if gateway_type == "mercadopago":
            result = self.external_manager.setup_mercadopago_integration(
                client_id=credentials.get('client_id'),
                client_secret=credentials.get('client_secret'),
                access_token=credentials.get('access_token')
            )
        elif gateway_type == "stripe":
            result = self.external_manager.setup_stripe_integration(
                api_key=credentials.get('secret_key'),
                webhook_secret=credentials.get('webhook_secret')
            )
        else:
            return {"success": False, "error": f"Gateway {gateway_type} não suportado"}
        
        return result
    
    def sync_external_systems_with_vault(self, client_id, session_token):
        """
        Sincroniza sistemas externos usando credenciais do cofre
        
        Args:
            client_id: ID do cliente
            session_token: Token de sessão do cofre
        """
        
        print(f"🔄 Sincronizando sistemas externos para cliente: {client_id}")
        
        # Lista de integrações disponíveis
        integrations = [
            "mercadopago", "stripe", "aws", "digitalocean", 
            "google_cloud", "openai", "anthropic"
        ]
        
        sync_results = {}
        
        for integration in integrations:
            try:
                credentials = self.get_integration_credentials(
                    client_id=client_id,
                    session_token=session_token,
                    integration_name=integration
                )
                
                if credentials:
                    # Realizar sincronização específica
                    if integration == "aws":
                        sync_result = self._sync_aws_services(credentials)
                    elif integration == "mercadopago":
                        sync_result = self._sync_mercadopago(credentials)
                    elif integration == "stripe":
                        sync_result = self._sync_stripe(credentials)
                    else:
                        sync_result = {"success": True, "message": f"{integration} verificado"}
                    
                    sync_results[integration] = sync_result
                    
                    if sync_result.get('success'):
                        print(f"✅ {integration} sincronizado")
                    else:
                        print(f"❌ Erro em {integration}: {sync_result.get('error')}")
                else:
                    sync_results[integration] = {"success": False, "error": "Credenciais não encontradas"}
                    
            except Exception as e:
                sync_results[integration] = {"success": False, "error": str(e)}
                print(f"❌ Erro ao sincronizar {integration}: {str(e)}")
        
        return {
            "success": True,
            "client_id": client_id,
            "sync_results": sync_results,
            "synced_at": datetime.now().isoformat()
        }
    
    def _sync_aws_services(self, credentials):
        """Sincronizar serviços AWS"""
        try:
            # Simular verificação de conectividade AWS
            required_keys = ['access_key_id', 'secret_access_key', 'region']
            
            if all(key in credentials for key in required_keys):
                return {
                    "success": True,
                    "services": ["EC2", "S3", "RDS"],
                    "region": credentials.get('region')
                }
            else:
                return {"success": False, "error": "Credenciais AWS incompletas"}
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _sync_mercadopago(self, credentials):
        """Sincronizar Mercado Pago"""
        try:
            required_keys = ['client_id', 'client_secret', 'access_token']
            
            if all(key in credentials for key in required_keys):
                return {
                    "success": True,
                    "features": ["payments", "subscriptions", "webhooks"],
                    "environment": "production" if "prod" in credentials.get('access_token', '') else "sandbox"
                }
            else:
                return {"success": False, "error": "Credenciais Mercado Pago incompletas"}
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _sync_stripe(self, credentials):
        """Sincronizar Stripe"""
        try:
            required_keys = ['secret_key', 'publishable_key']
            
            if all(key in credentials for key in required_keys):
                return {
                    "success": True,
                    "features": ["payments", "subscriptions", "webhooks"],
                    "environment": "live" if "sk_live" in credentials.get('secret_key', '') else "test"
                }
            else:
                return {"success": False, "error": "Credenciais Stripe incompletas"}
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def create_full_client_setup(self, client_data):
        """
        Configura cliente completo com todos os sistemas
        
        Args:
            client_data: Dicionário com dados completos do cliente
        """
        
        client_id = client_data['client_id']
        master_password = client_data['master_password']
        
        print(f"🚀 Configuração completa para cliente: {client_id}")
        
        # 1. Configurar cofre com integrações
        setup_result = self.setup_client_security(
            client_id=client_id,
            master_password=master_password,
            integrations_data=client_data.get('integrations', {})
        )
        
        if not setup_result.get('success'):
            return setup_result
        
        session_token = setup_result['session_token']
        
        # 2. Configurar sistemas externos
        external_setup = self.external_manager.setup_client_systems(
            client_id=client_id,
            configuration=client_data.get('external_config', {})
        )
        
        # 3. Sincronizar tudo
        sync_result = self.sync_external_systems_with_vault(
            client_id=client_id,
            session_token=session_token
        )
        
        # 4. Retornar resumo completo
        return {
            "success": True,
            "client_id": client_id,
            "setup_completed": True,
            "vault_configured": setup_result.get('success'),
            "external_systems": external_setup.get('success', False),
            "integrations_synced": sync_result.get('success'),
            "session_token": session_token,
            "setup_summary": {
                "vault_items": len(setup_result.get('stored_integrations', [])),
                "external_systems": len(external_setup.get('configured_systems', [])),
                "sync_results": sync_result.get('sync_results', {})
            },
            "setup_completed_at": datetime.now().isoformat()
        }

# Instância global da integração
security_integration = JGNEXTSecurityIntegration()

if __name__ == "__main__":
    print("🔐 JGNEXT Security Integration - Sistema de Integração de Segurança")
    print("🛡️ Conecta cofre de segurança com sistemas externos")
    print("🔒 Credenciais protegidas com criptografia militar")
    
    # Exemplo de uso
    exemplo_cliente = {
        "client_id": "EMPRESA_EXEMPLO_2024",
        "master_password": "MinhaS3nh@Ult4aS3gur@!2024",
        "integrations": {
            "mercadopago": {
                "client_id": "1234567890123456",
                "client_secret": "abcdef123456789secret",
                "access_token": "APP_USR-123456789-123456-abc123def456"
            },
            "aws": {
                "access_key_id": "AKIAIOSFODNN7EXAMPLE",
                "secret_access_key": "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
                "region": "us-east-1"
            }
        },
        "external_config": {
            "monitoring_enabled": True,
            "auto_scaling": True,
            "backup_schedule": "daily"
        }
    }
    
    print("\n📋 Exemplo de configuração de cliente:")
    print(f"   Client ID: {exemplo_cliente['client_id']}")
    print(f"   Integrações: {list(exemplo_cliente['integrations'].keys())}")
    print(f"   Configuração externa: {list(exemplo_cliente['external_config'].keys())}")
    
    print("\n🔧 Para usar esta integração:")
    print("   1. Configure o cliente: security_integration.create_full_client_setup(client_data)")
    print("   2. Recupere credenciais: security_integration.get_integration_credentials(...)")
    print("   3. Sincronize sistemas: security_integration.sync_external_systems_with_vault(...)")
