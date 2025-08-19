#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para testar o endpoint dos agentes com pinguins
"""

import requests
import json

def test_penguins_endpoint():
    """Testa o endpoint dos agentes com pinguins"""
    
    try:
        print("🐧 Testando endpoint dos agentes com pinguins...")
        
        # Testar endpoint
        response = requests.get("http://localhost:5000/api/agents/penguins")
        
        if response.status_code == 200:
            data = response.json()
            
            if data.get('success'):
                agents = data.get('agents', [])
                logo_url = data.get('logo_url')
                
                print(f"✅ Endpoint funcionando! {len(agents)} agentes encontrados")
                print(f"🎨 Logo: {logo_url}")
                print("\n🐧 Agentes e seus pinguins:")
                
                for agent in agents:
                    print(f"   • {agent['name']}")
                    print(f"     - Papel: {agent['role']}")
                    print(f"     - Pinguim: {agent['penguin_image']}")
                    print(f"     - Cor: {agent['color']}")
                    print(f"     - Skills: {agent['skills_count']}")
                    print(f"     - Email: {agent.get('email', 'N/A')}")
                    print()
                
                return True
            else:
                print(f"❌ Erro na resposta: {data.get('error')}")
                return False
        else:
            print(f"❌ Falha na requisição: {response.status_code}")
            print(f"Resposta: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Servidor não está rodando. Inicie com: python app.py")
        return False
    except Exception as e:
        print(f"❌ Erro: {str(e)}")
        return False

def test_dashboard_endpoint():
    """Testa o endpoint do dashboard atualizado"""
    
    try:
        print("\n📊 Testando endpoint do dashboard...")
        
        response = requests.get("http://localhost:5000/api/dashboard")
        
        if response.status_code == 200:
            data = response.json()
            agents = data.get('agents', [])
            
            print(f"✅ Dashboard funcionando! {len(agents)} agentes")
            
            for agent in agents:
                print(f"   • {agent['name']} ({agent['role']}) - {agent['specialty']}")
            
            return True
        else:
            print(f"❌ Dashboard falhou: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Erro no dashboard: {str(e)}")
        return False

if __name__ == "__main__":
    print("🚀 Testando endpoints dos pinguins...")
    
    success1 = test_penguins_endpoint()
    success2 = test_dashboard_endpoint()
    
    if success1 and success2:
        print("\n🎉 Todos os testes passaram!")
        print("\n📋 URLs disponíveis:")
        print("   • http://localhost:5000/api/agents/penguins - Agentes com pinguins")
        print("   • http://localhost:5000/api/dashboard - Dashboard com dados dos agentes")
        print("   • http://localhost:5000/static/penguin1.png - Pinguim 1 (Luna)")
        print("   • http://localhost:5000/static/penguin2.png - Pinguim 2 (Diego)")
        print("   • http://localhost:5000/static/penguin3.png - Pinguim 3 (Valen)")
        print("   • http://localhost:5000/static/penguin4.png - Pinguim 4 (Iris)")
        print("   • http://localhost:5000/static/penguin5.png - Pinguim 5 (Humberto)")
        print("   • http://localhost:5000/static/penguin6.png - Pinguim 6 (Gabriel)")
        print("   • http://localhost:5000/static/jgnext_logo_dark.png - Logo")
    else:
        print("\n❌ Alguns testes falharam.")
