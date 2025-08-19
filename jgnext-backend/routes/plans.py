from flask import Blueprint, jsonify
from models.plan import Plan

plans_bp = Blueprint('plans', __name__, url_prefix='/api')

@plans_bp.route('/plans', methods=['GET'])
def listar_planos():
    planos = Plan.query.all()
    return jsonify([
        {
            "id": p.id,
            "name": p.name,
            "stripe_price_id": p.stripe_price_id,
            "description": p.description,
            "value": p.value,
            "periodicity": getattr(p, "periodicity", None)
        } for p in planos
    ])

# Endpoint para processar compra de plano e créditos
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.user import User
from models.credit import Credit
from models.plan import Plan
from extensions import db

@plans_bp.route('/plans/purchase', methods=['POST'])
@jwt_required()
def purchase_plan():
    data = request.json
    plan_id = data.get('plan_id')
    user_id = get_jwt_identity()
    plan = Plan.query.get(plan_id)
    if not plan:
        return jsonify({'error': 'Plano não encontrado'}), 404
    # Exemplo: cliente "ganha" 50.000 créditos, sistema compra 35% disso
    display_credits = data.get('display_credits', 50000)  # pode vir do frontend ou do plano
    real_credits = int(display_credits * 0.35)
    # Atualiza ou cria saldo de créditos do cliente
    credit = Credit.query.filter_by(user_id=user_id).first()
    if not credit:
        credit = Credit(user_id=user_id, credits=display_credits)
        db.session.add(credit)
    else:
        credit.credits += display_credits
    db.session.commit()
    # Aqui você pode registrar o débito de créditos "reais" do projeto, se desejar
    return jsonify({
        'msg': 'Plano adquirido com sucesso',
        'plan': plan.name,
        'display_credits': display_credits,
        'real_credits_purchased': real_credits,
        'user_id': user_id
    })