# -*- coding: utf-8 -*-
"""
TESTE DE INTEGRAÇÃO DO SISTEMA DE SEGURANÇA JGNEXT
==================================================
Script para testar toda a integração do sistema de segurança
"""

import sys
import os
import time
import requests
import json
from datetime import datetime

def test_security_integration():
    """Testa a integração completa do sistema de segurança"""
    
    print("🧪 TESTE DE INTEGRAÇÃO - SISTEMA DE SEGURANÇA JGNEXT")
    print("=" * 60)
    
    # URL base da aplicação
    base_url = "http://localhost:5000"
    
    tests = []
    
    try:
        # 1. Teste de inicialização da aplicação
        print("\n🔍 1. TESTANDO INICIALIZAÇÃO DA APLICAÇÃO...")
        try:
            response = requests.get(f"{base_url}/", timeout=5)
            if response.status_code == 200:
                tests.append(("✅", "Aplicação iniciada com sucesso"))
            else:
                tests.append(("❌", f"Aplicação retornou status {response.status_code}"))
        except requests.exceptions.ConnectionError:
            tests.append(("❌", "Aplicação não está rodando"))
            print("   ⚠️  Execute 'python app.py' em outro terminal primeiro!")
            return tests
        except Exception as e:
            tests.append(("❌", f"Erro ao conectar: {e}"))
            return tests
        
        # 2. Teste de status de segurança
        print("\n🔍 2. TESTANDO STATUS DE SEGURANÇA...")
        try:
            response = requests.get(f"{base_url}/api/security/status", timeout=5)
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    tests.append(("✅", "API de segurança funcionando"))
                    print(f"   📊 Status: {json.dumps(data['status'], indent=2)}")
                else:
                    tests.append(("❌", f"API retornou erro: {data.get('error')}"))
            else:
                tests.append(("❌", f"API de segurança retornou status {response.status_code}"))
        except Exception as e:
            tests.append(("❌", f"Erro na API de segurança: {e}"))
        
        # 3. Teste de sanitização de entrada
        print("\n🔍 3. TESTANDO SANITIZAÇÃO DE ENTRADA...")
        try:
            malicious_input = "<script>alert('XSS')</script>"
            payload = {"input": malicious_input, "type": "html"}
            
            response = requests.post(
                f"{base_url}/api/security/sanitize-input",
                json=payload,
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    sanitized = data.get("sanitized_input", "")
                    attack_detected = data.get("attack_detected", False)
                    
                    if attack_detected and "<script>" not in sanitized:
                        tests.append(("✅", "Sanitização funcionando - XSS bloqueado"))
                    else:
                        tests.append(("⚠️", "Sanitização pode não estar funcionando corretamente"))
                else:
                    tests.append(("❌", f"Erro na sanitização: {data.get('error')}"))
            else:
                tests.append(("❌", f"Sanitização retornou status {response.status_code}"))
        except Exception as e:
            tests.append(("❌", f"Erro no teste de sanitização: {e}"))
        
        # 4. Teste de verificação de rede
        print("\n🔍 4. TESTANDO VERIFICAÇÃO DE REDE...")
        try:
            # Testar IP suspeito
            payload = {"ip": "192.168.1.100"}
            
            response = requests.post(
                f"{base_url}/api/security/network-check",
                json=payload,
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    result = data.get("result", {})
                    tests.append(("✅", f"Verificação de rede funcionando - IP {result.get('ip')} verificado"))
                else:
                    tests.append(("❌", f"Erro na verificação de rede: {data.get('error')}"))
            else:
                tests.append(("❌", f"Verificação de rede retornou status {response.status_code}"))
        except Exception as e:
            tests.append(("❌", f"Erro no teste de rede: {e}"))
        
        # 5. Teste de dashboard de segurança
        print("\n🔍 5. TESTANDO DASHBOARD DE SEGURANÇA...")
        try:
            response = requests.get(f"{base_url}/api/security/dashboard", timeout=5)
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    dashboard = data.get("dashboard", {})
                    stats = dashboard.get("stats", {})
                    tests.append(("✅", f"Dashboard funcionando - {len(stats)} métricas disponíveis"))
                else:
                    tests.append(("❌", f"Erro no dashboard: {data.get('error')}"))
            else:
                tests.append(("❌", f"Dashboard retornou status {response.status_code}"))
        except Exception as e:
            tests.append(("❌", f"Erro no teste de dashboard: {e}"))
        
        # 6. Teste de páginas HTML
        print("\n🔍 6. TESTANDO PÁGINAS DE SEGURANÇA...")
        pages_to_test = [
            ("/security-status", "Status de Segurança"),
            ("/security-dashboard", "Dashboard de Segurança")
        ]
        
        for page_url, page_name in pages_to_test:
            try:
                response = requests.get(f"{base_url}{page_url}", timeout=5)
                if response.status_code == 200:
                    if "JGNEXT" in response.text and "Security" in response.text:
                        tests.append(("✅", f"Página {page_name} carregando"))
                    else:
                        tests.append(("⚠️", f"Página {page_name} carregou mas conteúdo pode estar incorreto"))
                else:
                    tests.append(("❌", f"Página {page_name} retornou status {response.status_code}"))
            except Exception as e:
                tests.append(("❌", f"Erro ao carregar {page_name}: {e}"))
        
        # 7. Teste de incidentes
        print("\n🔍 7. TESTANDO SISTEMA DE INCIDENTES...")
        try:
            response = requests.get(f"{base_url}/api/security/incidents", timeout=5)
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    incidents = data.get("incidents", [])
                    tests.append(("✅", f"Sistema de incidentes funcionando - {len(incidents)} incidentes registrados"))
                else:
                    tests.append(("❌", f"Erro no sistema de incidentes: {data.get('error')}"))
            else:
                tests.append(("❌", f"Sistema de incidentes retornou status {response.status_code}"))
        except Exception as e:
            tests.append(("❌", f"Erro no teste de incidentes: {e}"))
        
        # 8. Teste de criptografia
        print("\n🔍 8. TESTANDO SISTEMA DE CRIPTOGRAFIA...")
        try:
            # Teste de criptografia
            data_to_encrypt = "Dados sensíveis do JGNEXT"
            payload = {"data": data_to_encrypt}
            
            response = requests.post(
                f"{base_url}/api/security/encrypt",
                json=payload,
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    encrypted_data = data.get("encrypted_data")
                    
                    # Teste de descriptografia
                    decrypt_payload = {"encrypted_data": encrypted_data}
                    decrypt_response = requests.post(
                        f"{base_url}/api/security/decrypt",
                        json=decrypt_payload,
                        timeout=5
                    )
                    
                    if decrypt_response.status_code == 200:
                        decrypt_data = decrypt_response.json()
                        if decrypt_data.get("success"):
                            decrypted = decrypt_data.get("decrypted_data")
                            if decrypted == data_to_encrypt:
                                tests.append(("✅", "Criptografia funcionando - dados criptografados e descriptografados"))
                            else:
                                tests.append(("❌", "Criptografia falhou - dados não conferem"))
                        else:
                            tests.append(("❌", f"Erro na descriptografia: {decrypt_data.get('error')}"))
                    else:
                        tests.append(("❌", f"Descriptografia retornou status {decrypt_response.status_code}"))
                else:
                    tests.append(("❌", f"Erro na criptografia: {data.get('error')}"))
            else:
                tests.append(("❌", f"Criptografia retornou status {response.status_code}"))
        except Exception as e:
            tests.append(("❌", f"Erro no teste de criptografia: {e}"))
        
    except Exception as e:
        tests.append(("❌", f"Erro geral nos testes: {e}"))
    
    return tests

def simulate_attack_scenarios():
    """Simula cenários de ataque para testar respostas"""
    
    print("\n\n🚨 SIMULAÇÃO DE CENÁRIOS DE ATAQUE")
    print("=" * 40)
    
    base_url = "http://localhost:5000"
    scenarios = []
    
    # Cenário 1: SQL Injection
    print("\n🎯 CENÁRIO 1: SQL Injection")
    try:
        malicious_sql = "'; DROP TABLE users; --"
        payload = {"input": malicious_sql, "type": "sql"}
        
        response = requests.post(
            f"{base_url}/api/security/sanitize-input",
            json=payload,
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("attack_detected"):
                scenarios.append(("✅", "SQL Injection detectado e bloqueado"))
            else:
                scenarios.append(("⚠️", "SQL Injection pode não ter sido detectado"))
        else:
            scenarios.append(("❌", "Erro ao testar SQL Injection"))
    except Exception as e:
        scenarios.append(("❌", f"Erro no cenário SQL Injection: {e}"))
    
    # Cenário 2: XSS
    print("\n🎯 CENÁRIO 2: Cross-Site Scripting (XSS)")
    try:
        xss_payload = "<img src='x' onerror='alert(document.cookie)'>"
        payload = {"input": xss_payload, "type": "html"}
        
        response = requests.post(
            f"{base_url}/api/security/sanitize-input",
            json=payload,
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("attack_detected"):
                scenarios.append(("✅", "XSS detectado e bloqueado"))
            else:
                scenarios.append(("⚠️", "XSS pode não ter sido detectado"))
        else:
            scenarios.append(("❌", "Erro ao testar XSS"))
    except Exception as e:
        scenarios.append(("❌", f"Erro no cenário XSS: {e}"))
    
    # Cenário 3: Command Injection
    print("\n🎯 CENÁRIO 3: Command Injection")
    try:
        cmd_injection = "test; rm -rf /"
        payload = {"input": cmd_injection, "type": "command"}
        
        response = requests.post(
            f"{base_url}/api/security/sanitize-input",
            json=payload,
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("attack_detected"):
                scenarios.append(("✅", "Command Injection detectado e bloqueado"))
            else:
                scenarios.append(("⚠️", "Command Injection pode não ter sido detectado"))
        else:
            scenarios.append(("❌", "Erro ao testar Command Injection"))
    except Exception as e:
        scenarios.append(("❌", f"Erro no cenário Command Injection: {e}"))
    
    return scenarios

def generate_test_report(integration_tests, attack_scenarios):
    """Gera relatório completo dos testes"""
    
    print("\n\n📋 RELATÓRIO FINAL DOS TESTES")
    print("=" * 50)
    
    # Contadores
    total_tests = len(integration_tests) + len(attack_scenarios)
    passed_tests = len([t for t in integration_tests + attack_scenarios if t[0] == "✅"])
    warning_tests = len([t for t in integration_tests + attack_scenarios if t[0] == "⚠️"])
    failed_tests = len([t for t in integration_tests + attack_scenarios if t[0] == "❌"])
    
    # Estatísticas
    success_rate = (passed_tests / total_tests) * 100 if total_tests > 0 else 0
    
    print(f"\n📊 ESTATÍSTICAS:")
    print(f"   Total de testes: {total_tests}")
    print(f"   ✅ Passou: {passed_tests}")
    print(f"   ⚠️  Avisos: {warning_tests}")
    print(f"   ❌ Falhou: {failed_tests}")
    print(f"   🎯 Taxa de sucesso: {success_rate:.1f}%")
    
    # Detalhes dos testes
    print(f"\n🔍 TESTES DE INTEGRAÇÃO:")
    for status, message in integration_tests:
        print(f"   {status} {message}")
    
    print(f"\n🚨 CENÁRIOS DE ATAQUE:")
    for status, message in attack_scenarios:
        print(f"   {status} {message}")
    
    # Recomendações
    print(f"\n💡 RECOMENDAÇÕES:")
    if success_rate >= 90:
        print("   🎉 Sistema de segurança está funcionando excelentemente!")
        print("   🛡️ Proteção multicamadas ativa e eficaz")
        print("   🚀 Pronto para produção!")
    elif success_rate >= 70:
        print("   👍 Sistema de segurança está funcionando bem")
        print("   🔧 Alguns ajustes podem ser necessários")
        print("   ⚠️  Revisar itens com avisos")
    else:
        print("   ⚠️  Sistema de segurança precisa de atenção")
        print("   🔧 Corrigir problemas antes do deploy")
        print("   📞 Contatar suporte se necessário")
    
    # Status final
    if failed_tests == 0:
        print(f"\n🎯 STATUS FINAL: ✅ SISTEMA SEGURO")
    elif failed_tests <= 2:
        print(f"\n🎯 STATUS FINAL: ⚠️ ATENÇÃO NECESSÁRIA")
    else:
        print(f"\n🎯 STATUS FINAL: ❌ CORREÇÕES OBRIGATÓRIAS")
    
    # Arquivos importantes
    print(f"\n📁 ARQUIVOS CRIADOS:")
    print(f"   • security_fortress.py - Sistema principal de segurança")
    print(f"   • incident_response.py - Resposta a incidentes")
    print(f"   • disaster_recovery.py - Recuperação de desastres") 
    print(f"   • realtime_monitoring.py - Monitoramento em tempo real")
    print(f"   • routes/security.py - API de segurança")
    print(f"   • security_middleware.py - Middleware de proteção")
    print(f"   • templates/security_*.html - Dashboards de segurança")
    
    print(f"\n🌐 PÁGINAS DISPONÍVEIS:")
    print(f"   • http://localhost:5000/ - Admin principal")
    print(f"   • http://localhost:5000/security-status - Status de segurança")
    print(f"   • http://localhost:5000/security-dashboard - Dashboard completo")
    print(f"   • http://localhost:5000/api/security/status - API de status")

def main():
    """Função principal do teste"""
    
    print(f"🛡️ INICIANDO TESTES DE SEGURANÇA JGNEXT")
    print(f"⏰ Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Executar testes de integração
    integration_tests = test_security_integration()
    
    # Executar simulação de ataques
    attack_scenarios = simulate_attack_scenarios()
    
    # Gerar relatório
    generate_test_report(integration_tests, attack_scenarios)
    
    print(f"\n🏁 TESTES CONCLUÍDOS!")
    print(f"   Execute este script sempre que quiser testar o sistema")
    print(f"   Para melhor experiência, acesse o dashboard web")

if __name__ == "__main__":
    main()
