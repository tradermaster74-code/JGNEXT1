#!/usr/bin/env python3
"""
Script para garantir que o chat do Cockpit Dashboard esteja funcionando corretamente
"""

import sqlite3
import json
import os

# Define caminho do arquivo HTML do dashboard
DASHBOARD_FILE = 'cockpit_dashboard_v3.html'

def verificar_integridade():
    """Verifica se todos os arquivos necessários existem"""
    arquivos_obrigatorios = [
        'cockpit_dashboard_v3.html',
        'dashboard_server.py',
        'chat_server.py',
        'chat_fix_cockpit.js'
    ]
    
    arquivos_faltantes = []
    for arquivo in arquivos_obrigatorios:
        if not os.path.exists(arquivo):
            arquivos_faltantes.append(arquivo)
    
    if arquivos_faltantes:
        print("[ERRO] Os seguintes arquivos estão faltando:")
        for arquivo in arquivos_faltantes:
            print(f"  - {arquivo}")
        return False
    
    return True

def criar_chat_api_basica():
    """Cria um arquivo JS para disponibilizar uma API simplificada de chat"""
    conteudo = """// API simplificada para o chat do cockpit
console.log("Carregando API simplificada para o chat do cockpit");

// Função global para enviar mensagem
window.sendChatMessage = function(agent, message, callback) {
    console.log(`Enviando mensagem para ${agent}: ${message}`);
    
    // Tentar primeiro na porta 5001 (servidor chat dedicado)
    fetch('http://localhost:5001/api/chat', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            agent: agent,
            message: message
        })
    })
    .then(response => {
        if (!response.ok) {
            throw new Error(`Erro na API de chat: ${response.status}`);
        }
        return response.json();
    })
    .then(data => {
        console.log("Resposta recebida:", data);
        if (callback && typeof callback === 'function') {
            callback(null, data);
        }
    })
    .catch(error => {
        console.error("Erro ao enviar mensagem para o servidor 5001, tentando 5000:", error);
        
        // Tentar na porta 5000 (servidor principal)
        fetch('http://localhost:5000/api/cockpit/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                agent: agent,
                message: message
            })
        })
        .then(response => {
            if (!response.ok) {
                throw new Error(`Erro na API de chat: ${response.status}`);
            }
            return response.json();
        })
        .then(data => {
            console.log("Resposta recebida do servidor alternativo:", data);
            if (callback && typeof callback === 'function') {
                callback(null, data);
            }
        })
        .catch(error2 => {
            console.error("Erro em ambos os servidores:", error2);
            if (callback && typeof callback === 'function') {
                callback(error2, null);
            }
        });
    });
};

// Função para configurar os botões de chat
document.addEventListener('DOMContentLoaded', function() {
    console.log("Configurando os botões de chat...");
    
    setTimeout(function() {
        const chatInputs = document.querySelectorAll('.chat-input');
        const sendButtons = document.querySelectorAll('.send-button, .chat-send-button');
        
        console.log(`Encontrados ${chatInputs.length} inputs de chat e ${sendButtons.length} botões de envio`);
        
        // Função para enviar mensagem
        function sendMessage(inputElement) {
            if (!inputElement) return;
            
            const message = inputElement.value.trim();
            if (!message) return;
            
            // Limpa o campo de entrada
            inputElement.value = '';
            
            // Determina o agente
            let agent = 'gabriel';  // Padrão
            
            const agentSelector = document.querySelector('.agent-selector');
            if (agentSelector && agentSelector.value) {
                agent = agentSelector.value;
            }
            
            const messagesContainer = document.querySelector('.chat-messages');
            if (!messagesContainer) {
                console.error("Container de mensagens não encontrado!");
                return;
            }
            
            // Adiciona mensagem do usuário
            const userMsg = document.createElement('div');
            userMsg.className = 'message user-message';
            userMsg.innerHTML = `<div class="message-content">${message}</div>`;
            messagesContainer.appendChild(userMsg);
            
            // Scroll para o final
            messagesContainer.scrollTop = messagesContainer.scrollHeight;
            
            // Indicador de digitação
            const typingIndicator = document.createElement('div');
            typingIndicator.className = 'message agent-message typing';
            typingIndicator.innerHTML = '<div class="typing-dots"><span>.</span><span>.</span><span>.</span></div>';
            messagesContainer.appendChild(typingIndicator);
            
            // Envia a mensagem
            window.sendChatMessage(agent, message, function(err, data) {
                // Remove o indicador de digitação
                messagesContainer.removeChild(typingIndicator);
                
                if (err) {
                    const errorMsg = document.createElement('div');
                    errorMsg.className = 'message system-message';
                    errorMsg.innerHTML = `<div class="message-content">Erro ao enviar mensagem: ${err.message}</div>`;
                    messagesContainer.appendChild(errorMsg);
                } else {
                    // Adiciona a resposta do agente
                    const response = data.response || "Não foi possível processar sua mensagem no momento.";
                    const agentMsg = document.createElement('div');
                    agentMsg.className = 'message agent-message';
                    
                    // Determina o avatar aleatoriamente
                    const avatarNum = Math.floor(Math.random() * 6) + 1;
                    
                    agentMsg.innerHTML = `
                        <div class="agent-icon">
                            <img src="static/penguin${avatarNum}.png" alt="${agent}">
                        </div>
                        <div class="message-content">
                            <div class="agent-name">${agent.charAt(0).toUpperCase() + agent.slice(1)}</div>
                            <div class="message-text">${response}</div>
                        </div>
                    `;
                    
                    messagesContainer.appendChild(agentMsg);
                }
                
                // Scroll para o final
                messagesContainer.scrollTop = messagesContainer.scrollHeight;
            });
        }
        
        // Configura os inputs
        chatInputs.forEach(input => {
            input.addEventListener('keydown', function(e) {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    sendMessage(this);
                }
            });
        });
        
        // Configura os botões
        sendButtons.forEach(button => {
            button.addEventListener('click', function() {
                // Encontra o input associado a este botão
                let input = this.previousElementSibling;
                while (input && !input.classList.contains('chat-input')) {
                    input = input.previousElementSibling;
                }
                
                if (!input) {
                    input = this.closest('.chat-footer').querySelector('.chat-input');
                }
                
                if (input) {
                    sendMessage(input);
                }
            });
        });
        
        // Configura o menu lateral
        const menuLinks = document.querySelectorAll('.side-menu a');
        menuLinks.forEach(link => {
            link.addEventListener('click', function(e) {
                e.preventDefault();
                
                const href = this.getAttribute('href');
                if (!href || !href.startsWith('#')) return;
                
                const targetId = href.substring(1);
                const targetSection = document.getElementById(targetId);
                
                if (targetSection) {
                    // Esconde todas as seções
                    document.querySelectorAll('.content-section').forEach(section => {
                        section.style.display = 'none';
                    });
                    
                    // Mostra a seção alvo
                    targetSection.style.display = 'block';
                    
                    // Marca este link como ativo
                    menuLinks.forEach(l => l.classList.remove('active'));
                    this.classList.add('active');
                }
            });
        });
    }, 1000);
});
"""
    
    with open('chat_api_simple.js', 'w', encoding='utf-8') as f:
        f.write(conteudo)
    
    print("[OK] Arquivo chat_api_simple.js criado com sucesso")

