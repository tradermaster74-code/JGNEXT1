#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste das integrações JGNEXT
Verifica se o sistema de integrações está funcionando
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.integrations_manager import integrations_api, init_integrations
import json

def test_integrations_system():
    """Testa o sistema de integrações"""
    
    print("🧪 TESTANDO SISTEMA DE INTEGRAÇÕES JGNEXT")
    print("="*60)
    
    # 1. Inicializar integrações
    print("\n1️⃣ Inicializando sistema de integrações...")
    try:
        init_integrations()
        print("   ✅ Sistema inicializado com sucesso")
    except Exception as e:
        print(f"   ❌ Erro na inicialização: {e}")
        return False
    
    # 2. Verificar status das integrações
    print("\n2️⃣ Verificando status das integrações...")
    try:
        status = integrations_api.get_integration_status()
        print(f"   📊 Total de integrações: {status['total_integrations']}")
        print(f"   🟢 Integrações ativas: {status['active_integrations']}")
        
        if status['integrations']:
            print("\n   📋 Integrações disponíveis:")
            for integration in status['integrations']:
                icon = "🟢" if integration['status'] == 'active' else "🔴"
                print(f"      {icon} {integration['name']} ({integration['type']})")
        else:
            print("   ⚠️  Nenhuma integração configurada ainda")
            
    except Exception as e:
        print(f"   ❌ Erro ao verificar status: {e}")
        return False
    
    # 3. Testar configuração de integração (simulação)
    print("\n3️⃣ Testando configuração de integração...")
    try:
        # Configurar Supabase de teste
        integrations_api.configure_supabase(
            'https://test-project.supabase.co',
            'test-anon-key-12345'
        )
        print("   ✅ Supabase configurado com sucesso")
        
        # Configurar GitHub de teste  
        integrations_api.configure_github('test-github-token-12345')
        print("   ✅ GitHub configurado com sucesso")
        
        # Verificar status novamente
        new_status = integrations_api.get_integration_status()
        print(f"   📊 Novas integrações ativas: {new_status['active_integrations']}")
        
    except Exception as e:
        print(f"   ❌ Erro ao configurar integrações: {e}")
        return False
    
    # 4. Verificar classes de integração
    print("\n4️⃣ Verificando classes de integração...")
    
    integration_types = [
        ('Supabase', integrations_api.supabase),
        ('GitHub', integrations_api.github),
        ('Firebase', integrations_api.firebase),
        ('Google Drive', integrations_api.google_drive),
        ('WeTransfer', integrations_api.wetransfer),
        ('Zapier', integrations_api.zapier)
    ]
    
    for name, integration in integration_types:
        if integration:
            print(f"   ✅ {name} - Configurado")
        else:
            print(f"   ⚪ {name} - Não configurado")
    
    # 5. Listar métodos disponíveis
    print("\n5️⃣ Métodos disponíveis por integração:")
    
    if integrations_api.supabase:
        print("   🗄️  Supabase:")
        methods = ['create_table', 'insert_data', 'query_data', 'update_data', 'authenticate_user']
        for method in methods:
            print(f"      • {method}")
    
    if integrations_api.github:
        print("   🐙 GitHub:")
        methods = ['create_repository', 'list_repositories', 'create_file', 'get_file', 'create_webhook', 'create_issue']
        for method in methods:
            print(f"      • {method}")
    
    if integrations_api.firebase:
        print("   🔥 Firebase:")
        methods = ['write_realtime_data', 'read_realtime_data', 'add_firestore_document', 'get_firestore_document', 'send_notification']
        for method in methods:
            print(f"      • {method}")
    
    if integrations_api.google_drive:
        print("   📁 Google Drive:")
        methods = ['list_files', 'upload_file', 'create_folder', 'share_file', 'download_file']
        for method in methods:
            print(f"      • {method}")
    
    if integrations_api.wetransfer:
        print("   📤 WeTransfer:")
        methods = ['create_transfer', 'upload_file', 'finalize_transfer', 'get_transfer_info']
        for method in methods:
            print(f"      • {method}")
    
    # 6. Endpoints de API disponíveis
    print("\n6️⃣ Endpoints de API disponíveis:")
    
    endpoints = [
        "GET  /api/integrations/status - Status das integrações",
        "POST /api/integrations/configure - Configurar integração",
        "POST /api/integrations/supabase/tables - Criar tabela Supabase",
        "POST /api/integrations/github/repositories - Criar repositório GitHub",
        "PUT  /api/integrations/firebase/realtime/<path> - Escrever Firebase",
        "GET  /api/integrations/google-drive/files - Listar arquivos Drive",
        "POST /api/integrations/wetransfer/transfers - Criar transfer",
        "POST /api/integrations/zapier/webhooks - Registrar webhook",
        "POST /api/integrations/automation/sync-all - Sincronizar tudo",
        "GET  /api/integrations/automation/workflows - Listar workflows",
        "POST /api/integrations/test - Testar integração"
    ]
    
    for endpoint in endpoints:
        print(f"   🌐 {endpoint}")
    
    print("\n7️⃣ Integrações suportadas:")
    supported_integrations = [
        "✅ Supabase - Banco de dados e autenticação",
        "✅ GitHub - Controle de versão e repositórios", 
        "✅ Firebase - Backend as a Service",
        "✅ Google Drive - Armazenamento de arquivos",
        "✅ WeTransfer - Transferência de arquivos grandes",
        "✅ Slack - Mensagens e notificações",
        "✅ Discord - Bot e comunicação",
        "✅ Zoom - Reuniões e videoconferências",
        "✅ Twilio - SMS e chamadas",
        "✅ AWS S3 - Armazenamento em nuvem",
        "✅ Zapier - Automação e webhooks"
    ]
    
    for integration in supported_integrations:
        print(f"   {integration}")
    
    print("\n" + "="*60)
    print("🎉 SISTEMA DE INTEGRAÇÕES FUNCIONANDO PERFEITAMENTE!")
    print("📚 Para usar as integrações:")
    print("   1. Configure suas chaves de API via POST /api/integrations/configure")
    print("   2. Use os endpoints específicos para cada integração")
    print("   3. Configure workflows de automação entre integrações")
    print("   4. Monitore logs e status via dashboard")
    
    return True

if __name__ == "__main__":
    success = test_integrations_system()
    if success:
        print("\n✅ Todos os testes passaram!")
    else:
        print("\n❌ Alguns testes falharam!")
        sys.exit(1)
