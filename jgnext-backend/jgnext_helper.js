// Arquivo JavaScript externo para resolver problemas no cockpit_dashboard_v3.html
console.log("JGNEXT Helper carregado!");

        // Função para conectar com o backend
function sendMessageToBackend(agent, message) {
    console.log("Enviando mensagem para backend:", { agent, message });
    
    // Criar ID de sessão único para o usuário se não existir
    if (!window.userSessionId) {
        window.userSessionId = 'user_' + Date.now() + '_' + Math.random().toString(36).substring(2, 9);
    }
    
    return fetch('http://localhost:5001/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
            agent: agent, 
            message: message,
            session_id: window.userSessionId
        })
    })
    .then(response => {
        console.log("Resposta recebida:", response);
        if (!response.ok) {
            throw new Error('Erro na resposta do servidor: ' + response.status);
        }
        return response.json();
    });
}// Função para enviar mensagem do chat
function sendChatMessage() {
    try {
        const input = document.getElementById('chat-input');
        if (!input) {
            console.error("Elemento de input não encontrado!");
            return;
        }
        
        const message = input.value.trim();
        if (!message) return;
        
        input.value = '';
        if (typeof input.style !== 'undefined') {
            input.style.height = 'auto';
        }
        
        // Usar agente atual ou padrão
        const currentAgent = window.currentAgent || 'gabriel';
        console.log("Agente atual:", currentAgent);
        
        // Área do chat
        const chatArea = document.getElementById('chat-conversation');
        if (!chatArea) {
            console.error("Área de chat não encontrada!");
            return;
        }
        
        // Adicionar mensagem do usuário
        chatArea.innerHTML += `
            <div class="chat-line">
                <span class="chat-timestamp">${new Date().toLocaleTimeString()}</span>
                <span class="chat-author user">Você:</span>
                <span class="chat-text">${message}</span>
            </div>
        `;
        chatArea.scrollTop = chatArea.scrollHeight;
        
        // Indicador de espera
        const waitingId = 'waiting-' + Date.now();
        chatArea.innerHTML += `
            <div id="${waitingId}" class="chat-line">
                <span class="chat-timestamp">${new Date().toLocaleTimeString()}</span>
                <span class="chat-author ai">${currentAgent}:</span>
                <span class="chat-text">Digitando...</span>
            </div>
        `;
        chatArea.scrollTop = chatArea.scrollHeight;
        
        // Timeout para resposta local caso o backend falhe
        const fallbackTimeout = setTimeout(() => {
            const waitingElem = document.getElementById(waitingId);
            if (waitingElem) {
                waitingElem.remove();
                
                // Resposta local de fallback
                chatArea.innerHTML += `
                    <div class="chat-line">
                        <span class="chat-timestamp">${new Date().toLocaleTimeString()}</span>
                        <span class="chat-author ai">${currentAgent}:</span>
                        <span class="chat-text">
                            Estou tendo problemas para me conectar ao servidor. 
                            Aqui está uma resposta simulada para: "${message}"
                        </span>
                    </div>
                `;
                chatArea.scrollTop = chatArea.scrollHeight;
            }
        }, 5000);
        
        // Tentar enviar para o backend
        sendMessageToBackend(currentAgent, message)
            .then(data => {
                clearTimeout(fallbackTimeout);
                
                // Remover mensagem de espera
                const waitingElem = document.getElementById(waitingId);
                if (waitingElem) {
                    waitingElem.remove();
                }
                
                // Adicionar resposta real
                chatArea.innerHTML += `
                    <div class="chat-line">
                        <span class="chat-timestamp">${new Date().toLocaleTimeString()}</span>
                        <span class="chat-author ai">${currentAgent}:</span>
                        <span class="chat-text">${data.response}</span>
                    </div>
                `;
                chatArea.scrollTop = chatArea.scrollHeight;
            })
            .catch(error => {
                clearTimeout(fallbackTimeout);
                console.error("Erro ao enviar mensagem:", error);
                
                // Remover mensagem de espera
                const waitingElem = document.getElementById(waitingId);
                if (waitingElem) {
                    waitingElem.remove();
                }
                
                // Mostrar erro
                chatArea.innerHTML += `
                    <div class="chat-line error-message">
                        <span class="chat-timestamp">${new Date().toLocaleTimeString()}</span>
                        <span class="chat-author system">Sistema:</span>
                        <span class="chat-text">Erro ao conectar com o servidor: ${error.message}</span>
                    </div>
                `;
                chatArea.scrollTop = chatArea.scrollHeight;
            });
    } catch (error) {
        console.error("Erro na função sendChatMessage:", error);
        alert("Erro ao enviar mensagem: " + error.message);
    }
}

