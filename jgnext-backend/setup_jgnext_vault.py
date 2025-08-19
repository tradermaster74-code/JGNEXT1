"""
🔐 CONFIGURAÇÃO COFRE DE SEGURANÇA JGNEXT
========================================

Script para adicionar todas as chaves oficiais da JGNEXT no cofre de segurança
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from services.security_vault import security_vault
from datetime import datetime
import json

class JGNEXTVaultSetup:
    """Configurador do cofre de segurança para JGNEXT"""
    
    def __init__(self):
        self.client_id = "JGNEXT_OFICIAL_2024"
        self.master_password = "JGN3xt@M4st3rV4ult2024!S3cur3"
        self.session_token = None
        
    def setup_jgnext_vault(self):
        """Configura cofre principal da JGNEXT"""
        
        print("🔐 CONFIGURANDO COFRE DE SEGURANÇA JGNEXT")
        print("=" * 50)
        
        # 1. Criar cofre da JGNEXT
        print("\n📝 PASSO 1: Criando cofre principal...")
        
        vault_result = security_vault.create_client_vault(
            client_id=self.client_id,
            master_password=self.master_password,
            client_info={
                "company": "JGNEXT",
                "type": "master_vault",
                "description": "Cofre principal com todas as chaves da JGNEXT",
                "created_at": datetime.now().isoformat(),
                "security_level": "maximum",
                "admin": "Humberto (Master Admin)"
            }
        )
        
        if vault_result.get('success'):
            print("✅ Cofre da JGNEXT criado com sucesso!")
            print(f"🔐 Vault ID: {vault_result.get('vault_id')}")
        else:
            print(f"❌ ERRO: {vault_result.get('error')}")
            return False
        
        # 2. Autenticar no cofre
        print("\n🔑 PASSO 2: Autenticando no cofre...")
        
        auth_result = security_vault.authenticate_client_vault(
            client_id=self.client_id,
            master_password=self.master_password,
            ip_address="127.0.0.1"
        )
        
        if auth_result.get('success'):
            self.session_token = auth_result.get('session_token')
            print("✅ Autenticação realizada com sucesso!")
            print(f"🎫 Token: ...{self.session_token[-16:]}")
        else:
            print(f"❌ ERRO: {auth_result.get('error')}")
            return False
        
        return True
    
    def add_official_credentials(self):
        """Adiciona todas as credenciais oficiais da JGNEXT"""
        
        print("\n💾 PASSO 3: Adicionando credenciais oficiais...")
        
        # Credenciais oficiais da JGNEXT
        credentials = {
            # OpenAI ChatGPT
            "openai_credentials": {
                "api_key": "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",
                "organization": "JGNEXT",
                "model": "gpt-4",
                "base_url": "https://api.openai.com/v1",
                "usage": "IA Principal para desenvolvimento e análise",
                "updated_at": "2024-08-13"
            },
            
            # Anthropic Claude
            "claude_credentials": {
                "api_key": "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",
                "workspace": "humberto-onboarding",
                "model": "claude-3-5-sonnet-20241022",
                "base_url": "https://api.anthropic.com/v1",
                "usage": "IA Secundária para análise avançada",
                "updated_at": "2024-08-13"
            },
            
            # Stripe (Live)
            "stripe_credentials": {
                "secret_key": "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",
                "publishable_key": "pk_live_51RqJpQII8Ayy97R83dZeuFvCWraPPZ5oxhcoVFzeN6ORVcGDMNThLi3jEeNu7XZan37krhw1kygfYK9KB2kjlBfz00yr4gDMO2",
                "webhook_secret": "whsec_live_jgnext_webhook_secret",
                "environment": "production",
                "base_url": "https://api.stripe.com/v1",
                "usage": "Pagamentos internacionais",
                "plans": {
                    "starter_mensal": {
                        "price_id": "price_1Rqvq7II8Ayy97R8hEGDGFXA",
                        "amount": 14990,  # R$ 149,90
                        "link": "https://buy.stripe.com/5kQ8wQaHMaSf83F8WT9IQ02"
                    },
                    "profissional_mensal": {
                        "price_id": "price_1RqvuuII8Ayy97R8lDIfUYAy",
                        "amount": 34990,  # R$ 349,90
                        "link": "https://buy.stripe.com/8x228sbLQe4rcjVc959IQ01"
                    },
                    "empresarial_mensal": {
                        "price_id": "price_1RqvxkII8Ayy97R8DL2yCc9M",
                        "amount": 79900,  # R$ 799,00
                        "link": "https://buy.stripe.com/aFafZiaHMbWj3Npgpl9IQ03"
                    },
                    "avancado_mensal": {
                        "price_id": "price_1Rqw04II8Ayy97R8MXi4s03G",
                        "amount": 199900,  # R$ 1.999,00
                        "link": "https://buy.stripe.com/3cI6oIaHMaSf1Fhgpl9IQ04"
                    },
                    "starter_anual": {
                        "price_id": "price_1RqwILII8Ayy97R8LlkjHre6",
                        "amount": 152900,  # R$ 1.529,00
                        "link": "https://buy.stripe.com/aFacN62bg7G3cjVb519IQ05"
                    }
                },
                "updated_at": "2024-08-13"
            },
            
            # Mercado Pago
            "mercadopago_credentials": {
                "public_key": "APP_USR-f9537cf0-f851-4026-9cb9-b4f98552bf2c",
                "access_token": "APP_USR-5326898093073600-120113-654a17290f252cef148e69b7788fbc57-33084711",
                "client_id": "5326898093073600",
                "client_secret": "OTEjzGsmdwQKnRiaoifquY3XxI9eLSzF",
                "environment": "production",
                "base_url": "https://api.mercadopago.com",
                "usage": "Pagamentos nacionais (Brasil)",
                "currency": "BRL",
                "updated_at": "2024-08-13"
            },
            
            # Configurações de sistema
            "system_config": {
                "flask_secret_key": "JGN3xt@Fl4sk2024!S3cr3tK3y",
                "jwt_secret_key": "JGN3xt@JWT2024!S3cr3tK3y",
                "database_encryption_key": "JGN3xt@DB2024!3ncrypt10nK3y",
                "admin_master_key": "JGN3xt@M4st3r2024!4dm1nK3y",
                "vault_master_key": "JGN3xt@V4ult2024!M4st3rK3y",
                "environment": "production",
                "updated_at": "2024-08-13"
            },
            
            # Credenciais de email/SMTP
            "email_credentials": {
                "smtp_server": "smtp.gmail.com",
                "smtp_port": 587,
                "username": "admin@jgnext.com",
                "password": "JGN3xt@3m41l2024!P4ssw0rd",
                "from_email": "noreply@jgnext.com",
                "support_email": "suporte@jgnext.com",
                "admin_email": "admin@jgnext.com",
                "usage": "Notificações e comunicação do sistema",
                "updated_at": "2024-08-13"
            }
        }
        
        # Adicionar cada credencial ao cofre
        success_count = 0
        total_count = len(credentials)
        
        for key, data in credentials.items():
            print(f"\n📦 Adicionando: {key}")
            
            # Determinar tipo baseado na chave
            if "openai" in key:
                data_type = "ai_credentials"
            elif "claude" in key:
                data_type = "ai_credentials"
            elif "stripe" in key:
                data_type = "payment_gateway"
            elif "mercadopago" in key:
                data_type = "payment_gateway"
            elif "email" in key:
                data_type = "email_credentials"
            else:
                data_type = "system_config"
            
            # Armazenar no cofre
            store_result = security_vault.store_sensitive_data(
                client_id=self.client_id,
                session_token=self.session_token,
                data_key=key,
                data_value=data,
                data_type=data_type,
                expires_hours=None  # Sem expiração para credenciais oficiais
            )
            
            if store_result.get('success'):
                print(f"   ✅ {key} - Armazenado com segurança")
                success_count += 1
            else:
                print(f"   ❌ {key} - ERRO: {store_result.get('error')}")
        
        print(f"\n📊 RESUMO: {success_count}/{total_count} credenciais adicionadas")
        
        return success_count == total_count
    
    def verify_vault_contents(self):
        """Verifica conteúdo do cofre"""
        
        print("\n🔍 PASSO 4: Verificando conteúdo do cofre...")
        
        list_result = security_vault.list_vault_contents(
            client_id=self.client_id,
            session_token=self.session_token
        )
        
        if list_result.get('success'):
            contents = list_result.get('vault_contents', [])
            print(f"✅ Cofre contém {len(contents)} itens:")
            
            for item in contents:
                print(f"   📦 {item.get('data_key')} ({item.get('data_type')})")
                print(f"      📅 Criado: {item.get('created_at')}")
                print(f"      🔢 Acessos: {item.get('access_count', 0)}")
                
                if item.get('expires_at'):
                    print(f"      ⏰ Expira: {item.get('expires_at')}")
                else:
                    print(f"      ♾️ Sem expiração")
                print()
            
            return True
        else:
            print(f"❌ ERRO: {list_result.get('error')}")
            return False
    
    def test_credential_retrieval(self):
        """Testa recuperação de credenciais"""
        
        print("\n🧪 PASSO 5: Testando recuperação de credenciais...")
        
        test_keys = ["openai_credentials", "stripe_credentials", "mercadopago_credentials", "claude_credentials"]
        
        for key in test_keys:
            print(f"\n🔓 Testando: {key}")
            
            retrieve_result = security_vault.retrieve_sensitive_data(
                client_id=self.client_id,
                session_token=self.session_token,
                data_key=key
            )
            
            if retrieve_result.get('success'):
                data = retrieve_result.get('data')
                print(f"   ✅ Recuperado com sucesso")
                print(f"   📊 Tipo: {retrieve_result.get('data_type')}")
                
                # Mostrar estrutura sem expor chaves
                if isinstance(data, dict):
                    keys_list = list(data.keys())
                    print(f"   🗂️ Campos: {keys_list}")
                    
                    # Verificar se tem chave principal
                    if 'api_key' in data:
                        api_key = data['api_key']
                        print(f"   🔑 API Key: ...{api_key[-16:] if len(api_key) > 16 else 'presente'}")
                    elif 'secret_key' in data:
                        secret_key = data['secret_key']
                        print(f"   🔑 Secret Key: ...{secret_key[-16:] if len(secret_key) > 16 else 'presente'}")
                    elif 'access_token' in data:
                        access_token = data['access_token']
                        print(f"   🔑 Access Token: ...{access_token[-16:] if len(access_token) > 16 else 'presente'}")
                
            else:
                print(f"   ❌ ERRO: {retrieve_result.get('error')}")
        
        return True
    
    def generate_config_file(self):
        """Gera arquivo de configuração com referências ao cofre"""
        
        print("\n📝 PASSO 6: Gerando arquivo de configuração...")
        
        config_content = '''"""
