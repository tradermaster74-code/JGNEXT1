import os
import requests

def generate_content_with_ai(agent_email, prompt):
    """
    Usa OpenAI para agentes Luna, Diego, Valen, Iris.
    Usa Claude para Humberto, Gabriel, Contato.
    """
    openai_agents = [
        'luna.salles@jgnext.com',
        'diego.martins@jgnext.com',
        'valen.torres@jgnext.com',
        'iris.mendel@jgnext.com',
    ]
    claude_agents = [
        'humberto@jgnext.com',
        'gabriel.silva@jgnext.com',
        'contato@jgnext.com',
    ]
    if agent_email in openai_agents:
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise Exception('OPENAI_API_KEY não configurada no .env')
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        data = {
            "model": "gpt-3.5-turbo",
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "max_tokens": 512
        }
        response = requests.post('https://api.openai.com/v1/chat/completions', headers=headers, json=data)
        response.raise_for_status()
        return response.json()['choices'][0]['message']['content']
    elif agent_email in claude_agents:
        api_key = os.getenv('CLAUDE_API_KEY')
        if not api_key:
            raise Exception('CLAUDE_API_KEY não configurada no .env')
        headers = {
            'x-api-key': api_key,
            'anthropic-version': '2023-06-01',
            'content-type': 'application/json'
        }
        data = {
            "model": "claude-3-5-sonnet-20241022",
            "max_tokens": 512,
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }
        response = requests.post('https://api.anthropic.com/v1/messages', headers=headers, json=data)
        response.raise_for_status()
        return response.json()['content'][0]['text']
    else:
        raise Exception('Agente não reconhecido para geração de conteúdo.')
