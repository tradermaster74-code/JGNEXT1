#!/usr/bin/env python3
from flask import Flask, request, jsonify
from flask_cors import CORS
import json, threading, time
import requests
import os

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(__file__)
KEYS_PATH = os.path.join(BASE_DIR, 'ai_keys.json')

def load_keys():
    try:
        with open(KEYS_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}

# Simple in-memory round-robin selector
provider_counter = { 'i': 0 }
providers = ['openai_gpt4', 'anthropic_claude']

AGENT_PERSONAS = {
    'gabriel': ('Gabriel Silva', 'Integrador', 'Você é Gabriel, integrador sênior na JGNEXT. Seja objetivo, técnico, e proponha passos concretos.'),
    'humberto': ('Humberto Silva', 'Financeiro', 'Você é Humberto, analista financeiro. Responda com foco em custos, ROI e viabilidade.'),
    'luna': ('Luna Salles', 'Planejadora', 'Você é Luna, planejadora. Foque em roadmap, cronograma e riscos.'),
    'iris': ('Iris Mendel', 'Marketing', 'Você é Iris, especialista em marketing. Dê sugestões táticas e métricas.'),
    'diego': ('Diego Martins', 'Executor', 'Você é Diego, executor. Ofereça passos operacionais e comandos claros.'),
    'valen': ('Valen Torres', 'Segurança', 'Você é Valen, especialista em segurança. Avalie riscos e controles.'),
}

def choose_provider():
    idx = provider_counter['i'] % len(providers)
    provider_counter['i'] += 1
    return providers[idx]

def call_openai(key, system_prompt, user_message):
    url = 'https://api.openai.com/v1/chat/completions'
    headers = {'Authorization': f'Bearer {key}', 'Content-Type': 'application/json'}
    payload = {
        'model': 'gpt-4',
        'messages': [
            {'role':'system','content': system_prompt},
            {'role':'user','content': user_message}
        ],
        'temperature': 0.2,
        'max_tokens': 800
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=20)
    resp.raise_for_status()
    data = resp.json()
    # defensive access
    choice = data.get('choices') and data['choices'][0]
    if choice and 'message' in choice:
        return choice['message'].get('content','')
    return data.get('choices', [{}])[0].get('text','')

def call_anthropic(key, system_prompt, user_message):
    url = 'https://api.anthropic.com/v1/messages'
    headers = {
        'x-api-key': key,
        'anthropic-version': '2023-06-01',
        'content-type': 'application/json'
    }
    payload = {
        'model': 'claude-3-5-sonnet-20241022',
        'messages': [
            {'role':'system','content': system_prompt},
            {'role':'user','content': user_message}
        ],
        'max_tokens': 800,
        'temperature': 0.2
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=20)
    resp.raise_for_status()
    data = resp.json()
    # Anthropic may return different shapes; try to extract text
    if isinstance(data, dict):
        if 'completion' in data:
            return data['completion']
        if 'choices' in data and data['choices']:
            return data['choices'][0].get('message', {}).get('content','')
    return ''

def generate_fallback(agent_name, user_message):
    # Produce a plausible, persona-driven response for offline testing
    agent_display = AGENT_PERSONAS.get(agent_name, (agent_name.capitalize(), 'Agente', 'Você é um agente JGNEXT.'))
    persona = agent_display[2]
    reply = (f"[{agent_display[0]} - {agent_display[1]}] Recebido: '{user_message}'.\n"
             "Resumo rápido: 1) Entender contexto; 2) Propor ação; 3) Próximos passos.\n"
             "Sugestão inicial: Crie integração via webhook, mapear campos e validar com testes automatizados.\n"
             "Se desejar, posso gerar um checklist e comandos de exemplo.")
    return reply

@app.route('/api/chat/message', methods=['POST'])
def chat_message():
    data = request.get_json() or {}
    message = data.get('message') or data.get('text') or ''
    agent = data.get('agent') or 'gabriel'

    keys = load_keys()
    provider = choose_provider()
    system_prompt = AGENT_PERSONAS.get(agent, ('Agente','Agente','Você é um agente JGNEXT.'))[2]
    # enrich system prompt with company style
    system_prompt = ("Você é um funcionário virtual da JGNEXT. Responda com tom profissional, focado em soluções, "
                     "entregando passos concretos, estimativas quando aplicável, e assumindo responsabilidade técnica. \n" + system_prompt)

    try:
        if provider == 'openai_gpt4' and keys.get('openai_gpt4'):
            text = call_openai(keys['openai_gpt4'], system_prompt, message)
            used = 'openai_gpt4'
        elif provider == 'anthropic_claude' and keys.get('anthropic_claude'):
            text = call_anthropic(keys['anthropic_claude'], system_prompt, message)
            used = 'anthropic_claude'
        else:
            # fallback to other key if available
            if keys.get('openai_gpt4'):
                text = call_openai(keys['openai_gpt4'], system_prompt, message)
                used = 'openai_gpt4'
            elif keys.get('anthropic_claude'):
                text = call_anthropic(keys['anthropic_claude'], system_prompt, message)
                used = 'anthropic_claude'
            else:
                raise RuntimeError('No provider keys available')
        if not text:
            raise RuntimeError('Empty response from provider')
        return jsonify({'success': True, 'response': text, 'provider': used, 'agent_name': agent})
    except Exception as e:
        # return fallback
        fallback = generate_fallback(agent, message)
        return jsonify({'success': True, 'response': fallback, 'provider': 'fallback', 'agent_name': agent, 'error': str(e)})

if __name__ == '__main__':
    # Run app on port 5001 for local testing
    print('Starting api_chat server on http://0.0.0.0:5001')
    app.run(host='0.0.0.0', port=5001, debug=False)
