from flask import Flask, request, jsonify
import os
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Permitir todas as origens para desenvolvimento

@app.route('/')
def home():
    return "API JGNEXT em execução"

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    agent = data.get('agent', 'gabriel')
    message = data.get('message', '')
    
    # Simulação de respostas da IA baseada no agente
    responses = {
        'gabriel': f"Olá! Sou Gabriel, especialista em integração. Sobre '{message}', posso implementar uma solução completa de integração para você.",
        'luna': f"Olá! Sou Luna, gestora de projetos. Analisando sua mensagem '{message}', posso ajudar a planejar um cronograma eficiente.",
        'humberto': f"Olá! Sou Humberto, consultor financeiro. Sobre '{message}', posso criar um plano financeiro detalhado.",
        'iris': f"Olá! Sou Iris, especialista em marketing. Para '{message}', posso desenvolver uma estratégia de marketing digital completa.",
        'diego': f"E aí! Diego aqui, desenvolvedor. Sobre '{message}', posso programar uma solução técnica ideal para seu caso.",
        'valen': f"Olá! Sou Valen, especialista em segurança. Analisando '{message}', posso implementar medidas de proteção para seu sistema."
    }
    
    response = responses.get(agent, responses['gabriel'])
    
    return jsonify({
        'agent': agent,
        'message': message,
        'response': response
    })

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'ok'})

@app.route('/api/cockpit/dashboard/summary', methods=['GET'])
def dashboard_summary():
    return jsonify({
        'users': 1250,
        'sessions': 8750,
        'agents': 6,
        'uptime': '99.8%'
    })

@app.route('/api/cockpit/agents/status', methods=['GET'])
def agents_status():
    return jsonify({
        'agents': [
            {'name': 'gabriel', 'status': 'online', 'messages': 1250},
            {'name': 'luna', 'status': 'online', 'messages': 980},
            {'name': 'humberto', 'status': 'online', 'messages': 760},
            {'name': 'iris', 'status': 'online', 'messages': 825},
            {'name': 'diego', 'status': 'online', 'messages': 910},
            {'name': 'valen', 'status': 'online', 'messages': 680}
        ]
    })

@app.route('/api/cockpit/clients/overview', methods=['GET'])
def clients_overview():
    return jsonify({
        'clients': [
            {'name': 'TechCorp', 'status': 'active', 'plan': 'enterprise'},
            {'name': 'MarketSmart', 'status': 'active', 'plan': 'business'},
            {'name': 'DevOps Inc', 'status': 'active', 'plan': 'enterprise'}
        ]
    })

@app.route('/api/cockpit/financial/health', methods=['GET'])
def financial_health():
    return jsonify({
        'monthly_revenue': 45000,
        'annual_growth': '28%',
        'subscription_rate': '94%',
        'churn_rate': '2.5%'
    })

@app.route('/api/cockpit/ai/usage', methods=['GET'])
def ai_usage():
    return jsonify({
        'total_tokens': 8500000,
        'monthly_cost': 2450,
        'average_request_tokens': 850,
        'requests_per_day': 3500
    })

@app.route('/api/cockpit/alerts/active', methods=['GET'])
def active_alerts():
    return jsonify({
        'alerts': [
            {
                'id': 'alert1',
                'type': 'info',
                'message': 'Sistema funcionando normalmente'
            }
        ]
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))
    app.run(host='0.0.0.0', port=port, debug=True)
