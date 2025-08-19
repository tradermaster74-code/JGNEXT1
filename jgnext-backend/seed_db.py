import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app
from extensions import db
from models.user import User
from models.plan import Plan
from models.agent import Agent
from models.credit import Credit
from utils.security import hash_password

with app.app_context():
    db.drop_all()
    db.create_all()

    # Usuários/agentes principais
    agentes = [
        User(name="Luna Salles", email="luna.salles@jgnext.com", password=hash_password("Luna2025*"), role="planejador"),
        User(name="Diego Martins", email="diego.martins@jgnext.com", password=hash_password("Diego2025*"), role="executor"),
        User(name="Valen Torres", email="valen.torres@jgnext.com", password=hash_password("Valen2025*"), role="observador"),
        User(name="Iris Mendel", email="iris.mendel@jgnext.com", password=hash_password("Iris2025*"), role="comunicador"),
        User(name="Humberto", email="humberto@jgnext.com", password=hash_password("Lolipe00*"), role="comercial"),
        User(name="Gabriel Silva", email="gabriel.silva@jgnext.com", password=hash_password("Lolipe00*"), role="integrador"),
        User(name="Contato", email="contato@jgnext.com", password=hash_password("Lolipe00*"), role="suporte"),
    ]
    db.session.add_all(agentes)

    # Planos Stripe e créditos (IDs reais do Stripe)
    planos = [
        Plan(name="Starter Mensal", stripe_price_id="price_1Rqvq7II8Ayy97R8hEGDGFXA", value=149.90, description="65.000 créditos"),
        Plan(name="Profissional Mensal", stripe_price_id="price_1RqvuuII8Ayy97R8lDIfUYAy", value=349.90, description="150.000 créditos"),
        Plan(name="Empresarial Mensal", stripe_price_id="price_1RqvxkII8Ayy97R8DL2yCc9M", value=799.00, description="350.000 créditos"),
        Plan(name="Avançado Mensal", stripe_price_id="price_1Rqw04II8Ayy97R8MXi4s03G", value=1999.00, description="900.000 créditos"),
        Plan(name="Starter Anual", stripe_price_id="price_1RqwILII8Ayy97R8LlkjHre6", value=1529.00, description="700.000 créditos"),
    ]
    db.session.add_all(planos)

    # Créditos iniciais para cada agente
    for i, user in enumerate(agentes, start=1):
        db.session.add(Credit(user_id=i, credits=100000))

    db.session.commit()
    print("Banco populado com agentes, planos e créditos conforme solicitado!")