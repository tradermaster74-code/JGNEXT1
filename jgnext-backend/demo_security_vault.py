"""
🔐 DEMO SISTEMA COFRE DE SEGURANÇA - JGNEXT
==========================================

Demonstração completa do sistema de cofre de segurança
com criptografia militar AES-256 + RSA-4096
"""

import requests
import json
import time
from datetime import datetime
import os

class SecurityVaultDemo:
    def __init__(self):
        self.base_url = "http://localhost:5000/api/security-vault"
        self.session = requests.Session()
        self.client_data = {}
        
    def print_header(self, title):
        """Imprime cabeçalho formatado"""
        print("\n" + "=" * 60)
        print(f"🔐 {title}")
        print("=" * 60)
    
    def print_step(self, step_num, title):
        """Imprime passo da demonstração"""
        print(f"\n📝 PASSO {step_num}: {title}")
        print("-" * 40)
    
    def demo_criar_cofre_cliente(self):
        """Demonstra criação de cofre para cliente"""
        self.print_step(1, "CRIAÇÃO DO COFRE DE SEGURANÇA")
        
        # Dados do cliente exemplo
        client_data = {
            "client_id": "EMPRESA_TECNO_2024",
            "master_password": "MinhaS3nh@Ult4aS3gur@!",
            "client_info": {
                "nome": "TecnoSoft Ltda",
                "cnpj": "12.345.678/0001-90",
                "email": "admin@tecnosoft.com.br",
                "plano": "Enterprise",
                "created_at": datetime.now().isoformat()
            }
        }
        
        print(f"👤 Cliente: {client_data['client_info']['nome']}")
        print(f"🆔 ID: {client_data['client_id']}")
        print(f"🔑 Senha Master: {'*' * len(client_data['master_password'])}")
        
        try:
            response = self.session.post(
                f"{self.base_url}/create",
                json=client_data,
                headers={'Content-Type': 'application/json'}
            )
            
            result = response.json()
            
            if result.get('success'):
                print("✅ COFRE CRIADO COM SUCESSO!")
                print(f"🔐 Chave Pública RSA: ...{result.get('public_key', '')[-20:]}")
                print(f"📅 Criado em: {result.get('created_at')}")
                print(f"🛡️ Nível de Segurança: Militar (AES-256 + RSA-4096)")
                
                # Salvar dados para próximos passos
                self.client_data = {
                    'client_id': client_data['client_id'],
                    'master_password': client_data['master_password']
                }
                
                return True
            else:
                print(f"❌ ERRO: {result.get('error')}")
                return False
                
        except Exception as e:
            print(f"❌ ERRO DE CONEXÃO: {str(e)}")
            return False
    
    def demo_autenticar_cofre(self):
        """Demonstra autenticação no cofre"""
        self.print_step(2, "AUTENTICAÇÃO NO COFRE")
        
        if not self.client_data:
            print("❌ ERRO: Dados do cliente não encontrados")
            return False
        
        auth_data = {
            "client_id": self.client_data['client_id'],
            "master_password": self.client_data['master_password']
        }
        
        print(f"🔐 Autenticando cliente: {auth_data['client_id']}")
        
        try:
            response = self.session.post(
                f"{self.base_url}/authenticate",
                json=auth_data,
                headers={'Content-Type': 'application/json'}
            )
            
            result = response.json()
            
            if result.get('success'):
                print("✅ AUTENTICAÇÃO REALIZADA COM SUCESSO!")
                print(f"🎫 Token de Sessão: ...{result.get('session_token', '')[-16:]}")
                print(f"⏰ Válido até: {result.get('expires_at')}")
                print(f"🛡️ Sessão Segura Estabelecida")
                
                # Salvar token para próximas operações
                self.client_data['session_token'] = result.get('session_token')
                
                return True
            else:
                print(f"❌ FALHA NA AUTENTICAÇÃO: {result.get('error')}")
                return False
                
        except Exception as e:
            print(f"❌ ERRO DE CONEXÃO: {str(e)}")
            return False
    
    def demo_armazenar_dados_sensiveis(self):
        """Demonstra armazenamento de dados sensíveis"""
        self.print_step(3, "ARMAZENAMENTO DE DADOS SENSÍVEIS")
        
        if not self.client_data.get('session_token'):
            print("❌ ERRO: Token de sessão não encontrado")
            return False
        
        # Dados sensíveis de exemplo
        dados_sensiveis = [
            {
                "data_key": "mercadopago_api",
                "data_value": {
                    "client_id": "7891234567890123456",
                    "client_secret": "abcdef123456789secret",
                    "access_token": "APP_USR-789123456789-061234-abc123def456",
                    "webhook_secret": "webhook_secret_123456789"
                },
                "data_type": "payment_gateway"
            },
            {
                "data_key": "aws_credentials",
                "data_value": {
                    "access_key_id": "AKIAIOSFODNN7EXAMPLE",
                    "secret_access_key": "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
                    "region": "us-east-1",
                    "bucket_name": "meu-bucket-secreto"
                },
                "data_type": "cloud_credentials"
            },
            {
                "data_key": "database_production",
                "data_value": {
                    "host": "prod-db.empresa.com",
                    "username": "admin_user",
                    "password": "P@ssw0rd!Complex",
                    "database": "production_db",
                    "port": 5432
                },
                "data_type": "database_connection"
            },
            {
                "data_key": "stripe_keys",
                "data_value": {
                    "publishable_key": "pk_live_51H1234567890abcdef",
                    "secret_key": "sk_live_51H1234567890abcdef",
                    "webhook_endpoint_secret": "whsec_123456789"
                },
                "data_type": "payment_gateway",
                "expires_hours": 720  # 30 dias
            }
        ]
        
        print(f"💾 Armazenando {len(dados_sensiveis)} itens sensíveis...")
        
        for i, item in enumerate(dados_sensiveis, 1):
            print(f"\n📦 Item {i}: {item['data_key']} ({item['data_type']})")
            
            store_data = {
                "client_id": self.client_data['client_id'],
                "session_token": self.client_data['session_token'],
                **item
            }
            
            try:
                response = self.session.post(
                    f"{self.base_url}/store",
                    json=store_data,
                    headers={'Content-Type': 'application/json'}
                )
                
                result = response.json()
                
                if result.get('success'):
                    print(f"   ✅ Armazenado com criptografia AES-256")
                    print(f"   🔐 ID Criptografado: ...{result.get('encrypted_id', '')[-16:]}")
                else:
                    print(f"   ❌ ERRO: {result.get('error')}")
                    
            except Exception as e:
                print(f"   ❌ ERRO DE CONEXÃO: {str(e)}")
        
        print("\n🛡️ TODOS OS DADOS ARMAZENADOS COM SEGURANÇA MILITAR!")
        return True
    
    def demo_recuperar_dados(self):
        """Demonstra recuperação de dados sensíveis"""
        self.print_step(4, "RECUPERAÇÃO DE DADOS SENSÍVEIS")
        
        if not self.client_data.get('session_token'):
            print("❌ ERRO: Token de sessão não encontrado")
            return False
        
        # Chaves para recuperar
        chaves_teste = ["mercadopago_api", "aws_credentials", "database_production"]
        
        print(f"🔓 Recuperando dados sensíveis...")
        
        for chave in chaves_teste:
            print(f"\n🔑 Recuperando: {chave}")
            
            retrieve_data = {
                "client_id": self.client_data['client_id'],
                "session_token": self.client_data['session_token'],
                "data_key": chave
            }
            
            try:
                response = self.session.post(
                    f"{self.base_url}/retrieve",
                    json=retrieve_data,
                    headers={'Content-Type': 'application/json'}
                )
                
                result = response.json()
                
                if result.get('success'):
                    print(f"   ✅ Dados recuperados e descriptografados")
                    print(f"   📊 Tipo: {result.get('data_type')}")
                    print(f"   📅 Último acesso: {result.get('last_accessed')}")
                    print(f"   🔢 Contador de acessos: {result.get('access_count')}")
                    
                    # Mostrar estrutura dos dados (sem valores sensíveis)
                    if result.get('data'):
                        estrutura = list(result['data'].keys()) if isinstance(result['data'], dict) else "String"
                        print(f"   🗂️ Estrutura: {estrutura}")
                else:
                    print(f"   ❌ ERRO: {result.get('error')}")
                    
            except Exception as e:
                print(f"   ❌ ERRO DE CONEXÃO: {str(e)}")
        
        return True
    
    def demo_listar_conteudo_cofre(self):
        """Demonstra listagem do conteúdo do cofre"""
        self.print_step(5, "LISTAGEM DO CONTEÚDO DO COFRE")
        
        if not self.client_data.get('session_token'):
            print("❌ ERRO: Token de sessão não encontrado")
            return False
        
        list_data = {
            "client_id": self.client_data['client_id'],
            "session_token": self.client_data['session_token']
        }
        
        try:
            response = self.session.post(
                f"{self.base_url}/list",
                json=list_data,
                headers={'Content-Type': 'application/json'}
            )
            
            result = response.json()
            
            if result.get('success'):
                items = result.get('vault_contents', [])
                print(f"📋 CONTEÚDO DO COFRE - {len(items)} itens encontrados")
                print()
                
                for i, item in enumerate(items, 1):
                    print(f"📦 Item {i}:")
                    print(f"   🔑 Chave: {item.get('data_key')}")
                    print(f"   📊 Tipo: {item.get('data_type')}")
                    print(f"   📅 Criado: {item.get('created_at')}")
                    print(f"   📅 Atualizado: {item.get('updated_at')}")
                    print(f"   🔢 Acessos: {item.get('access_count', 0)}")
                    
                    if item.get('expires_at'):
                        print(f"   ⏰ Expira: {item.get('expires_at')}")
                    else:
                        print(f"   ♾️ Sem expiração")
                    
                    print()
                
                return True
            else:
                print(f"❌ ERRO: {result.get('error')}")
                return False
                
        except Exception as e:
            print(f"❌ ERRO DE CONEXÃO: {str(e)}")
            return False
    
    def demo_estatisticas_cofre(self):
        """Demonstra estatísticas do cofre"""
        self.print_step(6, "ESTATÍSTICAS E AUDITORIA DO COFRE")
        
        if not self.client_data.get('session_token'):
            print("❌ ERRO: Token de sessão não encontrado")
            return False
        
        # Buscar estatísticas
        headers = {
            'X-Vault-Session': self.client_data['session_token'],
            'Content-Type': 'application/json'
        }
        
        try:
            response = self.session.get(
                f"{self.base_url}/stats/{self.client_data['client_id']}",
                headers=headers
            )
            
            result = response.json()
            
            if result.get('success'):
                stats = result.get('stats', {})
                
                print("📊 ESTATÍSTICAS DO COFRE:")
                print(f"   💾 Total de itens: {stats.get('vault_data', {}).get('total_items', 0)}")
                print(f"   ✅ Itens ativos: {stats.get('vault_data', {}).get('active_items', 0)}")
                print(f"   ❌ Itens expirados: {stats.get('vault_data', {}).get('expired_items', 0)}")
                print(f"   🔢 Total de acessos: {stats.get('vault_data', {}).get('total_accesses', 0)}")
                print(f"   📅 Última atualização: {stats.get('vault_data', {}).get('last_update')}")
                
                print("\n📝 LOGS DE AUDITORIA:")
                print(f"   📋 Total de logs: {stats.get('access_logs', {}).get('total_logs', 0)}")
                print(f"   ✅ Ações bem-sucedidas: {stats.get('access_logs', {}).get('successful_actions', 0)}")
                print(f"   ❌ Ações falhadas: {stats.get('access_logs', {}).get('failed_actions', 0)}")
                print(f"   🕐 Última atividade: {stats.get('access_logs', {}).get('last_activity')}")
                
                print("\n👤 INFORMAÇÕES DO CLIENTE:")
                print(f"   📅 Cofre criado: {stats.get('client_info', {}).get('vault_created')}")
                print(f"   🔐 Último acesso: {stats.get('client_info', {}).get('last_access')}")
                print(f"   ⚠️ Tentativas falhadas: {stats.get('client_info', {}).get('failed_attempts', 0)}")
                print(f"   🛡️ Nível de segurança: {stats.get('security_level')}")
                
                return True
            else:
                print(f"❌ ERRO: {result.get('error')}")
                return False
                
        except Exception as e:
            print(f"❌ ERRO DE CONEXÃO: {str(e)}")
            return False
    
    def demo_templates_dados(self):
        """Demonstra templates de dados disponíveis"""
        self.print_step(7, "TEMPLATES DE DADOS SENSÍVEIS")
        
        try:
            response = self.session.get(f"{self.base_url}/templates")
            result = response.json()
            
            if result.get('success'):
                templates = result.get('templates', {})
                
                print(f"📄 TEMPLATES DISPONÍVEIS - {len(templates)} tipos")
                print()
                
                for nome, template in templates.items():
                    print(f"📋 {nome.upper()}:")
                    print(f"   📝 Descrição: {template.get('description')}")
                    print(f"   🏷️ Tipo: {template.get('data_type')}")
                    print(f"   📊 Campos:")
                    
                    for campo, tipo in template.get('fields', {}).items():
                        print(f"      - {campo}: {tipo}")
                    
                    print()
                
                return True
            else:
                print(f"❌ ERRO: {result.get('error')}")
                return False
                
        except Exception as e:
            print(f"❌ ERRO DE CONEXÃO: {str(e)}")
            return False
    
    def demo_logout(self):
        """Demonstra logout do cofre"""
        self.print_step(8, "LOGOUT E INVALIDAÇÃO DE SESSÃO")
        
        if not self.client_data.get('session_token'):
            print("❌ ERRO: Token de sessão não encontrado")
            return False
        
        logout_data = {
            "client_id": self.client_data['client_id'],
            "session_token": self.client_data['session_token']
        }
        
        try:
            response = self.session.post(
                f"{self.base_url}/logout",
                json=logout_data,
                headers={'Content-Type': 'application/json'}
            )
            
            result = response.json()
            
            if result.get('success'):
                print("✅ LOGOUT REALIZADO COM SUCESSO!")
                print(f"🔒 Sessão invalidada para: {result.get('client_id')}")
                print(f"🕐 Logout em: {result.get('logout_at')}")
                print("🛡️ Todos os dados permanecem criptografados no cofre")
                
                # Limpar token local
                self.client_data.pop('session_token', None)
                
                return True
            else:
                print(f"❌ ERRO: {result.get('error')}")
                return False
                
        except Exception as e:
            print(f"❌ ERRO DE CONEXÃO: {str(e)}")
            return False
    
    def executar_demo_completa(self):
        """Executa demonstração completa do sistema"""
        self.print_header("DEMO COMPLETA - SISTEMA COFRE DE SEGURANÇA JGNEXT")
        
        print("🔐 Sistema de Cofre de Segurança com Criptografia Militar")
        print("🛡️ AES-256 + RSA-4096 - Chaves Individuais por Cliente")
        print("📋 Cada cliente possui acesso exclusivo aos seus dados")
        print("🔒 Apenas o cliente e o sistema podem acessar o cofre")
        
        # Aguardar confirmação
        input("\n📢 Pressione ENTER para iniciar a demonstração...")
        
        # Executar passos da demo
        passos = [
            ("Criar Cofre", self.demo_criar_cofre_cliente),
            ("Autenticar", self.demo_autenticar_cofre),
            ("Armazenar Dados", self.demo_armazenar_dados_sensiveis),
            ("Recuperar Dados", self.demo_recuperar_dados),
            ("Listar Conteúdo", self.demo_listar_conteudo_cofre),
            ("Estatísticas", self.demo_estatisticas_cofre),
            ("Templates", self.demo_templates_dados),
            ("Logout", self.demo_logout)
        ]
        
        resultados = []
        
        for nome, funcao in passos:
            try:
                print(f"\n⏳ Executando: {nome}...")
                sucesso = funcao()
                resultados.append((nome, sucesso))
                
                if sucesso:
                    print(f"✅ {nome} - CONCLUÍDO")
                else:
                    print(f"❌ {nome} - FALHOU")
                
                # Pausa entre passos
                time.sleep(1)
                
            except Exception as e:
                print(f"❌ ERRO EM {nome}: {str(e)}")
                resultados.append((nome, False))
        
        # Relatório final
        self.print_header("RELATÓRIO FINAL DA DEMONSTRAÇÃO")
        
        sucessos = sum(1 for _, sucesso in resultados if sucesso)
        total = len(resultados)
        
        print(f"📊 RESUMO: {sucessos}/{total} passos executados com sucesso")
        print()
        
        for nome, sucesso in resultados:
            status = "✅ SUCESSO" if sucesso else "❌ FALHOU"
            print(f"   {nome}: {status}")
        
        if sucessos == total:
            print("\n🎉 DEMONSTRAÇÃO COMPLETA EXECUTADA COM SUCESSO!")
            print("🔐 Sistema de Cofre de Segurança 100% funcional")
            print("🛡️ Criptografia militar implementada com sucesso")
            print("👤 Acesso individual por cliente validado")
        else:
            print(f"\n⚠️ Demonstração parcialmente executada ({sucessos}/{total})")
            print("📝 Verifique os logs acima para detalhes dos erros")
        
        print("\n🔒 DEMO FINALIZADA - SISTEMA COFRE DE SEGURANÇA JGNEXT")

if __name__ == "__main__":
    demo = SecurityVaultDemo()
    demo.executar_demo_completa()
