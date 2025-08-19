/**
 * JGNEXT COCKPIT DASHBOARD - SISTEMA DE 6 IAs
 * Adicione este script no final do seu dashboard original
 */

// Configuração da API
const API_URL = 'http://127.0.0.1:5001/api/chat';

// Dicionário de agentes e suas IAs
const agentModels = {
    'gabriel': 'OpenAI GPT-3.5',
    'luna': 'Claude 3',
    'humberto': 'Groq Llama',
    'iris': 'Cohere Command',
    'diego': 'Together AI',
    'valen': 'HuggingFace'
};

// Atualiza a função sendSimpleMessage para usar a API de 6 IAs
async function sendSimpleMessage() {
    const input = document.getElementById('chat-input');
    const message = input.value.trim();
    
    if (!message) return;
    
    input.value = '';
    
    // Detectar qual agente está selecionado
    const selectedAgent = currentAgent || 'gabriel';
    
    // Adicionar mensagem do usuário
    const chat = document.getElementById('chat-conversation');
    chat.innerHTML += `
        <div class="chat-line user">
            <span class="chat-timestamp">${new Date().toLocaleTimeString()}</span>
            <span class="chat-author">Você:</span>
            <span class="chat-text">${message}</span>
        </div>
    `;
    
    // Adicionar indicador de digitação
    const typingId = 'typing-' + Date.now();
    chat.innerHTML += `
        <div id="${typingId}" class="chat-line agent">
            <span class="chat-timestamp">${new Date().toLocaleTimeString()}</span>
            <span class="chat-author">${selectedAgent.charAt(0).toUpperCase() + selectedAgent.slice(1)}:</span>
            <span class="chat-text"><em>digitando...</em></span>
        </div>
    `;
    chat.scrollTop = chat.scrollHeight;
    
    try {
        console.log(`Enviando mensagem para ${selectedAgent} via ${API_URL}`);
        const response = await fetch(API_URL, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ 
                message: message, 
                agent: selectedAgent 
            }),
            mode: 'cors'
        });
        
        // Remover indicador de digitação
        const typingElement = document.getElementById(typingId);
        if (typingElement) {
            chat.removeChild(typingElement);
        }
        
        if (response.ok) {
            const data = await response.json();
            
            chat.innerHTML += `
                <div class="chat-line agent">
                    <span class="chat-timestamp">${new Date().toLocaleTimeString()}</span>
                    <span class="chat-author">${selectedAgent.charAt(0).toUpperCase() + selectedAgent.slice(1)} (${agentModels[selectedAgent]}):</span>
                    <span class="chat-text">${data.response}</span>
                </div>
            `;
        } else {
            throw new Error(`Erro ${response.status}: ${response.statusText}`);
        }
    } catch (error) {
        console.error('Erro na API:', error);
        
        // Remover indicador de digitação se ainda existir
        const typingElement = document.getElementById(typingId);
        if (typingElement) {
            chat.removeChild(typingElement);
        }
        
        // Mostrar mensagem de erro e resposta de backup
        chat.innerHTML += `
            <div class="chat-line agent">
                <span class="chat-timestamp">${new Date().toLocaleTimeString()}</span>
                <span class="chat-author">${selectedAgent.charAt(0).toUpperCase() + selectedAgent.slice(1)} (${agentModels[selectedAgent]}):</span>
                <span class="chat-text">Olá! Sou especialista da JGNEXT. Como posso ajudar? (Modo offline)</span>
            </div>
        `;
    }
    
    chat.scrollTop = chat.scrollHeight;
}

console.log('✅ Sistema JGNEXT com 6 IAs carregado na URL: ' + API_URL);
