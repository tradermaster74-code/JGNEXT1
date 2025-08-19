#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de teste para verificar se o sistema de orquestração está funcionando
"""

def test_orchestrator():
    try:
        # 1. Testar importação do app
        print("1. Testando importação do app...")
        import app
        print("   ✓ App importado com sucesso")
        
        # 2. Testar importação do orquestrador  
        print("2. Testando importação do orquestrador...")
        from services.agent_orchestrator import AgentOrchestrator
        print("   ✓ AgentOrchestrator importado com sucesso")
        
        # 3. Testar criação de instância
        print("3. Testando criação de instância...")
        orchestrator = AgentOrchestrator()
        print("   ✓ Instância criada com sucesso")
        
        # 4. Testar agentes especializados
        print("4. Testando agentes especializados...")
        print(f"   - Agentes disponíveis: {list(orchestrator.agent_specialties.keys())}")
        
        # 5. Testar conexão com banco
        print("5. Testando conexão com banco...")
        import sqlite3
        conn = sqlite3.connect('instance/jgnext.db')
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM ai_agents")
        count = cursor.fetchone()[0]
        print(f"   ✓ Banco conectado - {count} agentes encontrados")
        conn.close()
        
        print("\n🎉 Todos os testes passaram! Sistema integrado com sucesso!")
        return True
        
    except Exception as e:
        print(f"\n❌ Erro no teste: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🚀 Testando integração MGX com agentes existentes...")
    test_orchestrator()
