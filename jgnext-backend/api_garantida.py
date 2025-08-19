#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from flask import Flask, request, jsonify, make_response
from flask_cors import CORS
import json
import time

app = Flask(__name__)
# Permitir CORS de qualquer origem, inclusive file:///
CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)

# Configuração de agentes
AGENT_RESPONSES = {
    'gabriel': [
        "Olá! Sou Gabriel da JGNEXT, especialista em integração. Como posso ajudar com suas integrações de sistemas hoje?",
        "Ótima pergunta! A API que você precisa pode ser implementada usando REST ou GraphQL. O que prefere?",
        "Entendi suas necessidades. Vou criar um plano de integração completo para conectar todos esses sistemas.",
        "A solução mais eficiente para seu caso seria usar webhooks para manter tudo sincronizado em tempo real."
    ],
    'luna': [
        "Oi! Luna aqui, especialista em planejamento da JGNEXT. Vamos organizar seu projeto da melhor forma!",
        "Vejo que você precisa de um cronograma detalhado. Posso ajudar a criar um plano com marcos claros.",
        "Para esse projeto específico, recomendo dividirmos em 3 fases distintas com entregas incrementais.",
        "Uma abordagem ágil seria ideal nesse cenário, com sprints de 2 semanas e revisões regulares."
    ],
    'humberto': [
        "Olá, sou Humberto, especialista financeiro da JGNEXT. Como posso ajudar com suas questões financeiras?",
        "Analisando seu caso, vejo que podemos otimizar o fluxo de caixa com algumas mudanças estratégicas.",
        "O ROI desse projeto está estimado em 135% no primeiro ano, com break-even no quinto mês.",
        "Posso elaborar um relatório detalhado de viabilidade econômica para sua proposta de investimento."
    ],
    'iris': [
        "Hey! Iris aqui, especialista em marketing da JGNEXT. Vamos impulsionar sua presença digital!",
        "Sua estratégia de conteúdo pode ser aprimorada com um calendário editorial mais consistente.",
        "Após analisar suas métricas, recomendo focar em Instagram e LinkedIn para seu público-alvo.",
        "Um webinar gratuito seria excelente para gerar leads qualificados nesse segmento de mercado."
    ],
    'diego': [
        "E aí! Sou Diego, desenvolvedor da JGNEXT. Como posso ajudar com seu código hoje?",
        "Esse bug parece estar relacionado à concorrência na thread principal. Vamos refatorar usando async/await.",
        "Sua arquitetura atual pode se beneficiar do padrão Repository para separar lógica de acesso a dados.",
        "Posso criar um pipeline de CI/CD automatizado para agilizar seu processo de deploy."
    ],
    'valen': [
        "Olá! Sou Valen, especialista em segurança da JGNEXT. Vamos proteger seus sistemas!",
        "Identifiquei algumas vulnerabilidades no seu código. Vamos implementar validação de entrada rigorosa.",
        "Recomendo adicionar autenticação de dois fatores e criptografia ponta a ponta para mais segurança.",
        "Seu sistema precisa de uma política de gestão de senhas mais robusta e rotação regular de credenciais."
    ]
}

@app.route('/api/chat', methods=['POST', 'OPTIONS'])
def chat():
    # Responder a pre-flight CORS
    if request.method == 'OPTIONS':
        response = make_response()
        response.headers.add('Access-Control-Allow-Origin', '*')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
        response.headers.add('Access-Control-Allow-Methods', 'POST, OPTIONS')
        return response
    
    try:
        # Pequeno delay para simular processamento
        time.sleep(1)
        
        # Obter dados da requisição
        data = request.json
        message = data.get('message', '')
        agent = data.get('agent', 'gabriel').lower()
        
        # Validar agente
        if agent not in AGENT_RESPONSES:
            agent = 'gabriel'
        
        # Selecionar resposta com base no comprimento da mensagem
        message_length = len(message)
        index = message_length % len(AGENT_RESPONSES[agent])
        response_text = AGENT_RESPONSES[agent][index]
        
        # Adicionar menção à mensagem do usuário
        if message_length > 10:
            response_text = f"Sobre '{message[:20]}...': {response_text}"
        else:
            response_text = f"Você disse '{message}'. {response_text}"
        
        # Log no servidor
        print(f"Agente {agent} respondendo a: {message}")
        
        # Retornar resposta formatada
        return jsonify({
            'response': response_text,
            'agent': agent,
            'ai_model': f"IA-{agent.upper()}",
            'status': 'success'
        })
        
    except Exception as e:
        print(f"Erro: {str(e)}")
        return jsonify({
            'response': f"Desculpe, ocorreu um erro: {str(e)}",
            'agent': 'sistema',
            'status': 'error'
        })

if __name__ == '__main__':
    print("🚀 JGNEXT - Servidor API de 6 IAs iniciando...")
    print("📡 Acesse: http://127.0.0.1:5001/api/chat")
    app.run(debug=True, host='0.0.0.0', port=5001)
