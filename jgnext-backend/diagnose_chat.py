"""
🔍 DIAGNÓSTICO DE PROBLEMAS DO CHAT
==================================
Verifica e corrige problemas comuns do chat
"""

import os
import re

def check_chat_files():
    """Verifica arquivos relacionados ao chat"""
    
    print("🔍 DIAGNÓSTICO DO CHAT PROFISSIONAL")
    print("=" * 50)
    
    # 1. Verificar se arquivos existem
    files_to_check = [
        "cockpit_dashboard_v3.html",
        "templates/cockpit_dashboard_v3.html",
        "services/professional_chat_service.py",
        "api/professional_chat_api.py"
    ]
    
    print("\n1. 📁 Verificando arquivos...")
    for file_path in files_to_check:
        if os.path.exists(file_path):
            print(f"   ✅ {file_path}")
        else:
            print(f"   ❌ {file_path} - AUSENTE!")
    
    # 2. Verificar função sendMessage
    print("\n2. 🔍 Verificando função sendMessage...")
    
    html_files = ["cockpit_dashboard_v3.html", "templates/cockpit_dashboard_v3.html"]
    
    for html_file in html_files:
        if os.path.exists(html_file):
            with open(html_file, 'r', encoding='utf-8') as f:
                content = f.read()
                
            # Verificar se sendMessage existe
            if 'function sendMessage' in content:
                print(f"   ✅ {html_file}: função sendMessage encontrada")
                
                # Verificar se é async
                if 'async function sendMessage' in content:
                    print(f"   ✅ {html_file}: função é async")
                else:
                    print(f"   ⚠️ {html_file}: função não é async")
                
                # Verificar onclick
                onclick_count = content.count('onclick="sendMessage()"')
                print(f"   📊 {html_file}: {onclick_count} botões com onclick")
                
            else:
                print(f"   ❌ {html_file}: função sendMessage NÃO encontrada!")
    
    # 3. Verificar eventos onkeydown
    print("\n3. ⌨️ Verificando eventos de teclado...")
    
    for html_file in html_files:
        if os.path.exists(html_file):
            with open(html_file, 'r', encoding='utf-8') as f:
                content = f.read()
                
            if 'onkeydown=' in content:
                print(f"   ✅ {html_file}: eventos onkeydown encontrados")
            else:
                print(f"   ❌ {html_file}: eventos onkeydown AUSENTES!")
    
    # 4. Gerar correções automáticas
    print("\n4. 🔧 Problemas identificados e soluções:")
    
    corrections = []
    
    # Verificar se template existe
    if not os.path.exists("templates/cockpit_dashboard_v3.html"):
        corrections.append("❌ Arquivo template ausente - COPIAR arquivo principal")
    
    # Verificar função sendMessage
    main_html = "cockpit_dashboard_v3.html"
    if os.path.exists(main_html):
        with open(main_html, 'r', encoding='utf-8') as f:
            content = f.read()
            
        if 'function sendMessage' not in content:
            corrections.append("❌ Função sendMessage ausente - ADICIONAR função")
        
        if 'onkeydown=' not in content:
            corrections.append("❌ Eventos de teclado ausentes - ADICIONAR onkeydown")
            
        if 'onclick="sendMessage()"' not in content:
            corrections.append("❌ Botões sem onclick - CORRIGIR botões")
    
    if corrections:
        print("   🚨 PROBLEMAS ENCONTRADOS:")
        for correction in corrections:
            print(f"      {correction}")
    else:
        print("   ✅ Nenhum problema encontrado!")
    
    # 5. Verificar JavaScript
    print("\n5. 📜 Verificando JavaScript...")
    
    js_functions = [
        'sendMessage',
        'handleChatKeyDown',
        'uploadFile',
        'addChatMessage',
        'determineOptimalAgent'
    ]
    
    if os.path.exists(main_html):
        with open(main_html, 'r', encoding='utf-8') as f:
            content = f.read()
            
        for func in js_functions:
            if f'function {func}' in content:
                print(f"   ✅ Função {func} encontrada")
            else:
                print(f"   ❌ Função {func} AUSENTE!")
    
    return corrections

