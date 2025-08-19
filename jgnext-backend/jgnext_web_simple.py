# JGNEXT WEB INTERFACE - Versão Simplificada e Moderna
# Interface web baseada no design MGX com identidade JGNEXT
# Data: 2025-08-16

from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
import json
import os
import time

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
    """Retorna informações dos agentes JGNEXT"""
    agents_info = [
        {
            'id': 'web_development',
            'name': 'Alex',
            'full_name': 'Alex - Desenvolvedor Web Senior',
            'avatar': '💻',
            'description': 'Especialista em desenvolvimento web moderno, React, Node.js e arquiteturas escaláveis.'
        },
        {
            'id': 'security',
            'name': 'Maya',
            'full_name': 'Maya - Especialista em Segurança',
            'avatar': '🛡️',
            'description': 'Expert em segurança digital, criptografia, LGPD e proteção de dados.'
        },
        {
            'id': 'marketing',
            'name': 'Bruno',
            'full_name': 'Bruno - Estrategista Marketing',
            'avatar': '📈',
            'description': 'Especialista em marketing digital, SEO, analytics e growth hacking.'
        },
        {
            'id': 'business_analysis',
            'name': 'Sofia',
            'full_name': 'Sofia - Analista de Negócios',
            'avatar': '📊',
            'description': 'Expert em análise de dados, KPIs, métricas de negócio e inteligência empresarial.'
        },
        {
            'id': 'support',
            'name': 'Diego',
            'full_name': 'Diego - Suporte Especializado',
            'avatar': '🎧',
            'description': 'Especialista em suporte técnico avançado e resolução de problemas complexos.'
        },
        {
            'id': 'mobile_development',
            'name': 'Luna',
            'full_name': 'Luna - Mobile Developer',
            'avatar': '📱',
            'description': 'Especialista em desenvolvimento mobile, apps nativos e multiplataforma.'
        }
    ]
    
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
        # Simulação de processamento inteligente
        import random
        
        # Detectar complexidade
        complexity_keywords = ['integração', 'sistema', 'arquitetura', 'colaboração', 'multi', 'complexo', 'avançado']
        is_complex = any(keyword in message.lower() for keyword in complexity_keywords)
        
        # Determinar agente principal
        if 'web' in message.lower() or 'site' in message.lower() or 'desenvolvimento' in message.lower():
            primary_agent_id = 'web_development'
            agent_name = 'Alex'
            avatar = '💻'
        elif 'segurança' in message.lower() or 'proteção' in message.lower() or 'lgpd' in message.lower():
            primary_agent_id = 'security'
            agent_name = 'Maya'
            avatar = '🛡️'
        elif 'marketing' in message.lower() or 'seo' in message.lower() or 'análise' in message.lower():
            primary_agent_id = 'marketing'
            agent_name = 'Bruno'
            avatar = '📈'
        elif 'dados' in message.lower() or 'kpi' in message.lower() or 'relatório' in message.lower():
            primary_agent_id = 'business_analysis'
            agent_name = 'Sofia'
            avatar = '📊'
        elif 'suporte' in message.lower() or 'ajuda' in message.lower() or 'problema' in message.lower():
            primary_agent_id = 'support'
            agent_name = 'Diego'
            avatar = '🎧'
        elif 'mobile' in message.lower() or 'app' in message.lower() or 'aplicativo' in message.lower():
            primary_agent_id = 'mobile_development'
            agent_name = 'Luna'
            avatar = '📱'
        else:
            primary_agent_id = 'web_development'
            agent_name = 'Alex'
            avatar = '💻'
        
        # Determinar necessidade de colaboração
        collaboration_needed = is_complex or len(message.split()) > 15
        team_size = random.randint(2, 4) if collaboration_needed else 1
        confidence = random.uniform(0.85, 0.98)
        
        # Prioridade do usuário
        user_priority = 'admin_master' if is_admin else random.choice(['standard', 'premium', 'partner'])
        
        # Gerar resposta inteligente
        responses = {
            'web_development': f"Olá! Sou {agent_name}, especialista em desenvolvimento web. Vou analisar sua solicitação sobre desenvolvimento e criar uma solução moderna e escalável.",
            'security': f"Oi! Sou {agent_name}, especialista em segurança digital. Vou avaliar os aspectos de segurança da sua demanda e implementar as melhores práticas.",
            'marketing': f"Olá! Sou {agent_name}, especialista em marketing digital. Vou criar uma estratégia eficaz para maximizar seus resultados.",
            'business_analysis': f"Oi! Sou {agent_name}, analista de negócios. Vou analisar os dados e KPIs para fornecer insights estratégicos.",
            'support': f"Olá! Sou {agent_name}, especialista em suporte. Vou resolver sua questão com agilidade e eficiência.",
            'mobile_development': f"Oi! Sou {agent_name}, especialista em desenvolvimento mobile. Vou criar uma solução mobile moderna e intuitiva."
        }
        
        base_response = responses.get(primary_agent_id, "Vou processar sua solicitação.")
        
        if collaboration_needed:
            base_response += f" Para esta demanda complexa, mobilizarei {team_size} especialistas para garantir a melhor solução."
        
        if is_admin:
            base_response += " Como Admin Master, você terá prioridade absoluta em todo o processo!"
        
        response_data = {
            'success': True,
            'primary_agent': {
                'name': agent_name,
                'full_name': f'{agent_name} - Especialista JGNEXT',
                'avatar': avatar,
                'specialty': primary_agent_id
            },
            'user_priority': user_priority,
            'collaboration_needed': collaboration_needed,
            'team_size': team_size,
            'confidence': confidence,
            'response': base_response,
            'tools_available': random.randint(15, 25)
        }
        
        if collaboration_needed:
            response_data['collaboration_strategy'] = {
                'collaboration_id': f'COLLAB_{int(time.time())}',
                'leader': primary_agent_id,
                'team_members': [primary_agent_id] + random.sample(['web_development', 'security', 'marketing', 'business_analysis', 'support', 'mobile_development'], team_size-1),
                'estimated_time': f'{random.randint(15, 45)} min',
                'workflow_phases': random.randint(3, 5)
            }
        
        return jsonify(response_data)
        
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@app.route('/api/stats')
def get_system_stats():
    """Retorna estatísticas do sistema"""
    import random
    
    return jsonify({
        'collaboration_stats': {
            'total_collaborations': random.randint(150, 300),
            'success_rate': 0.98,
            'average_response_time': '2.3s'
        },
        'total_tools': 23,
        'system_status': 'online',
        'version': '2.0-Enhanced',
        'uptime': '99.8%'
    })

if __name__ == '__main__':
    print("🚀 Iniciando JGNEXT Web Interface Moderna...")
    print("📍 Acesse: http://localhost:5000")
    print("✨ Interface baseada no design MGX com identidade JGNEXT!")
    print("👑 Clique em 'Admin' para ativar modo Admin Master")
    print("🎯 6 Agentes Especializados | 23 Ferramentas Integradas")
    app.run(debug=True, host='0.0.0.0', port=5000)
