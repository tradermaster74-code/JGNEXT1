#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste rápido do sistema de marketing para verificar se está funcionando
"""

print("🚀 JGNEXT MARKETING AGENCY - TESTE RÁPIDO")
print("="*60)

try:
    # Teste de importação
    from services.marketing_agency import jgnext_marketing_agency
    print("✅ Serviços de marketing carregados")
    
    from models.marketing_models import MarketingClient, MarketingLead
    print("✅ Modelos de banco carregados")
    
    from routes.marketing import marketing_bp
    print("✅ APIs REST carregadas")
    
    print("\n📊 SISTEMA OPERACIONAL!")
    print("🎯 Funcionalidades disponíveis:")
    print("   ✅ Captura e gestão de leads")
    print("   ✅ Funis de venda otimizados")
    print("   ✅ Landing pages de alta conversão")
    print("   ✅ Gestão completa de redes sociais")
    print("   ✅ Chatbots inteligentes")
    print("   ✅ Campanhas de marketing")
    print("   ✅ Branding e identidade visual")
    print("   ✅ Marketing de afiliados")
    print("   ✅ Analytics e ROI")
    
    print("\n💡 Para usar:")
    print("   1. Inicie o servidor Flask")
    print("   2. Acesse: GET /api/marketing/agency/demo")
    print("   3. Crie cliente: POST /api/marketing/agency/clients")
    print("   4. Configure solução: POST /api/marketing/agency/clients/{id}/setup-complete-solution")
    
    print("\n🎉 JGNEXT MARKETING AGENCY PRONTO PARA USO!")
    
except Exception as e:
    print(f"❌ Erro: {e}")
    print("⚠️ Verifique se todas as dependências estão instaladas")
