#!/usr/bin/env python3
"""
Inicializador do Cockpit JGNEXT
Script para iniciar o servidor cockpit e verificar funcionamento
"""

import os
import sys
import time
import subprocess
import requests
import webbrowser

def main():
    """Função principal para iniciar o cockpit"""
    print("🚀 Inicializando Cockpit JGNEXT...")
    
    # Iniciar servidor cockpit em um processo separado
    cockpit_process = subprocess.Popen(
        [sys.executable, "cockpit_server.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    print("✅ Servidor Cockpit iniciado.")
    print("⏳ Aguardando servidor inicializar (5 segundos)...")
    time.sleep(5)
    
    # Verificar se o servidor está respondendo
    try:
        response = requests.get('http://localhost:8080/api/cockpit/status')
        if response.status_code == 200:
            print("✅ Servidor Cockpit respondendo corretamente.")
        else:
            print(f"⚠️ Servidor respondendo com código inesperado: {response.status_code}")
    except Exception as e:
        print(f"❌ Erro ao verificar servidor: {e}")
    
    # Testar API de chat
    try:
        chat_response = requests.post(
            'http://localhost:8080/api/cockpit/agents/gabriel/chat',
            json={"message": "Teste automático do chat profissional"}
        )
        if chat_response.status_code == 200:
            print("✅ API de chat profissional funcionando corretamente.")
            print(f"📝 Resposta: {chat_response.json().get('response', 'Sem resposta')}")
        else:
            print(f"⚠️ API de chat respondendo com código inesperado: {chat_response.status_code}")
    except Exception as e:
        print(f"❌ Erro ao testar API de chat: {e}")
    
    # Criar pasta de uploads se não existir
    try:
        if not os.path.exists('uploads'):
            os.makedirs('uploads')
            print("✅ Pasta de uploads criada")
    except Exception as e:
        print(f"⚠️ Erro ao criar pasta de uploads: {e}")
    
    # Testar API de upload
    try:
        test_file = os.path.join(os.path.dirname(__file__), 'cockpit_server.py')
        if os.path.exists(test_file):
            files = {'file': ('test.py', open(test_file, 'rb'), 'text/plain')}
            upload_response = requests.post('http://localhost:8080/api/cockpit/upload', files=files)
            if upload_response.status_code == 200:
                print("✅ API de upload funcionando corretamente.")
            else:
                print(f"⚠️ API de upload respondendo com código inesperado: {upload_response.status_code}")
    except Exception as e:
        print(f"❌ Erro ao testar API de upload: {e}")
    
    # Abrir navegador
    print("🌐 Abrindo dashboard no navegador...")
    webbrowser.open('http://localhost:8080/cockpit_dashboard_v3.html#chat-profissional')
    
    print("\n🎯 Cockpit JGNEXT inicializado com sucesso!")
    print("👉 Acesse: http://localhost:8080/cockpit_dashboard_v3.html")
    print("👉 Chat Profissional: http://localhost:8080/cockpit_dashboard_v3.html#chat-profissional")
    print("\nPressione Ctrl+C para encerrar o servidor quando terminar.")
    
    try:
        # Manter o script em execução
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Encerrando servidor Cockpit...")
        cockpit_process.terminate()
        cockpit_process.wait()
        print("👋 Servidor encerrado. Até logo!")

if __name__ == "__main__":
    main()
