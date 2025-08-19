from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import json
from datetime import datetime
import random

app = Flask(__name__)
CORS(app)

# Configuração simples
app.config['SECRET_KEY'] = 'jgnext-test-key'

# Agentes disponíveis
AGENTS = {
    'gabriel': {
        'name': 'Gabriel Silva',
        'role': 'Integrador de Sistemas',
        'emoji': '🔧',
        'specialties': ['Integrações', 'APIs', 'CRM', 'ERP', 'Webhooks']
    },
    'humberto': {
        'name': 'Humberto Silva',
        'role': 'Analista Financeiro', 
        'emoji': '💰',
        'specialties': ['ROI', 'Custos', 'Orçamento', 'Investimento']
    },
    'luna': {
        'name': 'Luna Salles',
        'role': 'Planejadora Estratégica',
        'emoji': '📋',
        'specialties': ['Roadmap', 'Planejamento', 'Estratégia']
    },
    'iris': {
        'name': 'Iris Mendel',
        'role': 'Especialista em Marketing',
        'emoji': '🚀',
        'specialties': ['Marketing Digital', 'Vendas', 'Campanhas']
    },
    'diego': {
        'name': 'Diego Martins',
        'role': 'Desenvolvedor Executor',
        'emoji': '💻',
        'specialties': ['Desenvolvimento', 'Código', 'Implementação']
    },
    'valen': {
        'name': 'Valen Torres',
        'role': 'Especialista em Segurança',
        'emoji': '🛡️',
        'specialties': ['Segurança', 'Proteção', 'Backup']
    }
}

# Rota principal - Cockpit
@app.route('/')
def cockpit():
    return send_from_directory('.', 'cockpit_dashboard_v3.html')

# Servir arquivos estáticos
@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('.', filename)

# API do Chat Profissional
@app.route('/api/chat', methods=['POST'])
def chat_api():
    try:
        data = request.get_json()
        message = data.get('message', '')
        agent_id = data.get('agent', 'gabriel')
        conversation_id = data.get('conversation_id', 'default')
        
        # Determinar agente se auto
        if agent_id == 'auto':
            agent_id = determine_agent(message)
        
        agent = AGENTS.get(agent_id, AGENTS['gabriel'])
        
        # Gerar resposta inteligente
        response = generate_agent_response(message, agent, agent_id)
        
        return jsonify({
            'success': True,
            'response': response,
            'agent': agent,
            'agent_id': agent_id,
            'timestamp': datetime.now().isoformat(),
            'conversation_id': conversation_id
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'response': 'Desculpe, ocorreu um erro. Tente novamente.'
        }), 500

def determine_agent(message):
    message_lower = message.lower()
    
    if any(word in message_lower for word in ['integra', 'conecta', 'api', 'webhook', 'crm', 'erp', 'sistema']):
        return 'gabriel'
    if any(word in message_lower for word in ['custo', 'roi', 'lucro', 'financeiro', 'preço', 'orçamento']):
        return 'humberto'
    if any(word in message_lower for word in ['plano', 'roadmap', 'estratégia', 'cronograma', 'projeto']):
        return 'luna'
    if any(word in message_lower for word in ['marketing', 'vendas', 'campanha', 'cliente', 'lead']):
        return 'iris'
    if any(word in message_lower for word in ['código', 'desenvolv', 'implementa', 'programa', 'bug']):
        return 'diego'
    if any(word in message_lower for word in ['segurança', 'proteção', 'backup', 'firewall']):
        return 'valen'
    
    return 'gabriel'

def generate_agent_response(message, agent, agent_id):
    responses = {
        'gabriel': [
            'Posso configurar APIs, webhooks e conectores para integrar seus sistemas de forma eficiente.',
            'Vou analisar a melhor forma de conectar esses sistemas. Que dados precisam ser sincronizados?',
            'Excelente! Posso criar uma integração robusta que automatize todo esse fluxo.',
            'Entendi sua solicitação. Vou verificar as opções de integração disponíveis.'
        ],
        'humberto': [
            'Vou calcular o ROI dessa implementação com base nos dados disponíveis.',
            'Posso fazer uma análise de viabilidade financeira detalhada para esse projeto.',
            'Excelente! Vou avaliar os custos vs benefícios e sugerir a melhor abordagem.',
            'Entendi. Vou avaliar o impacto financeiro dessa solicitação.'
        ],
        'luna': [
            'Vou criar um roadmap estratégico detalhado para essa implementação.',
            'Posso desenvolver um cronograma com marcos importantes e entregas.',
            'Excelente! Vou estruturar um plano de ação com etapas bem definidas.',
            'Entendi. Vou estruturar um plano de ação eficiente.'
        ],
        'iris': [
            'Vou criar uma estratégia de marketing focada em conversão e crescimento.',
            'Posso desenvolver campanhas que maximizem o ROI e o engajamento.',
            'Excelente! Vou analisar o público-alvo e criar uma abordagem personalizada.',
            'Entendi. Vou analisar o potencial de crescimento dessa ideia.'
        ],
        'diego': [
            'Vou implementar isso seguindo as melhores práticas de desenvolvimento.',
            'Posso criar uma solução robusta, escalável e bem documentada.',
            'Excelente! Vou desenvolver um código limpo e eficiente.',
            'Entendi. Vou desenvolver uma implementação eficiente.'
        ],
        'valen': [
            'Vou implementar as melhores práticas de segurança e compliance.',
            'Posso configurar proteções avançadas e monitoramento 24/7.',
            'Excelente! Vou garantir criptografia e backup automático.',
            'Entendi. Vou analisar os riscos e implementar proteções.'
        ]
    }
    
    agent_responses = responses.get(agent_id, responses['gabriel'])
    return random.choice(agent_responses)

# API de status do sistema
@app.route('/api/status')
def system_status():
    return jsonify({
        'status': 'online',
        'timestamp': datetime.now().isoformat(),
        'agents_available': len(AGENTS),
        'server': 'Test Server v1.0'
    })

# Health check
@app.route('/health')
def health():
    return jsonify({'status': 'healthy', 'service': 'JGNEXT Test Server'})

if __name__ == '__main__':
    print("🚀 Iniciando JGNEXT Test Server...")
    print("📡 Servidor rodando em: http://localhost:5000")
    print("🎛️ Cockpit Dashboard: http://localhost:5000")
    print("💬 API Chat: http://localhost:5000/api/chat")
    print("✅ Pronto para uso!")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
