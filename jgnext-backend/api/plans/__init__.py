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