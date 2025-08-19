"""
API de Desenvolvimento Natural - Conversational AI
Interface de linguagem natural como MGX.dev para criar aplicações
"""
from flask import Blueprint, request, jsonify, session
from services.agent_orchestrator import AgentOrchestrator
from models.credit_system import CreditManager
from models.agent import AIAgent
from models.agent_orchestrator import WorkflowTask
import openai
import json
import re
from datetime import datetime

natural_dev_bp = Blueprint('natural_dev', __name__, url_prefix='/api/dev')
orchestrator = AgentOrchestrator()

class NaturalLanguageProcessor:
    """Processa comandos em linguagem natural para desenvolvimento"""
    
    # Padrões de intenção
    INTENT_PATTERNS = {
        'create_website': [
            r'cri[ae] (?:um |uma )?(?:site|website|página)',
            r'quero (?:um |uma )?(?:site|website|página)',
            r'fazer (?:um |uma )?(?:site|website|página)',
            r'desenvolv\w+ (?:um |uma )?(?:site|website|página)'
        ],
        'create_ecommerce': [
            r'cri[ae] (?:um |uma )?(?:loja|e-commerce|ecommerce)',
            r'quero (?:um |uma )?(?:loja|e-commerce|ecommerce)',
            r'fazer (?:um |uma )?(?:loja|e-commerce|ecommerce)',
            r'vend\w+ online'
        ],
        'create_dashboard': [
            r'cri[ae] (?:um |uma )?(?:dashboard|painel)',
            r'quero (?:um |uma )?(?:dashboard|painel|relatório)',
            r'fazer (?:um |uma )?(?:dashboard|painel)',
            r'analis\w+ dados'
        ],
        'create_app': [
            r'cri[ae] (?:um |uma )?(?:app|aplicação|aplicativo)',
            r'quero (?:um |uma )?(?:app|aplicação|aplicativo)',
            r'desenvolv\w+ (?:um |uma )?(?:app|aplicação)'
        ],
        'create_game': [
            r'cri[ae] (?:um |uma )?jogo',
            r'quero (?:um |uma )?jogo',
            r'fazer (?:um |uma )?jogo'
        ]
    }
    
    @classmethod
    def detect_intent(cls, text: str) -> str:
        """Detecta intenção do usuário"""
        text_lower = text.lower()
        
        for intent, patterns in cls.INTENT_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    return intent.replace('create_', '')
                    
        return 'website'  # default
    
    @classmethod
    def extract_requirements(cls, text: str) -> dict:
        """Extrai requisitos do texto"""
        requirements = {
            'description': text,
            'features': [],
            'style': 'modern',
            'colors': [],
            'target_audience': 'geral'
        }
        
        text_lower = text.lower()
        
        # Detecta features específicas
        feature_patterns = {
            'payment': [r'pagamento', r'pagar', r'compra', r'venda'],
            'login': [r'login', r'cadastro', r'usuário', r'conta'],
            'admin': [r'admin', r'gerenciar', r'painel admin'],
            'blog': [r'blog', r'artigo', r'post'],
            'contact': [r'contato', r'formulário'],
            'gallery': [r'galeria', r'foto', r'imagem'],
            'newsletter': [r'newsletter', r'inscrição'],
            'search': [r'busca', r'pesquisa', r'filtro']
        }
        
        for feature, patterns in feature_patterns.items():
            if any(re.search(pattern, text_lower) for pattern in patterns):
                requirements['features'].append(feature)
        
        # Detecta cores
        color_patterns = {
            'azul': [r'azul'],
            'verde': [r'verde'],
            'vermelho': [r'vermelho'],
            'preto': [r'preto', r'escuro'],
            'branco': [r'branco', r'claro']
        }
        
        for color, patterns in color_patterns.items():
            if any(re.search(pattern, text_lower) for pattern in patterns):
                requirements['colors'].append(color)
        
        # Detecta estilo
        if any(word in text_lower for word in ['moderno', 'minimalista', 'clean']):
            requirements['style'] = 'modern'
        elif any(word in text_lower for word in ['clássico', 'tradicional']):
            requirements['style'] = 'classic'
        elif any(word in text_lower for word in ['criativo', 'artístico']):
            requirements['style'] = 'creative'
            
        return requirements

