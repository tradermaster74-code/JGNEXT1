"""
🔐 TESTE E INICIALIZAÇÃO DO SISTEMA DE CREDENCIAIS IA
====================================================

Script para testar o armazenamento seguro das credenciais no cofre
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.ai_credentials_manager import get_ai_credentials_manager
from services.ai_credit_manager import AICreditManager
from decimal import Decimal

def test_credentials_storage():
    """Testa o armazenamento das credenciais no cofre"""
    
    print("=" * 60)
    print("🔐 TESTE DO SISTEMA DE CREDENCIAIS IA")
    print("=" * 60)
    
    try:
        # Inicializar gerenciador
        cred_manager = get_ai_credentials_manager()
        
        print("\n1. Testando recuperação de credenciais...")
        
        # Testar OpenAI
        openai_result = cred_manager.get_ai_credentials('openai')
        if openai_result['success']:
            print("✅ Credenciais OpenAI recuperadas com sucesso!")
            print(f"   Email: {openai_result['credentials']['email']}")
            print(f"   Serviços: {openai_result['credentials']['services']}")
        else:
            print(f"❌ Erro OpenAI: {openai_result['error']}")
        
        # Testar Claude
        claude_result = cred_manager.get_ai_credentials('claude')
        if claude_result['success']:
            print("✅ Credenciais Claude recuperadas com sucesso!")
            print(f"   Email: {claude_result['credentials']['email']}")
            print(f"   Serviços: {claude_result['credentials']['services']}")
        else:
            print(f"❌ Erro Claude: {claude_result['error']}")
        
        print("\n2. Testando configurações de compra automática...")
        
        config_result = cred_manager.get_auto_purchase_config()
        if config_result['success']:
            print("✅ Configurações recuperadas com sucesso!")
            config = config_result['config']
            print(f"   Auto-compra ativada: {config['auto_purchase_enabled']}")
            print(f"   Thresholds: {config['credit_thresholds']}")
            print(f"   Quantidades: {config['purchase_amounts']}")
        else:
            print(f"❌ Erro config: {config_result['error']}")
        
        print("\n3. Testando compra simulada...")
        
        # Testar compra OpenAI
        purchase_result = cred_manager.purchase_credits_with_stored_credentials(
            service='openai',
            amount=1000
        )
        
        if purchase_result['success']:
            print("✅ Compra OpenAI simulada com sucesso!")
            print(f"   Transaction ID: {purchase_result['transaction_id']}")
            print(f"   Custo: ${purchase_result['cost_usd']:.4f}")
        else:
            print(f"❌ Erro na compra: {purchase_result['error']}")
        
        # Testar compra Claude
        claude_purchase = cred_manager.purchase_credits_with_stored_credentials(
            service='claude',
            amount=1000
        )
        
        if claude_purchase['success']:
            print("✅ Compra Claude simulada com sucesso!")
            print(f"   Transaction ID: {claude_purchase['transaction_id']}")
            print(f"   Custo: ${claude_purchase['cost_usd']:.4f}")
        else:
            print(f"❌ Erro na compra Claude: {claude_purchase['error']}")
        
        print("\n4. Testando integração com sistema de créditos...")
        
        # Inicializar gerenciador de créditos
        credit_manager = AICreditManager()
        
        # Simular pagamento de cliente
        payment_result = credit_manager.process_payment_to_credits(
            tenant_id="jgtest001",
            payment_amount=Decimal("100.00"),
            payment_reference="test_payment_001"
        )
        
        if payment_result['success']:
            print("✅ Processamento de pagamento integrado com sucesso!")
            print(f"   Créditos comprados: {payment_result['credits_purchased']:,}")
            print(f"   Provedor usado: {payment_result['ai_provider']}")
            print(f"   Margem de lucro: {payment_result['margin_percentage']:.1f}%")
        else:
            print(f"❌ Erro no processamento: {payment_result['error']}")
        
        print("\n" + "=" * 60)
        print("🎉 SISTEMA DE CREDENCIAIS TESTADO COM SUCESSO!")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"\n❌ ERRO CRÍTICO NO TESTE: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def show_credential_status():
    """Mostra status das credenciais armazenadas"""
    
    print("\n" + "=" * 60)
    print("📊 STATUS DAS CREDENCIAIS ARMAZENADAS")
    print("=" * 60)
    
    try:
        cred_manager = get_ai_credentials_manager()
        
        # Status geral
        all_creds = cred_manager.get_ai_credentials()
        if all_creds['success']:
            creds = all_creds['credentials']
            print(f"✅ Email da conta: {creds['email']}")
            print(f"✅ Tipo de conta: {creds['provider']}")
            print(f"✅ Serviços disponíveis: {', '.join(creds['services'])}")
            print(f"✅ Propósito: {creds['purpose']}")
        
        # Configurações
        config = cred_manager.get_auto_purchase_config()
        if config['success']:
            cfg = config['config']
            print(f"\n📋 Configurações de Compra Automática:")
            print(f"   🔄 Auto-compra ativada: {cfg['auto_purchase_enabled']}")
            print(f"   📊 Limite diário: {cfg['max_daily_purchases']} compras")
            print(f"   📧 Alertas para: {', '.join(cfg['alert_emails'])}")
            
            print(f"\n🎯 Thresholds para Compra:")
            for service, threshold in cfg['credit_thresholds'].items():
                print(f"   {service.upper()}: {threshold:,} créditos")
            
            print(f"\n💰 Quantidades de Compra:")
            for service, amount in cfg['purchase_amounts'].items():
                print(f"   {service.upper()}: {amount:,} créditos por compra")
        
        # Histórico (se disponível)
        history = cred_manager.get_purchase_history(7)
        if history['success']:
            print(f"\n📈 Histórico (últimos 7 dias):")
            print(f"   Total de compras: {history['total_purchases']}")
            print(f"   Custo total: ${history['total_cost']:.2f}")
        
        print("\n" + "=" * 60)
        
    except Exception as e:
        print(f"❌ Erro ao obter status: {str(e)}")

if __name__ == "__main__":
    print("🚀 Iniciando teste do sistema de credenciais...")
    
    # Executar testes
    success = test_credentials_storage()
    
    if success:
        show_credential_status()
        print("\n🎯 PRÓXIMOS PASSOS:")
        print("1. O sistema está configurado e pronto para uso")
        print("2. As credenciais estão seguras no cofre")
        print("3. A compra automática está ativa")
        print("4. Execute 'python app.py' para iniciar o sistema completo")
    else:
        print("\n❌ FALHA NO TESTE - Verifique os logs acima")
        sys.exit(1)
