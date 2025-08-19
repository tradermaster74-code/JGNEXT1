from flask import Blueprint, request, jsonify, current_app
from extensions import db
from models.proposal import Proposal
from services.stripe_service import criar_sessao_checkout
from flask_jwt_extended import jwt_required, get_jwt_identity
import os

stripe_bp = Blueprint('stripe', __name__)

@stripe_bp.route('/proposals/<int:proposal_id>/checkout', methods=['POST'])
@jwt_required()
def proposal_checkout(proposal_id):
    proposal = Proposal.query.get_or_404(proposal_id)
    user_id = get_jwt_identity()
    if proposal.user_id != user_id:
        return jsonify({'error': 'Unauthorized'}), 403
    # price_id pode ser dinâmico ou fixo, aqui usamos o valor estimado
    price_id = request.json.get('price_id')
    email = request.json.get('email')
    success_url = request.json.get('success_url', os.getenv('STRIPE_SUCCESS_URL', 'https://seusite.com/sucesso'))
    cancel_url = request.json.get('cancel_url', os.getenv('STRIPE_CANCEL_URL', 'https://seusite.com/cancelado'))
    checkout_url = criar_sessao_checkout(price_id, success_url, cancel_url, email)
    if checkout_url.startswith('Erro'):
        return jsonify({'error': checkout_url}), 400
    proposal.status = 'pending_payment'
    db.session.commit()
    return jsonify({'checkout_url': checkout_url})

# Webhook Stripe para pós-pagamento
@stripe_bp.route('/stripe/webhook', methods=['POST'])
def stripe_webhook():
    payload = request.data
    sig_header = request.headers.get('stripe-signature')
    endpoint_secret = os.getenv('STRIPE_WEBHOOK_SECRET')
    import stripe
    event = None
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, endpoint_secret
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 400
    # Exemplo: pagamento aprovado
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        # Aqui você pode buscar o proposal pelo session_id e atualizar status
        # Exemplo:
        # proposal = Proposal.query.filter_by(stripe_session_id=session['id']).first()
        # if proposal:
        #     proposal.status = 'paid'
        #     db.session.commit()
    return '', 200