@natural_dev_bp.route('/chat', methods=['POST'])
def chat_development():
    """
    Endpoint principal para desenvolvimento conversacional
    Exemplo: "Crie um e-commerce de roupas com pagamento integrado"
    """
    try:
        data = request.json
        user_message = data.get('message', '')
        user_id = data.get('user_id', 1)  # TODO: Pegar do JWT
        session_id = data.get('session_id', 'default')
        
        if not user_message:
            return jsonify({'error': 'Mensagem é obrigatória'}), 400
        
        # Verifica créditos
        can_execute, reason = CreditManager.can_execute_operation(user_id, 'ai_communication')
        if not can_execute:
            return jsonify({
                'error': 'Créditos insuficientes',
                'reason': reason,
                'suggestion': 'Considere fazer upgrade do seu plano'
            }), 402
        
        # Processa linguagem natural
        nlp = NaturalLanguageProcessor()
        intent = nlp.detect_intent(user_message)
        requirements = nlp.extract_requirements(user_message)
        
        # Determina se é para criar projeto ou responder pergunta
        if intent in ['website', 'ecommerce', 'dashboard', 'app', 'game']:
            return _create_project_from_chat(user_id, intent, requirements, user_message)
        else:
            return _answer_question(user_id, user_message, session_id)
            
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

def _create_project_from_chat(user_id: int, project_type: str, requirements: dict, user_message: str):
    """Cria projeto baseado na conversa"""
    try:
        # Deduz créditos
        operation_map = {
            'website': 'create_website',
            'ecommerce': 'create_ecommerce', 
            'dashboard': 'create_dashboard',
            'app': 'create_website',  # Usar custo base
            'game': 'create_website'
        }
        
        operation = operation_map.get(project_type, 'create_website')
        complexity = 'complex' if project_type == 'ecommerce' else 'medium'
        
        success = CreditManager.deduct_credits(
            user_id, operation, complexity, 
            f"Criação de {project_type} via chat"
        )
        
        if not success:
            return jsonify({'error': 'Falha ao debitar créditos'}), 402
        
        # Cria projeto
        project_id = orchestrator.create_project_workflow(project_type, requirements)
        
        # Resposta personalizada
        responses = {
            'website': "Perfeito! Vou criar um website incrível para você. Os nossos agentes especializados já estão trabalhando:",
            'ecommerce': "Excelente! Vou desenvolver uma loja online completa. Nossa equipe já começou:",
            'dashboard': "Ótimo! Vou criar um dashboard poderoso para análise de dados. Os agentes estão em ação:",
            'app': "Fantástico! Vou desenvolver uma aplicação robusta. A equipe já está trabalhando:",
            'game': "Que legal! Vou criar um jogo divertido. Os desenvolvedores já começaram:"
        }
        
        team_status = [
            "🎯 Emma (Gerente de Produto) - Analisando seus requisitos",
            "🏗️ Bob (Arquiteto) - Planejando a estrutura",
            "💻 Alex (Desenvolvedor) - Preparando o ambiente",
            "📊 David (Analista) - Configurando dados" if project_type in ['dashboard', 'ecommerce'] else None
        ]
        
        team_status = [status for status in team_status if status]
        
        return jsonify({
            'success': True,
            'project_id': project_id,
            'message': responses.get(project_type, responses['website']),
            'team_status': team_status,
            'estimated_time': _get_estimated_time(project_type),
            'next_update': "Você receberá atualizações em tempo real conforme o progresso."
        })
        
    except Exception as e:
        return jsonify({'error': f'Erro ao criar projeto: {str(e)}'}), 500