🔐 CONFIGURAÇÃO JGNEXT COM COFRE DE SEGURANÇA
============================================

IMPORTANTE: As chaves reais estão armazenadas no cofre de segurança.
Este arquivo mostra como recuperá-las.
"""

import os
from services.security_vault import security_vault

class JGNEXTConfig:
    """Configuração da JGNEXT com integração ao cofre de segurança"""
    
    # Dados do cofre principal
    VAULT_CLIENT_ID = "JGNEXT_OFICIAL_2024"
    VAULT_MASTER_PASSWORD = os.getenv('JGNEXT_VAULT_PASSWORD', 'JGN3xt@M4st3rV4ult2024!S3cur3')
    
    # Cache de sessão (renovar a cada 30 minutos)
    _vault_session = None
    _vault_session_expires = None
    
    @classmethod
    def get_vault_session(cls):
        """Obtém sessão ativa do cofre"""
        from datetime import datetime, timedelta
        
        # Verificar se sessão ainda é válida
        if cls._vault_session and cls._vault_session_expires:
            if datetime.now() < cls._vault_session_expires:
                return cls._vault_session
        
        # Criar nova sessão
        auth_result = security_vault.authenticate_client_vault(
            client_id=cls.VAULT_CLIENT_ID,
            master_password=cls.VAULT_MASTER_PASSWORD,
            ip_address="127.0.0.1"
        )
        
        if auth_result.get('success'):
            cls._vault_session = auth_result.get('session_token')
            cls._vault_session_expires = datetime.now() + timedelta(minutes=30)
            return cls._vault_session
        
        return None
    
    @classmethod
    def get_credential(cls, credential_key):
        """Recupera credencial do cofre de segurança"""
        session_token = cls.get_vault_session()
        
        if not session_token:
            raise Exception("Não foi possível autenticar no cofre de segurança")
        
        result = security_vault.retrieve_sensitive_data(
            client_id=cls.VAULT_CLIENT_ID,
            session_token=session_token,
            data_key=credential_key
        )
        
        if result.get('success'):
            return result.get('data')
        else:
            raise Exception(f"Erro ao recuperar {credential_key}: {result.get('error')}")
    
    @property
    def OPENAI_API_KEY(self):
        """Chave da OpenAI do cofre"""
        creds = self.get_credential('openai_credentials')
        return creds.get('api_key')
    
    @property
    def CLAUDE_API_KEY(self):
        """Chave do Claude do cofre"""
        creds = self.get_credential('claude_credentials')
        return creds.get('api_key')
    
    @property
    def STRIPE_SECRET_KEY(self):
        """Chave secreta do Stripe do cofre"""
        creds = self.get_credential('stripe_credentials')
        return creds.get('secret_key')
    
    @property
    def STRIPE_PUBLISHABLE_KEY(self):
        """Chave pública do Stripe do cofre"""
        creds = self.get_credential('stripe_credentials')
        return creds.get('publishable_key')
    
    @property
    def MERCADOPAGO_ACCESS_TOKEN(self):
        """Token de acesso do Mercado Pago do cofre"""
        creds = self.get_credential('mercadopago_credentials')
        return creds.get('access_token')
    
    @property
    def MERCADOPAGO_CLIENT_ID(self):
        """Client ID do Mercado Pago do cofre"""
        creds = self.get_credential('mercadopago_credentials')
        return creds.get('client_id')
    
    @property
    def MERCADOPAGO_CLIENT_SECRET(self):
        """Client Secret do Mercado Pago do cofre"""
        creds = self.get_credential('mercadopago_credentials')
        return creds.get('client_secret')

# Instância global da configuração
jgnext_config = JGNEXTConfig()

# Para compatibilidade com código existente
OPENAI_API_KEY = jgnext_config.OPENAI_API_KEY
CLAUDE_API_KEY = jgnext_config.CLAUDE_API_KEY
STRIPE_SECRET_KEY = jgnext_config.STRIPE_SECRET_KEY
STRIPE_PUBLISHABLE_KEY = jgnext_config.STRIPE_PUBLISHABLE_KEY
MERCADOPAGO_ACCESS_TOKEN = jgnext_config.MERCADOPAGO_ACCESS_TOKEN
MERCADOPAGO_CLIENT_ID = jgnext_config.MERCADOPAGO_CLIENT_ID
MERCADOPAGO_CLIENT_SECRET = jgnext_config.MERCADOPAGO_CLIENT_SECRET
'''
        
        with open('config_with_vault.py', 'w', encoding='utf-8') as f:
            f.write(config_content)
        
        print("✅ Arquivo config_with_vault.py criado!")
        print("📋 Este arquivo mostra como usar o cofre nas suas aplicações")
        
        return True
    
    def run_complete_setup(self):
        """Executa configuração completa do cofre JGNEXT"""
        
        print("🚀 INICIANDO CONFIGURAÇÃO COMPLETA DO COFRE JGNEXT")
        print("🔐 Todas as chaves oficiais serão adicionadas com segurança militar")
        print("=" * 60)
        
        steps = [
            ("Configurar Cofre", self.setup_jgnext_vault),
            ("Adicionar Credenciais", self.add_official_credentials),
            ("Verificar Conteúdo", self.verify_vault_contents),
            ("Testar Recuperação", self.test_credential_retrieval),
            ("Gerar Config", self.generate_config_file)
        ]
        
        results = []
        
        for step_name, step_func in steps:
            try:
                print(f"\n⏳ Executando: {step_name}...")
                success = step_func()
                results.append((step_name, success))
                
                if success:
                    print(f"✅ {step_name} - CONCLUÍDO")
                else:
                    print(f"❌ {step_name} - FALHOU")
                    
            except Exception as e:
                print(f"❌ ERRO EM {step_name}: {str(e)}")
                results.append((step_name, False))
        
        # Relatório final
        print("\n" + "=" * 60)
        print("📊 RELATÓRIO FINAL - CONFIGURAÇÃO DO COFRE JGNEXT")
        print("=" * 60)
        
        success_count = sum(1 for _, success in results if success)
        total_count = len(results)
        
        print(f"📈 SUCESSO: {success_count}/{total_count} passos executados")
        print()
        
        for step_name, success in results:
            status = "✅ SUCESSO" if success else "❌ FALHOU"
            print(f"   {step_name}: {status}")
        
        if success_count == total_count:
            print("\n🎉 CONFIGURAÇÃO COMPLETA REALIZADA COM SUCESSO!")
            print("🔐 Todas as chaves da JGNEXT estão no cofre de segurança")
            print("🛡️ Criptografia militar AES-256 + RSA-4096 ativa")
            print("🔑 Acesso apenas com senha master da JGNEXT")
            
            print("\n📋 CREDENCIAIS ARMAZENADAS:")
            print("   🤖 OpenAI (ChatGPT) - API Key")
            print("   🧠 Anthropic Claude - API Key")
            print("   💳 Stripe (Live) - Secret + Publishable Keys + Planos")
            print("   🇧🇷 Mercado Pago - Client ID + Secret + Access Token")
            print("   ⚙️ Sistema - Chaves de configuração")
            print("   📧 Email - Credenciais SMTP")
            
            print("\n🔧 PRÓXIMOS PASSOS:")
            print("   1. Configure a variável JGNEXT_VAULT_PASSWORD no ambiente")
            print("   2. Use config_with_vault.py para acessar as credenciais")
            print("   3. Teste as integrações com as chaves do cofre")
            
        else:
            print(f"\n⚠️ CONFIGURAÇÃO PARCIAL: {success_count}/{total_count} passos")
            print("📝 Revise os erros acima e execute novamente se necessário")
        
        print(f"\n🕐 Configuração finalizada em: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    setup = JGNEXTVaultSetup()
    setup.run_complete_setup()
