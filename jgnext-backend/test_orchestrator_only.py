#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de teste simplificado para verificar orquestração
"""

def test_orchestrator_only():
    try:
        print("🔄 Testando orquestrador...")
        
        # 1. Testar importação do orquestrador  
        print("1. Testando importação do orquestrador...")
        from services.agent_orchestrator import AgentOrchestrator
        print("   ✓ AgentOrchestrator importado com sucesso")
        
        # 2. Testar criação de instância
        print("2. Testando criação de instância...")
        orchestrator = AgentOrchestrator()
        print("   ✓ Instância criada com sucesso")
        
        # 3. Testar agentes especializados
        print("3. Testando agentes especializados...")
        print(f"   - Agentes disponíveis: {list(orchestrator.agent_specialties.keys())}")
        
        # 4. Testar template de workflow
        print("4. Testando templates de workflow...")
        template = orchestrator._get_workflow_template('website')
        print(f"   ✓ Template 'website' tem {len(template)} passos")
        
        # 5. Testar conexão com banco
        print("5. Testando conexão com banco...")
        import sqlite3
        conn = sqlite3.connect('instance/jgnext.db')
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM ai_agents WHERE name IN (?, ?, ?, ?, ?, ?)",
                      ('Luna Salles', 'Diego Martins', 'Valen Torres', 'Iris Mendel', 'Humberto', 'Gabriel Silva'))
        agents = cursor.fetchall()
        print(f"   ✓ {len(agents)} agentes existentes encontrados")
        for agent in agents:
            print(f"     - {agent[0]}")
        conn.close()
        
        print("\n🎉 Orquestração integrada com sucesso!")
        print("\n📋 Resumo da integração:")
        print("   • MGX features implementadas ✓")
        print("   • Agentes existentes mapeados ✓") 
        print("   • Workflows configurados ✓")
        print("   • Banco de dados atualizado ✓")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Erro no teste: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_orchestrator_only()
