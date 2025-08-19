# JGNEXT NoCode Platform - Interface Dividida Profissional
# Sistema completo similar ao Cursor/V0/Bolt.new

import time
import json
import uuid
from flask import Flask, render_template_string, request, jsonify, send_from_directory
from flask_cors import CORS

class JGNEXTNoCodePlatform:
    def __init__(self):
        self.app = Flask(__name__)
        CORS(self.app)
        self.setup_routes()
        
    def setup_routes(self):
        @self.app.route('/')
        def index():
            return self.get_professional_interface()
            
        @self.app.route('/static/<filename>')
        def static_files(filename):
            return send_from_directory('static', filename)
            
        @self.app.route('/api/chat', methods=['POST'])
        def chat_api():
            data = request.get_json()
            message = data.get('message', '')
            
            # Simulação de resposta
            response = {
                'success': True,
                'agent': 'Gabriel',
                'response': f'Recebido: {message}. Gerando código...',
                'code': self.generate_sample_code(message)
            }
            
            return jsonify(response)
    
    def generate_sample_code(self, message):
        if 'site' in message.lower() or 'html' in message.lower():
            return {
                'html': '''<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Projeto JGNEXT</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }
        .container {
            max-width: 800px;
            margin: 0 auto;
            text-align: center;
            padding: 40px;
            background: rgba(255,255,255,0.1);
            border-radius: 15px;
            backdrop-filter: blur(10px);
        }
        h1 {
            font-size: 3rem;
            margin-bottom: 20px;
        }
        .btn {
            background: #4CAF50;
            color: white;
            padding: 15px 30px;
            border: none;
            border-radius: 25px;
            font-size: 18px;
            cursor: pointer;
            margin: 10px;
            transition: all 0.3s;
        }
        .btn:hover {
            background: #45a049;
            transform: translateY(-2px);
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🚀 Projeto JGNEXT</h1>
        <p>Site gerado automaticamente pela IA!</p>
        <button class="btn" onclick="alert('Funcionando!')">Clique Aqui</button>
    </div>
</body>
</html>''',
                'css': '''/* Gerado automaticamente pelo JGNEXT */
body {
    font-family: Arial, sans-serif;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    margin: 0;
    padding: 20px;
}

.container {
    max-width: 800px;
    margin: 0 auto;
    text-align: center;
    padding: 40px;
    background: rgba(255,255,255,0.1);
    border-radius: 15px;
}''',
                'js': '''// JavaScript gerado automaticamente
console.log("JGNEXT Platform - Projeto iniciado!");

function inicializar() {
    console.log("Sistema inicializado com sucesso!");
}

// Executar quando página carregar
document.addEventListener('DOMContentLoaded', inicializar);'''
            }
        else:
            return {
                'python': f'''# Código Python gerado pelo JGNEXT
# Baseado na solicitação: {message}

def main():
    print("🚀 JGNEXT - Código gerado automaticamente!")
    print("Mensagem recebida:", "{message}")
    
    # Seu código aqui...
    
if __name__ == "__main__":
    main()'''
            }

    def get_professional_interface(self):
        return '''
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>JGNEXT NoCode Platform - Interface Profissional Dividida</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            background: #0a0e1a;
            color: #e4e7ec;
            height: 100vh;
            overflow: hidden;
        }
        
        /* HEADER PROFISSIONAL */
        .header {
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            height: 60px;
            background: #1a1f2e;
            border-bottom: 1px solid #2a2f3e;
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0 24px;
            z-index: 1000;
            box-shadow: 0 1px 3px rgba(0,0,0,0.4);
        }
        
        .logo-section {
            display: flex;
            align-items: center;
            gap: 12px;
        }
        
        .logo-img {
            height: 32px;
            width: auto;
        }
        
        .logo-text {
            font-size: 18px;
            font-weight: 700;
            background: linear-gradient(45deg, #6366f1, #8b5cf6);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        
        .header-actions {
            display: flex;
            align-items: center;
            gap: 12px;
        }
        
        .header-btn {
            background: #2563eb;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 6px;
            font-size: 14px;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.2s;
        }
        
        .header-btn:hover {
            background: #3b82f6;
        }
        
        .header-btn.secondary {
            background: #374151;
        }
        
        .header-btn.secondary:hover {
            background: #4b5563;
        }
        
        /* LAYOUT DIVIDIDO PRINCIPAL */
        .main-layout {
            display: flex;
            height: calc(100vh - 60px);
            margin-top: 60px;
        }
        
        /* PAINEL ESQUERDO - CHAT */
        .left-panel {
            width: 50%;
            background: #0f1419;
            border-right: 1px solid #2a2f3e;
            display: flex;
            flex-direction: column;
        }
        
        .chat-header {
            padding: 20px 24px;
            border-bottom: 1px solid #2a2f3e;
            background: #1a1f2e;
        }
        
        .chat-header h2 {
            font-size: 16px;
            font-weight: 600;
            color: #f9fafb;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        .chat-messages {
            flex: 1;
            padding: 24px;
            overflow-y: auto;
            display: flex;
            flex-direction: column;
            gap: 16px;
        }
        
        .message {
            max-width: 85%;
            padding: 12px 16px;
            border-radius: 12px;
            font-size: 14px;
            line-height: 1.5;
        }
        
        .message.user {
            background: #2563eb;
            color: white;
            align-self: flex-end;
            margin-left: auto;
        }
        
        .message.assistant {
            background: #1f2937;
            border: 1px solid #374151;
            align-self: flex-start;
        }
        
        .message-header {
            font-weight: 600;
            font-size: 12px;
            margin-bottom: 4px;
            opacity: 0.8;
        }
        
        .chat-input-area {
            padding: 24px;
            border-top: 1px solid #2a2f3e;
            background: #1a1f2e;
        }
        
        .input-container {
            display: flex;
            gap: 12px;
            align-items: flex-end;
        }
        
        .chat-input {
            flex: 1;
            background: #374151;
            border: 1px solid #4b5563;
            color: #f9fafb;
            padding: 12px 16px;
            border-radius: 8px;
            resize: none;
            font-family: inherit;
            font-size: 14px;
            min-height: 44px;
            max-height: 120px;
            outline: none;
        }
        
        .chat-input:focus {
            border-color: #6366f1;
            box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
        }
        
        .chat-input::placeholder {
            color: #9ca3af;
        }
        
        .send-btn {
            background: #059669;
            color: white;
            border: none;
            padding: 12px 20px;
            border-radius: 8px;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s;
            height: 44px;
        }
        
        .send-btn:hover:not(:disabled) {
            background: #047857;
        }
        
        .send-btn:disabled {
            background: #374151;
            cursor: not-allowed;
        }
        
        /* PAINEL DIREITO - CÓDIGO */
        .right-panel {
            width: 50%;
            background: #1a1f2e;
            display: flex;
            flex-direction: column;
        }
        
        .code-header {
            padding: 20px 24px;
            border-bottom: 1px solid #2a2f3e;
            background: #0f1419;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        
        .code-header h2 {
            font-size: 16px;
            font-weight: 600;
            color: #f9fafb;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        .code-actions {
            display: flex;
            gap: 8px;
        }
        
        .code-btn {
            background: #374151;
            color: #e4e7ec;
            border: none;
            padding: 6px 12px;
            border-radius: 6px;
            font-size: 12px;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.2s;
        }
        
        .code-btn:hover {
            background: #4b5563;
        }
        
        .code-btn.primary {
            background: #2563eb;
            color: white;
        }
        
        .code-btn.primary:hover {
            background: #3b82f6;
        }
        
        .code-tabs {
            display: flex;
            background: #0f1419;
            border-bottom: 1px solid #2a2f3e;
            overflow-x: auto;
        }
        
        .code-tab {
            padding: 12px 20px;
            background: none;
            border: none;
            color: #9ca3af;
            font-size: 13px;
            font-weight: 500;
            cursor: pointer;
            border-bottom: 2px solid transparent;
            transition: all 0.2s;
            white-space: nowrap;
        }
        
        .code-tab.active {
            color: #f9fafb;
            border-bottom-color: #6366f1;
            background: #1a1f2e;
        }
        
        .code-tab:hover:not(.active) {
            color: #e4e7ec;
            background: #374151;
        }
        
        .code-content {
            flex: 1;
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }
        
        .code-editor {
            flex: 1;
            background: #0f1419;
            color: #e4e7ec;
            font-family: 'JetBrains Mono', 'Fira Code', 'Consolas', monospace;
            font-size: 13px;
            line-height: 1.6;
            padding: 24px;
            overflow: auto;
            white-space: pre-wrap;
            border: none;
            outline: none;
            resize: none;
        }
        
        .code-preview {
            flex: 1;
            background: white;
            border: none;
            display: none;
        }
        
        .code-preview.active {
            display: block;
        }
        
        /* BARRA DE STATUS INFERIOR */
        .status-bar {
            position: fixed;
            bottom: 0;
            left: 0;
            right: 0;
            height: 32px;
            background: #1a1f2e;
            border-top: 1px solid #2a2f3e;
            display: flex;
            align-items: center;
            padding: 0 24px;
            font-size: 12px;
            color: #9ca3af;
            z-index: 100;
        }
        
        .status-item {
            display: flex;
            align-items: center;
            gap: 6px;
            margin-right: 20px;
        }
        
        .status-indicator {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #059669;
        }
        
        /* ANIMAÇÕES */
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
        
        .loading {
            animation: pulse 1.5s infinite;
        }
        
        /* SCROLLBAR PERSONALIZADA */
        ::-webkit-scrollbar {
            width: 6px;
            height: 6px;
        }
        
        ::-webkit-scrollbar-track {
            background: #1a1f2e;
        }
        
        ::-webkit-scrollbar-thumb {
            background: #4b5563;
            border-radius: 3px;
        }
        
        ::-webkit-scrollbar-thumb:hover {
            background: #6b7280;
        }
    </style>
</head>
<body>
    <!-- HEADER PROFISSIONAL -->
    <div class="header">
        <div class="logo-section">
            <img src="/static/jgnext_logo_dark.png" alt="JGNEXT" class="logo-img" />
            <div class="logo-text">JGNEXT</div>
        </div>
        <div class="header-actions">
            <button class="header-btn secondary">💾 Salvar</button>
            <button class="header-btn secondary">📤 Export</button>
            <button class="header-btn">▶️ Deploy</button>
        </div>
    </div>
    
    <!-- LAYOUT DIVIDIDO PRINCIPAL -->
    <div class="main-layout">
        <!-- PAINEL ESQUERDO - CHAT -->
        <div class="left-panel">
            <div class="chat-header">
                <h2>💬 Chat de Conversação</h2>
            </div>
            
            <div class="chat-messages" id="chatMessages">
                <div class="message assistant">
                    <div class="message-header">🤖 Sistema JGNEXT</div>
                    <div>Olá! Sou sua IA NoCode. Descreva o que você quer criar e eu vou gerar o código automaticamente. Exemplos:</div>
                    <br>
                    <div>• "Crie um site de vendas moderno"</div>
                    <div>• "Faça uma landing page para meu produto"</div>
                    <div>• "Desenvolva um app Python simples"</div>
                </div>
            </div>
            
            <div class="chat-input-area">
                <div class="input-container">
                    <textarea 
                        id="chatInput" 
                        class="chat-input" 
                        placeholder="Descreva o que você quer criar (ex: 'Crie um site moderno de vendas')..."
                        rows="1"
                    ></textarea>
                    <button id="sendBtn" class="send-btn">Enviar</button>
                </div>
            </div>
        </div>
        
        <!-- PAINEL DIREITO - CÓDIGO -->
        <div class="right-panel">
            <div class="code-header">
                <h2>⚡ Geração de Código</h2>
                <div class="code-actions">
                    <button class="code-btn">📁 Novo</button>
                    <button class="code-btn">💾 Salvar</button>
                    <button class="code-btn primary" id="runBtn">▶️ Executar</button>
                </div>
            </div>
            
            <div class="code-tabs">
                <button class="code-tab active" data-tab="html">📄 HTML</button>
                <button class="code-tab" data-tab="css">🎨 CSS</button>
                <button class="code-tab" data-tab="js">⚡ JavaScript</button>
                <button class="code-tab" data-tab="python">🐍 Python</button>
                <button class="code-tab" data-tab="preview">👁️ Preview</button>
            </div>
            
            <div class="code-content">
                <textarea id="codeEditor" class="code-editor" placeholder="// Seu código será gerado aqui automaticamente
// Digite no chat o que você quer criar!

console.log('🚀 JGNEXT NoCode Platform');
console.log('Aguardando sua solicitação...');"></textarea>
                <iframe id="codePreview" class="code-preview" src="about:blank"></iframe>
            </div>
        </div>
    </div>
    
    <!-- BARRA DE STATUS -->
    <div class="status-bar">
        <div class="status-item">
            <div class="status-indicator"></div>
            <span>Sistema Online</span>
        </div>
        <div class="status-item">
            <span>6 Agentes Ativos</span>
        </div>
        <div class="status-item">
            <span>196 Ferramentas Disponíveis</span>
        </div>
        <div class="status-item">
            <span id="currentAgent">Agente: Gabriel (Desenvolvimento)</span>
        </div>
    </div>
    
    <script>
        class JGNEXTNoCodeInterface {
            constructor() {
                this.chatInput = document.getElementById('chatInput');
                this.sendBtn = document.getElementById('sendBtn');
                this.chatMessages = document.getElementById('chatMessages');
                this.codeEditor = document.getElementById('codeEditor');
                this.codePreview = document.getElementById('codePreview');
                this.currentCode = {
                    html: '',
                    css: '',
                    js: '',
                    python: ''
                };
                this.activeTab = 'html';
                
                this.setupEventListeners();
                this.setupTabs();
            }
            
            setupEventListeners() {
                this.sendBtn.addEventListener('click', () => this.sendMessage());
                
                this.chatInput.addEventListener('keydown', (e) => {
                    if (e.key === 'Enter' && !e.shiftKey) {
                        e.preventDefault();
                        this.sendMessage();
                    }
                });
                
                this.chatInput.addEventListener('input', () => {
                    this.adjustTextareaHeight();
                });
            }
            
            setupTabs() {
                document.querySelectorAll('.code-tab').forEach(tab => {
                    tab.addEventListener('click', () => {
                        const tabName = tab.dataset.tab;
                        this.switchTab(tabName);
                    });
                });
            }
            
            switchTab(tabName) {
                // Remover active de todas as abas
                document.querySelectorAll('.code-tab').forEach(tab => {
                    tab.classList.remove('active');
                });
                
                // Ativar aba atual
                document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');
                
                if (tabName === 'preview') {
                    this.showPreview();
                } else {
                    this.showEditor();
                    this.activeTab = tabName;
                    this.codeEditor.value = this.currentCode[tabName] || '';
                }
            }
            
            showEditor() {
                this.codeEditor.style.display = 'block';
                this.codePreview.style.display = 'none';
            }
            
            showPreview() {
                this.codeEditor.style.display = 'none';
                this.codePreview.style.display = 'block';
                this.updatePreview();
            }
            
            updatePreview() {
                const html = this.currentCode.html || '';
                const css = this.currentCode.css || '';
                const js = this.currentCode.js || '';
                
                const fullHTML = `
                    <!DOCTYPE html>
                    <html>
                    <head>
                        <meta charset="UTF-8">
                        <style>${css}</style>
                    </head>
                    <body>
                        ${html}
                        <script>${js}</script>
                    </body>
                    </html>
                `;
                
                const blob = new Blob([fullHTML], { type: 'text/html' });
                this.codePreview.src = URL.createObjectURL(blob);
            }
            
            adjustTextareaHeight() {
                this.chatInput.style.height = 'auto';
                this.chatInput.style.height = Math.min(this.chatInput.scrollHeight, 120) + 'px';
            }
            
            async sendMessage() {
                const message = this.chatInput.value.trim();
                if (!message) return;
                
                // Adicionar mensagem do usuário
                this.addMessage('user', message);
                this.chatInput.value = '';
                this.adjustTextareaHeight();
                
                // Desabilitar botão
                this.sendBtn.disabled = true;
                this.sendBtn.textContent = 'Gerando...';
                
                try {
                    const response = await fetch('/api/chat', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ message })
                    });
                    
                    const data = await response.json();
                    
                    if (data.success) {
                        this.addMessage('assistant', data.response, data.agent);
                        
                        if (data.code) {
                            this.updateCode(data.code);
                        }
                    } else {
                        this.addMessage('assistant', 'Erro ao processar solicitação', '❌');
                    }
                } catch (error) {
                    this.addMessage('assistant', 'Erro de conexão', '❌');
                }
                
                // Reabilitar botão
                this.sendBtn.disabled = false;
                this.sendBtn.textContent = 'Enviar';
            }
            
            addMessage(type, content, agent = null) {
                const messageDiv = document.createElement('div');
                messageDiv.className = `message ${type}`;
                
                if (type === 'assistant') {
                    messageDiv.innerHTML = `
                        <div class="message-header">🤖 ${agent || 'Sistema'}</div>
                        <div>${content}</div>
                    `;
                } else {
                    messageDiv.innerHTML = `
                        <div class="message-header">👤 Você</div>
                        <div>${content}</div>
                    `;
                }
                
                this.chatMessages.appendChild(messageDiv);
                this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
            }
            
            updateCode(codeData) {
                // Atualizar código interno
                Object.assign(this.currentCode, codeData);
                
                // Atualizar editor se estiver na aba ativa
                if (this.currentCode[this.activeTab]) {
                    this.codeEditor.value = this.currentCode[this.activeTab];
                }
                
                // Piscar aba que tem código novo
                Object.keys(codeData).forEach(tab => {
                    const tabElement = document.querySelector(`[data-tab="${tab}"]`);
                    if (tabElement) {
                        tabElement.style.background = '#2563eb';
                        setTimeout(() => {
                            tabElement.style.background = '';
                        }, 1000);
                    }
                });
            }
        }
        
        // Inicializar quando DOM carregar
        document.addEventListener('DOMContentLoaded', () => {
            new JGNEXTNoCodeInterface();
        });
    </script>
</body>
</html>
        '''

    def run(self, host='127.0.0.1', port=5002):
        print("\n" + "="*60)
        print("🚀 JGNEXT NOCODE PLATFORM - INTERFACE PROFISSIONAL DIVIDIDA")
        print("="*60)
        print("✅ Layout dividido profissional (50% chat | 50% código)")
        print("✅ Interface similar ao Cursor/V0/Bolt.new")
        print("✅ Geração de código em tempo real")
        print("✅ Preview integrado")
        print("✅ Logo JGNEXT integrada")
        print("="*60)
        print(f"🌐 Interface: http://{host}:{port}")
        print("="*60)
        
        self.app.run(host=host, port=port, debug=False)

if __name__ == "__main__":
    platform = JGNEXTNoCodePlatform()
    platform.run()
