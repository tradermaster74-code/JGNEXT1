from flask import Flask, request, jsonify
from flask_cors import CORS
import logging
import traceback

# Importar o adaptador de IA
try:
    from adaptador_ia import process_chat_request
    IA_DISPONIVEL = True
    print("✅ Adaptador de IA carregado com sucesso")
except ImportError:
    IA_DISPONIVEL = False
    print("❌ Adaptador de IA não disponível, usando respostas de fallback")

app = Flask(__name__)
CORS(app)  # Permitir CORS para desenvolvimento

@app.route('/')
def index():
    return jsonify({
        "status": "online",
        "message": "Servidor de IA JGNEXT funcionando",
        "ia_disponivel": IA_DISPONIVEL,
        "endpoints": ["/api/chat"]
    })

# Rota principal para API de chat
@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        agent = data.get('agent', 'gabriel')
        message = data.get('message', '')
        history = data.get('history', [])
        
        if IA_DISPONIVEL:
            # Usar o backend de IA existente
            response = process_chat_request(
                agent=agent,
                message=message,
                history=history
            )
            return jsonify(response)
        else:
            # Resposta de fallback caso a IA não esteja disponível
            return jsonify({
                "agent": agent,
                "response": f"Sou o agente {agent}. Estou processando sua mensagem: {message}",
                "suggestions": ["Como posso ajudar mais?", "Precisa de detalhes adicionais?"]
            })
            
    except Exception as e:
        print(f"Erro: {str(e)}")
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("Servidor de IA iniciado na porta 5001")
    app.run(host='0.0.0.0', port=5001, debug=True)
