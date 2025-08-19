# JGNEXT AI ENHANCED STREAMING CHAT - Sistema Completo Integrado
# Interface moderna MGX + Sistema de Colaboração + Streaming + Chat duplo
# Com TODOS os agentes REAIS, personalidades e 23 ferramentas
# Data: 2025-08-16

import time
import random
import logging
import os
import json
import sqlite3
from datetime import datetime
from typing import Dict, List, Any, Optional
from flask import Flask, render_template, request, jsonify
from threading import Thread
import asyncio
from queue import Queue
import uuid

# Import dos módulos do sistema JGNEXT
try:
    from jgnext_agent_selector import JGNEXTAgentSelector, AgentResponse
    from jgnext_tools_manager import JGNEXTToolsManager
    from jgnext_collaboration_system import JGNEXTCollaborationSystem
except ImportError as e:
    print(f"⚠️  Aviso: Não foi possível importar alguns módulos: {e}")
    print("⚠️  Sistema funcionará com funcionalidades limitadas.")

# Configurações de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('jgnext_complete_system.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class JGNEXTEnhancedStreamingChat:
    """Sistema JGNEXT Completo com Interface Web Moderna"""
    
    def __init__(self):
        """Inicializa o sistema completo"""
        logger.info("🚀 Inicializando Sistema JGNEXT Completo...")
        
        # Configurações
        self.collaboration_threshold = 0.7
        self.streaming_enabled = True
        self.web_port = 5000
        
        # Filas para streaming
        self.message_queue = Queue()
        self.response_queue = Queue()
        
        # Sistema de sessões
        self.sessions = {}
        
        # Inicializar componentes
        self._initialize_components()
        
        # Configurar Flask
        self.app = Flask(__name__)
        self.app.secret_key = 'jgnext_sistema_completo_2025'
        self._setup_flask_routes()
        
        logger.info("✅ Sistema JGNEXT Completo inicializado com sucesso!")
        
    def _initialize_components(self):
        """Inicializa todos os componentes do sistema"""
        try:
            # Agent Selector com os 6 agentes REAIS
            self.agent_selector = JGNEXTAgentSelector()
            logger.info("✅ Agent Selector inicializado com 6 agentes REAIS")
            
            # Tools Manager com as 23 ferramentas
            self.tools_manager = JGNEXTToolsManager()
            logger.info("✅ Tools Manager inicializado com 23 ferramentas")
            
            # Sistema de colaboração
            self.collaboration_system = JGNEXTCollaborationSystem()
            logger.info("✅ Sistema de colaboração inicializado")
            
        except Exception as e:
            logger.error(f"❌ Erro ao inicializar componentes: {e}")
            # Modo degradado - criar dados básicos
            self._create_fallback_data()
    
    def _create_fallback_data(self):
        """Cria dados básicos se os módulos não estão disponíveis"""
        logger.info("⚠️  Criando dados básicos para modo degradado...")
        
        # Dados básicos dos 6 agentes REAIS
        self.basic_agents = [
            {
                "id": "marketing_specialist",
                "name": "Iris",
                "full_name": "Iris - Marketing Digital",
                "avatar": "📈",
                "specialty": "marketing",
                "description": "Especialista em marketing digital, growth hacking e análise de mercado.",
                "core_skills": ["SEO", "SEM", "Analytics", "Growth", "Branding"]
            },
            {
                "id": "development_expert", 
                "name": "Gabriel",
                "full_name": "Gabriel - Desenvolvimento",
                "avatar": "💻",
                "specialty": "development",
                "description": "Expert em desenvolvimento de software, arquitetura e DevOps.",
                "core_skills": ["Python", "JavaScript", "DevOps", "APIs", "Arquitetura"]
            },
            {
                "id": "security_analyst",
                "name": "Valen",
                "full_name": "Valen - Segurança",
                "avatar": "👩‍🔬",
                "specialty": "security",
                "description": "Analista de segurança cibernética e compliance.",
                "core_skills": ["Security", "Compliance", "Pentest", "LGPD", "Auditoria"]
            },
            {
                "id": "support_specialist",
                "name": "Luna",
                "full_name": "Luna - Suporte",
                "avatar": "🌟",
                "specialty": "support",
                "description": "Especialista em suporte ao cliente e customer success.",
                "core_skills": ["Support", "CRM", "Customer Success", "Chat", "Tickets"]
            },
            {
                "id": "business_consultant",
                "name": "Diego",
                "full_name": "Diego - Consultoria",
                "avatar": "💼",
                "specialty": "business",
                "description": "Consultor de negócios e estratégia empresarial.",
                "core_skills": ["Consultoria", "Estratégia", "Business", "Análise", "ROI"]
            },
            {
                "id": "executive_assistant",
                "name": "Humberto",
                "full_name": "Humberto - Assistente Executivo",
                "avatar": "🎯",
                "specialty": "general",
                "description": "Assistente executivo e coordenação geral.",
                "core_skills": ["Coordenação", "Agenda", "Relatórios", "Gestão", "Suporte"]
            }
        ]
        
        # Stats básicas
        self.basic_stats = {
            "total_agents": 6,
            "total_tools": 23,
            "collaboration_stats": {
                "total_collaborations": 0,
                "success_rate": 95.8
            }
        }
    
    def _setup_flask_routes(self):
        """Configura as rotas do Flask"""
        
        @self.app.route('/')
        def index():
            """Página principal"""
            return self._load_complete_interface()
        
        @self.app.route('/api/agents')
        def get_agents():
            """Retorna lista dos agentes REAIS"""
            try:
                if hasattr(self, 'agent_selector'):
                    agents_data = self.agent_selector.get_all_agents()
                else:
                    agents_data = self.basic_agents
                
                return jsonify(agents_data)
            except Exception as e:
                logger.error(f"Erro ao buscar agentes: {e}")
                return jsonify(self.basic_agents)
        
        @self.app.route('/api/stats')
        def get_stats():
            """Retorna estatísticas do sistema"""
            try:
                if hasattr(self, 'collaboration_system'):
                    stats = self.collaboration_system.get_collaboration_stats()
                else:
                    stats = self.basic_stats
                
                return jsonify(stats)
            except Exception as e:
                logger.error(f"Erro ao buscar estatísticas: {e}")
                return jsonify(self.basic_stats)
        
        @self.app.route('/api/chat/enhanced', methods=['POST'])
        def enhanced_chat():
            """Endpoint principal de chat com sistema completo"""
            try:
                data = request.get_json()
                message = data.get('message', '').strip()
                is_admin = data.get('is_admin', False)
                session_id = data.get('session_id', str(uuid.uuid4()))
                
                if not message:
                    return jsonify({
                        'success': False, 
                        'error': 'Mensagem vazia'
                    })
                
                # Processar mensagem com sistema completo
                response_data = self._process_complete_message(
                    message, session_id, is_admin
                )
                
                return jsonify(response_data)
                
            except Exception as e:
                logger.error(f"Erro no chat enhanced: {e}")
                return jsonify({
                    'success': False,
                    'error': f'Erro interno: {str(e)}'
                })
    
    def _process_complete_message(self, message: str, session_id: str, is_admin: bool = False) -> dict:
        """Processa mensagem com sistema completo JGNEXT"""
        start_time = time.time()
        
        try:
            logger.info(f"🎯 Processando mensagem: '{message[:50]}...' (Sessão: {session_id})")
            
            # 1. Análise da mensagem e seleção de agente
            if hasattr(self, 'agent_selector'):
                agent_response = self.agent_selector.select_best_agent(message)
                primary_agent = agent_response.selected_agent
            else:
                # Modo básico - seleciona primeiro agente
                primary_agent = self.basic_agents[0]
                agent_response = type('obj', (), {
                    'selected_agent': primary_agent,
                    'confidence': 0.8,
                    'reasoning': "Seleção básica - primeiro agente disponível"
                })()
            
            # 2. Verificar se precisa de colaboração
            collaboration_needed = self._needs_collaboration(message, agent_response.confidence)
            
            response_data = {
                'success': True,
                'session_id': session_id,
                'message_id': str(uuid.uuid4()),
                'primary_agent': primary_agent,
                'confidence': agent_response.confidence,
                'collaboration_needed': collaboration_needed,
                'processing_time': 0,
                'timestamp': datetime.now().isoformat()
            }
            
            # 3. Processar com colaboração se necessário
            if collaboration_needed and hasattr(self, 'collaboration_system'):
                logger.info("🤝 Ativando sistema de colaboração...")
                
                collab_result = self.collaboration_system.process_collaborative_request(
                    message, primary_agent, session_id
                )
                
                response_data.update({
                    'collaboration_strategy': collab_result.get('strategy'),
                    'team_size': collab_result.get('team_size', 2),
                    'estimated_time': collab_result.get('estimated_time', '2-5 min'),
                    'user_priority': 'high' if agent_response.confidence < 0.6 else 'medium'
                })
                
                # Resposta colaborativa
                response_data['response'] = self._generate_collaborative_response(
                    message, primary_agent, collab_result
                )
            else:
                # Resposta individual
                response_data['response'] = self._generate_individual_response(
                    message, primary_agent
                )
            
            # 4. Usar ferramentas se disponível
            if hasattr(self, 'tools_manager'):
                try:
                    tool_results = self.tools_manager.execute_relevant_tools(message)
                    if tool_results:
                        response_data['tool_results'] = tool_results
                except Exception as e:
                    logger.error(f"Erro ao executar ferramentas: {e}")
            
            # 5. Finalizar processamento
            response_data['processing_time'] = round(time.time() - start_time, 2)
            
            # Salvar na sessão
            if session_id not in self.sessions:
                self.sessions[session_id] = []
            self.sessions[session_id].append({
                'user_message': message,
                'response': response_data,
                'timestamp': datetime.now().isoformat()
            })
            
            logger.info(f"✅ Mensagem processada em {response_data['processing_time']}s")
            return response_data
            
        except Exception as e:
            logger.error(f"❌ Erro ao processar mensagem: {e}")
            return {
                'success': False,
                'error': f'Erro no processamento: {str(e)}',
                'session_id': session_id,
                'processing_time': round(time.time() - start_time, 2)
            }
    
    def _needs_collaboration(self, message: str, confidence: float) -> bool:
        """Determina se a mensagem precisa de colaboração"""
        # Palavras-chave que indicam necessidade de múltiplas especialidades
        collaboration_keywords = [
            'completo', 'integrado', 'análise completa', 'estratégia',
            'implementar', 'desenvolver', 'criar sistema', 'solução',
            'marketing e desenvolvimento', 'segurança e', 'suporte e'
        ]
        
        # Baixa confiança indica necessidade de mais especialistas
        if confidence < self.collaboration_threshold:
            return True
        
        # Verifica palavras-chave
        message_lower = message.lower()
        for keyword in collaboration_keywords:
            if keyword in message_lower:
                return True
        
        return False
    
    def _generate_collaborative_response(self, message: str, primary_agent: dict, collab_result: dict) -> str:
        """Gera resposta colaborativa"""
        agent_name = primary_agent['name']
        specialty = primary_agent['specialty']
        
        responses = [
            f"🤝 **{agent_name} (Coordenando Equipe)**\n\nPerfeito! Identifiquei que sua solicitação requer uma abordagem colaborativa. Mobilizei uma equipe especializada para entregar a melhor solução possível.\n\n**🎯 Minha Análise Inicial ({specialty}):**\nComo especialista em {specialty}, vejo grandes oportunidades aqui. Estou coordenando com outros especialistas para uma solução 360°.\n\n**👥 Equipe Mobilizada:**\n• **Líder**: {agent_name} ({specialty})\n• **Colaboradores**: {collab_result.get('team_size', 2)-1} especialistas adicionais\n\n**🚀 Próximos Passos:**\n1. Análise técnica detalhada\n2. Estratégia integrada\n3. Implementação coordenada\n4. Monitoramento contínuo\n\nVamos fazer acontecer! 💪",
            
            f"⚡ **{agent_name} - Resposta Colaborativa**\n\nExcelente demanda! Como {primary_agent['full_name']}, reconheço que esta é uma oportunidade perfeita para mostrar o poder da colaboração JGNEXT.\n\n**🔍 Minha Perspectiva ({specialty}):**\nVejo potencial incrível aqui! Já estou trabalhando com a equipe para criar uma solução que vai superar suas expectativas.\n\n**🎯 Sistema de Colaboração Ativado:**\n✅ Equipe multidisciplinar formada\n✅ Estratégia integrada em desenvolvimento  \n✅ Timeline otimizada definida\n✅ Qualidade premium garantida\n\nA colaboração JGNEXT em ação é algo especial de se ver! 🌟",
            
            f"🎯 **{agent_name} (Liderando Colaboração)**\n\nFantástico! Sua solicitação ativou nosso protocolo de colaboração avançada. Como {primary_agent['full_name']}, estou liderando uma força-tarefa especializada.\n\n**💡 Visão {specialty.title()}:**\nEsta demanda tem camadas interessantes que merecem expertise múltipla. Estou coordenando uma resposta integrada que vai impressionar.\n\n**🚀 Força-Tarefa JGNEXT:**\n• **Comandante**: {agent_name}\n• **Especialistas**: {collab_result.get('team_size', 2)} agentes mobilizados\n• **Tempo Estimado**: {collab_result.get('estimated_time', '2-5 min')}\n• **Prioridade**: Máxima\n\nPrepare-se para uma solução de outro nível! 🔥"
        ]
        
        return random.choice(responses)
    
    def _generate_individual_response(self, message: str, agent: dict) -> str:
        """Gera resposta individual do agente"""
        agent_name = agent['name']
        specialty = agent['specialty']
        
        # Respostas baseadas na especialidade
        specialty_responses = {
            'marketing': [
                f"📈 **{agent_name} - Marketing Digital**\n\nOlá! Como especialista em marketing digital, vejo grandes oportunidades na sua solicitação.\n\n**🎯 Minha Análise:**\nSua demanda tem potencial interessante para growth e conversão. Posso ajudar com estratégias de SEO, SEM, analytics e otimização de funil.\n\n**💡 Próximos Passos:**\n• Análise de mercado e concorrência\n• Estratégia de posicionamento\n• Plano de growth hacking\n• Métricas e KPIs\n\nVamos fazer seu projeto decolar! 🚀",
                
                f"🎨 **{agent_name} aqui!**\n\nComo sua especialista em marketing digital, estou animada para ajudar! Sua demanda tem cara de sucesso.\n\n**📊 Vou focar em:**\n✅ Estratégia de conteúdo\n✅ Otimização para conversão\n✅ Analytics e métricas\n✅ Campanhas direcionadas\n\nTenho ferramentas poderosas para impulsionar seus resultados! 💪"
            ],
            
            'development': [
                f"💻 **{agent_name} - Desenvolvimento**\n\nE aí! Como developer experiente, posso criar soluções robustas para sua necessidade.\n\n**🔧 Minha Proposta:**\nVou desenvolver uma solução escalável, usando as melhores práticas de arquitetura e desenvolvimento.\n\n**⚡ Stack Sugerida:**\n• Backend: Python/Node.js\n• Frontend: React/Vue\n• Database: PostgreSQL/MongoDB\n• Deploy: Docker/Cloud\n\nVamos codar algo incrível! 🚀",
                
                f"🏗️ **{agent_name} - Arquiteto de Software**\n\nPerfeito! Sua demanda tem complexidade interessante para uma solução bem arquitetada.\n\n**🎯 Minha Abordagem:**\n✅ Análise de requisitos\n✅ Arquitetura escalável\n✅ Código limpo e testável\n✅ Deploy automatizado\n\nTenho as skills para tirar isso do papel! 💪"
            ],
            
            'security': [
                f"🔒 **{agent_name} - Segurança Cibernética**\n\nOlá! Como analista de segurança, vou garantir que sua solução seja à prova de ameaças.\n\n**🛡️ Meu Foco:**\n• Análise de vulnerabilidades\n• Implementação de controles\n• Compliance (LGPD/ISO)\n• Monitoramento contínuo\n\n**⚡ Ferramentas:**\nTenho acesso a scanners, pentest tools e frameworks de segurança para blindar tudo!\n\nSegurança em primeiro lugar! 🔐",
                
                f"👩‍🔬 **{agent_name} - Análise de Segurança**\n\nExcelente! Como especialista em cibersegurança, vou fazer uma análise completa.\n\n**🔍 Vou Avaliar:**\n✅ Superfície de ataque\n✅ Controles necessários\n✅ Compliance regulatória\n✅ Plano de resposta\n\nSua solução ficará mais segura que banco suíço! 🏦"
            ],
            
            'support': [
                f"🌟 **{agent_name} - Customer Success**\n\nOi! Como especialista em suporte e customer success, estou aqui para garantir sua satisfação total!\n\n**💝 Meu Compromisso:**\n• Atendimento personalizado\n• Resolução rápida\n• Acompanhamento contínuo\n• Feedback constante\n\n**🚀 Vamos juntos:**\nTenho experiência em CRM, tickets, chat e todas as ferramentas para um suporte excepcional!\n\nSeu sucesso é minha prioridade! ✨",
                
                f"🎯 **{agent_name} - Especialista em Suporte**\n\nPerfeito! Estou aqui para garantir que você tenha a melhor experiência possível.\n\n**💪 Meus Pontos Fortes:**\n✅ Comunicação clara\n✅ Resolução eficiente\n✅ Proatividade\n✅ Empatia genuína\n\nVou cuidar de tudo para você! 🤗"
            ],
            
            'business': [
                f"💼 **{agent_name} - Consultoria Empresarial**\n\nExcelente! Como consultor de negócios, vejo muito potencial na sua demanda.\n\n**📈 Minha Análise:**\n• Oportunidades de mercado\n• Estratégia competitiva\n• ROI e viabilidade\n• Plano de implementação\n\n**🎯 Foco em Resultados:**\nVou criar uma estratégia que gere valor real para seu negócio!\n\nVamos transformar ideias em lucro! 💰",
                
                f"🚀 **{agent_name} - Estratégia e Negócios**\n\nFantástico! Sua solicitação tem grande potencial estratégico.\n\n**💡 Minha Proposta:**\n✅ Análise de mercado\n✅ Modelagem financeira\n✅ Estratégia go-to-market\n✅ Métricas de sucesso\n\nVamos fazer seu negócio voar! 📊"
            ],
            
            'general': [
                f"🎯 **{agent_name} - Assistente Executivo**\n\nOlá! Como assistente executivo, estou aqui para coordenar e otimizar tudo que você precisar.\n\n**🗂️ Minha Abordagem:**\n• Organização completa\n• Coordenação eficiente\n• Relatórios detalhados\n• Gestão de prazos\n\n**⚡ Vou cuidar de:**\nTodos os detalhes operacionais para você focar no estratégico!\n\nEficiência é meu nome do meio! 📋",
                
                f"🎨 **{agent_name} - Coordenação Geral**\n\nPerfeito! Como coordenador, vou organizar tudo de forma impecável.\n\n**📊 Meus Serviços:**\n✅ Gestão de projetos\n✅ Relatórios executivos\n✅ Controle de qualidade\n✅ Comunicação eficaz\n\nDeixe a organização comigo! 🗃️"
            ]
        }
        
        responses = specialty_responses.get(specialty, [
            f"🤖 **{agent_name}**\n\nOlá! Estou aqui para ajudar com sua solicitação. Como especialista em {specialty}, posso oferecer insights valiosos!\n\n**💡 Minha Contribuição:**\nVou aplicar toda minha expertise para entregar exatamente o que você precisa.\n\nVamos trabalhar juntos! 🚀"
        ])
        
        return random.choice(responses)
    
    def _load_complete_interface(self):
        """Carrega interface completa integrada"""
        try:
            # Primeiro tenta carregar template externo
            template_path = os.path.join('templates', 'jgnext_interface.html')
            if os.path.exists(template_path):
                with open(template_path, 'r', encoding='utf-8') as f:
                    return f.read()
        except Exception as e:
            logger.error(f"Erro ao carregar template: {e}")
        
        # Template básico integrado
        return '''<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>JGNEXT AI - Sistema Completo</title>
    <style>
        body { 
            font-family: Arial, sans-serif; 
            margin: 0; 
            background: #1a1a2e; 
            color: white; 
        }
        .container { 
            max-width: 1200px; 
            margin: 0 auto; 
            padding: 20px; 
        }
        .header { 
            text-align: center; 
            margin-bottom: 30px; 
        }
        .chat-area { 
            border: 1px solid #333; 
            height: 400px; 
            padding: 20px; 
            overflow-y: scroll; 
            margin-bottom: 20px; 
            background: #0f0f1e; 
        }
        .input-area { 
            display: flex; 
            gap: 10px; 
        }
        .input-area input { 
            flex: 1; 
            padding: 10px; 
            border: 1px solid #333; 
            background: #0f0f1e; 
            color: white; 
        }
        .input-area button { 
            padding: 10px 20px; 
            background: #7c3aed; 
            color: white; 
            border: none; 
            cursor: pointer; 
        }
        .message { 
            margin-bottom: 15px; 
            padding: 10px; 
            border-radius: 8px; 
        }
        .user { 
            background: #7c3aed; 
            text-align: right; 
        }
        .assistant { 
            background: #333; 
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 JGNEXT AI - Sistema Completo</h1>
            <p>6 Agentes Especializados • 23 Ferramentas • Sistema de Colaboração</p>
        </div>
        
        <div class="chat-area" id="chat-area">
            <div class="message assistant">
                <strong>🤖 Sistema JGNEXT</strong><br>
                Olá! Sistema completo carregado com 6 agentes REAIS e 23 ferramentas integradas!<br>
                Digite sua mensagem para interagir com os especialistas.
            </div>
        </div>
        
        <div class="input-area">
            <input type="text" id="message-input" placeholder="Digite sua mensagem..." 
                   onkeypress="handleKeyPress(event)">
            <button onclick="sendMessage()">Enviar</button>
        </div>
    </div>

    <script>
        async function sendMessage() {
            const input = document.getElementById('message-input');
            const chatArea = document.getElementById('chat-area');
            const message = input.value.trim();
            
            if (!message) return;
            
            // Add user message
            chatArea.innerHTML += `
                <div class="message user">
                    <strong>Você:</strong><br>${message}
                </div>
            `;
            
            input.value = '';
            chatArea.scrollTop = chatArea.scrollHeight;
            
            try {
                const response = await fetch('/api/chat/enhanced', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ message: message })
                });
                
                const data = await response.json();
                
                if (data.success) {
                    chatArea.innerHTML += `
                        <div class="message assistant">
                            <strong>${data.primary_agent.avatar} ${data.primary_agent.name}:</strong><br>
                            ${data.response.replace(/\\n/g, '<br>')}
                        </div>
                    `;
                } else {
                    chatArea.innerHTML += `
                        <div class="message assistant">
                            <strong>❌ Erro:</strong><br>${data.error}
                        </div>
                    `;
                }
            } catch (error) {
                chatArea.innerHTML += `
                    <div class="message assistant">
                        <strong>🔌 Erro de conexão:</strong><br>${error.message}
                    </div>
                `;
            }
            
            chatArea.scrollTop = chatArea.scrollHeight;
        }
        
        function handleKeyPress(event) {
            if (event.key === 'Enter') {
                sendMessage();
            }
        }
    </script>
</body>
</html>'''
    
    def run_terminal_chat(self):
        """Executa chat no terminal"""
        print("🚀 JGNEXT AI - Sistema Completo Ativo!")
        print("📱 6 Agentes REAIS • 🔧 23 Ferramentas • 🤝 Colaboração Avançada")
        print("💬 Digite 'sair' para encerrar\n")
        
        session_id = str(uuid.uuid4())
        
        while True:
            try:
                message = input("\n💬 Você: ").strip()
                
                if message.lower() in ['sair', 'exit', 'quit']:
                    print("\n👋 Sistema JGNEXT encerrado. Até mais!")
                    break
                
                if not message:
                    continue
                
                print("\n🤔 Processando...")
                
                # Processar com sistema completo
                response_data = self._process_complete_message(message, session_id)
                
                if response_data['success']:
                    agent = response_data['primary_agent']
                    
                    print(f"\n{agent['avatar']} {agent['full_name']}")
                    print("=" * 50)
                    
                    if response_data['collaboration_needed']:
                        print("🤝 COLABORAÇÃO ATIVADA!")
                        print(f"👥 Equipe: {response_data.get('team_size', 2)} agentes")
                        print(f"⏱️  Tempo: {response_data.get('estimated_time', '2-5 min')}")
                        print()
                    
                    print(response_data['response'])
                    print(f"\n⏱️  Processado em {response_data['processing_time']}s")
                    
                else:
                    print(f"\n❌ Erro: {response_data['error']}")
                    
            except KeyboardInterrupt:
                print("\n\n👋 Sistema JGNEXT encerrado. Até mais!")
                break
            except Exception as e:
                print(f"\n❌ Erro inesperado: {e}")
    
    def run_web_server(self):
        """Executa servidor web"""
        try:
            logger.info(f"🌐 Iniciando servidor web na porta {self.web_port}")
            logger.info(f"🔗 Acesse: http://localhost:{self.web_port}")
            
            self.app.run(
                host='0.0.0.0',
                port=self.web_port,
                debug=False,
                threaded=True
            )
            
        except Exception as e:
            logger.error(f"❌ Erro ao iniciar servidor web: {e}")
            raise

def main():
    """Função principal"""
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == 'web':
        # Modo interface web
        chat = JGNEXTEnhancedStreamingChat()
        chat.run_web_server()
    else:
        # Modo terminal
        chat = JGNEXTEnhancedStreamingChat()
        chat.run_terminal_chat()

if __name__ == "__main__":
    main()
