import os
import requests

def generate_image_with_ai(agent_email, prompt):
    """
    Usa OpenAI DALL-E para Luna, Diego, Valen, Iris.
    Usa simulação para os demais (pode ser expandido para Stable Diffusion, etc).
    """
    openai_agents = [
        'luna.salles@jgnext.com',
        'diego.martins@jgnext.com',
        'valen.torres@jgnext.com',
        'iris.mendel@jgnext.com',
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
            "model": "dall-e-3",
            "prompt": prompt,
            "n": 1,
            "size": "1024x1024"
        }
        response = requests.post('https://api.openai.com/v1/images/generations', headers=headers, json=data)
        response.raise_for_status()
        return response.json()['data'][0]['url']
    else:
        # Simulação para outros agentes
        return f"https://dummyimage.com/1024x1024/cccccc/000000&text={prompt.replace(' ', '+')[:30]}"
