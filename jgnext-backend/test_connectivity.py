"""
🧪 JGNEXT - Script de Teste de Backend
Verifica se o backend está funcionando corretamente
"""

import requests
import json
import time
import sys

def test_endpoint(url, description):
    """Testa um endpoint específico"""
    print(f"🔍 Testando: {description}")
    print(f"   URL: {url}")
    
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Sucesso: {response.status_code}")
            print(f"   📄 Resposta: {json.dumps(data, indent=2)[:200]}...")
            return True
        else:
            print(f"   ❌ Erro HTTP: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print(f"   ❌ Erro: Conexão recusada - servidor não está rodando?")
        return False
    except requests.exceptions.Timeout:
        print(f"   ❌ Erro: Timeout - servidor muito lento")
        return False
    except Exception as e:
        print(f"   ❌ Erro: {str(e)}")
        return False

def main():
    """Função principal de teste"""
    print("="*60)
    print("🧪 JGNEXT Backend - Teste de Conectividade")
    print("="*60)
    
    base_url = "http://localhost:5000"
    
    # Lista de endpoints para testar
    endpoints = [
        (f"{base_url}/", "Página inicial"),
        (f"{base_url}/api/test", "Endpoint de teste"),
        (f"{base_url}/api/agents", "Lista de agentes"),
        (f"{base_url}/api/metrics", "Métricas do sistema")
    ]
    
    results = []
    
    print(f"🌐 Testando servidor: {base_url}")
    print()
    
    for url, description in endpoints:
        success = test_endpoint(url, description)
        results.append((description, success))
        print()
        time.sleep(0.5)
    
    # Resumo dos resultados
    print("="*60)
    print("📊 RESUMO DOS TESTES")
    print("="*60)
    
    success_count = 0
    for description, success in results:
        status = "✅ PASSOU" if success else "❌ FALHOU"
        print(f"{status} - {description}")
        if success:
            success_count += 1
    
    print()
    print(f"📈 Resultado: {success_count}/{len(results)} testes passaram")
    
    if success_count == len(results):
        print("🎉 Todos os testes passaram! Backend está funcionando.")
        return True
    else:
        print("⚠️  Alguns testes falharam. Verifique se o servidor está rodando.")
        return False

def check_server_running():
    """Verifica se o servidor está rodando"""
    try:
        response = requests.get("http://localhost:5000/", timeout=2)
        return True
    except:
        return False

if __name__ == "__main__":
    if not check_server_running():
        print("❌ Servidor não está rodando na porta 5000")
        print("💡 Execute primeiro: python minimal_backend.py")
        print("🔄 Ou: python test_backend.py")
        sys.exit(1)
    
    success = main()
    sys.exit(0 if success else 1)
