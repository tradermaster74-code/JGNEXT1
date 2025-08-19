"""
API de Gerenciamento de Créditos
Endpoints para sistema de créditos como MGX.dev
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.credit_system import CreditManager, UserSubscription, CreditTransaction, PlanType
from extensions import db

credits_bp = Blueprint('credits', __name__, url_prefix='/api/credits')

@credits_bp.route('/balance', methods=['GET'])
@jwt_required()
def get_credit_balance():
    """Retorna saldo de créditos do usuário"""
    try:
        user_id = get_jwt_identity()
        summary = CreditManager.get_user_credit_summary(user_id)
        
        return jsonify({
            'success': True,
            'balance': summary
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@credits_bp.route('/plans', methods=['GET'])
def get_available_plans():
    """Lista planos disponíveis (como MGX.dev)"""
    plans = []
    
    for plan_type, config in CreditManager.PLAN_CONFIGS.items():
        plans.append({
            'id': plan_type.value,
            'name': config['name'],
            'price': config['price'],
            'monthly_credits': config['monthly_credits'],
            'daily_credits': config['daily_credits'],
            'features': _get_plan_features(plan_type),
            'recommended': plan_type == PlanType.PRO70  # Destaca Pro70
        })
    
    return jsonify({
        'plans': plans,
        'currency': 'USD'
    })

def _get_plan_features(plan_type: PlanType) -> list:
    """Retorna features por plano"""
    base_features = [
        'Equipe de IA multi-agente',
        'Desenvolvimento conversacional',
        'Deploy automático',
        'Código exportável'
    ]
    
    if plan_type == PlanType.FREE:
        return base_features + [
            'Projetos limitados',
            'Suporte por email'
        ]
    elif plan_type == PlanType.PRO20:
        return base_features + [
            'Projetos ilimitados',
            'Suporte prioritário',
            'Integrações básicas'
        ]
    elif plan_type == PlanType.PRO70:
        return base_features + [
            'Projetos ilimitados',
            'Suporte prioritário',
            'Integrações avançadas',
            'Backup automático',
            'Analytics detalhado'
        ]
    elif plan_type == PlanType.PRO200:
        return base_features + [
            'Tudo do Pro70',
            'Equipe dedicada',
            'SLA garantido',
            'Custom domains',
            'White-label'
        ]
    elif plan_type == PlanType.PRO500:
        return base_features + [
            'Tudo do Pro200',
            'Enterprise support',
            'On-premise deployment',
            'Custom integrations',
            'Dedicated account manager'
        ]
    
    return base_features

@credits_bp.route('/usage/history', methods=['GET'])
@jwt_required()
def get_usage_history():
    """Histórico de uso de créditos"""
    try:
        user_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        transactions = CreditTransaction.query.filter_by(user_id=user_id)\
            .order_by(CreditTransaction.created_at.desc())\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'success': True,
            'transactions': [t.to_dict() for t in transactions.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': transactions.total,
                'pages': transactions.pages
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@credits_bp.route('/estimate', methods=['POST'])
def estimate_project_cost():
    """Estima custo de um projeto"""
    try:
        data = request.json
        project_type = data.get('type', 'website')
        complexity = data.get('complexity', 'medium')
        features = data.get('features', [])
        
        # Custo base
        base_operation = f'create_{project_type}'
        base_cost = CreditManager.calculate_operation_cost(base_operation, complexity)
        
        # Custo adicional por features
        feature_costs = {
            'payment': 25000,
            'login': 15000,
            'admin': 20000,
            'blog': 10000,
            'gallery': 8000,
            'search': 12000,
            'newsletter': 5000
        }
        
        additional_cost = sum(feature_costs.get(feature, 0) for feature in features)
        total_cost = base_cost + additional_cost
        
        return jsonify({
            'success': True,
            'estimate': {
                'base_cost': base_cost,
                'additional_cost': additional_cost,
                'total_cost': total_cost,
                'breakdown': {
                    'project_type': project_type,
                    'complexity': complexity,
                    'features': features,
                    'feature_costs': {f: feature_costs.get(f, 0) for f in features}
                }
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
