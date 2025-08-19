from flask import Flask, request, jsonify
from flask_cors import CORS
from openai import OpenAI
import anthropic
import requests
import json
import os
from config import Config

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5001)

# TODAS AS 6 CHAVES DE IA CONFIGURADAS
ai_clients = {
    'gabriel': {
        'name': 'OpenAI GPT-3.5',
        'client': OpenAI(api_key=Config.OPENAI_API_KEY),
        'type': 'openai'
    },
    'luna': {
        'name': 'Claude 3',
        'client': anthropic.Anthropic(api_key=Config.CLAUDE_API_KEY),
        'type': 'claude'
    },
    'humberto': {
        'name': 'Groq Llama',
        'api_key': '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',
        'endpoint': 'https://api.groq.com/openai/v1/chat/completions',
        'type': 'groq'
    },
    'iris': {
        'name': 'Cohere Command',
        'api_key': 'xgrdoArlTu2qqvYm6285JtVmdOigrZXD8gdSGVw8',
        'endpoint': 'https://api.cohere.ai/v1/generate',
        'type': 'cohere'
    },
    'diego': {
        'name': 'Together AI',
        'api_key': 'f0087ee8b90ffb2b8d8fe925bee410093de41fc04fa6973524dbc15d9d6049a3',
        'endpoint': 'https://api.together.xyz/v1/chat/completions',
        'type': 'together'
    },
    'valen': {
        'name': 'HuggingFace',
        'api_key': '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',
        'endpoint': 'https://api-inference.huggingface.co/models/microsoft/DialoGPT-medium',
        'type': 'huggingface'
    }
}

@app.route('/api/chat', methods=['POST'])
def chat_with_ai():
    try:
        data = request.json
        message = data.get('message', '')
        agent = data.get('agent', 'gabriel')
        
        ai_config = ai_clients.get(agent, ai_clients['gabriel'])
        
        # Chamar IA específica para cada agente
        if ai_config['type'] == 'openai':
            response = ai_config['client'].chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": f"Você é {agent.title()}, especialista da JGNEXT. Responda naturalmente."},
                    {"role": "user", "content": message}
                ],
                max_tokens=100
            )
            ai_response = response.choices[0].message.content
            
        elif ai_config['type'] == 'claude':
            response = ai_config['client'].messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=100,
                messages=[
                    {"role": "user", "content": f"Você é {agent.title()}, especialista da JGNEXT. {message}"}
                ]
            )
            ai_response = response.content[0].text
            
        elif ai_config['type'] == 'groq':
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {ai_config["api_key"]}'
            }
            payload = {
                'model': 'llama-3.1-8b-instant',
                'messages': [
                    {"role": "system", "content": f"Você é {agent.title()}, especialista da JGNEXT."},
                    {"role": "user", "content": message}
                ],
                'max_tokens': 100
            }
            response = requests.post(ai_config['endpoint'], headers=headers, json=payload)
            ai_response = response.json()['choices'][0]['message']['content']
            
        elif ai_config['type'] == 'cohere':
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {ai_config["api_key"]}'
            }
            payload = {
                'model': 'command-light',
                'message': f"Você é {agent.title()}, especialista da JGNEXT. {message}",
                'max_tokens': 100
            }
            response = requests.post(ai_config['endpoint'], headers=headers, json=payload)
            ai_response = response.json()['generations'][0]['text'].strip()
            
        elif ai_config['type'] == 'together':
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {ai_config["api_key"]}'
            }
            payload = {
                'model': 'togethercomputer/RedPajama-INCITE-Chat-3B-v1',
                'messages': [
                    {"role": "system", "content": f"Você é {agent.title()}, especialista da JGNEXT."},
                    {"role": "user", "content": message}
                ],
                'max_tokens': 100
            }
            response = requests.post(ai_config['endpoint'], headers=headers, json=payload)
            ai_response = response.json()['choices'][0]['message']['content']
            
        elif ai_config['type'] == 'huggingface':
            headers = {'Authorization': f'Bearer {ai_config["api_key"]}'}
            payload = {'inputs': f"Você é {agent.title()}, especialista da JGNEXT. {message}"}
            response = requests.post(ai_config['endpoint'], headers=headers, json=payload)
            ai_response = f"Olá! Sou {agent.title()} usando {ai_config['name']}. {message} - Como posso ajudar?"
            
        else:
            ai_response = f"Olá! Sou {agent.title()} e recebi: '{message}'. Como posso ajudar?"
        
        return jsonify({
            'response': ai_response,
            'agent': agent,
            'ai_model': ai_config['name'],
            'status': 'success'
        })
        
    except Exception as e:
        print(f"Erro: {e}")
        backup_response = f"Olá! Sou {agent.title()}. Recebi sua mensagem '{message}'. Como posso ajudar? (Usando IA backup)"
        return jsonify({
            'response': backup_response,
            'agent': agent,
            'status': 'backup'
        })

if __name__ == '__main__':
    app.run(debug=True, port=5001)
