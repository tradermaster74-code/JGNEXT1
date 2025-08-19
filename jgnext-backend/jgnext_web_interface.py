# JGNEXT WEB INTERFACE - Interface Web Moderna com Colaboração de Agentes
# Baseada no design MGX mas com identidade visual JGNEXT
# Sistema completo de chat com colaboração em tempo real
# Data: 2025-08-16

from flask import Flask, render_template, request, Response, jsonify, send_from_directory
from flask_cors import CORS
import json
import asyncio
import threading
import time
import os
from jgnext_enhanced_streaming import JGNEXTEnhancedStreamingChat
from jgnext_agent_collaboration import PriorityLevel

app = Flask(__name__)
CORS(app)

# Instância do sistema enhanced
enhanced_chat = JGNEXTEnhancedStreamingChat()

@app.route('/')
def index():
    """Página principal da interface JGNEXT"""
    return render_template('jgnext_interface.html')

@app.route('/static/<path:filename>')
def static_files(filename):
    """Serve arquivos estáticos"""
    return send_from_directory('static', filename)

@app.route('/api/agents')
def get_agents():
    """Retorna informações dos agentes JGNEXT"""
    agents_info = []
    for specialty, agent in enhanced_chat.chat_system.agent_selector.agents.items():
        agents_info.append({
            'id': specialty.value,
            'name': agent['name'],
            'full_name': agent['full_name'],
            'avatar': agent['avatar'],
            'description': agent['description'],
            'expertise': agent.get('expertise', {}).get('core_skills', [])[:5]
        })
    
    return jsonify(agents_info)

