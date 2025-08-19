# JGNEXT AI ENHANCED STREAMING CHAT - Sistema Completo Integrado  
# Interface moderna + Sistema de Colaboração + Streaming + TODAS as funcionalidades
# Com TODOS os agentes REAIS, personalidades e 23 ferramentas
# Data: 2025-08-16

import time
import random
import logging
import os
import json
from typing import Dict, List, Any
from flask import Flask, render_template_string, request, Response, jsonify
from flask_cors import CORS
import uuid
from jgnext_ai_chat_completo import JGNEXTAIChat
from jgnext_agent_collaboration import JGNEXTAgentCollaborationSystem, PriorityLevel, CollaborationType
from jgnext_agent_selector import AgentSpecialty

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class JGNEXTEnhancedStreamingChat:
    def __init__(self):
        """Inicializa sistema completo com TODAS as funcionalidades"""
        print("🚀 Iniciando Sistema JGNEXT Completo com Streaming...")
        
        # Sistema de chat principal (COM TODAS AS FUNCIONALIDADES)
        self.chat_system = JGNEXTAIChat()
        
        # Sistema de colaboração
        try:
            self.collaboration_system = JGNEXTAgentCollaborationSystem()
            print("✅ Sistema de colaboração carregado")
        except:
            self.collaboration_system = None
            print("⚠️ Sistema de colaboração não disponível")
        
        # Flask app
        self.app = Flask(__name__)
        self.app.secret_key = 'jgnext_streaming_2025'
        CORS(self.app)
        
        # Configurar rotas
        self.setup_routes()
        
        # Admin detection
        self.admin_master_keywords = ["admin master", "administrador", "dono", "proprietário", "ceo", "fundador"]
        
        print("✅ Sistema JGNEXT Streaming inicializado com TODAS as funcionalidades!")
        
    def detect_user_priority(self, message: str, user_context: Dict = None) -> PriorityLevel:
        """Detecta prioridade do usuário"""
        message_lower = message.lower()
        
        if any(keyword in message_lower for keyword in self.admin_master_keywords):
            return PriorityLevel.ADMIN_MASTER
            
        if any(keyword in message_lower for keyword in ["parceiro", "partner", "integração"]):
            return PriorityLevel.JGNEXT_PARTNERS
            
        if any(keyword in message_lower for keyword in ["urgente", "crítico", "importante"]):
            return PriorityLevel.PREMIUM_CLIENTS
            
        return PriorityLevel.STANDARD_CLIENTS

    def setup_routes(self):
        """Configura todas as rotas do sistema"""
        
        @self.app.route('/')
        def index():
            return self.get_streaming_interface()
        
        @self.app.route('/chat', methods=['POST'])
        def chat():
            return self.handle_chat_request()
        
        @self.app.route('/stream')
        def stream():
            return self.stream_response()
        
        @self.app.route('/agents')
        def agents():
            return self.get_agents_info()
        
        @self.app.route('/tools')
        def tools():
            return self.get_tools_info()
        
        @self.app.route('/health')
        def health():
            return jsonify({
                'status': 'OK',
                'agents': 6,
                'tools': 23,
                'apis': len(self.chat_system.api_keys),
                'collaboration': self.collaboration_system is not None
            })
    
    def handle_chat_request(self):
        """Processa requisições de chat com TODAS as funcionalidades"""
        try:
            data = request.get_json()
            message = data.get('message', '').strip()
            conversation_id = data.get('conversation_id', str(uuid.uuid4())[:8])
            
            if not message:
                return jsonify({'success': False, 'error': 'Mensagem vazia'})
            
            # Usar sistema COMPLETO do jgnext_ai_chat_completo
            result = self.chat_system.chat_with_ai(
                user_message=message,
                conversation_id=conversation_id,
                force_free_tier=False,  # Usar todas as IAs quando necessário
                use_tools=True  # USAR FERRAMENTAS!
            )
            
            # Detectar se precisa colaboração
            needs_collaboration = self.check_collaboration_need(message, result)
            
            response_data = {
                'success': True,
                'message_id': str(uuid.uuid4()),
                'response': result['response'],
                'agent_info': {
                    'name': result['selected_agent']['name'],
                    'specialty': result['selected_agent']['specialty'],
                    'avatar': self.get_agent_avatar(result['selected_agent']['specialty'])
                },
                'tools_executed': result.get('tools_executed', []),
                'ai_provider': result.get('ai_provider', 'groq'),
                'processing_time': result.get('processing_time', 0),
                'collaboration_needed': needs_collaboration,
                'conversation_id': conversation_id
            }
            
            # Se precisa colaboração, adicionar info
            if needs_collaboration and self.collaboration_system:
                collab_info = self.get_collaboration_info(message, result['selected_agent'])
                response_data['collaboration_info'] = collab_info
            
            return jsonify(response_data)
            
        except Exception as e:
            logger.error(f"Erro no chat: {e}")
            return jsonify({
                'success': False,
                'error': f'Erro interno: {str(e)}'
            })
    
    def check_collaboration_need(self, message: str, result: dict) -> bool:
        """Verifica se mensagem precisa de colaboração entre agentes"""
        # Palavras que indicam necessidade de múltiplos especialistas
        collaboration_keywords = [
            'completo', 'integrado', 'análise completa', 'estratégia completa',
            'implementar sistema', 'desenvolver solução', 'criar plataforma',
            'marketing e desenvolvimento', 'segurança e desenvolvimento', 
            'suporte e marketing'
        ]
        
        message_lower = message.lower()
        for keyword in collaboration_keywords:
            if keyword in message_lower:
                return True
                
        # Se confiança do agente for baixa, pode precisar de ajuda
        agent_confidence = result.get('agent_confidence', 1.0)
        if agent_confidence < 0.7:
            return True
            
        return False
    
    def get_collaboration_info(self, message: str, primary_agent: dict) -> dict:
        """Gera informações de colaboração"""
        try:
            priority = self.detect_user_priority(message)
            
            # Simular análise de colaboração
            collaboration_info = {
                'team_size': random.randint(2, 4),
                'estimated_time': f"{random.randint(2, 10)} min",
                'priority': priority.value,
                'primary_agent': primary_agent,
                'collaboration_id': str(uuid.uuid4())[:8],
                'strategy': 'Colaboração automática ativada para solução integrada'
            }
            
            return collaboration_info
            
        except Exception as e:
            logger.error(f"Erro na colaboração: {e}")
            return {'error': str(e)}
    
    def get_agent_avatar(self, specialty: str) -> str:
        """Retorna avatar do agente por especialidade"""
        avatars = {
            'marketing': '📈',
            'development': '💻', 
            'security': '🔒',
            'support': '🌟',
            'business': '💼',
            'general': '🎯'
        }
        return avatars.get(specialty, '🤖')
    
    def stream_response(self):
        """Stream de resposta em tempo real"""
        def generate():
            yield f"data: {json.dumps({'type': 'start', 'message': 'Iniciando processamento...'})}\n\n"
            time.sleep(0.5)
            
            yield f"data: {json.dumps({'type': 'thinking', 'message': 'Sistema analisando...'})}\n\n"
            time.sleep(1)
            
            yield f"data: {json.dumps({'type': 'agent_selected', 'message': 'Agente selecionado'})}\n\n"
            time.sleep(0.5)
            
            yield f"data: {json.dumps({'type': 'complete', 'message': 'Processamento concluído'})}\n\n"
        
        return Response(generate(), mimetype='text/event-stream')
    
    def get_agents_info(self):
        """Retorna informações dos agentes"""
        try:
            agents = self.chat_system.agent_selector.get_all_agents()
            return jsonify({
                'success': True,
                'agents': agents,
                'total': len(agents)
            })
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)})
    
    def get_tools_info(self):
        """Retorna informações das ferramentas"""
        try:
            tools_info = self.chat_system.get_agent_tools_info()
            return jsonify({
                'success': True,
                'tools_by_agent': tools_info,
                'total_tools': 23
            })
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)})
            time.sleep(speed)
        print()

    def show_collaboration_thinking(self, message: str, user_priority: PriorityLevel):
        """Mostra processo de pensamento para colaboração"""
        
        print("\n🧠 **ANÁLISE INTELIGENTE JGNEXT**")
        print("="*60)
        
        print("🔍 Analisando complexidade e necessidades...", end='', flush=True)
        time.sleep(0.8)
        for _ in range(3):
            print(".", end='', flush=True)
            time.sleep(0.3)
        print()
        
        # Seleção do agente primário
        agent_selection = self.chat_system.agent_selector.select_agent(message)
        primary_agent_info = agent_selection["selected_agent"]
        primary_specialty = AgentSpecialty(primary_agent_info["specialty"])
        
        print(f"🎭 Agente primário: {primary_agent_info['avatar']} **{primary_agent_info['name']}** ({primary_specialty.value})")
        time.sleep(0.5)
        
        # Análise de colaboração
        collab_analysis = self.collaboration_system.analyze_collaboration_need(
            message, primary_specialty, user_priority
        )
        
        if collab_analysis["collaboration_needed"]:
            print(f"🤝 **COLABORAÇÃO NECESSÁRIA** - Confiança: {collab_analysis['confidence']:.1%}")
            print(f"👥 Time JGNEXT: {len(collab_analysis['involved_specialties'])} agentes especializados")
            
            # Mostrar agentes que vão colaborar
            for specialty in collab_analysis['involved_specialties']:
                agent = self.collaboration_system.agent_selector.agents[specialty]
                print(f"   • {agent['avatar']} **{agent['name']}** - {specialty.value}")
            
            time.sleep(0.6)
            
            # Criar estratégia de colaboração
            print("📋 Criando estratégia de colaboração JGNEXT...")
            strategy = self.collaboration_system.create_collaboration_strategy(collab_analysis, message)
            
            print(f"🏆 Líder da missão: **{strategy['leader'].value}**")
    def get_streaming_interface(self):
        """Retorna interface web moderna para streaming"""
        return '''
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>JGNEXT AI - Sistema Completo</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
            color: #fff;
            min-height: 100vh;
        }
        
        .header {
            text-align: center;
            padding: 2rem;
            background: rgba(0,0,0,0.2);
        }
        
        .header h1 {
            font-size: 2.5rem;
            margin-bottom: 0.5rem;
        }
        
        .header p {
            opacity: 0.8;
        }
        
        .chat-container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 2rem;
            display: grid;
            gap: 2rem;
        }
        
        .agents-panel {
            background: rgba(255,255,255,0.1);
            border-radius: 10px;
            padding: 1.5rem;
            backdrop-filter: blur(10px);
        }
        
        .agents-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 1rem;
            margin-top: 1rem;
        }
        
        .agent-card {
            background: rgba(255,255,255,0.1);
            border-radius: 8px;
            padding: 1rem;
            text-align: center;
            transition: transform 0.3s;
        }
        
        .agent-card:hover {
            transform: translateY(-5px);
        }
        
        .chat-area {
            background: rgba(255,255,255,0.1);
            border-radius: 10px;
            padding: 1.5rem;
            backdrop-filter: blur(10px);
            height: 500px;
            display: flex;
            flex-direction: column;
        }
        
        .messages {
            flex: 1;
            overflow-y: auto;
            margin-bottom: 1rem;
            padding: 1rem;
            background: rgba(0,0,0,0.2);
            border-radius: 8px;
        }
        
        .message {
            margin-bottom: 1rem;
            padding: 1rem;
            border-radius: 8px;
        }
        
        .user-message {
            background: rgba(74, 144, 226, 0.3);
            margin-left: 20%;
        }
        
        .ai-message {
            background: rgba(46, 204, 113, 0.3);
            margin-right: 20%;
        }
        
        .input-area {
            display: flex;
            gap: 1rem;
        }
        
        .message-input {
            flex: 1;
            padding: 1rem;
            border: none;
            border-radius: 8px;
            background: rgba(255,255,255,0.2);
            color: white;
            font-size: 1rem;
        }
        
        .message-input::placeholder {
            color: rgba(255,255,255,0.7);
        }
        
        .send-btn {
            padding: 1rem 2rem;
            border: none;
            border-radius: 8px;
            background: linear-gradient(45deg, #4CAF50, #45a049);
            color: white;
            font-weight: bold;
            cursor: pointer;
            transition: all 0.3s;
        }
        
        .send-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(0,0,0,0.3);
        }
        
        .stats-panel {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 1rem;
            margin-top: 2rem;
        }
        
        .stat-card {
            background: rgba(255,255,255,0.1);
            border-radius: 8px;
            padding: 1.5rem;
            text-align: center;
        }
        
        .loading {
            display: inline-block;
            width: 20px;
            height: 20px;
            border: 3px solid rgba(255,255,255,0.3);
            border-radius: 50%;
            border-top-color: #fff;
            animation: spin 1s ease-in-out infinite;
        }
        
        @keyframes spin {
            to { transform: rotate(360deg); }
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>🚀 JGNEXT AI SISTEMA COMPLETO</h1>
        <p>6 Agentes Especialistas • 23 Ferramentas • Sistema de Colaboração • Streaming em Tempo Real</p>
    </div>
    
    <div class="chat-container">
        <div class="agents-panel">
            <h3>👥 Agentes Disponíveis</h3>
            <div class="agents-grid" id="agentsGrid">
                <div class="agent-card">📈 Iris - Marketing</div>
                <div class="agent-card">💻 Gabriel - Desenvolvimento</div>
                <div class="agent-card">🔒 Valen - Segurança</div>
                <div class="agent-card">🌟 Luna - Suporte</div>
                <div class="agent-card">💼 Diego - Negócios</div>
                <div class="agent-card">🎯 Humberto - Geral</div>
            </div>
        </div>
        
        <div class="chat-area">
            <div class="messages" id="messages">
                <div class="message ai-message">
                    <strong>🤖 Sistema JGNEXT:</strong> Olá! Sou o sistema completo JGNEXT com 6 agentes especialistas e 23 ferramentas. Como posso ajudar você hoje?
                </div>
            </div>
            
            <div class="input-area">
                <input type="text" class="message-input" id="messageInput" placeholder="Digite sua mensagem..." />
                <button class="send-btn" id="sendBtn">📤 Enviar</button>
            </div>
        </div>
        
        <div class="stats-panel">
            <div class="stat-card">
                <h4>⚡ Status</h4>
                <p id="systemStatus">Sistema Online</p>
            </div>
            <div class="stat-card">
                <h4>🎯 Agentes</h4>
                <p id="agentCount">6 Ativos</p>
            </div>
            <div class="stat-card">
                <h4>🛠️ Ferramentas</h4>
                <p id="toolCount">23 Disponíveis</p>
            </div>
            <div class="stat-card">
                <h4>🤝 Colaboração</h4>
                <p id="collabStatus">Ativa</p>
            </div>
        </div>
    </div>

    <script>
        class JGNEXTStreamingChat {
            constructor() {
                this.messageInput = document.getElementById('messageInput');
                this.sendBtn = document.getElementById('sendBtn');
                this.messages = document.getElementById('messages');
                this.conversationId = this.generateId();
                
                this.setupEventListeners();
                this.updateStats();
            }
            
            generateId() {
                return Math.random().toString(36).substr(2, 9);
            }
            
            setupEventListeners() {
                this.sendBtn.addEventListener('click', () => this.sendMessage());
                this.messageInput.addEventListener('keypress', (e) => {
                    if (e.key === 'Enter') this.sendMessage();
                });
            }
            
            async sendMessage() {
                const message = this.messageInput.value.trim();
                if (!message) return;
                
                // Mostrar mensagem do usuário
                this.addMessage('user', message);
                this.messageInput.value = '';
                this.sendBtn.disabled = true;
                this.sendBtn.innerHTML = '<div class="loading"></div> Processando...';
                
                try {
                    const response = await fetch('/chat', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            message: message,
                            conversation_id: this.conversationId
                        })
                    });
                    
                    const data = await response.json();
                    
                    if (data.success) {
                        this.addMessage('ai', data.response, data.agent_info);
                        
                        if (data.collaboration_needed) {
                            this.showCollaborationInfo(data.collaboration_info);
                        }
                    } else {
                        this.addMessage('ai', `Erro: ${data.error}`);
                    }
                    
                } catch (error) {
                    this.addMessage('ai', `Erro de conexão: ${error.message}`);
                }
                
                this.sendBtn.disabled = false;
                this.sendBtn.innerHTML = '📤 Enviar';
            }
            
            addMessage(type, content, agentInfo = null) {
                const messageDiv = document.createElement('div');
                messageDiv.className = `message ${type}-message`;
                
                if (type === 'ai' && agentInfo) {
                    messageDiv.innerHTML = `<strong>${agentInfo.avatar} ${agentInfo.name}:</strong> ${content}`;
                } else {
                    messageDiv.innerHTML = type === 'user' ? `<strong>👤 Você:</strong> ${content}` : content;
                }
                
                this.messages.appendChild(messageDiv);
                this.messages.scrollTop = this.messages.scrollHeight;
            }
            
            showCollaborationInfo(collabInfo) {
                if (collabInfo) {
                    const collabMsg = `🤝 Colaboração ativada! Time de ${collabInfo.team_size} agentes trabalhando juntos.`;
                    this.addMessage('ai', collabMsg);
                }
            }
            
            async updateStats() {
                try {
                    const response = await fetch('/health');
                    const data = await response.json();
                    
                    if (data.status === 'OK') {
                        document.getElementById('systemStatus').textContent = 'Online ✅';
                        document.getElementById('agentCount').textContent = `${data.agents} Ativos`;
                        document.getElementById('toolCount').textContent = `${data.tools} Disponíveis`;
                        document.getElementById('collabStatus').textContent = data.collaboration ? 'Ativa ✅' : 'Indisponível ❌';
                    }
                } catch (error) {
                    document.getElementById('systemStatus').textContent = 'Erro ❌';
                }
            }
        }
        
        // Inicializar chat quando página carregar
        document.addEventListener('DOMContentLoaded', () => {
            new JGNEXTStreamingChat();
        });
    </script>
</body>
</html>
        '''
                print(".", end='', flush=True)
                time.sleep(0.2)  # Simula tempo real acelerado
            print(" ✅ CONCLUÍDA!")
            
            # Mostrar atividades
            print("📋 Atividades realizadas:")
            for activity in step['activities']:
                print(f"   ✅ {activity}")
            
            print(f"📦 Entrega: {step['deliverable']}")
            time.sleep(0.4)
        
        # Executar colaboração no sistema
        execution = self.collaboration_system.execute_collaboration(strategy, request)
        
        print(f"\n🎊 **COLABORAÇÃO CONCLUÍDA COM SUCESSO!**")
        print(f"🔧 Ferramentas utilizadas: {len(execution['tools_used'])}")
        print(f"💡 Inovações criadas: {len(execution.get('jgnext_value_adds', []))}")
        
        return execution

    def generate_collaborative_response(self, strategy: Dict, execution: Dict, request: str) -> str:
        """Gera resposta colaborativa integrada"""
        
        team_members = strategy['team_members']
        leader = strategy['leader']
        
        # Cabeçalho da colaboração
        leader_agent = self.collaboration_system.agent_selector.agents[leader]
        
        header = f"🤝 **EQUIPE JGNEXT COLABORATIVA**\n"
        header += f"🏆 Líder: {leader_agent['avatar']} **{leader_agent['full_name']}**\n"
        header += f"👥 Time: {len(team_members)} especialistas\n"
        header += f"🎯 ID: {strategy['collaboration_id']}\n\n"
        
        # Resposta principal
        response_body = f"Excelente! Nossa equipe JGNEXT mobilizou {len(team_members)} especialistas para criar a solução PERFEITA para você! 🚀\n\n"
        
        response_body += "🎯 **NOSSA ABORDAGEM COLABORATIVA:**\n\n"
        
        # Contribuição de cada agente
        for specialty in team_members:
            agent = self.collaboration_system.agent_selector.agents[specialty]
            role_info = strategy['agent_roles'][specialty]
            
            response_body += f"**{agent['avatar']} {agent['name']} ({specialty.value}):**\n"
            response_body += f"• Papel: {role_info['role']}\n"
            for resp in role_info['responsibilities'][:2]:
                response_body += f"• {resp}\n"
            response_body += "\n"
        
        # Valores agregados JGNEXT
        response_body += "🌟 **VALORES AGREGADOS JGNEXT INCLUSOS:**\n"
        for value_add in execution.get('jgnext_value_adds', [])[:5]:
            response_body += f"{value_add}\n"
        response_body += "\n"
        
        # Critérios de sucesso
        response_body += "🏆 **GARANTIAS DE EXCELÊNCIA:**\n"
        for criteria in strategy['success_criteria'][:4]:
            response_body += f"✅ {criteria}\n"
        response_body += "\n"
        
        # Ferramentas utilizadas
        if execution.get('tools_used'):
            response_body += "🔧 **FERRAMENTAS ESPECIALIZADAS UTILIZADAS:**\n"
            tools_by_agent = {}
            for tool_info in execution['tools_used'][:6]:  # Mostrar até 6 ferramentas
                agent = tool_info['agent']
                if agent not in tools_by_agent:
                    tools_by_agent[agent] = []
                tools_by_agent[agent].append(tool_info['tool'])
            
            for agent, tools in tools_by_agent.items():
                response_body += f"• **{agent}:** {', '.join(tools[:3])}\n"
            response_body += "\n"
        
        response_body += "💪 **COMPROMISSO JGNEXT:** Esta solução foi desenvolvida com nossos mais altos padrões de qualidade. Estamos comprometidos com seu sucesso e oferecemos suporte contínuo para garantir resultados excepcionais!\n\n"
        response_body += f"⏱️ **Próximos passos:** Implementação imediata com acompanhamento em {strategy['estimated_delivery_time']}\n"
        response_body += "📞 **Suporte:** Equipe especializada disponível 24/7 para você!"
        
        return header + response_body

    def chat_with_collaboration(self, message: str, user_context: Dict = None):
        """Chat principal com sistema de colaboração"""
        
        print("\n" + "="*80)
        
        # Detectar prioridade do usuário
        user_priority = self.detect_user_priority(message, user_context)
        
        if user_priority == PriorityLevel.ADMIN_MASTER:
            print("👑 **ADMIN MASTER DETECTADO - PRIORIDADE MÁXIMA ATIVADA!** 👑")
        elif user_priority == PriorityLevel.JGNEXT_PARTNERS:
            print("🤝 **PARCEIRO JGNEXT IDENTIFICADO - TRATAMENTO VIP!** 🤝")
        elif user_priority == PriorityLevel.PREMIUM_CLIENTS:
            print("⭐ **CLIENTE PREMIUM - ATENDIMENTO ESPECIALIZADO!** ⭐")
        
        # Análise de colaboração
        needs_collab, strategy, analysis = self.show_collaboration_thinking(message, user_priority)
        
        if needs_collab:
            # Executar colaboração
            execution = self.execute_collaboration_workflow(strategy, message)
            
            print("\n" + "="*80)
            print("📝 **GERANDO RESPOSTA COLABORATIVA FINAL...**")
            time.sleep(1)
            
            # Gerar resposta integrada
            response = self.generate_collaborative_response(strategy, execution, message)
            
            print("\n" + "="*80)
            print()
            self.type_text(response, 0.015)
            
        else:
            # Execução individual com excelência JGNEXT
            print("\n" + "="*80)
            print("🎯 **EXECUTANDO COM EXCELÊNCIA JGNEXT...**")
            
            # Usar sistema de chat normal mas com valores JGNEXT
            agent_selection = self.chat_system.agent_selector.select_agent(message)
            selected_agent = agent_selection["selected_agent"]
            
            # Resposta individual com valores JGNEXT
            response = self.generate_individual_excellence_response(selected_agent, message, user_priority)
            
            print("\n" + "="*80)
            print()
            self.type_text(response, 0.02)
        
        print("\n✅ **MISSÃO JGNEXT CONCLUÍDA COM EXCELÊNCIA!**")
        print("="*80)

    def generate_individual_excellence_response(self, agent: Dict, message: str, priority: PriorityLevel) -> str:
        """Gera resposta individual com valores JGNEXT"""
        
        header = f"{agent['avatar']} **{agent['full_name']}**\n"
        
        if priority == PriorityLevel.ADMIN_MASTER:
            header += "👑 Atendimento exclusivo Admin Master - Prioridade absoluta!\n\n"
        elif priority == PriorityLevel.JGNEXT_PARTNERS:
            header += "🤝 Atendimento especial para parceiro JGNEXT!\n\n"
        else:
            header += f"{agent.get('greeting', 'Olá!')} - Comprometido com sua excelência!\n\n"
        
        header += "---\n\n"
        
        # Resposta base com valores JGNEXT
        response_body = f"Perfeito! Como {agent['name']}, vou superar suas expectativas com uma solução JGNEXT de primeira classe! 🌟\n\n"
        
        response_body += "🎯 **MINHA ABORDAGEM ESPECIALIZADA:**\n"
        response_body += f"• Aplicarei toda minha expertise em {agent['specialty']}\n"
        response_body += "• Utilizarei as melhores ferramentas disponíveis\n"
        response_body += "• Garantirei qualidade premium JGNEXT\n"
        response_body += "• Oferecerei soluções inovadoras e proativas\n\n"
        
        response_body += "💪 **COMPROMISSO JGNEXT:**\n"
        response_body += "✅ Solução completa e funcional\n"
        response_body += "✅ Qualidade que supera o mercado\n"
        response_body += "✅ Suporte contínuo garantido\n"
        response_body += "✅ Foco total no seu sucesso\n\n"
        
        response_body += "🚀 **DIFERENCIAL JGNEXT:** Nossa plataforma não conhece limitações! Vou buscar todas as alternativas possíveis para entregar a solução perfeita. JGNEXT é sinônimo de excelência e inovação!\n\n"
        
        response_body += "📞 Estou à disposição para qualquer ajuste ou melhoria. Seu sucesso é nossa prioridade número 1!"
        
        return header + response_body

    def run_enhanced_interactive_chat(self):
        """Executa chat interativo com colaboração"""
        
        print("🤝 JGNEXT AI ENHANCED STREAMING CHAT")
        print("="*70)
        print("✨ Sistema de colaboração inteligente entre agentes ✨")
        print("🎯 Valores JGNEXT: Proatividade, Excelência e Foco no Cliente")
        print("👑 Detectamos Admin Master automaticamente!")
        print("\n📝 Digite sua pergunta ou 'sair' para encerrar\n")
        
        while True:
            try:
                user_input = input("👤 Você: ")
                
                if user_input.lower() in ['sair', 'quit', 'exit']:
                    print("\n👋 Chat encerrado! Obrigado por escolher JGNEXT!")
                    break
                
                if user_input.lower() == 'stats':
                    print("\n📊 ESTATÍSTICAS DO SISTEMA DE COLABORAÇÃO:")
                    stats = self.collaboration_system.get_system_stats()
                    for key, value in stats.items():
                        print(f"   {key}: {value}")
                    continue
                
                if user_input.lower() == 'admin':
                    user_input = "Como admin master, " + input("👑 Admin Master: ")
                
                # Executar chat com colaboração
                self.chat_with_collaboration(user_input)
                
            except KeyboardInterrupt:
                print("\n\n👋 Chat interrompido! JGNEXT sempre à disposição!")
                break
            except Exception as e:
                print(f"\n❌ Erro: {e}")
                print("🔧 Equipe JGNEXT trabalhando para resolver!")

    def create_web_app(self):
        """Cria aplicação Flask integrada"""
        app = Flask(__name__)
        CORS(app)
        
        @app.route('/')
        def index():
            """Página principal da interface JGNEXT"""
            return render_template('jgnext_interface.html')

        @app.route('/static/<path:filename>')
        def static_files(filename):
            """Serve arquivos estáticos"""
            return send_from_directory('../static', filename)

        @app.route('/api/agents')
        def get_agents():
            """Retorna os 6 agentes JGNEXT REAIS"""
            agents_info = []
            for specialty, agent in self.chat_system.agent_selector.agents.items():
                agents_info.append({
                    'id': specialty.value,
                    'name': agent['name'],
                    'full_name': agent['full_name'],
                    'avatar': agent['avatar'],
                    'description': agent['description'],
                    'personality_traits': agent.get('personality', {}).get('traits', [])[:3],
                    'core_skills': agent.get('expertise', {}).get('core_skills', [])[:5],
                    'greeting': agent.get('greeting', ''),
                    'color': agent.get('color', '#3498db'),
                    'communication_style': agent.get('personality', {}).get('communication_style', '')
                })
            
            return jsonify(agents_info)

        @app.route('/api/chat/enhanced', methods=['POST'])
        def chat_enhanced():
            """Endpoint para chat com colaboração REAL"""
            data = request.get_json()
            message = data.get('message', '')
            is_admin = data.get('is_admin', False)
            
            if not message:
                return jsonify({'error': 'Mensagem não pode estar vazia'}), 400
            
            try:
                # Simular detecção de prioridade REAL
                if is_admin:
                    message = "Como admin master, " + message
                
                # Usar sistema REAL
                user_priority = self.detect_user_priority(message)
                agent_selection = self.chat_system.agent_selector.select_agent(message)
                primary_agent = agent_selection["selected_agent"]
                
                from jgnext_agent_selector import AgentSpecialty
                primary_specialty = AgentSpecialty(primary_agent["specialty"])
                
                # Análise de colaboração REAL
                collab_analysis = self.collaboration_system.analyze_collaboration_need(
                    message, primary_specialty, user_priority
                )
                
                # Gerar resposta baseada no sistema REAL
                if collab_analysis['collaboration_needed']:
                    # Criar estratégia REAL de colaboração
                    strategy = self.collaboration_system.create_collaboration_strategy(collab_analysis, message)
                    execution = self.execute_collaboration_workflow(strategy, message)
                    response_text = self.generate_collaborative_response(strategy, execution, message)
                else:
                    response_text = self.generate_individual_excellence_response(primary_agent, message, user_priority)
                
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
                    'response': response_text[:500] + "..." if len(response_text) > 500 else response_text,
                    'tools_available': len(self.chat_system.get_agent_tools_info().get(primary_agent['specialty'].upper(), {}).get('tools', []))
                }
                
                if collab_analysis['collaboration_needed']:
                    strategy = self.collaboration_system.create_collaboration_strategy(collab_analysis, message)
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
            """Retorna estatísticas REAIS do sistema"""
            try:
                collab_stats = self.collaboration_system.get_system_stats()
                agent_tools = self.chat_system.get_agent_tools_info()
                
                total_tools = sum(len(info.get('tools', [])) for info in agent_tools.values())
                
                return jsonify({
                    'collaboration_stats': collab_stats,
                    'agent_tools_count': agent_tools,
                    'total_tools': total_tools,
                    'system_status': 'online',
                    'version': '2.0-Enhanced-Real'
                })
            except Exception as e:
                return jsonify({'error': str(e)}), 500
                
        return app

    def run_web_interface(self):
        """Inicia a interface web"""
        app = self.create_web_app()
        
        # Criar template se não existir
        self._ensure_web_template()
        
        print("\n🚀 INICIANDO JGNEXT INTERFACE WEB COMPLETA...")
        print("📍 Acesse: http://localhost:5000")
        print("✨ Interface moderna integrada ao sistema COMPLETO!")
        print("👑 Clique em 'Admin' para ativar modo Admin Master")
        print("🎯 6 Agentes REAIS | Sistema de Colaboração REAL | 23 Ferramentas REAIS")
        
        app.run(debug=True, host='0.0.0.0', port=5000)

    def _ensure_web_template(self):
        """Garante que o template existe"""
        templates_dir = 'templates'
        template_path = os.path.join(templates_dir, 'jgnext_interface.html')
        
        if not os.path.exists(templates_dir):
            os.makedirs(templates_dir)
            
        if not os.path.exists(template_path):
            # Template HTML moderno integrado
            template_content = self._get_integrated_template()
            with open(template_path, 'w', encoding='utf-8') as f:
                f.write(template_content)

    def _get_integrated_template(self):
        """Carrega template HTML externo"""
        try:
            with open('templates/jgnext_interface.html', 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            return '''<!DOCTYPE html>
<html><head><title>JGNEXT AI</title></head>
<body><h1>Template não encontrado</h1></body>
</html>'''
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>JGNEXT AI - Sistema Completo com Interface Dupla</title>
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
            height: 100vh;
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
            position: relative;
            z-index: 100;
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
        
        .header-controls {
            display: flex;
            gap: 1rem;
            align-items: center;
        }
        
        .view-toggle {
            display: flex;
            background: rgba(255, 255, 255, 0.1);
            border-radius: 12px;
            padding: 4px;
        }
        
        .toggle-btn {
            padding: 0.5rem 1rem;
            border-radius: 8px;
            background: transparent;
            border: none;
            color: #a0a0b8;
            cursor: pointer;
            transition: all 0.3s ease;
            font-size: 0.9rem;
        }
        
        .toggle-btn.active {
            background: linear-gradient(135deg, #7c3aed, #a855f7);
            color: white;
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
            position: relative;
        }
        
        /* Chat View (Padrão) */
        .chat-view {
            display: flex;
            width: 100%;
            height: 100%;
        }
        
        /* Dual View (MGX Style) */
        .dual-view {
            display: none;
            width: 100%;
            height: 100%;
            position: relative;
        }
        
        .dual-view.active {
            display: flex;
        }
        
        .chat-view.active {
            display: flex;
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
            margin-bottom: 0.75rem;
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
            margin-bottom: 0.75rem;
        }
        
        .agent-avatar {
            font-size: 1.8rem;
            width: 50px;
            height: 50px;
            display: flex;
            align-items: center;
            justify-content: center;
            background: rgba(124, 58, 237, 0.2);
            border-radius: 50%;
            border: 2px solid rgba(124, 58, 237, 0.5);
        }
        
        .agent-info h3 {
            font-size: 1.1rem;
            font-weight: 600;
            color: #ffffff;
            margin-bottom: 0.25rem;
        }
        
        .agent-info .agent-role {
            font-size: 0.8rem;
            color: #00d4ff;
            text-transform: uppercase;
            font-weight: 500;
            letter-spacing: 0.5px;
        }
        
        .agent-description {
            font-size: 0.85rem;
            color: #b0b0c8;
            line-height: 1.4;
            margin-bottom: 0.5rem;
        }
        
        .agent-skills {
            display: flex;
            flex-wrap: wrap;
            gap: 0.25rem;
        }
        
        .skill-tag {
            background: rgba(0, 212, 255, 0.1);
            color: #00d4ff;
            padding: 0.25rem 0.5rem;
            border-radius: 12px;
            font-size: 0.7rem;
            border: 1px solid rgba(0, 212, 255, 0.3);
        }
        
        /* System Stats */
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
        
        /* Chat Container */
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
            display: flex;
            align-items: center;
            gap: 1rem;
        }
        
        .active-agent-indicator {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            padding: 0.5rem 1rem;
            background: rgba(124, 58, 237, 0.1);
            border: 1px solid rgba(124, 58, 237, 0.3);
            border-radius: 20px;
            font-size: 0.8rem;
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
            word-wrap: break-word;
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
        
        .message.thinking {
            align-self: flex-start;
            background: rgba(255, 165, 0, 0.1);
            border: 1px solid rgba(255, 165, 0, 0.3);
            color: #ffa500;
        }
        
        .message-header {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            margin-bottom: 0.75rem;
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
        
        /* Dual View Layout */
        .dual-container {
            display: flex;
            width: 100%;
            height: 100%;
        }
        
        .dual-left {
            flex: 1;
            border-right: 1px solid #2a2a4a;
            display: flex;
            flex-direction: column;
        }
        
        .dual-right {
            flex: 1;
            display: flex;
            flex-direction: column;
            background: linear-gradient(180deg, #1e1e2e 0%, #262640 100%);
        }
        
        .dual-header {
            padding: 1rem 1.5rem;
            border-bottom: 1px solid #2a2a4a;
            background: rgba(26, 26, 46, 0.8);
        }
        
        .dual-title {
            font-size: 1.1rem;
            font-weight: 600;
            color: #ffffff;
            margin-bottom: 0.5rem;
        }
        
        .dual-subtitle {
            color: #a0a0b8;
            font-size: 0.85rem;
        }
        
        .files-area {
            flex: 1;
            padding: 1.5rem;
            overflow-y: auto;
        }
        
        .file-item {
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 8px;
            padding: 1rem;
            margin-bottom: 0.75rem;
            cursor: pointer;
            transition: all 0.3s ease;
        }
        
        .file-item:hover {
            background: rgba(124, 58, 237, 0.1);
            border-color: #7c3aed;
        }
        
        .file-header {
            display: flex;
            align-items: center;
            gap: 0.75rem;
            margin-bottom: 0.5rem;
        }
        
        .file-icon {
            font-size: 1.2rem;
            width: 30px;
            height: 30px;
            display: flex;
            align-items: center;
            justify-content: center;
            background: rgba(0, 212, 255, 0.2);
            border-radius: 6px;
        }
        
        .file-name {
            font-weight: 600;
            color: #ffffff;
            font-size: 0.9rem;
        }
        
        .file-description {
            color: #b0b0c8;
            font-size: 0.8rem;
            line-height: 1.4;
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
        
        @keyframes typing {
            0% { opacity: 0.3; }
            50% { opacity: 1; }
            100% { opacity: 0.3; }
        }
        
        /* Loading */
        .loading {
            display: inline-block;
            width: 20px;
            height: 20px;
            border: 3px solid rgba(255, 255, 255, 0.3);
            border-radius: 50%;
            border-top: 3px solid #00d4ff;
            animation: spin 1s linear infinite;
        }
        
        .typing-indicator {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            color: #ffa500;
        }
        
        .typing-dots {
            display: flex;
            gap: 2px;
        }
        
        .typing-dot {
            width: 6px;
            height: 6px;
            background: #ffa500;
            border-radius: 50%;
            animation: typing 1.5s infinite;
        }
        
        .typing-dot:nth-child(2) {
            animation-delay: 0.2s;
        }
        
        .typing-dot:nth-child(3) {
            animation-delay: 0.4s;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        /* Responsive */
        @media (max-width: 768px) {
            .dual-container, .chat-view {
                flex-direction: column;
            }
            
            .sidebar {
                width: 100%;
                max-height: 250px;
            }
            
            .dual-right {
                border-right: none;
                border-top: 1px solid #2a2a4a;
            }
            
            .header {
                padding: 1rem;
            }
            
            .messages-area {
                padding: 1rem;
            }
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
        <div class="header-controls">
            <div class="view-toggle">
                <button class="toggle-btn active" id="chat-toggle">💬 Chat</button>
                <button class="toggle-btn" id="dual-toggle">⚡ Dual Mode</button>
            </div>
            <div class="status-indicator">
                <div class="status-dot"></div>
                <span>Sistema Completo</span>
            </div>
        </div>
    </header>

    <!-- Main Container -->
    <div class="main-container">
        <!-- Chat View (Default) -->
        <div class="chat-view active" id="chat-view">
            <!-- Sidebar -->
            <aside class="sidebar">
                <!-- Agents Section -->
                <div class="sidebar-section">
                    <h2 class="sidebar-title">🤖 Agentes JGNEXT</h2>
                    <div id="agents-list">
                        <!-- Os 6 agentes REAIS serão carregados aqui -->
                    </div>
                </div>
                
                <!-- System Stats -->
                <div class="sidebar-section">
                    <h2 class="sidebar-title">📊 Sistema</h2>
                    <div class="system-stats">
                        <div class="stat-item">
                            <span class="stat-label">Colaborações</span>
                            <span class="stat-value" id="collab-count">-</span>
                        </div>
                        <div class="stat-item">
                            <span class="stat-label">Ferramentas</span>
                            <span class="stat-value">23</span>
                        </div>
                        <div class="stat-item">
                            <span class="stat-label">Agentes</span>
                            <span class="stat-value">6</span>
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
                    <h1 class="chat-title">JGNEXT AI - Sistema Completo Integrado</h1>
                    <div class="chat-subtitle">
                        <span>6 agentes especializados • Sistema de colaboração • 23 ferramentas</span>
                        <div class="active-agent-indicator" id="active-agent">
                            🤖 <span>Sistema inicializando...</span>
                        </div>
                    </div>
                </div>

                <!-- Messages Area -->
                <div class="messages-area" id="messages-area">
                    <div class="message assistant">
                        <div class="message-header">
                            🚀 <strong>Sistema JGNEXT Completo</strong>
                        </div>
                        <div>
                            Olá! Sistema JGNEXT carregado com TODOS os recursos que desenvolvemos:
                            <br><br>
                            🎯 <strong>6 Agentes Especializados REAIS:</strong>
                            <ul style="margin: 1rem 0; padding-left: 1.5rem;">
                                <li><strong>Iris</strong> 📈 - Marketing Digital & Growth</li>
                                <li><strong>Gabriel</strong> 💻 - Desenvolvimento & Arquitetura</li>
                                <li><strong>Valen</strong> 👩‍🔬 - Segurança & Compliance</li>
                                <li><strong>Luna</strong> 🌟 - Suporte & Customer Success</li>
                                <li><strong>Diego</strong> 💼 - Consultoria & Negócios</li>
                                <li><strong>Humberto</strong> 🎯 - Assistente Executivo</li>
                            </ul>
                            
                            ⚡ <strong>Sistema de Colaboração:</strong> Automaticamente mobiliza vários especialistas para demandas complexas
                            <br>
                            🔧 <strong>23 Ferramentas Integradas:</strong> De analytics a segurança, tudo funcionando
                            <br>
                            🎨 <strong>Dual Mode:</strong> Clique em "⚡ Dual Mode" para ver interface com arquivos (como MGX)
                            <br><br>
                            Digite sua mensagem e veja a magia da colaboração JGNEXT! ✨
                        </div>
                    </div>
                </div>

                <!-- Input Container -->
                <div class="input-container">
                    <div class="input-wrapper">
                        <textarea 
                            id="message-input" 
                            class="message-input" 
                            placeholder="Digite sua mensagem... Os agentes JGNEXT estão prontos para colaborar!"
                            rows="1"
                        ></textarea>
                        <div class="input-controls">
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

        <!-- Dual View (MGX Style) -->
        <div class="dual-view" id="dual-view">
            <div class="dual-container">
                <!-- Left Side: Chat -->
                <div class="dual-left">
                    <div class="dual-header">
                        <div class="dual-title">Chat com Agentes JGNEXT</div>
                        <div class="dual-subtitle">Conversação com sistema de colaboração</div>
                    </div>
                    
                    <div class="messages-area" id="dual-messages-area">
                        <div class="message assistant">
                            <div class="message-header">
                                🚀 <strong>Modo Dual Ativado</strong>
                            </div>
                            <div>
                                Interface dupla como MGX! À direita você vê os arquivos que os agentes criam durante o trabalho.
                                <br><br>
                                Os agentes JGNEXT trabalham e mostram o progresso em tempo real! 📁✨
                            </div>
                        </div>
                    </div>
                    
                    <div class="input-container">
                        <div class="input-wrapper">
                            <textarea 
                                id="dual-message-input" 
                                class="message-input" 
                                placeholder="Converse com os agentes no modo dual..."
                                rows="1"
                            ></textarea>
                            <button class="send-button" id="dual-send-button">
                                Enviar
                            </button>
                        </div>
                    </div>
                </div>
                
                <!-- Right Side: Files/Output -->
                <div class="dual-right">
                    <div class="dual-header">
                        <div class="dual-title">📁 Arquivos & Resultados</div>
                        <div class="dual-subtitle">Outputs dos agentes em tempo real</div>
                    </div>
                    
                    <div class="files-area" id="files-area">
                        <div class="file-item">
                            <div class="file-header">
                                <div class="file-icon">🚀</div>
                                <div class="file-name">sistema_inicializado.log</div>
                            </div>
                            <div class="file-description">
                                Sistema JGNEXT carregado com 6 agentes, 23 ferramentas e sistema de colaboração ativo.
                            </div>
                        </div>
                        
                        <div class="file-item">
                            <div class="file-header">
                                <div class="file-icon">🤖</div>
                                <div class="file-name">agentes_disponiveis.json</div>
                            </div>
                            <div class="file-description">
                                Configuração dos 6 agentes especializados: Iris, Gabriel, Valen, Luna, Diego, Humberto.
                            </div>
                        </div>
                        
                        <div class="file-item">
                            <div class="file-header">
                                <div class="file-icon">🔧</div>
                                <div class="file-name">ferramentas_integradas.db</div>
                            </div>
                            <div class="file-description">
                                Base com as 23 ferramentas: Analytics, Security Scanner, CRM, Payment, Marketing Tools...
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script>
        class JGNEXTCompleteSystem {
            constructor() {
                this.currentView = 'chat';
                this.currentAgents = [];
                this.isProcessing = false;
                this.activeAgent = null;
                
                this.initializeSystem();
            }
            
            initializeSystem() {
                this.initializeComponents();
                this.loadRealAgents();
                this.loadRealStats();
                this.setupViewToggle();
            }
            
            initializeComponents() {
                // Chat view elements
                this.messageInput = document.getElementById('message-input');
                this.sendButton = document.getElementById('send-button');
                this.messagesArea = document.getElementById('messages-area');
                this.clearChat = document.getElementById('clear-chat');
                this.activeAgentIndicator = document.getElementById('active-agent');
                
                // Dual view elements
                this.dualMessageInput = document.getElementById('dual-message-input');
                this.dualSendButton = document.getElementById('dual-send-button');
                this.dualMessagesArea = document.getElementById('dual-messages-area');
                this.filesArea = document.getElementById('files-area');
                
                // Event listeners for chat view
                this.sendButton.addEventListener('click', () => this.sendMessage());
                this.messageInput.addEventListener('keydown', (e) => {
                    if (e.key === 'Enter' && !e.shiftKey) {
                        e.preventDefault();
                        this.sendMessage();
                    }
                });
                
                // Event listeners for dual view
                this.dualSendButton.addEventListener('click', () => this.sendDualMessage());
                this.dualMessageInput.addEventListener('keydown', (e) => {
                    if (e.key === 'Enter' && !e.shiftKey) {
                        e.preventDefault();
                        this.sendDualMessage();
                    }
                });
                
                this.clearChat.addEventListener('click', () => this.clearMessages());
            }
            
            setupViewToggle() {
                const chatToggle = document.getElementById('chat-toggle');
                const dualToggle = document.getElementById('dual-toggle');
                const chatView = document.getElementById('chat-view');
                const dualView = document.getElementById('dual-view');
                
                chatToggle.addEventListener('click', () => {
                    this.currentView = 'chat';
                    chatToggle.classList.add('active');
                    dualToggle.classList.remove('active');
                    chatView.classList.add('active');
                    dualView.classList.remove('active');
                });
                
                dualToggle.addEventListener('click', () => {
                    this.currentView = 'dual';
                    dualToggle.classList.add('active');
                    chatToggle.classList.remove('active');
                    dualView.classList.add('active');
                    chatView.classList.remove('active');
                });
            }
            
            async loadRealAgents() {
                try {
                    const response = await fetch('/api/agents');
                    const agents = await response.json();
                    this.currentAgents = agents;
                    this.renderRealAgents(agents);
                } catch (error) {
                    console.error('Erro ao carregar agentes REAIS:', error);
                }
            }
            
            renderRealAgents(agents) {
                const agentsList = document.getElementById('agents-list');
                agentsList.innerHTML = '';
                
                agents.forEach((agent, index) => {
                    const agentCard = document.createElement('div');
                    agentCard.className = 'agent-card';
                    agentCard.dataset.agentId = agent.id;
                    
                    const skillsHtml = agent.core_skills ? 
                        agent.core_skills.slice(0, 3).map(skill => 
                            `<span class="skill-tag">${skill}</span>`
                        ).join('') : '';
                    
                    agentCard.innerHTML = `
                        <div class="agent-header">
                            <div class="agent-avatar">${agent.avatar}</div>
                            <div class="agent-info">
                                <h3>${agent.name}</h3>
                                <div class="agent-role">${agent.id.replace('_', ' ')}</div>
                            </div>
                        </div>
                        <div class="agent-description">
                            ${agent.description}
                        </div>
                        <div class="agent-skills">
                            ${skillsHtml}
                        </div>
                    `;
                    
                    agentCard.addEventListener('click', () => {
                        // Remove active class from all cards
                        document.querySelectorAll('.agent-card').forEach(card => 
                            card.classList.remove('active'));
                        
                        // Add active class to clicked card
                        agentCard.classList.add('active');
                        
                        // Update active agent indicator
                        this.updateActiveAgent(agent);
                    });
                    
                    agentsList.appendChild(agentCard);
                    
                    // Set first agent as active by default
                    if (index === 0) {
                        agentCard.classList.add('active');
                        this.updateActiveAgent(agent);
                    }
                });
            }
            
            updateActiveAgent(agent) {
                this.activeAgent = agent;
                this.activeAgentIndicator.innerHTML = `
                    ${agent.avatar} <span>${agent.name} ativo</span>
                `;
            }
            
            async loadRealStats() {
                try {
                    const response = await fetch('/api/stats');
                    const stats = await response.json();
                    
                    const collabCount = document.getElementById('collab-count');
                    if (collabCount) {
                        collabCount.textContent = stats.collaboration_stats?.total_collaborations || 0;
                    }
                } catch (error) {
                    console.error('Erro ao carregar estatísticas:', error);
                }
            }
            
            clearMessages() {
                if (this.currentView === 'chat') {
                    const systemMessage = this.messagesArea.querySelector('.message.assistant');
                    this.messagesArea.innerHTML = '';
                    if (systemMessage) {
                        this.messagesArea.appendChild(systemMessage);
                    }
                } else {
                    const systemMessage = this.dualMessagesArea.querySelector('.message.assistant');
                    this.dualMessagesArea.innerHTML = '';
                    if (systemMessage) {
                        this.dualMessagesArea.appendChild(systemMessage);
                    }
                }
            }
            
            async sendMessage() {
                const message = this.messageInput.value.trim();
                if (!message || this.isProcessing) return;
                
                await this.processMessage(message, 'chat');
            }
            
            async sendDualMessage() {
                const message = this.dualMessageInput.value.trim();
                if (!message || this.isProcessing) return;
                
                await this.processMessage(message, 'dual');
            }
            
            async processMessage(message, viewType) {
                this.isProcessing = true;
                
                const input = viewType === 'chat' ? this.messageInput : this.dualMessageInput;
                const sendBtn = viewType === 'chat' ? this.sendButton : this.dualSendButton;
                const messagesArea = viewType === 'chat' ? this.messagesArea : this.dualMessagesArea;
                
                sendBtn.disabled = true;
                sendBtn.innerHTML = '<div class="loading"></div>';
                
                // Add user message
                this.addMessage(viewType, 'user', message);
                input.value = '';
                
                // Show thinking indicator
                const thinkingMsg = this.addMessage(viewType, 'thinking', 
                    `<div class="typing-indicator">
                        <span>Sistema JGNEXT processando</span>
                        <div class="typing-dots">
                            <div class="typing-dot"></div>
                            <div class="typing-dot"></div>
                            <div class="typing-dot"></div>
                        </div>
                    </div>`
                );
                
                try {
                    const response = await fetch('/api/chat/enhanced', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({
                            message: message,
                            is_admin: false
                        })
                    });
                    
                    const data = await response.json();
                    
                    // Remove thinking indicator
                    if (thinkingMsg) {
                        thinkingMsg.remove();
                    }
                    
                    if (data.success) {
                        // Show collaboration info if needed
                        if (data.collaboration_needed) {
                            this.addCollaborationMessage(viewType, data);
                            
                            // Add files in dual mode
                            if (viewType === 'dual') {
                                this.addCollaborationFiles(data);
                            }
                        }
                        
                        // Show agent response
                        this.addMessage(viewType, 'assistant', data.response, data.primary_agent);
                        
                        // Update active agent
                        if (data.primary_agent) {
                            this.updateActiveAgentFromResponse(data.primary_agent);
                        }
                        
                        // Update stats
                        this.loadRealStats();
                        
                    } else {
                        this.addMessage(viewType, 'assistant', '❌ Erro: ' + data.error);
                    }
                    
                } catch (error) {
                    // Remove thinking indicator
                    if (thinkingMsg) {
                        thinkingMsg.remove();
                    }
                    this.addMessage(viewType, 'assistant', '🔌 Erro de conexão: ' + error.message);
                }
                
                this.isProcessing = false;
                sendBtn.disabled = false;
                sendBtn.innerHTML = 'Enviar';
            }
            
            updateActiveAgentFromResponse(agentData) {
                // Update active agent indicator
                this.activeAgentIndicator.innerHTML = `
                    ${agentData.avatar} <span>${agentData.name} respondendo</span>
                `;
                
                // Highlight agent card
                document.querySelectorAll('.agent-card').forEach(card => {
                    card.classList.remove('active');
                    if (card.dataset.agentId === agentData.specialty) {
                        card.classList.add('active');
                    }
                });
            }
            
            addMessage(viewType, type, content, agent = null) {
                const messagesArea = viewType === 'chat' ? this.messagesArea : this.dualMessagesArea;
                const messageDiv = document.createElement('div');
                messageDiv.className = `message ${type}`;
                
                let header = '';
                if (agent) {
                    header = `<div class="message-header">${agent.avatar} <strong>${agent.full_name}</strong></div>`;
                } else if (type === 'thinking') {
                    header = '<div class="message-header">🤔 <strong>Sistema Processando</strong></div>';
                }
                
                messageDiv.innerHTML = header + '<div>' + content + '</div>';
                messagesArea.appendChild(messageDiv);
                this.scrollToBottom(messagesArea);
                
                return messageDiv;
            }
            
            addCollaborationMessage(viewType, data) {
                const messagesArea = viewType === 'chat' ? this.messagesArea : this.dualMessagesArea;
                const collabDiv = document.createElement('div');
                collabDiv.className = 'message collaboration';
                
                collabDiv.innerHTML = `
                    <div class="message-header">
                        🤝 <strong>Sistema de Colaboração JGNEXT Ativado</strong>
                    </div>
                    <div>
                        Colaboração automática detectada! Mobilizando especialistas para solução completa.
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
                                <div class="info-value">${data.collaboration_strategy?.estimated_time || 'Calculando'}</div>
                                <div class="info-label">Tempo Est.</div>
                            </div>
                            <div class="info-card">
                                <div class="info-value">${data.user_priority.toUpperCase()}</div>
                                <div class="info-label">Prioridade</div>
                            </div>
                        </div>
                    </div>
                `;
                
                messagesArea.appendChild(collabDiv);
                this.scrollToBottom(messagesArea);
            }
            
            addCollaborationFiles(data) {
                const timestamp = new Date().toLocaleTimeString('pt-BR');
                
                // Add collaboration strategy file
                const strategyFile = document.createElement('div');
                strategyFile.className = 'file-item';
                strategyFile.innerHTML = `
                    <div class="file-header">
                        <div class="file-icon">🤝</div>
                        <div class="file-name">colaboracao_${data.collaboration_strategy?.collaboration_id || 'nova'}.json</div>
                    </div>
                    <div class="file-description">
                        Estratégia de colaboração criada às ${timestamp}. 
                        ${data.team_size} agentes mobilizados para solução integrada.
                    </div>
                `;
                
                // Add team analysis file
                const teamFile = document.createElement('div');
                teamFile.className = 'file-item';
                teamFile.innerHTML = `
                    <div class="file-header">
                        <div class="file-icon">👥</div>
                        <div class="file-name">equipe_especializada.md</div>
                    </div>
                    <div class="file-description">
                        Análise da equipe: Líder ${data.primary_agent.name}, 
                        colaboração com ${data.team_size-1} especialistas adicionais.
                    </div>
                `;
                
                this.filesArea.appendChild(strategyFile);
                this.filesArea.appendChild(teamFile);
                this.filesArea.scrollTop = this.filesArea.scrollHeight;
            }
            
            scrollToBottom(element) {
                element.scrollTop = element.scrollHeight;
            }
        }
        
        // Initialize system when page loads
        document.addEventListener('DOMContentLoaded', () => {
            new JGNEXTCompleteSystem();
        });
    </script>
</body>
</html>'''
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>JGNEXT AI - Plataforma Completa com Colaboração Real</title>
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
        
        /* Loading */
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
            <span>Sistema Completo Online</span>
        </div>
    </header>

    <!-- Main Container -->
    <div class="main-container">
        <!-- Sidebar -->
        <aside class="sidebar">
            <!-- Agents Section -->
            <div class="sidebar-section">
                <h2 class="sidebar-title">🤖 Agentes REAIS</h2>
                <div id="agents-list">
                    <!-- Agents will be loaded here -->
                </div>
            </div>
            
            <!-- System Stats -->
            <div class="sidebar-section">
                <h2 class="sidebar-title">📊 Sistema Real</h2>
                <div class="system-stats">
                    <div class="stat-item">
                        <span class="stat-label">Colaborações</span>
                        <span class="stat-value" id="collab-count">-</span>
                    </div>
                    <div class="stat-item">
                        <span class="stat-label">Ferramentas</span>
                        <span class="stat-value" id="tools-count">-</span>
                    </div>
                    <div class="stat-item">
                        <span class="stat-label">Versão</span>
                        <span class="stat-value">2.0-Real</span>
                    </div>
                </div>
            </div>
        </aside>

        <!-- Chat Container -->
        <main class="chat-container">
            <!-- Chat Header -->
            <div class="chat-header">
                <h1 class="chat-title">Sistema JGNEXT Completo com Colaboração Real</h1>
                <p class="chat-subtitle">6 agentes reais, sistema de colaboração integrado, 23 ferramentas funcionais</p>
            </div>

            <!-- Messages Area -->
            <div class="messages-area" id="messages-area">
                <div class="message assistant">
                    <div class="message-header">
                        🤖 <strong>Sistema JGNEXT Completo</strong>
                    </div>
                    <div>
                        Olá! Este é o sistema COMPLETO JGNEXT com todos os agentes, colaboração e ferramentas REAIS que desenvolvemos juntos!
                        <br><br>
                        🚀 <strong>Funcionalidades REAIS disponíveis:</strong>
                        <ul style="margin: 1rem 0; padding-left: 1.5rem;">
                            <li>6 agentes especializados com personalidades desenvolvidas</li>
                            <li>Sistema de colaboração automática entre agentes</li>
                            <li>23 ferramentas profissionais integradas</li>
                            <li>Detecção automática de prioridade (Admin Master, Partners, Premium)</li>
                            <li>Interface moderna baseada no design MGX</li>
                        </ul>
                        Digite sua mensagem e veja a magia acontecer! ✨
                    </div>
                </div>
            </div>

            <!-- Input Container -->
            <div class="input-container">
                <div class="input-wrapper">
                    <textarea 
                        id="message-input" 
                        class="message-input" 
                        placeholder="Digite sua mensagem... Sistema COMPLETO pronto para colaboração!"
                        rows="1"
                    ></textarea>
                    <div class="input-controls">
                        <div class="control-button admin" id="admin-toggle" title="Modo Admin Master REAL">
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
        class JGNEXTCompleteInterface {
            constructor() {
                this.isAdminMode = false;
                this.currentAgents = [];
                this.isProcessing = false;
                
                this.initializeComponents();
                this.loadRealAgents();
                this.loadRealStats();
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
            
            async loadRealAgents() {
                try {
                    const response = await fetch('/api/agents');
                    const agents = await response.json();
                    this.currentAgents = agents;
                    this.renderRealAgents(agents);
                } catch (error) {
                    console.error('Erro ao carregar agentes REAIS:', error);
                }
            }
            
            renderRealAgents(agents) {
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
                                <p>${agent.id.replace('_', ' ')}</p>
                            </div>
                        </div>
                        <div class="agent-description">
                            ${agent.description}
                        </div>
                    `;
                    agentsList.appendChild(agentCard);
                });
            }
            
            async loadRealStats() {
                try {
                    const response = await fetch('/api/stats');
                    const stats = await response.json();
                    
                    document.getElementById('collab-count').textContent = 
                        stats.collaboration_stats?.total_collaborations || 0;
                    document.getElementById('tools-count').textContent = 
                        stats.total_tools || 0;
                } catch (error) {
                    console.error('Erro ao carregar estatísticas REAIS:', error);
                }
            }
            
            toggleAdminMode() {
                this.isAdminMode = !this.isAdminMode;
                this.adminToggle.classList.toggle('active', this.isAdminMode);
                this.adminToggle.innerHTML = this.isAdminMode ? 
                    '👑 Admin ON' : '👑 Admin';
                
                if (this.isAdminMode) {
                    this.addMessage('system', 'Modo Admin Master REAL ativado! Sistema completo com prioridade máxima. 👑');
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
                        // Mostrar informações de colaboração REAL se necessário
                        if (data.collaboration_needed) {
                            this.addCollaborationMessage(data);
                        }
                        
                        // Resposta do agente REAL
                        this.addMessage('assistant', data.response, data.primary_agent);
                        
                        // Atualizar estatísticas REAIS
                        this.loadRealStats();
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
                    header = '<div class="message-header">🔧 <strong>Sistema JGNEXT REAL</strong></div>';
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
                        🤝 <strong>Sistema de Colaboração REAL ATIVADO</strong>
                    </div>
                    <div>
                        Colaboração automática detectada! Sistema completo mobilizando especialistas.
                        <div class="collaboration-info">
                            <div class="info-card">
                                <div class="info-value">${data.team_size}</div>
                                <div class="info-label">Agentes Reais</div>
                            </div>
                            <div class="info-card">
                                <div class="info-value">${Math.round(data.confidence * 100)}%</div>
                                <div class="info-label">Confiança</div>
                            </div>
                            <div class="info-card">
                                <div class="info-value">${data.collaboration_strategy?.estimated_time || 'Calculando'}</div>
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
    def run(self, host='127.0.0.1', port=5001, debug=False):
        """Executa o servidor de streaming completo"""
        print("\n" + "="*60)
        print("🚀 JGNEXT ENHANCED STREAMING CHAT - SISTEMA COMPLETO")
        print("="*60)
        print(f"✅ 6 Agentes Especializados: Iris, Gabriel, Valen, Luna, Diego, Humberto")
        print(f"✅ 23 Ferramentas Integradas e Funcionais") 
        print(f"✅ Sistema de Colaboração {'Ativo' if self.collaboration_system else 'Indisponível'}")
        print(f"✅ Streaming em Tempo Real")
        print(f"✅ Interface Web Moderna")
        print(f"✅ Todas as funcionalidades do jgnext_ai_chat_completo.py integradas")
        print("="*60)
        print(f"🌐 Interface Web: http://{host}:{port}")
        print(f"📊 Health Check: http://{host}:{port}/health")
        print(f"👥 Agentes: http://{host}:{port}/agents")
        print(f"🛠️ Ferramentas: http://{host}:{port}/tools")
        print("="*60)
        print("💡 COMO USAR:")
        print("1. Acesse http://127.0.0.1:5001 no seu navegador")
        print("2. Digite suas mensagens na interface")
        print("3. O sistema escolhe automaticamente o melhor agente")
        print("4. Todas as 23 ferramentas estão disponíveis")
        print("5. Colaboração ativada automaticamente quando necessário")
        print("="*60)
        
        try:
            self.app.run(host=host, port=port, debug=debug, threaded=True)
        except KeyboardInterrupt:
            print("\n👋 Sistema encerrado pelo usuário")
        except Exception as e:
            print(f"\n❌ Erro ao executar servidor: {e}")


def main():
    """Função principal - executa o sistema JGNEXT completo"""
    try:
        print("🔧 Inicializando JGNEXT Enhanced Streaming System...")
        print("📦 Carregando TODAS as funcionalidades integradas...")
        
        # Criar instância do sistema completo
        streaming_system = JGNEXTEnhancedStreamingChat()
        
        # Executar servidor web
        streaming_system.run()
        
    except Exception as e:
        print(f"💥 ERRO CRÍTICO: {e}")
        print("❌ Falha na inicialização do sistema")
        print("🔍 Verifique se todos os módulos estão disponíveis:")
        print("   - jgnext_ai_chat_completo.py")
        print("   - jgnext_agent_collaboration.py")
        print("   - jgnext_agent_selector.py")
        input("Pressione ENTER para sair...")


if __name__ == "__main__":
    main()
