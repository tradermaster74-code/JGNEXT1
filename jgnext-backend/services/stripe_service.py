import os
import stripe

STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY")
STRIPE_PUBLISHABLE_KEY = os.getenv("STRIPE_PUBLISHABLE_KEY")

stripe.api_key = STRIPE_SECRET_KEY

def criar_sessao_checkout(price_id, success_url, cancel_url, email):
    """Cria uma sessão de checkout Stripe para assinatura"""
    try:
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price': price_id,
                'quantity': 1,
            }],
            mode='subscription',
            success_url=success_url,
            cancel_url=cancel_url,
            customer_email=email
        )
        return session.url
    except Exception as e:
        return f"Erro ao criar sessão Stripe: {str(e)}"