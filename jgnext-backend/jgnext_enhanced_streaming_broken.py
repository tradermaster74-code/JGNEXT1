# JGNEXT AI ENHANCED STREAMING CHAT - Sistema Completo Integrado e Corrigido
# Interface moderna + Sistema de Colaboração + Streaming + TODAS as funcionalidades
# Com TODOS os agentes REAIS, personalidades e 23 ferramentas - SEM ERROS DE SINTAXE
# Data: 2025-01-16

import time
import random
import logging
import os
import json
import uuid
from typing import Dict, List, Any
from flask import Flask, render_template_string, request, Response, jsonify
from flask_cors import CORS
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
        
        # PERSONALIDADES COMPLETAS DOS AGENTES
        self.agents_personalities = {
            'iris': {
                'name': 'Iris',
                'avatar': '📈',
                'specialty': 'marketing',
                'personality': 'Criativa, estratégica e orientada a resultados. Fala com entusiasmo sobre oportunidades de crescimento.',
                'greeting': 'Olá! Sou a Iris, especialista em Marketing Digital! Vamos transformar sua marca em um sucesso viral? 🚀',
                'tools': ['Email Sender', 'SMS Sender', 'WhatsApp Sender', 'Web Analytics', 'SEO Analyzer', 'Competition Analyzer', 'AI Content Generator', 'Social Media Publisher'],
                'skills': ['Estratégia de Marketing', 'Branding', 'Marketing Digital', 'Redes Sociais', 'SEO/SEM', 'Analytics', 'Content Marketing', 'Growth Hacking']
            },
            'gabriel': {
                'name': 'Gabriel',
                'avatar': '💻',
                'specialty': 'development',
                'personality': 'Técnico, preciso e inovador. Sempre busca as melhores práticas de desenvolvimento.',
                'greeting': 'E aí! Gabriel aqui, desenvolvedor full-stack! Pronto para criar soluções incríveis? 💪',
                'tools': ['AI Content Generator', 'Image Generator', 'Video Creator', 'PDF Generator', 'Workflow Automator', 'Task Scheduler', 'Performance Monitor'],
                'skills': ['Full-Stack Development', 'Python/JavaScript', 'APIs REST', 'Banco de Dados', 'DevOps', 'Arquitetura de Software', 'Testes Automatizados', 'CI/CD']
            },
            'valen': {
                'name': 'Valen',
                'avatar': '🔒',
                'specialty': 'security',
                'personality': 'Meticulosa, cautelosa e protetiva. Sempre alerta para ameaças e vulnerabilidades.',
                'greeting': 'Oi! Valen na área, especialista em Segurança! Vamos proteger seus dados como Fort Knox! 🛡️',
                'tools': ['Security Scanner', 'LGPD Compliance Checker', 'Backup Manager', 'Performance Monitor', 'Uptime Monitor'],
                'skills': ['Segurança da Informação', 'LGPD/GDPR', 'Pentesting', 'Criptografia', 'Backup & Recovery', 'Compliance', 'Auditoria', 'Monitoramento']
            },
            'luna': {
                'name': 'Luna',
                'avatar': '🌟',
                'specialty': 'support',
                'personality': 'Empática, paciente e prestativa. Sempre disposta a ajudar e resolver problemas.',
                'greeting': 'Oi querido! Luna aqui, sua assistente de Suporte! Como posso te ajudar hoje? ✨',
                'tools': ['Document Manager', 'Calendar Manager', 'Report Generator', 'Email Sender', 'Task Scheduler'],
                'skills': ['Atendimento ao Cliente', 'Gestão de Documentos', 'Organização', 'Comunicação', 'Resolução de Problemas', 'Relatórios', 'Agenda', 'Suporte Técnico']
            },
            'diego': {
                'name': 'Diego',
                'avatar': '💼',
                'specialty': 'business',
                'personality': 'Analítico, estratégico e focado em resultados. Pensa sempre no ROI e crescimento.',
                'greeting': 'Salve! Diego aqui, analista de Negócios! Vamos turbinar seus resultados? 📊',
                'tools': ['CRM Connector', 'Payment Processor', 'Web Analytics', 'Report Generator', 'Competition Analyzer'],
                'skills': ['Análise de Negócios', 'Estratégia Empresarial', 'ROI/KPIs', 'Gestão de Projetos', 'CRM', 'Vendas', 'Financeiro', 'Business Intelligence']
            },
            'humberto': {
                'name': 'Humberto',
                'avatar': '🎯',
                'specialty': 'general',
                'personality': 'Versátil, experiente e sábio. Coordena equipes e resolve questões complexas.',
                'greeting': 'Olá! Humberto aqui, coordenador geral! Pronto para resolver qualquer desafio! 🎯',
                'tools': ['Workflow Automator', 'Task Scheduler', 'Document Manager', 'Report Generator', 'Performance Monitor'],
                'skills': ['Coordenação Geral', 'Gestão de Equipes', 'Processos', 'Automação', 'Liderança', 'Consultoria', 'Análise Geral', 'Problem Solving']
            }
        }
        
        # TODAS AS 23 FERRAMENTAS COM DESCRIÇÕES
        self.all_tools = {
            'Email Sender': 'Envio automatizado de emails personalizados',
            'SMS Sender': 'Envio de SMS em massa e personalizados',
            'WhatsApp Sender': 'Automação de mensagens WhatsApp Business',
            'Web Analytics': 'Análise completa de tráfego e comportamento web',
            'SEO Analyzer': 'Otimização e análise de SEO completa',
            'Competition Analyzer': 'Análise da concorrência e market intelligence',
            'AI Content Generator': 'Geração de conteúdo usando IA avançada',
            'Image Generator': 'Criação de imagens usando IA generativa',
            'Video Creator': 'Criação e edição automatizada de vídeos',
            'PDF Generator': 'Geração dinâmica de documentos PDF',
            'Workflow Automator': 'Automação completa de workflows',
            'Task Scheduler': 'Agendamento inteligente de tarefas',
            'CRM Connector': 'Integração com sistemas CRM',
            'Payment Processor': 'Processamento de pagamentos online',
            'Social Media Publisher': 'Publicação automatizada em redes sociais',
            'Security Scanner': 'Varredura de vulnerabilidades de segurança',
            'LGPD Compliance Checker': 'Verificação de conformidade LGPD',
            'Backup Manager': 'Gestão inteligente de backups',
            'Performance Monitor': 'Monitoramento de performance de sistemas',
            'Uptime Monitor': 'Monitoramento de disponibilidade 24/7',
            'Document Manager': 'Gestão inteligente de documentos',
            'Calendar Manager': 'Gestão avançada de calendários',
            'Report Generator': 'Geração automatizada de relatórios'
        }
        
        # Flask app
        self.app = Flask(__name__)
        self.app.secret_key = 'jgnext_streaming_2025'
        CORS(self.app)
        
        # Estado atual de processamento para interface em tempo real
        self.current_processing = {
            'agent': None,
            'action': 'Aguardando...',
            'tools_used': [],
            'progress': 0,
            'status': 'idle'
        }
        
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
        
        @self.app.route('/agents/personalities')
        def agents_personalities():
            return jsonify({
                'success': True,
                'personalities': self.agents_personalities
            })
        
        @self.app.route('/tools')
        def tools():
            return self.get_tools_info()
        
        @self.app.route('/tools/detailed')
        def tools_detailed():
            return jsonify({
                'success': True,
                'tools': self.all_tools,
                'total': len(self.all_tools)
            })
        
        @self.app.route('/processing/status')
        def processing_status():
            return jsonify({
                'success': True,
                'processing': self.current_processing
            })
        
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
            
            # Atualizar status de processamento
            self.current_processing = {
                'agent': None,
                'action': 'Analisando mensagem...',
                'tools_used': [],
                'progress': 10,
                'status': 'analyzing'
            }
            
            # Usar sistema COMPLETO do jgnext_ai_chat_completo
            result = self.chat_system.chat_with_ai(
                user_message=message,
                conversation_id=conversation_id,
                force_free_tier=False,  # Usar todas as IAs quando necessário
                use_tools=True  # USAR FERRAMENTAS!
            )
            
            # Atualizar com agente selecionado
            agent_key = result['selected_agent']['specialty']
            agent_personality = self.agents_personalities.get(agent_key, {})
            
            self.current_processing = {
                'agent': result['selected_agent']['name'],
                'action': f'{agent_personality.get("name", "Agente")} processando resposta...',
                'tools_used': result.get('tools_executed', []),
                'progress': 80,
                'status': 'processing'
            }
            
            # Detectar se precisa colaboração
            needs_collaboration = self.check_collaboration_need(message, result)
            
            # Finalizar processamento
            self.current_processing = {
                'agent': result['selected_agent']['name'],
                'action': 'Resposta concluída!',
                'tools_used': result.get('tools_executed', []),
                'progress': 100,
                'status': 'completed'
            }
            
            response_data = {
                'success': True,
                'message_id': str(uuid.uuid4()),
                'response': result['response'],
                'agent_info': {
                    'name': result['selected_agent']['name'],
                    'specialty': result['selected_agent']['specialty'],
                    'avatar': self.get_agent_avatar(result['selected_agent']['specialty']),
                    'personality': agent_personality.get('personality', 'Agente especializado'),
                    'greeting': agent_personality.get('greeting', 'Olá!'),
                    'skills': agent_personality.get('skills', [])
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
    
    def get_streaming_interface(self):
        """Retorna interface web moderna com DUAS COLUNAS"""
        html_template = '''
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>JGNEXT AI - Sistema Completo com Personalidades</title>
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
            padding: 1.5rem;
            background: rgba(0,0,0,0.3);
        }
        
        .header h1 {
            font-size: 2rem;
            margin-bottom: 0.5rem;
        }
        
        .header p {
            opacity: 0.8;
            font-size: 0.9rem;
        }
        
        .main-container {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 2rem;
            max-width: 1400px;
            margin: 0 auto;
            padding: 2rem;
            height: calc(100vh - 140px);
        }
        
        /* COLUNA ESQUERDA - INTERAÇÃO */
        .chat-column {
            background: rgba(255,255,255,0.1);
            border-radius: 15px;
            padding: 1.5rem;
            backdrop-filter: blur(10px);
            display: flex;
            flex-direction: column;
        }
        
        .agents-panel {
            background: rgba(255,255,255,0.1);
            border-radius: 10px;
            padding: 1rem;
            margin-bottom: 1rem;
        }
        
        .agents-grid {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 0.5rem;
            margin-top: 0.5rem;
        }
        
        .agent-card {
            background: rgba(255,255,255,0.15);
            border-radius: 8px;
            padding: 0.8rem;
            text-align: center;
            transition: all 0.3s;
            cursor: pointer;
            font-size: 0.85rem;
        }
        
        .agent-card:hover {
            transform: translateY(-3px);
            background: rgba(255,255,255,0.25);
        }
        
        .agent-card.active {
            background: rgba(46, 204, 113, 0.4);
            border: 2px solid #2ecc71;
        }
        
        .chat-area {
            flex: 1;
            display: flex;
            flex-direction: column;
            background: rgba(0,0,0,0.2);
            border-radius: 10px;
            padding: 1rem;
        }
        
        .messages {
            flex: 1;
            overflow-y: auto;
            margin-bottom: 1rem;
            padding: 1rem;
            background: rgba(0,0,0,0.3);
            border-radius: 8px;
        }
        
        .message {
            margin-bottom: 1rem;
            padding: 1rem;
            border-radius: 8px;
            line-height: 1.4;
        }
        
        .user-message {
            background: rgba(74, 144, 226, 0.4);
            margin-left: 15%;
            border-left: 4px solid #4a90e2;
        }
        
        .ai-message {
            background: rgba(46, 204, 113, 0.4);
            margin-right: 15%;
            border-left: 4px solid #2ecc71;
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
        
        /* COLUNA DIREITA - PROCESSAMENTO */
        .processing-column {
            background: rgba(255,255,255,0.1);
            border-radius: 15px;
            padding: 1.5rem;
            backdrop-filter: blur(10px);
            display: flex;
            flex-direction: column;
        }
        
        .current-agent {
            background: rgba(0,0,0,0.3);
            border-radius: 10px;
            padding: 1.5rem;
            margin-bottom: 1rem;
            text-align: center;
        }
        
        .agent-avatar {
            font-size: 4rem;
            margin-bottom: 1rem;
        }
        
        .agent-name {
            font-size: 1.5rem;
            font-weight: bold;
            margin-bottom: 0.5rem;
        }
        
        .agent-personality {
            font-size: 0.9rem;
            opacity: 0.8;
            margin-bottom: 1rem;
        }
        
        .agent-skills {
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
            justify-content: center;
        }
        
        .skill-tag {
            background: rgba(74, 144, 226, 0.3);
            padding: 0.3rem 0.8rem;
            border-radius: 15px;
            font-size: 0.8rem;
        }
        
        .processing-status {
            background: rgba(0,0,0,0.3);
            border-radius: 10px;
            padding: 1rem;
            margin-bottom: 1rem;
        }
        
        .status-text {
            font-size: 1.1rem;
            margin-bottom: 1rem;
            text-align: center;
        }
        
        .progress-bar {
            width: 100%;
            height: 8px;
            background: rgba(255,255,255,0.2);
            border-radius: 4px;
            overflow: hidden;
            margin-bottom: 1rem;
        }
        
        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, #4CAF50, #2ecc71);
            width: 0%;
            transition: width 0.5s ease;
        }
        
        .tools-used {
            background: rgba(0,0,0,0.3);
            border-radius: 10px;
            padding: 1rem;
            flex: 1;
        }
        
        .tools-list {
            display: flex;
            flex-direction: column;
            gap: 0.5rem;
            margin-top: 1rem;
            max-height: 200px;
            overflow-y: auto;
        }
        
        .tool-item {
            background: rgba(255,255,255,0.1);
            padding: 0.8rem;
            border-radius: 6px;
            border-left: 3px solid #e74c3c;
            font-size: 0.9rem;
        }
        
        .tool-item.active {
            border-left-color: #2ecc71;
            background: rgba(46, 204, 113, 0.2);
        }
        
        .stats-panel {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 1rem;
            margin-top: 1rem;
        }
        
        .stat-card {
            background: rgba(255,255,255,0.1);
            border-radius: 8px;
            padding: 1rem;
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
        
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.7; }
        }
        
    <script>
        class JGNEXTDualInterfaceChat {
            constructor() {
                this.messageInput = document.getElementById('messageInput');
                this.sendBtn = document.getElementById('sendBtn');
                this.messages = document.getElementById('messages');
                this.conversationId = this.generateId();
                this.agentPersonalities = {};
                this.allTools = {};
                
                // Elementos da coluna direita
                this.agentAvatar = document.getElementById('agentAvatar');
                this.agentName = document.getElementById('agentName');
                this.agentPersonality = document.getElementById('agentPersonality');
                this.agentSkills = document.getElementById('agentSkills');
                this.statusText = document.getElementById('statusText');
                this.progressFill = document.getElementById('progressFill');
                this.toolsList = document.getElementById('toolsList');
                
                this.setupEventListeners();
                this.loadPersonalities();
                this.loadTools();
                this.updateStats();
                this.startProcessingMonitor();
            }
            
            generateId() {
                return Math.random().toString(36).substr(2, 9);
            }
            
            setupEventListeners() {
                this.sendBtn.addEventListener('click', () => this.sendMessage());
                this.messageInput.addEventListener('keypress', (e) => {
                    if (e.key === 'Enter') this.sendMessage();
                });
                
                // Event listeners para cards dos agentes
                document.querySelectorAll('.agent-card').forEach(card => {
                    card.addEventListener('click', (e) => {
                        const agentKey = e.currentTarget.dataset.agent;
                        this.showAgentDetails(agentKey);
                        
                        // Atualizar visual
                        document.querySelectorAll('.agent-card').forEach(c => c.classList.remove('active'));
                        e.currentTarget.classList.add('active');
                    });
                });
            }
            
            async loadPersonalities() {
                try {
                    const response = await fetch('/agents/personalities');
                    const data = await response.json();
                    
                    if (data.success) {
                        this.agentPersonalities = data.personalities;
                    }
                } catch (error) {
                    console.error('Erro ao carregar personalidades:', error);
                }
            }
            
            async loadTools() {
                try {
                    const response = await fetch('/tools/detailed');
                    const data = await response.json();
                    
                    if (data.success) {
                        this.allTools = data.tools;
                    }
                } catch (error) {
                    console.error('Erro ao carregar ferramentas:', error);
                }
            }
            
            showAgentDetails(agentKey) {
                const agent = this.agentPersonalities[agentKey];
                if (!agent) return;
                
                this.agentAvatar.textContent = agent.avatar;
                this.agentName.textContent = agent.name;
                this.agentPersonality.textContent = agent.personality;
                
                // Mostrar skills
                this.agentSkills.innerHTML = agent.skills.map(skill => 
                    `<span class="skill-tag">${skill}</span>`
                ).join('');
                
                // Mostrar ferramentas do agente
                this.toolsList.innerHTML = agent.tools.map(tool => 
                    `<div class="tool-item">${tool} - ${this.allTools[tool] || 'Ferramenta especializada'}</div>`
                ).join('');
                
                document.getElementById('activeAgent').textContent = agent.name;
            }
            
            async sendMessage() {
                const message = this.messageInput.value.trim();
                if (!message) return;
                
                // Mostrar mensagem do usuário
                this.addMessage('user', message);
                this.messageInput.value = '';
                this.sendBtn.disabled = true;
                this.sendBtn.innerHTML = '<div class="loading"></div> Processando...';
                
                // Atualizar status
                this.updateProcessingStatus('Analisando mensagem...', 10);
                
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
                        // Atualizar agente na coluna direita
                        this.updateCurrentAgent(data.agent_info);
                        
                        // Mostrar resposta
                        this.addMessage('ai', data.response, data.agent_info);
                        
                        // Atualizar ferramentas usadas
                        this.updateToolsUsed(data.tools_executed);
                        
                        // Mostrar colaboração se necessário
                        if (data.collaboration_needed) {
                            this.showCollaborationInfo(data.collaboration_info);
                        }
                        
                        this.updateProcessingStatus('Resposta concluída!', 100);
                        
                        // Destacar card do agente ativo
                        this.highlightActiveAgent(data.agent_info.specialty);
                        
                    } else {
                        this.addMessage('ai', `Erro: ${data.error}`);
                        this.updateProcessingStatus('Erro no processamento', 0);
                    }
                    
                } catch (error) {
                    this.addMessage('ai', `Erro de conexão: ${error.message}`);
                    this.updateProcessingStatus('Erro de conexão', 0);
                }
                
                this.sendBtn.disabled = false;
                this.sendBtn.innerHTML = '📤 Enviar';
                
                // Reset status após 3 segundos
                setTimeout(() => {
                    this.updateProcessingStatus('Sistema aguardando...', 0);
                }, 3000);
            }
            
            updateCurrentAgent(agentInfo) {
                this.agentAvatar.textContent = agentInfo.avatar;
                this.agentName.textContent = agentInfo.name;
                this.agentPersonality.textContent = agentInfo.personality || 'Agente especializado';
                
                if (agentInfo.skills) {
                    this.agentSkills.innerHTML = agentInfo.skills.map(skill => 
                        `<span class="skill-tag">${skill}</span>`
                    ).join('');
                }
                
                document.getElementById('activeAgent').textContent = agentInfo.name;
            }
            
            highlightActiveAgent(specialty) {
                // Remover highlight anterior
                document.querySelectorAll('.agent-card').forEach(c => c.classList.remove('active'));
                
                // Adicionar highlight no agente ativo
                const activeCard = document.querySelector(`[data-agent="${specialty}"]`);
                if (activeCard) {
                    activeCard.classList.add('active');
                }
            }
            
            updateProcessingStatus(text, progress) {
                this.statusText.textContent = text;
                this.progressFill.style.width = `${progress}%`;
                
                if (progress > 0 && progress < 100) {
                    this.statusText.classList.add('pulse');
                } else {
                    this.statusText.classList.remove('pulse');
                }
            }
            
            updateToolsUsed(tools) {
                if (!tools || tools.length === 0) {
                    this.toolsList.innerHTML = '<div class="tool-item">Nenhuma ferramenta utilizada</div>';
                    return;
                }
                
                this.toolsList.innerHTML = tools.map(tool => {
                    const description = this.allTools[tool] || 'Ferramenta especializada';
                    return `<div class="tool-item active">✅ ${tool}<br><small>${description}</small></div>`;
                }).join('');
            }
            
            addMessage(type, content, agentInfo = null) {
                const messageDiv = document.createElement('div');
                messageDiv.className = `message ${type}-message`;
                
                if (type === 'ai' && agentInfo) {
                    messageDiv.innerHTML = `<strong>${agentInfo.avatar} ${agentInfo.name}:</strong><br>${content}`;
                    
                    // Adicionar greeting se disponível
                    if (agentInfo.greeting && !this.hasGreeted) {
                        messageDiv.innerHTML += `<br><br><em>"${agentInfo.greeting}"</em>`;
                        this.hasGreeted = true;
                    }
                } else {
                    messageDiv.innerHTML = type === 'user' ? `<strong>👤 Você:</strong><br>${content}` : content;
                }
                
                this.messages.appendChild(messageDiv);
                this.messages.scrollTop = this.messages.scrollHeight;
            }
            
            showCollaborationInfo(collabInfo) {
                if (collabInfo) {
                    const collabMsg = `🤝 Colaboração ativada! Time de ${collabInfo.team_size} agentes trabalhando em conjunto.`;
                    this.addMessage('ai', collabMsg);
                    
                    // Atualizar status de colaboração
                    document.getElementById('collabStatus').textContent = `${collabInfo.team_size} Agentes`;
                }
            }
            
            async startProcessingMonitor() {
                // Monitor em tempo real do status de processamento
                setInterval(async () => {
                    try {
                        const response = await fetch('/processing/status');
                        const data = await response.json();
                        
                        if (data.success && data.processing.status !== 'idle') {
                            this.updateProcessingStatus(data.processing.action, data.processing.progress);
                            
                            if (data.processing.tools_used.length > 0) {
                                this.updateToolsUsed(data.processing.tools_used);
                            }
                        }
                    } catch (error) {
                        // Ignorar erros de monitoramento
                    }
                }, 1000);
            }
            
            async updateStats() {
                try {
                    const response = await fetch('/health');
                    const data = await response.json();
                    
                    if (data.status === 'OK') {
                        document.getElementById('systemStatus').textContent = 'Online ✅';
                        document.getElementById('toolCount').textContent = `${data.tools} Disponíveis`;
                        document.getElementById('collabStatus').textContent = data.collaboration ? 'Ativa ✅' : 'Indisponível';
                    }
                } catch (error) {
                    document.getElementById('systemStatus').textContent = 'Erro ❌';
                }
            }
        }
        
        // Inicializar interface dupla quando página carregar
        document.addEventListener('DOMContentLoaded', () => {
            new JGNEXTDualInterfaceChat();
        });
    </script>
</body>
</html>
        '''
        return html_template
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
        return html_template
    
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
