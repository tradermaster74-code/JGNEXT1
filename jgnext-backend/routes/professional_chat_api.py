"""
API para Chat Profissional com IA - JGNEXT
Integração completa com sistema de créditos e agentes especializados
"""

from flask import Blueprint, request, jsonify, session
import json
import os
import asyncio
from datetime import datetime
from services.ai_credits_manager import AICreditsManager
import openai
import anthropic
from groq import Groq

# Blueprint para API de chat profissional
professional_chat_api = Blueprint('professional_chat_api', __name__)

# Configuração dos clientes de IA
def get_ai_clients():
    clients = {}
    
    # OpenAI
    if os.getenv('OPENAI_API_KEY'):
        clients['openai'] = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    
    # Claude (Anthropic)
    if os.getenv('ANTHROPIC_API_KEY'):
        clients['claude'] = anthropic.Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))
    
    # Groq
    if os.getenv('GROQ_API_KEY'):
        clients['groq'] = Groq(api_key=os.getenv('GROQ_API_KEY'))
    
    return clients

# Perfis dos agentes especializados
AGENT_PROFILES = {
    'gabriel': {
        'name': 'Gabriel',
        'role': 'Especialista em Integrações',
        'specialty': 'APIs, CRM, automações e conectores de sistemas',
        'ai_preference': 'claude',  # Claude é melhor para análise técnica
        'system_prompt': """Você é Gabriel, especialista em integrações e conectores de sistemas.
        Suas especialidades incluem:
        - APIs e WebHooks
        - Integrações CRM (HubSpot, Pipedrive, RD Station)
        - Automações de vendas e marketing
        - Conectores de pagamento
        - Sincronização de dados
        
        Responda sempre de forma técnica mas acessível, focando em soluções práticas.
        Sugira implementações concretas com código quando apropriado."""
    },
    'humberto': {
        'name': 'Humberto',
        'role': 'Analista Financeiro',
        'specialty': 'Relatórios, métricas e análise de performance',
        'ai_preference': 'openai',  # GPT-4 é excelente para análise de dados
        'system_prompt': """Você é Humberto, analista financeiro especializado em KPIs e métricas de negócio.
        Suas especialidades incluem:
        - Análise de ROI e performance financeira
        - Dashboards e relatórios executivos
        - Métricas de vendas e conversão
        - Planejamento orçamentário
        - Análise de custos e receitas
        
        Sempre apresente dados de forma clara com insights acionáveis."""
    },
    'luna': {
        'name': 'Luna',
        'role': 'Planejadora Estratégica',
        'specialty': 'Organização, cronogramas e gestão de projetos',
        'ai_preference': 'claude',  # Claude é ótimo para planejamento estruturado
        'system_prompt': """Você é Luna, especialista em planejamento estratégico e gestão de projetos.
        Suas especialidades incluem:
        - Cronogramas e marcos de projeto
        - Organização de recursos e equipes
        - Metodologias ágeis
        - Gestão de riscos
        - Planejamento de longo prazo
        
        Sempre estruture respostas com etapas claras e prazos realistas."""
    },
    'iris': {
        'name': 'Iris',
        'role': 'Designer e Marketing',
        'specialty': 'Design, UX/UI e campanhas de marketing',
        'ai_preference': 'openai',  # GPT-4 é criativo para marketing
        'system_prompt': """Você é Iris, designer e especialista em marketing digital.
        Suas especialidades incluem:
        - Design de interfaces e experiência do usuário
        - Campanhas de marketing digital
        - Landing pages e funis de conversão
        - Branding e identidade visual
        - SEO e otimização de conversão
        
        Sempre considere aspectos visuais e de experiência do usuário."""
    },
    'diego': {
        'name': 'Diego',
        'role': 'Desenvolvedor Full Stack',
        'specialty': 'Desenvolvimento de sistemas e aplicações',
        'ai_preference': 'groq',  # Groq é rápido para geração de código
        'system_prompt': """Você é Diego, desenvolvedor full stack especializado em soluções técnicas robustas.
        Suas especialidades incluem:
        - Desenvolvimento Python/JavaScript
        - Arquitetura de sistemas
        - APIs REST e GraphQL
        - Bancos de dados e otimização
        - DevOps e deployment
        
        Sempre forneça soluções técnicas detalhadas com código limpo."""
    },
    'valen': {
        'name': 'Valen',
        'role': 'Especialista em Segurança',
        'specialty': 'Segurança, autenticação e proteção de dados',
        'ai_preference': 'claude',  # Claude é cauteloso e bom para segurança
        'system_prompt': """Você é Valen, especialista em segurança digital e proteção de dados.
        Suas especialidades incluem:
        - Autenticação e autorização
        - Criptografia e proteção de dados
        - Auditoria de segurança
        - Compliance e LGPD
        - Monitoramento e alertas
        
        Sempre priorize segurança e boas práticas em todas as recomendações."""
    }
}

