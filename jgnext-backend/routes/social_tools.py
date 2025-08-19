from flask import Blueprint, request, jsonify
import requests

social_bp = Blueprint('social', __name__, url_prefix='/api/social')

# Facebook/Instagram Graph API (exemplo de postagem)
@social_bp.route('/facebook/post', methods=['POST'])
def post_facebook():
    data = request.json
    page_access_token = data.get('access_token')
    message = data.get('message')
    page_id = data.get('page_id')
    if not all([page_access_token, message, page_id]):
        return jsonify({'error': 'Parâmetros obrigatórios: access_token, message, page_id'}), 400
    url = f'https://graph.facebook.com/{page_id}/feed'
    payload = {'message': message, 'access_token': page_access_token}
    resp = requests.post(url, data=payload)
    return jsonify(resp.json())

# WhatsApp Cloud API (exemplo de envio de mensagem)
@social_bp.route('/whatsapp/send', methods=['POST'])
def send_whatsapp():
    data = request.json
    token = data.get('token')
    phone = data.get('phone')
    message = data.get('message')
    if not all([token, phone, message]):
        return jsonify({'error': 'Parâmetros obrigatórios: token, phone, message'}), 400
    url = 'https://graph.facebook.com/v19.0/your_whatsapp_number_id/messages'
    headers = {'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'}
    payload = {
        'messaging_product': 'whatsapp',
        'to': phone,
        'type': 'text',
        'text': {'body': message}
    }
    resp = requests.post(url, json=payload, headers=headers)
    return jsonify(resp.json())

# Twitter (X) API v2 (exemplo de tweet)
@social_bp.route('/twitter/tweet', methods=['POST'])
def post_tweet():
    data = request.json
    bearer_token = data.get('bearer_token')
    message = data.get('message')
    if not all([bearer_token, message]):
        return jsonify({'error': 'Parâmetros obrigatórios: bearer_token, message'}), 400
    url = 'https://api.twitter.com/2/tweets'
    headers = {'Authorization': f'Bearer {bearer_token}', 'Content-Type': 'application/json'}
    payload = {'text': message}
    resp = requests.post(url, json=payload, headers=headers)
    return jsonify(resp.json())
