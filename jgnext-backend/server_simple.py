#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from flask import Flask, request, jsonify
from flask_cors import CORS
import json

app = Flask(__name__)
# Permitir CORS de qualquer origem, incluindo file:///
CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)

@app.route('/api/chat', methods=['POST', 'OPTIONS'])
def chat():
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'})
    
    try:
        data = request.get_json()
        message = data.get('message', '')
        agent = data.get('agent', 'gabriel')
        
        # Simulação das 6 IAs diferentes
        responses = {
            'gabriel': f"Olá! Sou Gabriel da JGNEXT (OpenAI). Você disse: '{message}'. Como especialista em integração, posso ajudar com APIs e sistemas!",
            'luna': f"Oi! Luna aqui (Claude)! Recebi: '{message}'. Como especialista em planejamento, vou pensar em estratégias para você!",
            'humberto': f"Salve! Humberto (Groq) falando! '{message}' - Como especialista financeiro, posso analisar custos e ROI!",
            'iris': f"Hey! Iris (Cohere) aqui! Sobre '{message}' - Como especialista em marketing, vou criar campanhas incríveis!",
            'diego': f"E aí! Diego (Together AI)! Vi que você disse '{message}'. Como dev, posso programar qualquer coisa!",
            'valen': f"Olá! Valen (HuggingFace) presente! '{message}' - Como especialista em segurança, vou proteger tudo!"
        }
        
        response_text = responses.get(agent, responses['gabriel'])
        
        return jsonify({
            'response': response_text,
            'agent': agent,
            'ai_model': f"IA-{agent.upper()}",
            'status': 'success'
        })
        
    except Exception as e:
        return jsonify({
            'response': f"Erro: {str(e)}",
            'agent': 'sistema',
            'status': 'error'
        })

if __name__ == '__main__':
    print("🚀 Servidor JGNEXT com 6 IAs iniciando...")
    print("📡 Acesse: http://localhost:5001")
    app.run(debug=True, host='127.0.0.1', port=5001)
