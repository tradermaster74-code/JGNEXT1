from flask import Blueprint, request, jsonify
from flask_babel import _
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from extensions import db
from models import User, Plan, Agent, Credit
import os
import stripe

main_bp = Blueprint('main', __name__)

# Configuração Stripe
stripe.api_key = os.getenv('STRIPE_SECRET_KEY')

# --- Autenticação ---
@main_bp.route('/api/login', methods=['POST'])
def login():
    data = request.json
    user = User.query.filter_by(email=data.get('email')).first()
    if user and user.password == data.get('password'):
        access_token = create_access_token(identity=user.id)
        return jsonify(access_token=access_token, user={"id": user.id, "name": user.name, "role": user.role, "msg": _(u"Login successful.")})
    return jsonify({"msg": _(u"Invalid credentials.")}), 401

# --- Planos Stripe ---
@main_bp.route('/api/planos', methods=['GET'])
def listar_planos():
    planos = Plan.query.all()
    return jsonify([{
        "id": p.id,
        "name": p.name,
        "stripe_price_id": p.stripe_price_id,
        "value": p.value,
        "description": p.description
    } for p in planos])

@main_bp.route('/api/stripe/session', methods=['POST'])
@jwt_required()
def criar_sessao_stripe():
    data = request.json
    session = stripe.checkout.Session.create(
        payment_method_types=['card'],
        line_items=[{
            'price': data['stripe_price_id'],
            'quantity': 1,
        }],
        mode='subscription',
        success_url=data['success_url'],
        cancel_url=data['cancel_url'],
        customer_email=data.get('email')
    )
    return jsonify({"checkout_url": session.url})

# --- Agentes de IA ---
@main_bp.route('/api/agents', methods=['GET'])
@jwt_required()
def listar_agentes():
    agentes = Agent.query.all()
    return jsonify([{
        "id": a.id,
        "name": a.name,
        "role": a.role,
        "email": a.email,
        "status": a.status,
        "health": a.health,
        "last_check": a.last_check
    } for a in agentes])

# --- Créditos do usuário ---
@main_bp.route('/api/credits', methods=['GET'])
@jwt_required()
def consultar_creditos():
    user_id = get_jwt_identity()
    credit = Credit.query.filter_by(user_id=user_id).first()
    return jsonify({"credits": credit.credits if credit else 0})

# --- Monitoramento simples ---
@main_bp.route('/api/health', methods=['GET'])
def health():
    return jsonify({"status": "ok", "msg": "JGNEXT backend rodando!"})