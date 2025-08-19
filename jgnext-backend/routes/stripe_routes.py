from flask import Blueprint, request, jsonify
import stripe
import os

stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

stripe_bp = Blueprint('stripe', __name__, url_prefix='/api')

@stripe_bp.route('/create-checkout-session', methods=['POST'])
def create_checkout_session():
    data = request.json
    price_id = data.get("price_id")
    if not price_id:
        return jsonify({"error": "price_id é obrigatório"}), 400

    try:
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price': price_id,
                'quantity': 1,
            }],
            mode='subscription',
            success_url=data.get("success_url", "https://seusite.com/sucesso"),
            cancel_url=data.get("cancel_url", "https://seusite.com/cancelado"),
        )
        return jsonify({"checkout_url": session.url})
    except Exception as e:
        return jsonify({"error": str(e)}), 400