@app.route('/api/chat/enhanced', methods=['POST'])
def chat_enhanced():
    """Endpoint para chat com colaboração"""
    data = request.get_json()
    message = data.get('message', '')
    is_admin = data.get('is_admin', False)
    
    if not message:
        return jsonify({'error': 'Mensagem não pode estar vazia'}), 400
    
    try:
        # Simular detecção de prioridade
        if is_admin:
            message = "Como admin master, " + message
        
        # Processar com sistema enhanced (simulado para API)
        user_priority = enhanced_chat.detect_user_priority(message)
        
        # Análise básica
        agent_selection = enhanced_chat.chat_system.agent_selector.select_agent(message)
        primary_agent = agent_selection["selected_agent"]
        
        from jgnext_agent_selector import AgentSpecialty
        primary_specialty = AgentSpecialty(primary_agent["specialty"])
        
        collab_analysis = enhanced_chat.collaboration_system.analyze_collaboration_need(
            message, primary_specialty, user_priority
        )
        
        response_data = {
            'success': True,
            'primary_agent': {
                'name': primary_agent['name'],
                'full_name': primary_agent['full_name'],
                'avatar': primary_agent['avatar'],
                'specialty': primary_agent['specialty']
            },
            'user_priority': user_priority.value,
            'collaboration_needed': collab_analysis['collaboration_needed'],
            'team_size': len(collab_analysis['involved_specialties']),
            'confidence': collab_analysis['confidence'],
            'response': f"Sistema JGNEXT processou sua solicitação com {len(collab_analysis['involved_specialties'])} especialista(s). Colaboração {'necessária' if collab_analysis['collaboration_needed'] else 'não necessária'}.",
            'tools_available': len(enhanced_chat.chat_system.get_agent_tools_info().get(primary_agent['specialty'].upper(), {}).get('total_tools', 0))
        }
        
        if collab_analysis['collaboration_needed']:
            # Criar estratégia de colaboração
            strategy = enhanced_chat.collaboration_system.create_collaboration_strategy(collab_analysis, message)
            response_data['collaboration_strategy'] = {
                'collaboration_id': strategy['collaboration_id'],
                'leader': strategy['leader'].value,
                'team_members': [spec.value for spec in strategy['team_members']],
                'estimated_time': strategy['estimated_delivery_time'],
                'workflow_phases': len(strategy['workflow_steps'])
            }
        
        return jsonify(response_data)
        
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@app.route('/api/stats')
def get_system_stats():
    """Retorna estatísticas do sistema"""
    try:
        collab_stats = enhanced_chat.collaboration_system.get_system_stats()
        agent_tools = enhanced_chat.chat_system.get_agent_tools_info()
        
        total_tools = sum(info['total_tools'] for info in agent_tools.values())
        
        return jsonify({
            'collaboration_stats': collab_stats,
            'agent_tools_count': agent_tools,
            'total_tools': total_tools,
            'system_status': 'online',
            'version': '2.0-Enhanced'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Salvar template HTML moderno
template_html = '''<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>JGNEXT AI - Plataforma de Colaboração Inteligente</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            background: #0a0a0f;
            color: #ffffff;
            overflow-x: hidden;
        }
        
        /* Header */
        .header {
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            padding: 1rem 2rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid #2a2a4a;
            backdrop-filter: blur(10px);
        }
        
        .logo-section {
            display: flex;
            align-items: center;
            gap: 1rem;
        }
        
        .logo {
            width: 50px;
            height: 50px;
            border-radius: 8px;
        }
        
        .logo-text {
            font-size: 1.5rem;
            font-weight: 700;
            background: linear-gradient(45deg, #00d4ff, #7c3aed);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        
        .status-indicator {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            padding: 0.5rem 1rem;
            background: rgba(34, 197, 94, 0.1);
            border: 1px solid #22c55e;
            border-radius: 20px;
            font-size: 0.9rem;
        }
        
        .status-dot {
            width: 8px;
            height: 8px;
            background: #22c55e;
            border-radius: 50%;
            animation: pulse 2s infinite;
        }
        
        /* Main Layout */
        .main-container {
            display: flex;
            height: calc(100vh - 80px);
        }
        
        /* Sidebar */
        .sidebar {
            width: 320px;
            background: linear-gradient(180deg, #1e1e2e 0%, #262640 100%);
            border-right: 1px solid #2a2a4a;
            display: flex;
            flex-direction: column;
            overflow-y: auto;
        }
        
        .sidebar-section {
            padding: 1.5rem;
            border-bottom: 1px solid rgba(42, 42, 74, 0.5);
        }
        
        .sidebar-title {
            font-size: 1.1rem;
            font-weight: 600;
            margin-bottom: 1rem;
            color: #a0a0b8;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        .agent-card {
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 12px;
            padding: 1rem;
            margin-bottom: 0.5rem;
            cursor: pointer;
            transition: all 0.3s ease;
            position: relative;
            overflow: hidden;
        }
        
        .agent-card:hover {
            background: rgba(124, 58, 237, 0.1);
            border-color: #7c3aed;
            transform: translateY(-2px);
        }
        
        .agent-card.active {
            background: linear-gradient(135deg, rgba(124, 58, 237, 0.2), rgba(0, 212, 255, 0.1));
            border-color: #00d4ff;
        }
        
        .agent-header {
            display: flex;
            align-items: center;
            gap: 0.75rem;
            margin-bottom: 0.5rem;
        }
        
        .agent-avatar {
            font-size: 1.5rem;
            width: 40px;
            height: 40px;
            display: flex;
            align-items: center;
            justify-content: center;
            background: rgba(124, 58, 237, 0.2);
            border-radius: 50%;
            border: 2px solid rgba(124, 58, 237, 0.5);
        }
        
        .agent-info h3 {
            font-size: 1rem;
            font-weight: 600;
            color: #ffffff;
        }
        
        .agent-info p {
            font-size: 0.8rem;
            color: #a0a0b8;
            text-transform: capitalize;
        }
        
        .agent-description {
            font-size: 0.8rem;
            color: #b0b0c8;
            line-height: 1.4;
        }
        
        .system-stats {
            background: rgba(0, 212, 255, 0.05);
            border: 1px solid rgba(0, 212, 255, 0.2);
            border-radius: 12px;
            padding: 1rem;
        }
        
        .stat-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0.5rem 0;
            border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        }
        
        .stat-item:last-child {
            border-bottom: none;
        }
        
        .stat-label {
            font-size: 0.9rem;
            color: #a0a0b8;
        }
        
        .stat-value {
            font-weight: 600;
            color: #00d4ff;
        }
        
        /* Chat Area */
        .chat-container {
            flex: 1;
            display: flex;
            flex-direction: column;
            background: linear-gradient(180deg, #0a0a0f 0%, #1a1a2e 100%);
        }
        
        .chat-header {
            padding: 1.5rem;
            border-bottom: 1px solid #2a2a4a;
            background: rgba(26, 26, 46, 0.8);
            backdrop-filter: blur(10px);
        }
        
        .chat-title {
            font-size: 1.3rem;
            font-weight: 600;
            margin-bottom: 0.5rem;
            background: linear-gradient(45deg, #ffffff, #a0a0b8);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        
        .chat-subtitle {
            color: #a0a0b8;
            font-size: 0.9rem;
        }
        
        .messages-area {
            flex: 1;
            overflow-y: auto;
            padding: 2rem;
            display: flex;
            flex-direction: column;
            gap: 1rem;
        }
        
        .message {
            max-width: 80%;
            padding: 1rem 1.5rem;
            border-radius: 18px;
            position: relative;
            animation: fadeInUp 0.3s ease;
        }
        
        .message.user {
            align-self: flex-end;
            background: linear-gradient(135deg, #7c3aed, #a855f7);
            color: white;
            margin-left: auto;
        }
        
        .message.assistant {
            align-self: flex-start;
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.1);
            color: #ffffff;
        }
        
        .message.collaboration {
            align-self: center;
            background: linear-gradient(135deg, rgba(0, 212, 255, 0.1), rgba(124, 58, 237, 0.1));
            border: 1px solid rgba(0, 212, 255, 0.3);
            max-width: 90%;
            text-align: center;
        }
        
        .message-header {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            margin-bottom: 0.5rem;
            font-weight: 600;
            font-size: 0.9rem;
        }
        
        .collaboration-info {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 1rem;
            margin-top: 1rem;
            padding: 1rem;
            background: rgba(0, 0, 0, 0.2);
            border-radius: 12px;
        }
        
        .info-card {
            text-align: center;
            padding: 0.5rem;
        }
        
        .info-value {
            font-size: 1.2rem;
            font-weight: 700;
            color: #00d4ff;
            margin-bottom: 0.25rem;
        }
        
        .info-label {
            font-size: 0.8rem;
            color: #a0a0b8;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        /* Input Area */
        .input-container {
            padding: 1.5rem;
            border-top: 1px solid #2a2a4a;
            background: rgba(26, 26, 46, 0.9);
            backdrop-filter: blur(10px);
        }
        
        .input-wrapper {
            position: relative;
            display: flex;
            gap: 1rem;
            align-items: flex-end;
        }
        
        .message-input {
            flex: 1;
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 20px;
            padding: 1rem 1.5rem;
            color: #ffffff;
            font-size: 1rem;
            line-height: 1.4;
            resize: none;
            min-height: 50px;
            max-height: 150px;
            transition: all 0.3s ease;
        }
        
        .message-input:focus {
            outline: none;
            border-color: #7c3aed;
            background: rgba(124, 58, 237, 0.1);
        }
        
        .message-input::placeholder {
            color: #6b7280;
        }
        
        .input-controls {
            display: flex;
            gap: 0.5rem;
        }
        
        .control-button {
            padding: 0.75rem;
            background: rgba(124, 58, 237, 0.1);
            border: 1px solid rgba(124, 58, 237, 0.3);
            border-radius: 12px;
            color: #7c3aed;
            cursor: pointer;
            transition: all 0.3s ease;
            font-size: 0.9rem;
            text-align: center;
            min-width: 60px;
        }
        
        .control-button:hover {
            background: rgba(124, 58, 237, 0.2);
            border-color: #7c3aed;
        }
        
        .control-button.admin {
            background: linear-gradient(135deg, #f59e0b, #d97706);
            border-color: #f59e0b;
            color: white;
        }
        
        .send-button {
            padding: 1rem 2rem;
            background: linear-gradient(135deg, #7c3aed, #a855f7);
            border: none;
            border-radius: 16px;
            color: white;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
        }
        
        .send-button:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(124, 58, 237, 0.4);
        }
        
        .send-button:disabled {
            opacity: 0.5;
            cursor: not-allowed;
            transform: none;
        }
        
        /* Animations */
        @keyframes fadeInUp {
            from {
                opacity: 0;
                transform: translateY(20px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
        
        /* Responsive */
        @media (max-width: 768px) {
            .main-container {
                flex-direction: column;
            }
            
            .sidebar {
                width: 100%;
                max-height: 300px;
            }
            
            .header {
                padding: 1rem;
            }
            
            .messages-area {
                padding: 1rem;
            }
        }
        
        .loading {
            display: inline-block;
            width: 20px;
            height: 20px;
            border: 3px solid rgba(255, 255, 255, 0.3);
            border-radius: 50%;
            border-top: 3px solid #00d4ff;
            animation: spin 1s linear infinite;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
    </style>
</head>
<body>
    <!-- Header -->
    <header class="header">
        <div class="logo-section">
            <img src="/static/jgnext_logo_dark.png" alt="JGNEXT Logo" class="logo">
            <div class="logo-text">JGNEXT AI</div>
        </div>
        <div class="status-indicator">
            <div class="status-dot"></div>
            <span>Sistema Online</span>
        </div>
    </header>

    <!-- Main Container -->
    <div class="main-container">
        <!-- Sidebar -->
        <aside class="sidebar">
            <!-- Agents Section -->
            <div class="sidebar-section">
                <h2 class="sidebar-title">🤖 Agentes Especializados</h2>
                <div id="agents-list">
                    <!-- Agents will be loaded here -->
                </div>
            </div>
            
            <!-- System Stats -->
            <div class="sidebar-section">
                <h2 class="sidebar-title">📊 Estatísticas</h2>
                <div class="system-stats">
                    <div class="stat-item">
                        <span class="stat-label">Colaborações</span>
                        <span class="stat-value" id="collab-count">0</span>
                    </div>
                    <div class="stat-item">
                        <span class="stat-label">Ferramentas</span>
                        <span class="stat-value" id="tools-count">0</span>
                    </div>
                    <div class="stat-item">
                        <span class="stat-label">Taxa de Sucesso</span>
                        <span class="stat-value">100%</span>
                    </div>
                    <div class="stat-item">
                        <span class="stat-label">Versão</span>
                        <span class="stat-value">2.0</span>
                    </div>
                </div>
            </div>
        </aside>

        <!-- Chat Container -->
        <main class="chat-container">
            <!-- Chat Header -->
            <div class="chat-header">
                <h1 class="chat-title">Plataforma de Colaboração Inteligente</h1>
                <p class="chat-subtitle">Sistema JGNEXT com 6 agentes especializados e 23 ferramentas integradas</p>
            </div>

            <!-- Messages Area -->
            <div class="messages-area" id="messages-area">
                <div class="message assistant">
                    <div class="message-header">
                        🤖 <strong>Sistema JGNEXT</strong>
                    </div>
                    <div>
                        Olá! Sou Alex, um assistente AI da JGNEXT pronto para ajudá-lo com desenvolvimento web, aplicativos e implementação. 
                        <br><br>
                        Nossa plataforma conta com <strong>6 agentes especializados</strong> que trabalham em colaboração para entregar soluções de excelência:
                        <br><br>
                        🎯 <strong>O que posso fazer por você hoje?</strong>
                        <ul style="margin: 1rem 0; padding-left: 1.5rem;">
                            <li>Desenvolvimento web e aplicações</li>
                            <li>Soluções de segurança avançadas</li>
                            <li>Estratégias de marketing digital</li>
                            <li>Análises de negócios e KPIs</li>
                            <li>Suporte técnico especializado</li>
                        </ul>
                    </div>
                </div>
            </div>

            <!-- Input Container -->
            <div class="input-container">
                <div class="input-wrapper">
                    <textarea 
                        id="message-input" 
                        class="message-input" 
                        placeholder="Digite sua mensagem... (Shift + Enter para nova linha)"
                        rows="1"
                    ></textarea>
                    <div class="input-controls">
                        <div class="control-button admin" id="admin-toggle" title="Modo Admin Master">
                            👑 Admin
                        </div>
                        <div class="control-button" id="clear-chat" title="Limpar Chat">
                            🗑️ Limpar
                        </div>
                    </div>
                    <button class="send-button" id="send-button">
                        Enviar
                    </button>
                </div>
            </div>
        </main>
    </div>

    <script>
        class JGNEXTInterface {
            constructor() {
                this.isAdminMode = false;
                this.currentAgents = [];
                this.isProcessing = false;
                
                this.initializeComponents();
                this.loadAgents();
                this.loadStats();
            }
            
            initializeComponents() {
                this.messageInput = document.getElementById('message-input');
                this.sendButton = document.getElementById('send-button');
                this.messagesArea = document.getElementById('messages-area');
                this.adminToggle = document.getElementById('admin-toggle');
                this.clearChat = document.getElementById('clear-chat');
                
                // Event listeners
                this.sendButton.addEventListener('click', () => this.sendMessage());
                this.messageInput.addEventListener('keydown', (e) => {
                    if (e.key === 'Enter' && !e.shiftKey) {
                        e.preventDefault();
                        this.sendMessage();
                    }
                });
                
                this.adminToggle.addEventListener('click', () => this.toggleAdminMode());
                this.clearChat.addEventListener('click', () => this.clearMessages());
            }
            
            async loadAgents() {
                try {
                    const response = await fetch('/api/agents');
                    const agents = await response.json();
                    this.currentAgents = agents;
                    this.renderAgents(agents);
                } catch (error) {
                    console.error('Erro ao carregar agentes:', error);
                }
            }
            
            renderAgents(agents) {
                const agentsList = document.getElementById('agents-list');
                agentsList.innerHTML = '';
                
                agents.forEach(agent => {
                    const agentCard = document.createElement('div');
                    agentCard.className = 'agent-card';
                    agentCard.innerHTML = `
                        <div class="agent-header">
                            <div class="agent-avatar">${agent.avatar}</div>
                            <div class="agent-info">
                                <h3>${agent.name}</h3>
                                <p>${agent.id}</p>
                            </div>
                        </div>
                        <div class="agent-description">
                            ${agent.description}
                        </div>
                    `;
                    agentsList.appendChild(agentCard);
                });
            }
            
            async loadStats() {
                try {
                    const response = await fetch('/api/stats');
                    const stats = await response.json();
                    
                    document.getElementById('collab-count').textContent = 
                        stats.collaboration_stats?.total_collaborations || 0;
                    document.getElementById('tools-count').textContent = 
                        stats.total_tools || 0;
                } catch (error) {
                    console.error('Erro ao carregar estatísticas:', error);
                }
            }
            
            toggleAdminMode() {
                this.isAdminMode = !this.isAdminMode;
                this.adminToggle.classList.toggle('active', this.isAdminMode);
                this.adminToggle.innerHTML = this.isAdminMode ? 
                    '👑 Admin ON' : '👑 Admin';
                
                if (this.isAdminMode) {
                    this.addMessage('system', 'Modo Admin Master ativado! Prioridade máxima garantida. 👑');
                }
            }
            
            clearMessages() {
                const systemMessages = this.messagesArea.querySelectorAll('.message.assistant');
                this.messagesArea.innerHTML = '';
                if (systemMessages.length > 0) {
                    this.messagesArea.appendChild(systemMessages[0]); // Manter mensagem inicial
                }
            }
            
            async sendMessage() {
                const message = this.messageInput.value.trim();
                if (!message || this.isProcessing) return;
                
                this.isProcessing = true;
                this.sendButton.disabled = true;
                this.sendButton.innerHTML = '<div class="loading"></div>';
                
                // Adicionar mensagem do usuário
                this.addMessage('user', message);
                this.messageInput.value = '';
                
                try {
                    const response = await fetch('/api/chat/enhanced', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({
                            message: message,
                            is_admin: this.isAdminMode
                        })
                    });
                    
                    const data = await response.json();
                    
                    if (data.success) {
                        // Mostrar informações de colaboração se necessário
                        if (data.collaboration_needed) {
                            this.addCollaborationMessage(data);
                        }
                        
                        // Resposta do agente
                        this.addMessage('assistant', data.response, data.primary_agent);
                        
                        // Atualizar estatísticas
                        this.loadStats();
                    } else {
                        this.addMessage('system', 'Erro: ' + data.error);
                    }
                    
                } catch (error) {
                    this.addMessage('system', 'Erro de conexão: ' + error.message);
                }
                
                this.isProcessing = false;
                this.sendButton.disabled = false;
                this.sendButton.innerHTML = 'Enviar';
            }
            
            addMessage(type, content, agent = null) {
                const messageDiv = document.createElement('div');
                messageDiv.className = `message ${type}`;
                
                let header = '';
                if (agent) {
                    header = `<div class="message-header">${agent.avatar} <strong>${agent.full_name}</strong></div>`;
                } else if (type === 'system') {
                    header = '<div class="message-header">🔧 <strong>Sistema JGNEXT</strong></div>';
                }
                
                messageDiv.innerHTML = header + '<div>' + content + '</div>';
                this.messagesArea.appendChild(messageDiv);
                this.scrollToBottom();
            }
            
            addCollaborationMessage(data) {
                const collabDiv = document.createElement('div');
                collabDiv.className = 'message collaboration';
                
                collabDiv.innerHTML = `
                    <div class="message-header">
                        🤝 <strong>Colaboração JGNEXT Ativada</strong>
                    </div>
                    <div>
                        Sistema detectou necessidade de colaboração entre especialistas!
                        <div class="collaboration-info">
                            <div class="info-card">
                                <div class="info-value">${data.team_size}</div>
                                <div class="info-label">Agentes</div>
                            </div>
                            <div class="info-card">
                                <div class="info-value">${Math.round(data.confidence * 100)}%</div>
                                <div class="info-label">Confiança</div>
                            </div>
                            <div class="info-card">
                                <div class="info-value">${data.collaboration_strategy?.estimated_time || 'N/A'}</div>
                                <div class="info-label">Tempo Est.</div>
                            </div>
                            <div class="info-card">
                                <div class="info-value">${data.user_priority.toUpperCase()}</div>
                                <div class="info-label">Prioridade</div>
                            </div>
                        </div>
                    </div>
                `;
                
                this.messagesArea.appendChild(collabDiv);
                this.scrollToBottom();
            }
            
            scrollToBottom() {
                this.messagesArea.scrollTop = this.messagesArea.scrollHeight;
            }
        }
        
        // Inicializar interface quando página carregar
        document.addEventListener('DOMContentLoaded', () => {
            new JGNEXTInterface();
        });
    </script>
</body>
</html>'''

# Salvar template
templates_dir = 'templates'
if not os.path.exists(templates_dir):
    os.makedirs(templates_dir)

with open(os.path.join(templates_dir, 'jgnext_interface.html'), 'w', encoding='utf-8') as f:
    f.write(template_html)

if __name__ == '__main__':
    print("🚀 Iniciando JGNEXT Web Interface...")
    print("📍 Acesse: http://localhost:5000")
    print("✨ Interface moderna com colaboração de agentes!")
    print("👑 Clique em 'Admin' para ativar modo Admin Master")
    app.run(debug=True, host='0.0.0.0', port=5000)