// Função para anexar arquivo
function uploadFile() {
    try {
        // Criar input file temporário
        const fileInput = document.createElement('input');
        fileInput.type = 'file';
        fileInput.accept = '.txt,.pdf,.doc,.docx,.jpg,.png,.gif';
        fileInput.style.display = 'none';
        
        fileInput.onchange = function(event) {
            const file = event.target.files[0];
            if (file) {
                console.log("Arquivo selecionado:", file.name);
                
                // Atualizar campo de input com informação do arquivo
                const chatInput = document.getElementById('chat-input');
                if (chatInput) {
                    const currentText = chatInput.value;
                    chatInput.value = `${currentText}\n\n📎 Arquivo anexado: ${file.name} (${(file.size / 1024).toFixed(1)} KB)`;
                }
                
                // Adicionar mensagem no chat
                const chatArea = document.getElementById('chat-conversation');
                if (chatArea) {
                    chatArea.innerHTML += `
                        <div class="chat-line system-message">
                            <span class="chat-timestamp">${new Date().toLocaleTimeString()}</span>
                            <span class="chat-author system">Sistema:</span>
                            <span class="chat-text">📎 Arquivo "${file.name}" anexado com sucesso!</span>
                        </div>
                    `;
                    chatArea.scrollTop = chatArea.scrollHeight;
                }
            }
            
            // Remover input temporário
            document.body.removeChild(fileInput);
        };
        
        // Adicionar ao body e clicar
        document.body.appendChild(fileInput);
        fileInput.click();
    } catch (error) {
        console.error("Erro na função uploadFile:", error);
        alert("Erro ao anexar arquivo: " + error.message);
    }
}

// Inicialização quando a página carrega
document.addEventListener('DOMContentLoaded', function() {
    console.log("🤖 JGNEXT Helper - DOM Carregado");
    
    // Verificar se elementos críticos existem
    const chatInput = document.getElementById('chat-input');
    const sendButton = document.querySelector('button.action-btn.send-action');
    const uploadButton = document.querySelector('button.action-btn[title="Upload arquivo"]');
    
    // Registrar handlers de eventos
    if (chatInput) {
        console.log("✅ Chat input encontrado");
        chatInput.addEventListener('keydown', function(e) {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                sendChatMessage();
                return false;
            }
        });
    } else {
        console.error("❌ Chat input não encontrado");
    }
    
    if (sendButton) {
        console.log("✅ Botão de envio encontrado");
        sendButton.addEventListener('click', function(e) {
            e.preventDefault();
            sendChatMessage();
            return false;
        });
    } else {
        console.error("❌ Botão de envio não encontrado");
    }
    
    if (uploadButton) {
        console.log("✅ Botão de upload encontrado");
        uploadButton.addEventListener('click', function(e) {
            e.preventDefault();
            uploadFile();
            return false;
        });
    } else {
        console.error("❌ Botão de upload não encontrado");
    }
    
    // Sobrescrever as funções originais
    window.sendMessage = sendChatMessage;
    window.uploadFile = uploadFile;
    
    // Adicionar mensagem de boas-vindas
    setTimeout(() => {
        const chatArea = document.getElementById('chat-conversation');
        if (chatArea) {
            chatArea.innerHTML += `
                <div class="chat-line">
                    <span class="chat-timestamp">${new Date().toLocaleTimeString()}</span>
                    <span class="chat-author system">Sistema:</span>
                    <span class="chat-text">👋 Bem-vindo ao Cockpit JGNEXT! Como posso ajudá-lo hoje?</span>
                </div>
            `;
            chatArea.scrollTop = chatArea.scrollHeight;
        }
    }, 500);
});
