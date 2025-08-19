from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route('/')
def home():
    return "JGNEXT Chat API está funcionando!"

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    agent = data.get('agent', 'gabriel')
    message = data.get('message', '')
    
    response = f"Olá! Sou o agente {agent}. Recebi sua mensagem: {message}"
    
    return jsonify({
        'agent': agent,
        'message': message,
        'response': response
    })

if __name__ == '__main__':
    print("🚀 Iniciando servidor de chat na porta 5001...")
    print("📡 Endpoint: http://localhost:5001/api/chat")
    app.run(host='0.0.0.0', port=5001, debug=True)
