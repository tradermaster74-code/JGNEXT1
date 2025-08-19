# JGNEXT AI STREAMING WEB API - Interface Web com Feedback em Tempo Real
# API Flask com Server-Sent Events para streaming como ChatGPT/Claude
# Data: 2025-08-16

from flask import Flask, render_template, request, Response, jsonify
from flask_cors import CORS
import json
import asyncio
import threading
from jgnext_streaming_chat import JGNEXTStreamingChat

app = Flask(__name__)
CORS(app)

# Instância do sistema de streaming
streaming_chat = JGNEXTStreamingChat()

@app.route('/')
def index():
    """Página principal do chat streaming"""
    return render_template('streaming_chat.html')

@app.route('/api/chat/stream', methods=['POST'])
def chat_stream():
    """Endpoint de streaming para chat"""
    data = request.get_json()
    message = data.get('message', '')
    
    if not message:
        return jsonify({'error': 'Mensagem não pode estar vazia'}), 400
    
    def generate_stream():
        """Gerador que produz eventos SSE"""
        
        # Executar streaming de forma síncrona
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        async def async_generate():
            async for update in streaming_chat.execute_with_feedback(message):
                # Converter para formato SSE
                sse_data = {
                    'type': update['type'],
                    'content': update.get('content', ''),
                    'emoji': update.get('emoji', ''),
                    'timestamp': int(time.time() * 1000)
                }
                
                # Adicionar dados específicos por tipo
                if update['type'] == 'agent_selection':
                    sse_data['agent'] = update.get('agent', {})
                elif update['type'] == 'tools_analysis':
                    sse_data['tools_keywords'] = update.get('tools_keywords', [])
                elif update['type'] == 'ai_routing':
                    sse_data['routing'] = update.get('routing', {})
                elif update['type'] == 'file_operation':
                    sse_data['operation'] = update.get('operation', '')
                    sse_data['file'] = update.get('file', '')
                elif update['type'] == 'tool_result':
                    sse_data['tool_result'] = update.get('tool_result', {})
                
                yield f"data: {json.dumps(sse_data, ensure_ascii=False)}\n\n"
        
        # Executar o gerador assíncrono
        try:
            for event in loop.run_until_complete(async_collect_events(async_generate())):
                yield event
        finally:
            loop.close()
    
    return Response(
        generate_stream(), 
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'Connection': 'keep-alive',
            'Access-Control-Allow-Origin': '*'
        }
    )

async def async_collect_events(async_gen):
    """Coleta eventos assíncronos para uso síncrono"""
    events = []
    async for event in async_gen:
        events.append(event)
    return events

@app.route('/api/agents')
def get_agents():
    """Retorna informações sobre os agentes disponíveis"""
    agents_info = []
    for specialty, agent in streaming_chat.chat_system.agent_selector.agents.items():
        agents_info.append({
            'specialty': specialty.value,
            'name': agent['name'],
            'full_name': agent['full_name'],
            'avatar': agent['avatar'],
            'description': agent['description']
        })
    
    return jsonify(agents_info)

@app.route('/api/stats')
def get_stats():
    """Retorna estatísticas do sistema"""
    stats = {
        'router_stats': streaming_chat.chat_system.get_router_stats(),
        'tool_stats': streaming_chat.chat_system.get_tool_usage_stats(),
        'agents_info': streaming_chat.chat_system.get_agent_tools_info()
    }
    return jsonify(stats)