def create_minimal_fix():
    """Cria correção mínima para o chat"""
    
    print("\n🔧 CRIANDO CORREÇÃO MÍNIMA...")
    
    minimal_js = """
    <script>
        // Correção mínima para chat
        console.log('🔧 Correção de chat carregada');
        
        function sendMessage() {
            console.log('📤 sendMessage chamada');
            
            const input = document.getElementById('chat-input');
            if (!input) {
                console.error('❌ Input não encontrado');
                alert('Erro: Campo de input não encontrado!');
                return;
            }
            
            const message = input.value.trim();
            if (!message) {
                console.log('⚠️ Mensagem vazia');
                alert('Digite uma mensagem!');
                return;
            }
            
            console.log('💬 Mensagem:', message);
            
            // Simular resposta local
            const chatConversation = document.getElementById('chat-conversation');
            if (chatConversation) {
                const timestamp = new Date().toLocaleTimeString();
                
                // Adicionar mensagem do usuário
                const userDiv = document.createElement('div');
                userDiv.className = 'chat-line user';
                userDiv.innerHTML = `
                    <span class="chat-timestamp">${timestamp}</span>
                    <span class="chat-author user">Você:</span>
                    <span class="chat-text">${message}</span>
                `;
                chatConversation.appendChild(userDiv);
                
                // Resposta automática
                setTimeout(() => {
                    const agentDiv = document.createElement('div');
                    agentDiv.className = 'chat-line agent';
                    agentDiv.innerHTML = `
                        <span class="chat-timestamp">${new Date().toLocaleTimeString()}</span>
                        <span class="chat-author">Gabriel Silva (Integrador):</span>
                        <span class="chat-text">🔧 Entendi! Processando sua solicitação: "${message}"</span>
                    `;
                    chatConversation.appendChild(agentDiv);
                    chatConversation.scrollTop = chatConversation.scrollHeight;
                }, 500);
                
                chatConversation.scrollTop = chatConversation.scrollHeight;
            }
            
            // Limpar input
            input.value = '';
            
            console.log('✅ Mensagem processada');
        }
        
        function uploadFile() {
            console.log('📎 uploadFile chamada');
            alert('📎 Função de upload ativada!\\nEm breve: anexo de arquivos');
        }
        
        function handleChatKeyDown(event) {
            if (event.key === 'Enter' && !event.shiftKey) {
                event.preventDefault();
                sendMessage();
            }
        }
        
        // Verificar elementos na página
        document.addEventListener('DOMContentLoaded', function() {
            console.log('🚀 DOM carregado, verificando elementos...');
            
            const input = document.getElementById('chat-input');
            const conversation = document.getElementById('chat-conversation');
            const sendBtn = document.querySelector('button[onclick*="sendMessage"]');
            
            console.log('Input:', input ? '✅' : '❌');
            console.log('Conversation:', conversation ? '✅' : '❌');
            console.log('Send Button:', sendBtn ? '✅' : '❌');
            
            if (input) {
                input.addEventListener('keydown', handleChatKeyDown);
                console.log('✅ Event listener adicionado ao input');
            }
            
            if (sendBtn) {
                sendBtn.addEventListener('click', function(e) {
                    e.preventDefault();
                    sendMessage();
                });
                console.log('✅ Event listener adicionado ao botão');
            }
        });
    </script>
    """
    
    with open('chat_fix.html', 'w', encoding='utf-8') as f:
        f.write(minimal_js)
    
    print("   ✅ Arquivo chat_fix.html criado")
    print("   📋 Copie o conteúdo e cole antes de </body> no cockpit")

if __name__ == "__main__":
    # Mudar para diretório do backend
    os.chdir(r"c:\Projeto JGNEXT1\jgnext-backend")
    
    # Executar diagnóstico
    problems = check_chat_files()
    
    # Criar correção
    create_minimal_fix()
    
    print("\n🎯 RESUMO:")
    if problems:
        print("   🚨 Problemas encontrados - aplicar correções")
    else:
        print("   ✅ Chat deve estar funcionando")
    
    print("   📍 Teste direto: test_chat_interface.html")
    print("   🌐 Cockpit completo: http://localhost:5000/cockpit")
    
    print("\n" + "=" * 50)