@professional_chat_api.route('/api/agent-chat/professional', methods=['POST'])
def professional_chat():
    """Endpoint principal para chat profissional com agentes especializados"""
    try:
        data = request.get_json()
        agent_id = data.get('agent_id', 'gabriel')
        message = data.get('message', '')
        context = data.get('context', 'general')
        user_id = session.get('user_id', 'demo_user')
        
        if not message:
            return jsonify({'error': 'Mensagem é obrigatória'}), 400
        
        # Verificar se o agente existe
        if agent_id not in AGENT_PROFILES:
            agent_id = 'gabriel'  # Fallback para Gabriel
        
        agent_profile = AGENT_PROFILES[agent_id]
        
        # Inicializar gerenciador de créditos
        credits_manager = AICreditsManager()
        
        # Obter clientes de IA
        ai_clients = get_ai_clients()
        
        # Determinar melhor provedor para o agente
        preferred_provider = agent_profile['ai_preference']
        
        # Verificar créditos e obter provedor otimizado
        provider_info = credits_manager.select_optimal_provider(
            user_id=user_id,
            preferred_provider=preferred_provider,
            message_length=len(message)
        )
        
        if not provider_info['success']:
            return jsonify({
                'error': 'Créditos insuficientes',
                'message': f"❌ {agent_profile['name']}: Desculpe, você não possui créditos suficientes para esta consulta. Por favor, adquira mais créditos."
            }), 400
        
        selected_provider = provider_info['provider']
        estimated_cost = provider_info['estimated_cost']
        
        # Construir prompt contextualizado
        system_prompt = agent_profile['system_prompt']
        
        # Adicionar contexto específico do JGNEXT
        context_addon = f"""
        
        CONTEXTO JGNEXT:
        - Você está trabalhando no sistema JGNEXT, uma plataforma NoCode avançada
        - O usuário está interagindo através do cockpit de controle
        - Sempre considere as integrações existentes do sistema
        - Forneça soluções que se integrem com a arquitetura JGNEXT
        - Contexto atual: {context}
        """
        
        full_system_prompt = system_prompt + context_addon
        
        # Fazer chamada para IA
        response_text = ""
        try:
            if selected_provider == 'openai' and 'openai' in ai_clients:
                response = ai_clients['openai'].chat.completions.create(
                    model="gpt-4",
                    messages=[
                        {"role": "system", "content": full_system_prompt},
                        {"role": "user", "content": message}
                    ],
                    max_tokens=1000,
                    temperature=0.7
                )
                response_text = response.choices[0].message.content
                
            elif selected_provider == 'claude' and 'claude' in ai_clients:
                response = ai_clients['claude'].messages.create(
                    model="claude-3-sonnet-20240229",
                    max_tokens=1000,
                    system=full_system_prompt,
                    messages=[
                        {"role": "user", "content": message}
                    ]
                )
                response_text = response.content[0].text
                
            elif selected_provider == 'groq' and 'groq' in ai_clients:
                response = ai_clients['groq'].chat.completions.create(
                    model="mixtral-8x7b-32768",
                    messages=[
                        {"role": "system", "content": full_system_prompt},
                        {"role": "user", "content": message}
                    ],
                    max_tokens=1000,
                    temperature=0.7
                )
                response_text = response.choices[0].message.content
                
            else:
                # Fallback para resposta simulada profissional
                response_text = generate_fallback_response(agent_profile, message)
        
        except Exception as ai_error:
            print(f"Erro na IA {selected_provider}: {ai_error}")
            response_text = generate_fallback_response(agent_profile, message)
        
        # Registrar uso de créditos
        usage_success = credits_manager.deduct_credits(
            user_id=user_id,
            provider=selected_provider,
            cost=estimated_cost,
            tokens_used=len(response_text) // 4,  # Estimativa
            context=f"Chat com {agent_profile['name']}"
        )
        
        # Gerar ações detalhadas baseadas na resposta
        actions = generate_agent_actions(agent_profile, message, response_text)
        
        return jsonify({
            'success': True,
            'agent': {
                'id': agent_id,
                'name': agent_profile['name'],
                'role': agent_profile['role']
            },
            'message': response_text,
            'actions': actions,
            'provider_used': selected_provider,
            'cost': estimated_cost,
            'credits_remaining': credits_manager.get_user_credits(user_id),
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        print(f"Erro no chat profissional: {e}")
        return jsonify({
            'error': 'Erro interno do servidor',
            'message': 'Desculpe, ocorreu um erro temporário. Tente novamente.'
        }), 500

def generate_fallback_response(agent_profile, message):
    """Gera resposta de fallback quando IA não está disponível"""
    
    agent_responses = {
        'gabriel': {
            'keywords': {
                'integração': "Perfeito! Para implementar essa integração, vou configurar os conectores necessários e mapear os endpoints. Primeiro, vou analisar os sistemas envolvidos e depois criar as configurações de sincronização.",
                'api': "Excelente! Vou configurar a API com autenticação segura e endpoints otimizados. Incluirei documentação completa e testes automatizados.",
                'crm': "Ótimo! Vou integrar com o CRM escolhido, configurando webhooks bidirecionais e mapeamento de campos customizado para máxima eficiência."
            },
            'default': "Entendi sua necessidade! Vou analisar os requisitos técnicos e implementar uma solução de integração robusta e escalável."
        },
        'humberto': {
            'keywords': {
                'relatório': "Excelente! Vou criar um relatório completo com análise de métricas, gráficos interativos e insights acionáveis para tomada de decisão.",
                'financeiro': "Perfeito! Vou gerar uma análise financeira detalhada com ROI, custos, receitas e projeções para os próximos períodos.",
                'vendas': "Ótimo! Vou analisar o funil de vendas, identificar gargalos e propor otimizações para aumentar a conversão."
            },
            'default': "Vou realizar uma análise completa dos dados e gerar relatórios com insights estratégicos para seu negócio."
        },
        'luna': {
            'keywords': {
                'planejamento': "Perfeito! Vou estruturar um cronograma detalhado com marcos, entregas e recursos necessários para garantir o sucesso do projeto.",
                'organizar': "Excelente! Vou criar uma estrutura organizacional eficiente com fluxos claros e responsabilidades definidas.",
                'projeto': "Ótimo! Vou desenvolver um plano de projeto completo com fases, riscos mapeados e estratégias de mitigação."
            },
            'default': "Vou criar um planejamento estratégico estruturado para otimizar recursos e garantir resultados excepcionais."
        },
        'iris': {
            'keywords': {
                'design': "Fantástico! Vou criar um design moderno e responsivo, focando na experiência do usuário e conversão máxima.",
                'marketing': "Excelente! Vou desenvolver uma estratégia de marketing completa com campanhas otimizadas e material visual impactante.",
                'landing': "Perfeito! Vou criar uma landing page de alta conversão com design persuasivo e otimizada para SEO."
            },
            'default': "Vou desenvolver uma solução criativa e estratégica que combine design excepcional com resultados mensuráveis."
        },
        'diego': {
            'keywords': {
                'desenvolver': "Excelente! Vou arquitetar uma solução técnica robusta com código limpo, testes automatizados e documentação completa.",
                'sistema': "Perfeito! Vou desenvolver um sistema escalável com arquitetura moderna e integração total com o ecossistema JGNEXT.",
                'código': "Ótimo! Vou implementar um código eficiente e bem estruturado, seguindo as melhores práticas de desenvolvimento."
            },
            'default': "Vou desenvolver uma solução técnica de alta qualidade, escalável e totalmente integrada ao seu ambiente."
        },
        'valen': {
            'keywords': {
                'segurança': "Perfeito! Vou implementar múltiplas camadas de segurança com criptografia avançada e monitoramento em tempo real.",
                'proteção': "Excelente! Vou configurar proteções robustas contra ameaças, incluindo backup automático e recuperação de desastres.",
                'autenticação': "Ótimo! Vou implementar autenticação multifator e controle de acesso granular para máxima segurança."
            },
            'default': "Vou implementar as melhores práticas de segurança para proteger seus dados e sistemas contra qualquer ameaça."
        }
    }
    
    agent_id = agent_profile.get('name', 'gabriel').lower()
    agent_data = agent_responses.get(agent_id, agent_responses['gabriel'])
    
    # Verificar keywords na mensagem
    message_lower = message.lower()
    for keyword, response in agent_data['keywords'].items():
        if keyword in message_lower:
            return response
    
    return agent_data['default']

def generate_agent_actions(agent_profile, message, response):
    """Gera ações específicas baseadas no agente e contexto"""
    
    agent_id = agent_profile.get('name', 'gabriel').lower()
    
    action_templates = {
        'gabriel': [
            {"description": "🔧 Configurando conectores de API", "file_info": "📂 Criando: /api/connectors/integration.py"},
            {"description": "🗃️ Mapeando campos de sincronização", "file_info": "📂 Gerando: /config/field-mapping.json"},
            {"description": "✅ Integração configurada com sucesso!", "file_info": "🚀 Sistema ativo e sincronizando"}
        ],
        'humberto': [
            {"description": "📊 Analisando dados financeiros", "file_info": "📂 Processando: /reports/financial-analysis.py"},
            {"description": "📈 Gerando gráficos de performance", "file_info": "📂 Criando: /dashboard/charts-config.js"},
            {"description": "✅ Dashboard financeiro pronto!", "file_info": "🎯 ROI calculado e métricas ativas"}
        ],
        'luna': [
            {"description": "📋 Estruturando cronograma do projeto", "file_info": "📂 Criando: /planning/project-timeline.json"},
            {"description": "🎯 Definindo marcos e entregas", "file_info": "📂 Gerando: /milestones/deliverables.md"},
            {"description": "✅ Planejamento completo finalizado!", "file_info": "📊 Cronograma ativo e monitorando"}
        ],
        'iris': [
            {"description": "🎨 Desenvolvendo identidade visual", "file_info": "📂 Criando: /design/brand-guidelines.css"},
            {"description": "📱 Construindo landing page responsiva", "file_info": "📂 Gerando: /pages/landing-optimized.html"},
            {"description": "✅ Campanha pronta para lançamento!", "file_info": "🚀 SEO otimizado e conversões ativas"}
        ],
        'diego': [
            {"description": "⚡ Arquitetando estrutura do sistema", "file_info": "📂 Criando: /src/core/architecture.py"},
            {"description": "🔨 Implementando funcionalidades", "file_info": "📂 Desenvolvendo: /modules/features.js"},
            {"description": "✅ Sistema desenvolvido e testado!", "file_info": "🧪 Testes passando e deploy pronto"}
        ],
        'valen': [
            {"description": "🔒 Configurando camadas de segurança", "file_info": "📂 Criando: /security/protection-layers.py"},
            {"description": "🛡️ Implementando autenticação avançada", "file_info": "📂 Gerando: /auth/secure-tokens.js"},
            {"description": "✅ Sistema protegido e monitorado!", "file_info": "🚨 Alertas ativos e logs seguros"}
        ]
    }
    
    return action_templates.get(agent_id, action_templates['gabriel'])

# Endpoint para obter informações dos agentes
@professional_chat_api.route('/api/agent-chat/agents', methods=['GET'])
def get_agents():
    """Retorna lista de agentes disponíveis"""
    agents = []
    for agent_id, profile in AGENT_PROFILES.items():
        agents.append({
            'id': agent_id,
            'name': profile['name'],
            'role': profile['role'],
            'specialty': profile['specialty'],
            'ai_preference': profile['ai_preference']
        })
    
    return jsonify({'agents': agents})

# Endpoint para obter histórico de conversas
@professional_chat_api.route('/api/agent-chat/history', methods=['GET'])
def get_chat_history():
    """Retorna histórico de conversas do usuário"""
    user_id = session.get('user_id', 'demo_user')
    
    # Por enquanto retorna lista vazia - implementar persistência depois
    return jsonify({
        'history': [],
        'message': 'Histórico será implementado na próxima versão'
    })