def atualizar_html():
    """Atualiza o HTML para incluir o novo script"""
    try:
        with open(DASHBOARD_FILE, 'r', encoding='utf-8') as f:
            conteudo = f.read()
        
        # Verifica se o chat_api_simple.js já está incluído
        if 'chat_api_simple.js' not in conteudo:
            # Procura pela seção de scripts
            if '<script src="chat_fix_cockpit.js"></script>' in conteudo:
                conteudo = conteudo.replace(
                    '<script src="chat_fix_cockpit.js"></script>',
                    '<script src="chat_fix_cockpit.js"></script>\n    <script src="chat_api_simple.js"></script>'
                )
            else:
                # Adiciona após os scripts existentes de chat
                conteudo = conteudo.replace(
                    '<script src="chat_cockpit_integrator.js"></script>',
                    '<script src="chat_cockpit_integrator.js"></script>\n    <script src="chat_api_simple.js"></script>'
                )
            
            with open(DASHBOARD_FILE, 'w', encoding='utf-8') as f:
                f.write(conteudo)
            
            print(f"[OK] Arquivo {DASHBOARD_FILE} atualizado com sucesso")
        else:
            print(f"[INFO] O arquivo {DASHBOARD_FILE} já contém a referência ao chat_api_simple.js")
    
    except Exception as e:
        print(f"[ERRO] Falha ao atualizar o HTML: {e}")

def main():
    """Função principal"""
    print("\n=== SCRIPT DE CORREÇÃO DO CHAT DO COCKPIT ===")
    
    # Verifica integridade dos arquivos
    if not verificar_integridade():
        print("[AVISO] Problemas de integridade encontrados")
    
    # Cria o arquivo de API simplificada
    criar_chat_api_basica()
    
    # Atualiza o HTML para incluir o novo script
    atualizar_html()
    
    print("\n=== INSTRUÇÕES ===")
    print("1. Execute o servidor de chat: python chat_server.py (porta 5001)")
    print("2. Execute o servidor dashboard: python dashboard_server.py (porta 5000)")
    print("3. Acesse o dashboard em: http://localhost:5000")
    print("\nOs servidores precisam estar rodando para o chat funcionar corretamente!")

if __name__ == "__main__":
    main()
