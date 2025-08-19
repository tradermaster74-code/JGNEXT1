#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para testar os endpoints MGX com agentes existentes
"""

import requests
import json
import time

BASE_URL = "http://localhost:5000"

def test_mgx_endpoints():
    """Testa os endpoints MGX implementados"""
    
    print("🚀 Testando endpoints MGX com agentes existentes...")
    
    # Aguardar servidor inicializar
    print("⏳ Aguardando servidor...")
    time.sleep(3)
    
    try:
        # 1. Testar health check
        print("\n1. Testando health check...")
        response = requests.get(f"{BASE_URL}/api/health")
        if response.status_code == 200:
            print("   ✓ Health check OK")
        else:
            print(f"   ❌ Health check falhou: {response.status_code}")
            
        # 2. Testar criação de projeto de orquestração
        print("\n2. Testando criação de projeto...")
        project_data = {
            "project_type": "website",
            "requirements": {
                "title": "Site de Teste",
                "description": "Website simples para testar orquestração",
                "features": ["responsive", "seo"]
            }
        }
        
        response = requests.post(
            f"{BASE_URL}/api/orchestrator/projects",
            json=project_data,
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code == 201:
            project_id = response.json().get('project_id')
            print(f"   ✓ Projeto criado: {project_id}")
            
            # 3. Testar listagem de projetos
            print("\n3. Testando listagem de projetos...")
            response = requests.get(f"{BASE_URL}/api/orchestrator/projects")
            if response.status_code == 200:
                projects = response.json()
                print(f"   ✓ {len(projects)} projetos encontrados")
            else:
                print(f"   ❌ Listagem falhou: {response.status_code}")
                
            # 4. Testar status do projeto
            print("\n4. Testando status do projeto...")
            response = requests.get(f"{BASE_URL}/api/orchestrator/projects/{project_id}/status")
            if response.status_code == 200:
                status = response.json()
                print(f"   ✓ Status: {status.get('status', 'N/A')}")
            else:
                print(f"   ❌ Status falhou: {response.status_code}")
                
        else:
            print(f"   ❌ Criação do projeto falhou: {response.status_code}")
            print(f"   Resposta: {response.text}")
            
        # 5. Testar desenvolvimento natural
        print("\n5. Testando desenvolvimento natural...")
        natural_data = {
            "message": "Crie um site simples para uma padaria",
            "context": {}
        }
        
        response = requests.post(
            f"{BASE_URL}/api/natural-development/chat",
            json=natural_data,
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"   ✓ Resposta recebida: {result.get('response', 'N/A')[:100]}...")
        else:
            print(f"   ❌ Desenvolvimento natural falhou: {response.status_code}")
            
        # 6. Testar colaboração entre agentes
        print("\n6. Testando colaboração entre agentes...")
        response = requests.get(f"{BASE_URL}/api/orchestrator/agents/collaboration")
        if response.status_code == 200:
            collabs = response.json()
            print(f"   ✓ {len(collabs)} colaborações encontradas")
        else:
            print(f"   ❌ Colaboração falhou: {response.status_code}")
            
        print("\n🎉 Testes dos endpoints MGX concluídos!")
        
    except requests.exceptions.ConnectionError:
        print("❌ Não foi possível conectar ao servidor. Certifique-se que está rodando em localhost:5000")
    except Exception as e:
        print(f"❌ Erro durante os testes: {str(e)}")

if __name__ == "__main__":
    test_mgx_endpoints()