def _answer_question(user_id: int, question: str, session_id: str):
    """Responde perguntas usando IA"""
    try:
        # Deduz créditos para comunicação IA
        success = CreditManager.deduct_credits(
            user_id, 'ai_communication', 'simple',
            "Pergunta via chat"
        )
        
        if not success:
            return jsonify({'error': 'Créditos insuficientes para pergunta'}), 402
        
        # Contexto do sistema
        system_context = """
        Você é Mike, o líder da equipe de IA do JGNEXT. Você coordena uma equipe de agentes especializados:
        - Emma: Gerente de Produto (requisitos e pesquisa)
        - Bob: Arquiteto de Sistema (design e arquitetura)  
        - Alex: Engenheiro de Software (desenvolvimento e deploy)
        - David: Analista de Dados (dados e ML)
        
        Você pode criar websites, e-commerce, dashboards, aplicações e jogos através de comandos simples.
        Seja útil, direto e mencione como a equipe pode ajudar.
        """
        
        # Chama OpenAI
        response = openai.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_context},
                {"role": "user", "content": question}
            ],
            max_tokens=500
        )
        
        ai_response = response.choices[0].message.content
        
        return jsonify({
            'success': True,
            'message': ai_response,
            'type': 'conversation',
            'suggestions': [
                "Crie um website para minha empresa",
                "Desenvolva um e-commerce de roupas",
                "Faça um dashboard de vendas",
                "Como funciona a equipe de agentes?"
            ]
        })
        
    except Exception as e:
        return jsonify({'error': f'Erro ao processar pergunta: {str(e)}'}), 500

def _get_estimated_time(project_type: str) -> str:
    """Retorna tempo estimado por tipo de projeto"""
    times = {
        'website': '2-4 horas',
        'ecommerce': '4-8 horas', 
        'dashboard': '3-6 horas',
        'app': '6-12 horas',
        'game': '4-8 horas'
    }
    return times.get(project_type, '2-4 horas')

@natural_dev_bp.route('/projects/<project_id>/stream', methods=['GET'])
def stream_project_progress(project_id):
    """Stream de progresso do projeto em tempo real"""
    try:
        status = orchestrator.get_project_status(project_id)
        
        if 'error' in status:
            return jsonify(status), 404
        
        # Adiciona informações de streaming
        streaming_info = {
            'last_update': datetime.utcnow().isoformat(),
            'active_agents': [],
            'current_phase': 'iniciando'
        }
        
        # Identifica agentes ativos
        for task in status.get('tasks', []):
            if task['status'] == 'in_progress' and task['assigned_agent_id']:
                agent = AIAgent.query.get(task['assigned_agent_id'])
                if agent:
                    streaming_info['active_agents'].append({
                        'name': agent.name,
                        'task': task['description']
                    })
        
        # Determina fase atual
        completed = status.get('completed_tasks', 0)
        total = status.get('total_tasks', 1)
        
        if completed == 0:
            streaming_info['current_phase'] = 'Iniciando projeto'
        elif completed < total * 0.3:
            streaming_info['current_phase'] = 'Análise e planejamento'
        elif completed < total * 0.7:
            streaming_info['current_phase'] = 'Desenvolvimento'
        elif completed < total:
            streaming_info['current_phase'] = 'Testes e finalização'
        else:
            streaming_info['current_phase'] = 'Concluído'
        
        status.update(streaming_info)
        
        return jsonify(status)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@natural_dev_bp.route('/capabilities', methods=['GET'])
