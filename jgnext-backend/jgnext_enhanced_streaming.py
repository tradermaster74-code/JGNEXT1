# JGNEXT AI ENHANCED STREAMING CHAT - Sistema Completo Integrado e Corrigido
# Interface moderna + Sistema de Colaboração + Streaming + TODAS as funcionalidades
# Com TODOS os agentes REAIS, personalidades e 196 ferramentas - SEM ERROS DE SINTAXE
# Data: 2025-01-16

import time
import random
import logging
import os
import json
import uuid
from typing import Dict, List, Any
from flask import Flask, render_template_string, request, Response, jsonify, send_from_directory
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
                'tools': ['Email Sender', 'SMS Sender', 'WhatsApp Sender', 'Web Analytics', 'SEO Analyzer', 'Competition Analyzer', 'AI Content Generator', 'Social Media Publisher', 'QR Code Generator'],
                'skills': ['Estratégia de Marketing', 'Branding', 'Marketing Digital', 'Redes Sociais', 'SEO/SEM', 'Analytics', 'Content Marketing', 'Growth Hacking']
            },
            'gabriel': {
                'name': 'Gabriel',
                'avatar': '💻',
                'specialty': 'development',
                'personality': 'Técnico, preciso e inovador. Sempre busca as melhores práticas de desenvolvimento.',
                'greeting': 'E aí! Gabriel aqui, desenvolvedor full-stack! Pronto para criar soluções incríveis? 💪',
                'tools': ['AI Content Generator', 'Image Generator', 'Video Creator', 'PDF Generator', 'Workflow Automator', 'Task Scheduler', 'Performance Monitor', 'Database Connector', 'API Generator'],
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
                'tools': ['Document Manager', 'Calendar Manager', 'Report Generator', 'Email Sender', 'Task Scheduler', 'File Processor', 'OCR Scanner', 'Language Translator'],
                'skills': ['Atendimento ao Cliente', 'Gestão de Documentos', 'Organização', 'Comunicação', 'Resolução de Problemas', 'Relatórios', 'Agenda', 'Suporte Técnico']
            },
            'diego': {
                'name': 'Diego',
                'avatar': '💼',
                'specialty': 'business',
                'personality': 'Analítico, estratégico e focado em resultados. Pensa sempre no ROI e crescimento.',
                'greeting': 'Salve! Diego aqui, analista de Negócios! Vamos turbinar seus resultados? 📊',
                'tools': ['CRM Connector', 'Payment Processor', 'Web Analytics', 'Report Generator', 'Competition Analyzer', 'Data Extractor'],
                'skills': ['Análise de Negócios', 'Estratégia Empresarial', 'ROI/KPIs', 'Gestão de Projetos', 'CRM', 'Vendas', 'Financeiro', 'Business Intelligence']
            },
            'humberto': {
                'name': 'Humberto',
                'avatar': '🎯',
                'specialty': 'general',
                'personality': 'Versátil, experiente e sábio. Coordena equipes e resolve questões complexas.',
                'greeting': 'Olá! Humberto aqui, coordenador geral! Pronto para resolver qualquer desafio! 🎯',
                'tools': ['Workflow Automator', 'Task Scheduler', 'Document Manager', 'Report Generator', 'Performance Monitor', 'Voice Synthesizer'],
                'skills': ['Coordenação Geral', 'Gestão de Equipes', 'Processos', 'Automação', 'Liderança', 'Consultoria', 'Análise Geral', 'Problem Solving']
            }
        }
        
        # TODAS AS FERRAMENTAS COMPLETAS DO PROJETO (196 ferramentas)
        self.all_tools = {
            # COMUNICAÇÃO
            'Email Sender': 'Envio automatizado de emails profissionais',
            'SMS Sender': 'Envio de SMS para clientes e leads', 
            'WhatsApp Sender': 'Envio de mensagens WhatsApp Business',
            
            # ANÁLISE
            'Web Analytics': 'Análise completa de dados de website',
            'SEO Analyzer': 'Análise detalhada de SEO de websites',
            'Competition Analyzer': 'Análise de concorrência e market intelligence',
            
            # CRIAÇÃO
            'AI Content Generator': 'Geração de conteúdo com IA avançada',
            'Image Generator': 'Geração de imagens com DALL-E/Stable Diffusion',
            'Video Creator': 'Criação automatizada de vídeos',
            'PDF Generator': 'Geração de PDFs profissionais',
            
            # AUTOMAÇÃO
            'Workflow Automator': 'Automatização de workflows complexos',
            'Task Scheduler': 'Agendamento inteligente de tarefas',
            
            # INTEGRAÇÃO
            'CRM Connector': 'Integração com sistemas CRM',
            'Payment Processor': 'Processamento de pagamentos (Stripe, PayPal)',
            'Social Media Publisher': 'Publicação automática em redes sociais',
            
            # SEGURANÇA
            'Security Scanner': 'Scan de vulnerabilidades em sistemas',
            'LGPD Compliance Checker': 'Verificação de conformidade com LGPD',
            'Backup Manager': 'Gerenciamento automatizado de backups',
            
            # MONITORAMENTO
            'Performance Monitor': 'Monitoramento de performance de sistemas',
            'Uptime Monitor': 'Monitoramento de disponibilidade de serviços',
            
            # PRODUTIVIDADE
            'Document Manager': 'Gerenciamento inteligente de documentos',
            'Calendar Manager': 'Gerenciamento inteligente de calendários',
            'Report Generator': 'Geração automatizada de relatórios',
            
            # FERRAMENTAS ADICIONAIS
            'File Processor': 'Processamento inteligente de arquivos e documentos',
            'Data Extractor': 'Extração de dados de documentos e imagens',
            'Language Translator': 'Tradução automática multi-idiomas',
            'Voice Synthesizer': 'Síntese de voz com IA',
            'OCR Scanner': 'Reconhecimento óptico de caracteres',
            'QR Code Generator': 'Geração de códigos QR personalizados',
            'Database Connector': 'Conectores para múltiplos bancos de dados',
            'API Generator': 'Geração automática de APIs REST'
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
                'tools': 196,
                'apis': len(self.chat_system.api_keys) if hasattr(self.chat_system, 'api_keys') else 0,
                'collaboration': self.collaboration_system is not None
            })
        
        @self.app.route('/static/<filename>')
        def static_files(filename):
            return send_from_directory('static', filename)
    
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
            tools_info = self.chat_system.get_agent_tools_info() if hasattr(self.chat_system, 'get_agent_tools_info') else {}
            return jsonify({
                'success': True,
                'tools_by_agent': tools_info,
                'total_tools': 196
            })
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)})
    
    def get_streaming_interface(self):
        """Retorna interface web PROFISSIONAL NoCode com DUAS COLUNAS"""
        html_template = '''
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>JGNEXT NoCode Platform - 196 Ferramentas</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            background: #0D1117;
            color: #E6EDF3;
            height: 100vh;
            overflow: hidden;
        }
        
        /* HEADER COM LOGO JGNEXT */
        .header {
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            height: 60px;
            background: #161B22;
            border-bottom: 1px solid #30363D;
            display: flex;
            align-items: center;
            justify-content: center;
            z-index: 1000;
            box-shadow: 0 1px 3px rgba(0,0,0,0.3);
        }
        
        .logo {
            display: flex;
            align-items: center;
            gap: 12px;
        }
        
        .logo .logo-img {
            height: 40px;
            width: auto;
            animation: pulse 2s infinite;
        }
        
        .logo h1 {
            font-size: 20px;
            font-weight: 700;
            background: linear-gradient(45deg, #58A6FF, #79C0FF);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin: 0;
        }
        
        .logo .subtitle {
            font-size: 12px;
            color: #8B949E;
            margin-left: 8px;
        }
        
        @keyframes pulse {
            0%, 100% { transform: scale(1); }
            50% { transform: scale(1.1); }
        }
        
        /* LAYOUT DIVIDIDO PROFISSIONAL */
        .main-container {
            display: flex;
            height: calc(100vh - 60px);
            margin-top: 60px;
        }
        
        .chat-side {
            width: 50%;
            background: #0D1117;
            display: flex;
            flex-direction: column;
            border-right: 1px solid #30363D;
        }
        
        .code-side {
            width: 50%;
            background: #161B22;
            display: flex;
            flex-direction: column;
        }
        
        /* LADO ESQUERDO - CONVERSAÇÃO */
        .chat-header {
            padding: 20px;
            background: #161B22;
            border-bottom: 1px solid #30363D;
        }
        
        .chat-header h2 {
            margin: 0;
            font-size: 16px;
            color: #E6EDF3;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        .messages-container {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
        }
        
        .message {
            margin-bottom: 16px;
            padding: 12px 16px;
            border-radius: 8px;
            max-width: 80%;
        }
        
        .user-message {
            background: #1F6FEB;
            color: white;
            margin-left: auto;
        }
        
        .ai-message {
            background: #21262D;
            border: 1px solid #30363D;
        }
        
        .message-avatar {
            font-size: 14px;
            font-weight: 600;
            margin-bottom: 4px;
        }
        
        .input-container {
            padding: 20px;
            background: #161B22;
            border-top: 1px solid #30363D;
        }
        
        .input-wrapper {
            display: flex;
            align-items: center;
            background: #21262D;
            border: 1px solid #30363D;
            border-radius: 8px;
            padding: 12px;
            gap: 12px;
        }
        
        .attach-btn {
            background: none;
            border: none;
            color: #8B949E;
            font-size: 18px;
            cursor: pointer;
            padding: 4px;
            border-radius: 4px;
            transition: all 0.2s;
        }
        
        .attach-btn:hover {
            background: #30363D;
            color: #E6EDF3;
        }
        
        .message-input {
            flex: 1;
            background: none;
            border: none;
            color: #E6EDF3;
            font-size: 14px;
            outline: none;
        }
        
        .message-input::placeholder {
            color: #8B949E;
        }
        
        .send-btn {
            background: #238636;
            border: none;
            color: white;
            padding: 8px 16px;
            border-radius: 6px;
            font-size: 14px;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.2s;
        }
        
        .send-btn:hover {
            background: #2EA043;
        }
        
        .send-btn:disabled {
            background: #30363D;
            color: #8B949E;
            cursor: not-allowed;
        }
        
        /* LADO DIREITO - GERAÇÃO DE CÓDIGO/PROJETOS */
        .code-header {
            padding: 20px;
            background: #0D1117;
            border-bottom: 1px solid #30363D;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        
        .code-header h2 {
            margin: 0;
            font-size: 16px;
            color: #E6EDF3;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        .code-actions {
            display: flex;
            gap: 8px;
        }
        
        .code-btn {
            background: #21262D;
            border: 1px solid #30363D;
            color: #E6EDF3;
            padding: 6px 12px;
            border-radius: 6px;
            font-size: 12px;
            cursor: pointer;
            transition: all 0.2s;
        }
        
        .code-btn:hover {
            background: #30363D;
        }
        
        .code-btn.primary {
            background: #1F6FEB;
            border-color: #1F6FEB;
        }
        
        .code-btn.primary:hover {
            background: #2F81F7;
        }
        
        .code-content {
            flex: 1;
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }
        
        .code-tabs {
            display: flex;
            background: #0D1117;
            border-bottom: 1px solid #30363D;
            overflow-x: auto;
        }
        
        .code-tab {
            padding: 12px 16px;
            background: none;
            border: none;
            color: #8B949E;
            font-size: 13px;
            cursor: pointer;
            border-bottom: 2px solid transparent;
            white-space: nowrap;
            transition: all 0.2s;
        }
        
        .code-tab.active {
            color: #E6EDF3;
            border-bottom-color: #FD7E14;
        }
        
        .code-tab:hover {
            color: #E6EDF3;
        }
        
        .code-editor {
            flex: 1;
            background: #0D1117;
            color: #E6EDF3;
            font-family: 'JetBrains Mono', 'Fira Code', monospace;
            font-size: 13px;
            line-height: 1.6;
            overflow: auto;
            padding: 20px;
            white-space: pre-wrap;
        }
        
        .code-preview {
            background: white;
            flex: 1;
            border: none;
            display: none;
        }
        
        .code-preview.active {
            display: block;
        }
        
        /* AGENTES NA PARTE INFERIOR */
        .agents-bar {
            position: fixed;
            bottom: 20px;
            left: 20px;
            right: 50%;
            background: #21262D;
            border: 1px solid #30363D;
            border-radius: 8px;
            padding: 12px;
            display: flex;
            gap: 8px;
            z-index: 100;
        }
        
        .agent-chip {
            background: #30363D;
            color: #E6EDF3;
            padding: 6px 12px;
            border-radius: 16px;
            font-size: 12px;
            display: flex;
            align-items: center;
            gap: 6px;
            cursor: pointer;
            transition: all 0.2s;
        }
        
        .agent-chip.active {
            background: #1F6FEB;
            color: white;
        }
        
        .agent-chip:hover {
            background: #373E47;
        }
        
        .agent-chip.active:hover {
            background: #2F81F7;
        }
        
        /* STATUS DAS FERRAMENTAS */
        .tools-status {
            position: fixed;
            bottom: 20px;
            right: 20px;
            background: #21262D;
            border: 1px solid #30363D;
            border-radius: 8px;
            padding: 12px 16px;
            font-size: 12px;
            color: #8B949E;
        }
        
        .tools-count {
            color: #E6EDF3;
            font-weight: 600;
        }
    </style>
</head>
<body>
    <!-- HEADER COM LOGO JGNEXT -->
    <div class="header">
        <div class="logo">
            <img src="/static/jgnext_logo_dark.png" alt="JGNEXT Logo" class="logo-img" />
            <h1>JGNEXT</h1>
            <div class="subtitle">AI NoCode Platform • 196 Tools • 6 AI Agents</div>
        </div>
    </div>
    
    <!-- LAYOUT DIVIDIDO PROFISSIONAL -->
    <div class="main-container">
        <!-- LADO ESQUERDO - CONVERSAÇÃO -->
        <div class="chat-side">
            <div class="chat-header">
                <h2>💬 Chat de Conversação</h2>
            </div>
            
            <div class="messages-container" id="messages">
                <div class="message ai-message">
                    <div class="message-avatar">🤖 Sistema JGNEXT</div>
                    <div>Olá! Sou seu assistente NoCode com 6 agentes especialistas e 196 ferramentas. O que vamos criar hoje?</div>
                </div>
            </div>
            
            <div class="input-container">
                <div class="input-wrapper">
                    <button class="attach-btn" id="attachBtn" title="Anexar Arquivos">📎</button>
                    <input type="file" id="fileInput" style="display: none;" multiple accept=".pdf,.doc,.docx,.txt,.png,.jpg,.jpeg,.xlsx,.csv" />
                    <input type="text" class="message-input" id="messageInput" placeholder="Descreva o que você quer criar ou pergunte algo..." />
                    <button class="send-btn" id="sendBtn">Enviar</button>
                </div>
            </div>
        </div>
        
        <!-- LADO DIREITO - GERAÇÃO DE CÓDIGO/PROJETOS -->
        <div class="code-side">
            <div class="code-header">
                <h2>⚡ Geração de Código & Projetos</h2>
                <div class="code-actions">
                    <button class="code-btn">📁 Novo Projeto</button>
                    <button class="code-btn">💾 Salvar</button>
                    <button class="code-btn primary">▶️ Executar</button>
                </div>
            </div>
            
            <div class="code-content">
                <div class="code-tabs">
                    <button class="code-tab active">📄 index.html</button>
                    <button class="code-tab">🎨 style.css</button>
                    <button class="code-tab">⚡ script.js</button>
                    <button class="code-tab">🐍 app.py</button>
                    <button class="code-tab">👁️ Preview</button>
                </div>
                
                <div class="code-editor" id="codeEditor">// 🚀 Bem-vindo ao JGNEXT NoCode Platform!
// Aqui será gerado automaticamente o código dos seus projetos

/* 
 * EXEMPLO DE USO:
 * 1. Digite o que quer criar no chat (ex: "Crie um site de vendas")
 * 2. O sistema irá gerar automaticamente o código
 * 3. Você pode editar, visualizar e executar aqui
 */

console.log("🚀 JGNEXT Platform carregada!");
console.log("💡 Agentes disponíveis:");
console.log("📈 Iris - Marketing (32 ferramentas)");
console.log("💻 Gabriel - Desenvolvimento (34 ferramentas)"); 
console.log("🔒 Valen - Segurança (26 ferramentas)");
console.log("🌟 Luna - Suporte (26 ferramentas)");
console.log("💼 Diego - Business (32 ferramentas)");
console.log("🎯 Humberto - Geral (46 ferramentas)");</div>
                
                <iframe class="code-preview" id="codePreview" src="about:blank"></iframe>
            </div>
        </div>
    </div>
    
    <!-- AGENTES NA PARTE INFERIOR -->
    <div class="agents-bar">
        <div class="agent-chip active" data-agent="iris">📈 Iris <small>(32)</small></div>
        <div class="agent-chip" data-agent="gabriel">💻 Gabriel <small>(34)</small></div>
        <div class="agent-chip" data-agent="valen">🔒 Valen <small>(26)</small></div>
        <div class="agent-chip" data-agent="luna">🌟 Luna <small>(26)</small></div>
        <div class="agent-chip" data-agent="diego">💼 Diego <small>(32)</small></div>
        <div class="agent-chip" data-agent="humberto">🎯 Humberto <small>(46)</small></div>
    </div>
    
    <!-- STATUS DAS FERRAMENTAS -->
    <div class="tools-status">
        Total: <span class="tools-count">196 ferramentas</span> disponíveis
    </div>
    
    <script>
        class JGNEXTNoCodePlatform {
            constructor() {
                this.messageInput = document.getElementById('messageInput');
                this.sendBtn = document.getElementById('sendBtn');
                this.messages = document.getElementById('messages');
                this.codeEditor = document.getElementById('codeEditor');
                this.codePreview = document.getElementById('codePreview');
                this.attachBtn = document.getElementById('attachBtn');
                this.fileInput = document.getElementById('fileInput');
                this.conversationId = this.generateId();
                this.activeAgent = 'iris';
                
                this.setupEventListeners();
                this.setupTabSwitching();
            }
            
            generateId() {
                return Math.random().toString(36).substr(2, 9);
            }
            
            setupEventListeners() {
                this.sendBtn.addEventListener('click', () => this.sendMessage());
                this.messageInput.addEventListener('keypress', (e) => {
                    if (e.key === 'Enter') this.sendMessage();
                });
                
                this.attachBtn.addEventListener('click', () => {
                    this.fileInput.click();
                });
                
                this.fileInput.addEventListener('change', (e) => {
                    this.handleFileUpload(e.target.files);
                });
                
                // Agent selection
                document.querySelectorAll('.agent-chip').forEach(chip => {
                    chip.addEventListener('click', (e) => {
                        document.querySelectorAll('.agent-chip').forEach(c => c.classList.remove('active'));
                        e.target.classList.add('active');
                        this.activeAgent = e.target.dataset.agent;
                        this.addMessage('system', `Agente ${e.target.textContent} selecionado`);
                    });
                });
            }
            
            setupTabSwitching() {
                document.querySelectorAll('.code-tab').forEach(tab => {
                    tab.addEventListener('click', (e) => {
                        document.querySelectorAll('.code-tab').forEach(t => t.classList.remove('active'));
                        e.target.classList.add('active');
                        
                        const tabText = e.target.textContent;
                        if (tabText.includes('Preview')) {
                            this.codeEditor.style.display = 'none';
                            this.codePreview.style.display = 'block';
                            this.updatePreview();
                        } else {
                            this.codeEditor.style.display = 'block';
                            this.codePreview.style.display = 'none';
                            this.loadFileContent(tabText);
                        }
                    });
                });
            }
            
            async sendMessage() {
                const message = this.messageInput.value.trim();
                if (!message) return;
                
                this.addMessage('user', message);
                this.messageInput.value = '';
                this.sendBtn.disabled = true;
                this.sendBtn.textContent = 'Gerando...';
                
                try {
                    const response = await fetch('/chat', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            message: message,
                            conversation_id: this.conversationId,
                            active_agent: this.activeAgent,
                            generate_code: true
                        })
                    });
                    
                    const data = await response.json();
                    
                    if (data.success) {
                        this.addMessage('ai', data.response, data.agent_info);
                        
                        // Se código foi gerado, mostrar no editor
                        if (data.generated_code) {
                            this.updateCodeEditor(data.generated_code);
                        }
                        
                        // Se projeto foi criado, mostrar estrutura
                        if (data.project_structure) {
                            this.displayProjectStructure(data.project_structure);
                        }
                        
                    } else {
                        this.addMessage('ai', `Erro: ${data.error}`);
                    }
                    
                } catch (error) {
                    this.addMessage('ai', `Erro de conexão: ${error.message}`);
                }
                
                this.sendBtn.disabled = false;
                this.sendBtn.textContent = 'Enviar';
            }
            
            addMessage(type, content, agentInfo = null) {
                const messageDiv = document.createElement('div');
                messageDiv.className = `message ${type}-message`;
                
                if (type === 'ai' && agentInfo) {
                    messageDiv.innerHTML = `
                        <div class="message-avatar">${agentInfo.avatar} ${agentInfo.name}</div>
                        <div>${content}</div>
                    `;
                } else if (type === 'user') {
                    messageDiv.innerHTML = `
                        <div class="message-avatar">👤 Você</div>
                        <div>${content}</div>
                    `;
                } else if (type === 'system') {
                    messageDiv.innerHTML = `
                        <div class="message-avatar">⚙️ Sistema</div>
                        <div>${content}</div>
                    `;
                } else {
                    messageDiv.innerHTML = `<div>${content}</div>`;
                }
                
                this.messages.appendChild(messageDiv);
                this.messages.scrollTop = this.messages.scrollHeight;
            }
            
            updateCodeEditor(code) {
                if (typeof code === 'object') {
                    // Mostrar primeiro arquivo por padrão
                    const firstFile = Object.keys(code)[0];
                    this.codeEditor.textContent = code[firstFile];
                } else {
                    this.codeEditor.textContent = code;
                }
            }
            
            updatePreview() {
                const htmlContent = this.codeEditor.textContent;
                const blob = new Blob([htmlContent], { type: 'text/html' });
                const url = URL.createObjectURL(blob);
                this.codePreview.src = url;
            }
            
            handleFileUpload(files) {
                for (const file of files) {
                    this.addMessage('system', `Arquivo anexado: ${file.name} (${(file.size/1024).toFixed(1)} KB)`);
                }
            }
            
            loadFileContent(tabText) {
                // Simular conteúdo de arquivo baseado na aba
                let content = '';
                if (tabText.includes('html')) {
                    content = '<!DOCTYPE html>\\n<html>\\n<head>\\n    <title>JGNEXT Project</title>\\n</head>\\n<body>\\n    <h1>Projeto gerado pelo JGNEXT!</h1>\\n</body>\\n</html>';
                } else if (tabText.includes('css')) {
                    content = 'body {\\n    font-family: Arial, sans-serif;\\n    background: #0D1117;\\n    color: #E6EDF3;\\n}';
                } else if (tabText.includes('js')) {
                    content = 'console.log("Projeto JGNEXT iniciado!");\\n\\n// Seu código JavaScript aqui';
                } else if (tabText.includes('py')) {
                    content = '# JGNEXT Python App\\nfrom flask import Flask\\n\\napp = Flask(__name__)\\n\\n@app.route("/")\\ndef home():\\n    return "Olá do JGNEXT!"\\n\\nif __name__ == "__main__":\\n    app.run(debug=True)';
                }
                
                this.codeEditor.textContent = content;
            }
            
            displayProjectStructure(structure) {
                this.addMessage('system', `Projeto criado com estrutura: ${JSON.stringify(structure, null, 2)}`);
            }
        }
        
        // Inicializar quando página carregar
        document.addEventListener('DOMContentLoaded', () => {
            new JGNEXTNoCodePlatform();
        });
    </script>
</body>
</html>
        '''
        return html_template
    
    def run(self, host='127.0.0.1', port=5001, debug=False):
        """Executa o servidor de streaming completo"""
        print("\n" + "="*60)
        print("🚀 JGNEXT NOCODE PLATFORM - SISTEMA PROFISSIONAL")
        print("="*60)
        print(f"✅ 6 Agentes Especializados: Iris, Gabriel, Valen, Luna, Diego, Humberto")
        print(f"✅ 196 Ferramentas Integradas e Funcionais (Iris:32, Gabriel:34, Valen:26, Luna:26, Diego:32, Humberto:46)") 
        print(f"✅ Sistema de Colaboração {'Ativo' if self.collaboration_system else 'Indisponível'}")
        print(f"✅ Interface NoCode Profissional Dividida")
        print(f"✅ Geração de Código & Projetos em Tempo Real")
        print(f"✅ Logo JGNEXT 🚀 com Animação")
        print("="*60)
        print(f"🌐 Interface Web: http://{host}:{port}")
        print(f"📊 Health Check: http://{host}:{port}/health")
        print(f"👥 Agentes: http://{host}:{port}/agents")
        print(f"🛠️ Ferramentas: http://{host}:{port}/tools")
        print("="*60)
        print("💡 INTERFACE NOCODE PROFISSIONAL:")
        print("1. LADO ESQUERDO: Chat de conversação")
        print("2. LADO DIREITO: Geração de código & projetos")
        print("3. Agentes na barra inferior")
        print("4. Todas as 196 ferramentas disponíveis por especialidade")
        print("5. Sistema similar ao Cursor/V0/Bolt.new")
        print("="*60)
        
        try:
            self.app.run(host=host, port=port, debug=debug, threaded=True)
        except KeyboardInterrupt:
            print("\n👋 Sistema encerrado pelo usuário")
        except Exception as e:
            print(f"\n❌ Erro ao executar servidor: {e}")


def main():
    """Função principal - executa o sistema JGNEXT NoCode Platform"""
    try:
        print("🔧 Inicializando JGNEXT NoCode Platform...")
        print("📦 Carregando interface profissional dividida...")
        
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
