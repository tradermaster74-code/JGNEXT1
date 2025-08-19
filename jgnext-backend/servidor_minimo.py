#!/usr/bin/env python3
"""
Servidor minimalista para testar o chat profissional do Cockpit
"""
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

app = Flask(__name__, static_folder='.')
CORS(app)

@app.route('/', defaults={'path': 'cockpit_dashboard_v3.html'})
@app.route('/<path:path>')
def serve_file(path):
    """Serve arquivos estáticos"""
    return send_from_directory('.', path)

@app.route('/api/cockpit/chat', methods=['POST'])
def chat():
    """API de chat profissional"""
    data = request.get_json()
    message = data.get('message', '')
    agent_id = data.get('agent', 'gabriel')
    
    # Nomes completos dos agentes
    agent_names = {
        'gabriel': 'Gabriel Silva (Integrador)',
        'humberto': 'Humberto Silva (Financeiro)',
        'luna': 'Luna Salles (Planejadora)',
        'iris': 'Iris Mendel (Marketing)',
        'diego': 'Diego Martins (Executor)',
        'valen': 'Valen Torres (Segurança)'
    }
    
    agent_name = agent_names.get(agent_id, 'Assistente')
    
    # Resposta simples
    if "olá" in message.lower() or "ola" in message.lower() or "oi" in message.lower():
        response = f"Olá! Sou {agent_name}, como posso ajudar?"
    else:
        response = f"Recebi sua mensagem: '{message}'. Como {agent_name}, estou aqui para ajudar. O que mais você gostaria de saber?"
    
    return jsonify({
        'agent': agent_id,
        'message': message,
        'response': response
    })

if __name__ == '__main__':
    print("\n🚀 Servidor minimalista para teste do Chat Profissional")
    print("🌐 Acesse: http://localhost:8080/cockpit_dashboard_v3.html#chat-profissional")
    app.run(host='0.0.0.0', port=8080, debug=True)
