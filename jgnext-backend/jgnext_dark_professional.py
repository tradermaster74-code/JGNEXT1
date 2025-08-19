# JGNEXT AI - Interface Profissional Dark Theme
# Sistema completo com interface moderna e layout profissional
# Data: 2025-08-16

import time
import random
import logging
import os
import json
import uuid
from flask import Flask, render_template_string, request, Response, jsonify, send_from_directory
from flask_cors import CORS

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class JGNEXTProfessionalInterface:
    def __init__(self):
        """Inicializa o sistema com interface dark theme profissional"""
        print("🚀 Iniciando JGNEXT com interface profissional dark theme...")
        
        # Configuração do Flask
        self.app = Flask(__name__, static_url_path='/static')
        CORS(self.app)
        
        # Dados dos agentes (simplificado)
        self.agents = {
            'gabriel': {
                'name': 'Gabriel',
                'specialty': 'Desenvolvimento',
                'icon': '💻'
            }
        }
        
        # Configurar rotas do Flask
        self.setup_routes()
        
    def setup_routes(self):
        """Configurar todas as rotas da API"""
        
        @self.app.route('/')
        def home():
            return self.get_professional_interface()
        
        @self.app.route('/static/<path:path>')
        def static_files(path):
            return send_from_directory('static', path)
            
        @self.app.route('/chat', methods=['POST'])
        def chat():
            return self.handle_chat_request()
    
    def handle_chat_request(self):
        """Processa requisições de chat"""
        try:
            data = request.get_json()
            message = data.get('message', '').strip()
            
            if not message:
                return jsonify({'success': False, 'error': 'Mensagem vazia'})
            
            # Demo code - in real system would call AI model
            response = f"Recebido: {message}\n\nEsta é uma resposta de demonstração. Em um sistema completo, eu geraria código e projetos com base na sua solicitação."
            
            # Generate demo code
            if "site" in message.lower() or "página" in message.lower():
                code_html = """<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Site Gerado</title>
    <link rel="stylesheet" href="styles.css">
</head>
<body>
    <header>
        <nav>
            <div class="logo">MinhaMarca</div>
            <ul>
                <li><a href="#">Home</a></li>
                <li><a href="#">Produtos</a></li>
                <li><a href="#">Sobre</a></li>
                <li><a href="#">Contato</a></li>
            </ul>
        </nav>
    </header>
    
    <main>
        <section class="hero">
            <h1>Bem-vindo ao site gerado pelo JGNEXT</h1>
            <p>Uma solução completa para seu negócio</p>
            <button>Saiba mais</button>
        </section>
    </main>
    
    <footer>
        <p>© 2025 - Criado com JGNEXT</p>
    </footer>
</body>
</html>"""

                code_css = """* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    line-height: 1.6;
}

header {
    background-color: #2c3e50;
    color: white;
    padding: 1rem 2rem;
}

nav {
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.logo {
    font-size: 1.5rem;
    font-weight: bold;
}

nav ul {
    display: flex;
    list-style: none;
}

nav ul li {
    margin-left: 1rem;
}

nav ul li a {
    color: white;
    text-decoration: none;
}

.hero {
    height: 80vh;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    text-align: center;
    padding: 0 2rem;
    background: linear-gradient(rgba(0,0,0,0.5), rgba(0,0,0,0.5)), url('https://source.unsplash.com/random/1600x900/?business');
    background-size: cover;
    background-position: center;
    color: white;
}

.hero h1 {
    font-size: 3rem;
    margin-bottom: 1rem;
}

.hero p {
    font-size: 1.5rem;
    margin-bottom: 2rem;
}

button {
    padding: 0.8rem 2rem;
    background-color: #3498db;
    color: white;
    border: none;
    border-radius: 5px;
    font-size: 1rem;
    cursor: pointer;
    transition: background-color 0.3s;
}

button:hover {
    background-color: #2980b9;
}

footer {
    background-color: #2c3e50;
    color: white;
    text-align: center;
    padding: 1rem;
    margin-top: 2rem;
}"""

                code_js = """document.addEventListener('DOMContentLoaded', function() {
    console.log('Site carregado com sucesso!');
    
    // Adicionar animação nos botões
    const buttons = document.querySelectorAll('button');
    buttons.forEach(button => {
        button.addEventListener('click', function() {
            alert('Botão clicado! Em um site real, esta ação levaria a outra página ou funcionalidade.');
        });
    });
    
    // Adicionar efeito de scroll suave
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            document.querySelector(this.getAttribute('href')).scrollIntoView({
                behavior: 'smooth'
            });
        });
    });
});"""

                return jsonify({
                    'success': True,
                    'response': response,
                    'code': {
                        'html': code_html,
                        'css': code_css,
                        'js': code_js,
                        'currentTab': 'html'
                    }
                })
            
            return jsonify({
                'success': True,
                'response': response
            })
            
        except Exception as e:
            logger.error(f"Erro no chat: {e}")
            return jsonify({
                'success': False,
                'error': f'Erro interno: {str(e)}'
            })
    
    def get_professional_interface(self):
        """Retorna a interface profissional dark theme"""
        html = '''
<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>JGNEXT | Plataforma NoCode</title>
    <link rel="icon" href="/static/jgnext_logo_dark.png" type="image/png">
    <style>
        :root {
            --bg-color: #1a1d21;
            --bg-secondary: #20232a;
            --bg-tertiary: #282c34;
            --text-primary: #f0f0f0;
            --text-secondary: #a0a0a0;
            --accent-blue: #4d84ff;
            --accent-green: #26c281;
            --border-color: #333842;
            --input-bg: #2d323b;
            --header-height: 60px;
            --footer-height: 50px;
            --border-radius: 6px;
        }
        
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif;
        }
        
        body {
            background-color: var(--bg-color);
            color: var(--text-primary);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }
        
        /* Header com Logo */
        .app-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            height: var(--header-height);
            padding: 0 20px;
            background-color: var(--bg-secondary);
            border-bottom: 1px solid var(--border-color);
        }
        
        .logo-container {
            display: flex;
            align-items: center;
        }
        
        .logo-container img {
            height: 30px;
            margin-right: 8px;
        }
        
        .logo-text {
            color: var(--text-primary);
            font-size: 22px;
            font-weight: bold;
            letter-spacing: 0.5px;
        }
        
        .header-actions {
            display: flex;
            gap: 10px;
        }
        
        .btn {
            padding: 8px 14px;
            border-radius: var(--border-radius);
            font-weight: 500;
            font-size: 14px;
            cursor: pointer;
            transition: all 0.2s ease;
            border: none;
            outline: none;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        
        .btn-secondary {
            background-color: var(--bg-tertiary);
            color: var(--text-primary);
            border: 1px solid var(--border-color);
        }
        
        .btn-secondary:hover {
            background-color: #353a46;
        }
        
        .btn-primary {
            background-color: var(--accent-blue);
            color: white;
        }
        
        .btn-primary:hover {
            background-color: #3a70e3;
        }
        
        /* Main Content Area */
        .content-container {
            display: flex;
            flex: 1;
            overflow: hidden;
        }
        
        /* Chat Section */
        .chat-container {
            display: flex;
            flex-direction: column;
            width: 50%;
            border-right: 1px solid var(--border-color);
        }
        
        .chat-header {
            padding: 15px;
            display: flex;
            align-items: center;
            gap: 10px;
            border-bottom: 1px solid var(--border-color);
            background-color: var(--bg-secondary);
        }
        
        .chat-title {
            font-size: 16px;
            font-weight: 500;
        }
        
        .chat-messages {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
            display: flex;
            flex-direction: column;
            gap: 20px;
        }
        
        .message {
            max-width: 85%;
            padding: 14px;
            border-radius: var(--border-radius);
            line-height: 1.5;
            position: relative;
            animation: fadeIn 0.3s ease;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .system-message {
            background-color: var(--bg-secondary);
            color: var(--text-secondary);
            font-size: 14px;
            padding: 10px 14px;
            border-radius: var(--border-radius);
            align-self: center;
            text-align: center;
            max-width: 85%;
            width: max-content;
        }
        
        .ai-message {
            background-color: var(--bg-tertiary);
            color: var(--text-primary);
            align-self: flex-start;
            border-left: 3px solid var(--accent-blue);
            white-space: pre-wrap;
        }
        
        .user-message {
            background-color: var(--accent-blue);
            color: white;
            align-self: flex-end;
        }
        
        .chat-input-container {
            padding: 20px;
            background-color: var(--bg-secondary);
            border-top: 1px solid var(--border-color);
            position: relative;
        }
        
        .chat-input-wrapper {
            display: flex;
            align-items: center;
            background-color: var(--input-bg);
            border-radius: var(--border-radius);
            overflow: hidden;
            padding: 0 10px;
            border: 1px solid var(--border-color);
        }
        
        .chat-input {
            flex: 1;
            padding: 12px 15px;
            background-color: transparent;
            border: none;
            outline: none;
            color: var(--text-primary);
            font-size: 15px;
        }
        
        .send-btn {
            background-color: var(--accent-blue);
            color: white;
            border: none;
            width: 36px;
            height: 36px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            transition: background-color 0.2s;
            margin-left: 10px;
        }
        
        .send-btn:hover {
            background-color: #3a70e3;
        }
        
        .send-btn svg {
            width: 16px;
            height: 16px;
        }
        
        .chat-input::placeholder {
            color: var(--text-secondary);
        }
        
        /* Code Section */
        .code-container {
            display: flex;
            flex-direction: column;
            width: 50%;
        }
        
        .code-header {
            padding: 15px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            border-bottom: 1px solid var(--border-color);
            background-color: var(--bg-secondary);
        }
        
        .code-title {
            font-size: 16px;
            font-weight: 500;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .code-actions {
            display: flex;
            gap: 10px;
        }
        
        .tab-container {
            display: flex;
            background-color: var(--bg-tertiary);
            overflow-x: auto;
            border-bottom: 1px solid var(--border-color);
        }
        
        .tab {
            padding: 10px 20px;
            cursor: pointer;
            font-size: 14px;
            border-right: 1px solid var(--border-color);
            transition: all 0.2s;
            display: flex;
            align-items: center;
            gap: 6px;
            white-space: nowrap;
        }
        
        .tab.active {
            background-color: var(--bg-secondary);
            color: var(--accent-blue);
            border-bottom: 2px solid var(--accent-blue);
        }
        
        .tab:hover:not(.active) {
            background-color: #30343d;
        }
        
        .code-content {
            flex: 1;
            position: relative;
            overflow: hidden;
        }
        
        .code-editor {
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            padding: 15px;
            font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
            font-size: 14px;
            line-height: 1.5;
            white-space: pre-wrap;
            overflow-y: auto;
            background-color: var(--bg-color);
            color: #d4d4d4;
            display: none;
        }
        
        .code-editor.active {
            display: block;
        }
        
        .preview-container {
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background-color: white;
            display: none;
        }
        
        .preview-container.active {
            display: block;
        }
        
        iframe {
            width: 100%;
            height: 100%;
            border: none;
        }
        
        /* Syntax Highlighting */
        .token.comment { color: #6A9955; }
        .token.string { color: #CE9178; }
        .token.number { color: #B5CEA8; }
        .token.keyword { color: #569CD6; }
        .token.operator { color: #D4D4D4; }
        .token.tag { color: #569CD6; }
        .token.attribute { color: #9CDCFE; }
        .token.function { color: #DCDCAA; }
        .token.class-name { color: #4EC9B0; }
        
        /* Agent Status Bar */
        .agent-status-bar {
            height: var(--footer-height);
            background-color: var(--bg-secondary);
            border-top: 1px solid var(--border-color);
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0 20px;
        }
        
        .agent-info {
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .agent-avatar {
            width: 24px;
            height: 24px;
            background-color: var(--accent-blue);
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 14px;
        }
        
        .agent-name {
            font-size: 14px;
            font-weight: 500;
        }
        
        .agent-specialty {
            font-size: 12px;
            color: var(--text-secondary);
        }
        
        .tool-info {
            font-size: 12px;
            color: var(--text-secondary);
            display: flex;
            align-items: center;
            gap: 5px;
        }
        
        @media (max-width: 768px) {
            .content-container {
                flex-direction: column;
            }
            
            .chat-container, .code-container {
                width: 100%;
                height: 50%;
            }
        }
    </style>
</head>
<body>
    <!-- Header com Logo -->
    <div class="app-header">
        <div class="logo-container">
            <img src="/static/jgnext_logo_dark.png" alt="JGNEXT Logo" />
            <div class="logo-text">JGNEXT</div>
        </div>
        <div class="header-actions">
            <button class="btn btn-secondary">Salvar</button>
            <button class="btn btn-secondary">Export</button>
            <button class="btn btn-primary">Deploy</button>
        </div>
    </div>
    
    <!-- Main Content Area -->
    <div class="content-container">
        <!-- Chat Section -->
        <div class="chat-container">
            <div class="chat-header">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M8 9H16M8 13H14M8 17H12M8 5C6.89543 5 6 5.89543 6 7V17C6 18.1046 6.89543 19 8 19H16C17.1046 19 18 18.1046 18 17V7C18 5.89543 17.1046 5 16 5H8Z" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                </svg>
                <div class="chat-title">Chat de Conversação</div>
            </div>
            
            <div class="chat-messages" id="chatMessages">
                <div class="message ai-message">
                    <p>Olá! Sou seu IA NoCode. Descreva o que você quer criar e eu vou gerar o código automaticamente. Exemplos:</p>
                    <ul style="margin-left: 20px; margin-top: 10px;">
                        <li>"Crie um site de vendas moderno"</li>
                        <li>"Faça uma landing page para meu produto"</li>
                        <li>"Desenvolva um app Python simples"</li>
                    </ul>
                </div>
            </div>
            
            <div class="chat-input-container">
                <div class="chat-input-wrapper">
                    <input type="text" id="messageInput" class="chat-input" placeholder="Digite sua mensagem..." />
                    <button id="sendBtn" class="send-btn">
                        <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                            <path d="M22 2L11 13" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                            <path d="M22 2L15 22L11 13L2 9L22 2Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                        </svg>
                    </button>
                </div>
            </div>
        </div>
        
        <!-- Code Section -->
        <div class="code-container">
            <div class="code-header">
                <div class="code-title">
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <path d="M8 3H7C5.89543 3 5 3.89543 5 5V19C5 20.1046 5.89543 21 7 21H17C18.1046 21 19 20.1046 19 19V5C19 3.89543 18.1046 3 17 3H16M12 3C10.8954 3 10 3.89543 10 5C10 6.10457 10.8954 7 12 7C13.1046 7 14 6.10457 14 5C14 3.89543 13.1046 3 12 3Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                    </svg>
                    <span>Geração de Código</span>
                </div>
                <div class="code-actions">
                    <button class="btn btn-secondary">Novo</button>
                    <button class="btn btn-secondary">Salvar</button>
                    <button class="btn btn-primary">Executar</button>
                </div>
            </div>
            
            <div class="tab-container" id="codeTabs">
                <div class="tab active" data-tab="html">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <path d="M9 22L3 16L9 10" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                        <path d="M15 22L21 16L15 10" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" transform="rotate(180 18 16)"/>
                    </svg>
                    HTML
                </div>
                <div class="tab" data-tab="css">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <path d="M4 3L5.77778 16.0895L12 19L18.2222 16.0895L20 3H4Z" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>
                        <path d="M7 7H17L16 15L12 16.5L8 15L7.5 12.5" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                    </svg>
                    CSS
                </div>
                <div class="tab" data-tab="js">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <path d="M3 3H21V21H3V3Z" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>
                        <path d="M9 8V17C9 17 9 18 8 18C7 18 7 17 7 17" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                        <path d="M13 8V12C13 12.5 13 13 14 13C15 13 15 12.5 15 12V8" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                        <path d="M14 16V17" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                    </svg>
                    JavaScript
                </div>
                <div class="tab" data-tab="python">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <path d="M12 2C9.71613 2 8.61567 2.20408 7.5 2.74316C6.5 3.22964 6 4.28299 6 5.6V7H12V8H4C2.89543 8 2 8.89543 2 10C2 11.1046 2.89543 12 4 12H5V17C5 19.2091 6.79086 21 9 21H12H15C17.2091 21 19 19.2091 19 17V12H20C21.1046 12 22 11.1046 22 10C22 8.89543 21.1046 8 20 8H18V5.6C18 4.28299 17.5 3.22964 16.5 2.74316C15.3843 2.20408 14.2839 2 12 2Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                        <circle cx="9" cy="10" r="1" fill="currentColor"/>
                        <circle cx="15" cy="14" r="1" fill="currentColor"/>
                    </svg>
                    Python
                </div>
                <div class="tab" data-tab="preview">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <path d="M15 12C15 13.6569 13.6569 15 12 15C10.3431 15 9 13.6569 9 12C9 10.3431 10.3431 9 12 9C13.6569 9 15 10.3431 15 12Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                        <path d="M12.0004 5C7.52281 5 3.73253 7.94288 2.45825 12C3.73253 16.0571 7.52281 19 12.0004 19C16.478 19 20.2683 16.0571 21.5426 12C20.2683 7.94288 16.478 5 12.0004 5Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                    </svg>
                    Preview
                </div>
            </div>
            
            <div class="code-content">
                <!-- Code editors for each tab -->
                <div id="htmlEditor" class="code-editor active">
// Seu código será gerado aqui automaticamente
// Digite no chat o que você quer criar!

console.log("🚀 JGNEXT NoCode Platform");
console.log("Aguardando sua solicitação...");
                </div>
                
                <div id="cssEditor" class="code-editor"></div>
                <div id="jsEditor" class="code-editor"></div>
                <div id="pythonEditor" class="code-editor"></div>
                
                <!-- Preview container -->
                <div id="previewContainer" class="preview-container">
                    <iframe id="previewFrame" sandbox="allow-scripts allow-same-origin"></iframe>
                </div>
            </div>
        </div>
    </div>
    
    <!-- Agent Status Bar -->
    <div class="agent-status-bar">
        <div class="agent-info">
            <div class="agent-avatar">💻</div>
            <div>
                <div class="agent-name">Gabriel</div>
                <div class="agent-specialty">Desenvolvimento</div>
            </div>
        </div>
        <div class="tool-info">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M14 7L17 10M11 10L9 12L4 17L7 20L12 15L14 13M7 3L5 5L9 9L11 7L7 3Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
            34 Ferramentas Disponíveis
        </div>
    </div>
    
    <script>
        document.addEventListener('DOMContentLoaded', function() {
            const messageInput = document.getElementById('messageInput');
            const sendBtn = document.getElementById('sendBtn');
            const chatMessages = document.getElementById('chatMessages');
            const codeTabs = document.getElementById('codeTabs');
            const codeEditors = {
                html: document.getElementById('htmlEditor'),
                css: document.getElementById('cssEditor'),
                js: document.getElementById('jsEditor'),
                python: document.getElementById('pythonEditor')
            };
            const previewContainer = document.getElementById('previewContainer');
            const previewFrame = document.getElementById('previewFrame');
            
            // Ativa o tab selecionado e mostra o editor correspondente
            function activateTab(tabId) {
                // Desativa todos os tabs
                document.querySelectorAll('.tab').forEach(tab => {
                    tab.classList.remove('active');
                });
                
                // Desativa todos os editores
                document.querySelectorAll('.code-editor').forEach(editor => {
                    editor.classList.remove('active');
                });
                
                // Desativa o preview
                previewContainer.classList.remove('active');
                
                // Ativa o tab selecionado
                document.querySelector(`.tab[data-tab="${tabId}"]`).classList.add('active');
                
                if (tabId === 'preview') {
                    // Se for o tab de preview, mostra o preview
                    previewContainer.classList.add('active');
                    updatePreview();
                } else {
                    // Senão, mostra o editor correspondente
                    codeEditors[tabId]?.classList.add('active');
                }
            }
            
            // Configura os tabs
            codeTabs.querySelectorAll('.tab').forEach(tab => {
                tab.addEventListener('click', () => {
                    const tabId = tab.getAttribute('data-tab');
                    activateTab(tabId);
                });
            });
            
            // Adiciona mensagem ao chat
            function addMessage(type, content) {
                const messageDiv = document.createElement('div');
                messageDiv.className = `message ${type}-message`;
                messageDiv.innerHTML = content;
                chatMessages.appendChild(messageDiv);
                chatMessages.scrollTop = chatMessages.scrollHeight;
            }
            
            // Atualiza o preview
            function updatePreview() {
                const htmlContent = codeEditors.html.textContent || '';
                const cssContent = codeEditors.css.textContent || '';
                const jsContent = codeEditors.js.textContent || '';
                
                const fullContent = `
                    <!DOCTYPE html>
                    <html>
                    <head>
                        <style>${cssContent}</style>
                    </head>
                    <body>
                        ${htmlContent}
                        <script>${jsContent}<\/script>
                    </body>
                    </html>
                `;
                
                const blob = new Blob([fullContent], { type: 'text/html' });
                previewFrame.src = URL.createObjectURL(blob);
            }
            
            // Envia mensagem
            async function sendMessage() {
                const message = messageInput.value.trim();
                if (!message) return;
                
                // Adiciona mensagem do usuário ao chat
                addMessage('user', message);
                
                // Limpa o input
                messageInput.value = '';
                
                // Desabilita o botão durante o processamento
                sendBtn.disabled = true;
                
                try {
                    // Envia a mensagem para o servidor
                    const response = await fetch('/chat', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify({ message })
                    });
                    
                    const data = await response.json();
                    
                    // Adiciona a resposta ao chat
                    if (data.success) {
                        addMessage('ai', data.response);
                        
                        // Atualiza os editores de código se houver código
                        if (data.code) {
                            codeEditors.html.textContent = data.code.html || '';
                            codeEditors.css.textContent = data.code.css || '';
                            codeEditors.js.textContent = data.code.js || '';
                            codeEditors.python.textContent = data.code.python || '';
                            
                            // Ativa o tab correspondente
                            if (data.code.currentTab) {
                                activateTab(data.code.currentTab);
                            }
                        }
                    } else {
                        addMessage('system', `Erro: ${data.error}`);
                    }
                } catch (error) {
                    console.error('Erro ao enviar mensagem:', error);
                    addMessage('system', `Erro de conexão: ${error.message}`);
                }
                
                // Reabilita o botão
                sendBtn.disabled = false;
            }
            
            // Evento de clique do botão de envio
            sendBtn.addEventListener('click', sendMessage);
            
            // Evento de pressionar Enter no input
            messageInput.addEventListener('keypress', function(e) {
                if (e.key === 'Enter') {
                    sendMessage();
                }
            });
            
            // Foca no input ao iniciar
            messageInput.focus();
            
            console.log("Interface JGNEXT inicializada com sucesso!");
        });
    </script>
</body>
</html>
        '''
        return html
        
    def run(self, host='0.0.0.0', port=5002, debug=False):
        """Executar o servidor Flask"""
        print("="*60)
        print("🚀 JGNEXT NoCode Platform")
        print("Interface Profissional Dark Theme")
        print("="*60)
        print(f"🌐 Servidor iniciado em http://127.0.0.1:{port}")
        print("💻 Layout dividido profissional com tema dark")
        print("🔥 Envie sua solicitação no chat para gerar código")
        print("="*60)
        
        try:
            self.app.run(host=host, port=port, debug=debug, threaded=True)
        except KeyboardInterrupt:
            print("\n👋 Sistema encerrado pelo usuário")
        except Exception as e:
            print(f"\n❌ Erro ao executar servidor: {e}")


def main():
    """Função principal - executa o sistema"""
    try:
        print("🔧 Inicializando JGNEXT Professional Interface...")
        
        # Criar instância do sistema
        system = JGNEXTProfessionalInterface()
        
        # Executar servidor web
        system.run(port=5002)
        
    except Exception as e:
        print(f"💥 ERRO CRÍTICO: {e}")
        print("❌ Falha na inicialização do sistema")
        input("Pressione ENTER para sair...")


if __name__ == "__main__":
    main()
