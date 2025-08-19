import os
import requests

def shorten_url(long_url):
    """
    Usa Bitly se BITLY_TOKEN estiver configurado, senão simula.
    """
    bitly_token = os.getenv('BITLY_TOKEN')
    if bitly_token:
        headers = {
            'Authorization': f'Bearer {bitly_token}',
            'Content-Type': 'application/json'
        }
        data = {"long_url": long_url}
        resp = requests.post('https://api-ssl.bitly.com/v4/shorten', headers=headers, json=data)
        resp.raise_for_status()
        return resp.json()['link']
    else:
        # Simulação
        return f"https://short.url/{abs(hash(long_url)) % 1000000}"