# Template HTML embutido
chat_template = '''
<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>JGNEXT AI Streaming Chat</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
        }
        
        .chat-container {
            width: 90%;
            max-width: 800px;
            height: 90vh;
            background: white;
            border-radius: 15px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }
        
        .chat-header {
            background: linear-gradient(45deg, #667eea, #764ba2);
            color: white;
            padding: 20px;
            text-align: center;
        }
        
        .chat-messages {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
            background: #f8f9fa;
        }
        
        .message {
            margin-bottom: 15px;
            padding: 12px 16px;
            border-radius: 10px;
            animation: fadeIn 0.3s ease;
        }
        
        .message.user {
            background: #007bff;
            color: white;
            margin-left: 20%;
        }
        
        .message.assistant {
            background: white;
            border: 1px solid #e9ecef;
            margin-right: 20%;
        }
        
        .message.thinking {
            background: #fff3cd;
            border: 1px solid #ffeaa7;
            font-style: italic;
        }
        
        .message.process {
            background: #d1ecf1;
            border: 1px solid #b3d4fc;
            font-size: 0.9em;
        }
        
        .chat-input {
            padding: 20px;
            border-top: 1px solid #e9ecef;
            background: white;
        }
        
        .input-group {
            display: flex;
            gap: 10px;
        }
        
        #messageInput {
            flex: 1;
            padding: 12px;
            border: 1px solid #ddd;
            border-radius: 25px;
            outline: none;
            font-size: 16px;
        }
        
        #sendButton {
            padding: 12px 24px;
            background: #007bff;
            color: white;
            border: none;
            border-radius: 25px;
            cursor: pointer;
            font-weight: bold;
        }
        
        #sendButton:disabled {
            background: #6c757d;
            cursor: not-allowed;
        }
        
        .typing-indicator {
            display: none;
            padding: 10px;
            font-style: italic;
            color: #6c757d;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .agent-header {
            font-weight: bold;
            color: #495057;
            border-bottom: 1px solid #e9ecef;
            padding-bottom: 8px;
            margin-bottom: 12px;
        }
        
        .process-step {
            padding: 8px 12px;
            margin: 5px 0;
            border-radius: 6px;
            font-size: 0.9em;
        }
        
        .step-thinking { background: #fff3cd; }
        .step-agent { background: #f8d7da; }
        .step-tools { background: #d4edda; }
        .step-routing { background: #cce5ff; }
        .step-file { background: #e2e3e5; }
    </style>
</head>
<body>
    <div class="chat-container">
        <div class="chat-header">
            <h1>🤖 JGNEXT AI Streaming Chat</h1>
            <p>Experiência interativa com feedback em tempo real</p>
        </div>
        
        <div class="chat-messages" id="chatMessages">
            <div class="message assistant">
                <div class="agent-header">🤖 Sistema JGNEXT AI</div>
                Olá! Eu sou seu assistente AI com múltiplos especialistas. Faça uma pergunta e veja a mágica acontecer em tempo real! ✨
            </div>
        </div>
        
        <div class="typing-indicator" id="typingIndicator">
            🤔 Processando...
        </div>
        
        <div class="chat-input">
            <div class="input-group">
                <input type="text" id="messageInput" placeholder="Digite sua mensagem..." />
                <button id="sendButton">Enviar</button>
            </div>
        </div>
    </div>

    <script>
        const chatMessages = document.getElementById('chatMessages');
        const messageInput = document.getElementById('messageInput');
        const sendButton = document.getElementById('sendButton');
        const typingIndicator = document.getElementById('typingIndicator');
        
        let currentMessageDiv = null;
        let isProcessing = false;
        
        // Enviar mensagem
        function sendMessage() {
            const message = messageInput.value.trim();
            if (!message || isProcessing) return;
            
            // Adicionar mensagem do usuário
            addMessage('user', message);
            
            // Limpar input e desabilitar
            messageInput.value = '';
            setProcessingState(true);
            
            // Iniciar streaming
            startStreaming(message);
        }
        
        // Iniciar streaming SSE
        function startStreaming(message) {
            const eventSource = new EventSource('/api/chat/stream', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ message: message })
            });
            
            // Usar fetch para SSE com POST
            fetch('/api/chat/stream', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ message: message })
            })
            .then(response => {
                const reader = response.body.getReader();
                const decoder = new TextDecoder();
                
                function readStream() {
                    reader.read().then(({ done, value }) => {
                        if (done) {
                            setProcessingState(false);
                            return;
                        }
                        
                        const chunk = decoder.decode(value);
                        const lines = chunk.split('\\n');
                        
                        for (const line of lines) {
                            if (line.startsWith('data: ')) {
                                try {
                                    const data = JSON.parse(line.slice(6));
                                    handleStreamUpdate(data);
                                } catch (e) {
                                    console.error('Error parsing SSE data:', e);
                                }
                            }
                        }
                        
                        readStream();
                    });
                }
                
                readStream();
            })
            .catch(error => {
                console.error('Streaming error:', error);
                setProcessingState(false);
            });
        }
        
        // Processar atualizações do stream
        function handleStreamUpdate(data) {
            switch (data.type) {
                case 'thinking':
                case 'agent_selection':
                case 'tools_analysis':
                case 'ai_routing':
                case 'file_operation':
                case 'tool_execution':
                case 'generating_response':
                    addProcessStep(data);
                    break;
                    
                case 'response_start':
                    currentMessageDiv = createMessageDiv('assistant');
                    if (data.agent) {
                        const header = document.createElement('div');
                        header.className = 'agent-header';
                        header.innerHTML = `${data.agent.avatar} ${data.agent.full_name}`;
                        currentMessageDiv.appendChild(header);
                    }
                    break;
                    
                case 'response_chunk':
                    if (currentMessageDiv) {
                        currentMessageDiv.innerHTML += data.content;
                        scrollToBottom();
                    }
                    break;
                    
                case 'response_complete':
                    addProcessStep(data);
                    currentMessageDiv = null;
                    break;
            }
        }
        
        // Adicionar mensagem
        function addMessage(type, content) {
            const messageDiv = createMessageDiv(type);
            messageDiv.textContent = content;
            scrollToBottom();
        }
        
        // Criar div de mensagem
        function createMessageDiv(type) {
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${type}`;
            chatMessages.appendChild(messageDiv);
            return messageDiv;
        }
        
        // Adicionar step do processo
        function addProcessStep(data) {
            const stepDiv = document.createElement('div');
            stepDiv.className = 'message process';
            stepDiv.innerHTML = `${data.emoji || '🔄'} ${data.content}`;
            chatMessages.appendChild(stepDiv);
            scrollToBottom();
        }
        
        // Controlar estado de processamento
        function setProcessingState(processing) {
            isProcessing = processing;
            sendButton.disabled = processing;
            typingIndicator.style.display = processing ? 'block' : 'none';
        }
        
        // Scroll para baixo
        function scrollToBottom() {
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }
        
        // Event listeners
        sendButton.addEventListener('click', sendMessage);
        messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') sendMessage();
        });
        
        // Foco inicial
        messageInput.focus();
    </script>
</body>
</html>
'''

# Salvar template
import os
templates_dir = 'templates'
if not os.path.exists(templates_dir):
    os.makedirs(templates_dir)

with open(os.path.join(templates_dir, 'streaming_chat.html'), 'w', encoding='utf-8') as f:
    f.write(chat_template)

if __name__ == '__main__':
    import time
    print("🚀 Iniciando JGNEXT AI Streaming Web Chat...")
    print("📍 Acesse: http://localhost:5000")
    print("✨ Interface com feedback em tempo real como ChatGPT/Claude!")
    app.run(debug=True, host='0.0.0.0', port=5000)
