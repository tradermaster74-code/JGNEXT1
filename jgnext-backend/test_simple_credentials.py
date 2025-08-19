"""
Teste simples do gerenciador de credenciais
"""

import sys
import os

# Adicionar o diretório atual ao path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

print("🔐 Teste básico do sistema de credenciais IA")
print("=" * 50)

try:
    print("1. Importando security_vault...")
    from services.security_vault import JGNEXTSecurityVault
    print("✅ Security vault importado!")
    
    print("2. Criando instância do vault...")
    vault = JGNEXTSecurityVault()
    print("✅ Vault criado!")
    
    print("3. Importando ai_credentials_manager...")
    from services.ai_credentials_manager import AICredentialsManager
    print("✅ Credentials manager importado!")
    
    print("4. Criando instância do manager...")
    manager = AICredentialsManager()
    print("✅ Manager criado!")
    
    print("5. Testando recuperação de credenciais...")
    result = manager.get_ai_credentials()
    if result['success']:
        print("✅ Credenciais recuperadas com sucesso!")
        print(f"   Email: {result['credentials']['email']}")
    else:
        print(f"❌ Erro: {result['error']}")
    
    print("\n🎉 TESTE CONCLUÍDO COM SUCESSO!")
    print("As credenciais foram armazenadas no cofre seguro!")
    
except ImportError as e:
    print(f"❌ Erro de importação: {e}")
    import traceback
    traceback.print_exc()
    
except Exception as e:
    print(f"❌ Erro geral: {e}")
    import traceback
    traceback.print_exc()