def get_capabilities():
    """Retorna capacidades da plataforma (como MGX.dev)"""
    return jsonify({
        'team_members': [
            {
                'name': 'Mike',
                'role': 'Líder da Equipe',
                'avatar': '👨‍💼',
                'specialties': ['Coordenação', 'Planejamento', 'Distribuição de tarefas'],
                'tools': ['Plan', 'Search', 'Communication']
            },
            {
                'name': 'Emma', 
                'role': 'Gerente de Produto',
                'avatar': '👩‍💼',
                'specialties': ['Análise de requisitos', 'Pesquisa de mercado', 'PRD'],
                'tools': ['Editor', 'Search', 'Research']
            },
            {
                'name': 'Bob',
                'role': 'Arquiteto de Sistema', 
                'avatar': '👨‍🔧',
                'specialties': ['Arquitetura', 'Design de sistema', 'Especificações'],
                'tools': ['Editor', 'Diagram', 'Documentation']
            },
            {
                'name': 'Alex',
                'role': 'Engenheiro de Software',
                'avatar': '👨‍💻', 
                'specialties': ['Desenvolvimento', 'Coding', 'Deploy'],
                'tools': ['Editor', 'Terminal', 'Deployer', 'Browser', 'Supabase']
            },
            {
                'name': 'David',
                'role': 'Analista de Dados',
                'avatar': '👨‍🔬',
                'specialties': ['Análise de dados', 'ML', 'Visualização'],
                'tools': ['Notebook', 'Terminal', 'Scraping', 'Browser']
            }
        ],
        'project_types': [
            {
                'type': 'website',
                'name': 'Website/Landing Page',
                'description': 'Sites corporativos, portfólios, blogs',
                'examples': ['Site institucional', 'Portfólio pessoal', 'Blog', 'Landing page']
            },
            {
                'type': 'ecommerce', 
                'name': 'E-commerce',
                'description': 'Lojas online completas',
                'examples': ['Loja de roupas', 'Marketplace', 'Site de vendas', 'Catálogo online']
            },
            {
                'type': 'dashboard',
                'name': 'Dashboard/Analytics', 
                'description': 'Painéis de dados e visualizações',
                'examples': ['Dashboard de vendas', 'Relatórios gerenciais', 'Analytics', 'KPIs']
            },
            {
                'type': 'app',
                'name': 'Aplicação Web',
                'description': 'Aplicações web complexas', 
                'examples': ['Sistema de gestão', 'CRM', 'ERP', 'Plataforma SaaS']
            },
            {
                'type': 'game',
                'name': 'Jogo Web',
                'description': 'Jogos interativos',
                'examples': ['Jogo de puzzle', 'Quiz', 'Jogo arcade', 'Simulador']
            }
        ],
        'features': [
            'Desenvolvimento conversacional em linguagem natural',
            'Equipe de IA multi-agente 24/7',
            'Deploy automático',
            'Código limpo e documentado',
            'Suporte a múltiplas linguagens',
            'Integração com APIs externas',
            'Responsive design',
            'Otimização SEO'
        ]
    })

@natural_dev_bp.route('/examples', methods=['GET'])
def get_examples():
    """Retorna exemplos de comandos (como MGX.dev)"""
    return jsonify({
        'examples': [
            {
                'category': 'Websites',
                'commands': [
                    "Crie um site para minha empresa de consultoria",
                    "Quero um portfólio para designer gráfico",
                    "Faça um blog sobre tecnologia",
                    "Desenvolva uma landing page para curso online"
                ]
            },
            {
                'category': 'E-commerce',
                'commands': [
                    "Crie uma loja de roupas com pagamento",
                    "Quero vender produtos artesanais online",
                    "Faça um marketplace de eletrônicos", 
                    "Desenvolva uma loja virtual de livros"
                ]
            },
            {
                'category': 'Dashboards',
                'commands': [
                    "Crie um dashboard de vendas",
                    "Quero analisar dados de marketing",
                    "Faça relatórios gerenciais interativos",
                    "Desenvolva um painel de KPIs"
                ]
            },
            {
                'category': 'Aplicações',
                'commands': [
                    "Crie um sistema de gestão de clientes",
                    "Quero uma plataforma de cursos online",
                    "Faça um sistema de reservas",
                    "Desenvolva uma rede social simples"
                ]
            },
            {
                'category': 'Jogos',
                'commands': [
                    "Crie um jogo de puzzle",
                    "Quero um quiz interativo",
                    "Faça um jogo de memória",
                    "Desenvolva um simulador simples"
                ]
            }
        ]
    })
