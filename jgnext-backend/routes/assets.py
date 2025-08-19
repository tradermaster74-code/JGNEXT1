from flask import Blueprint, jsonify
import os

assets_bp = Blueprint('assets', __name__)

@assets_bp.route('/api/assets', methods=['GET'])
def get_assets():
    # Exemplo de URLs estáticas (ajuste conforme seu ambiente)
    base_url = '/static/assets/'
    pinguins = [
        {'name': 'Pinguim 1', 'url': base_url + 'pinguim1.svg'},
        {'name': 'Pinguim 2', 'url': base_url + 'pinguim2.svg'},
        {'name': 'Pinguim 3', 'url': base_url + 'pinguim3.svg'}
    ]
    logo = {'name': 'Logotipo', 'url': base_url + 'logo.svg'}
    return jsonify({'pinguins': pinguins, 'logo': logo})
