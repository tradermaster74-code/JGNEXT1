"""
🤖 API DE CRÉDITOS DE IA - JGNEXT
===============================
Endpoints para gerenciar créditos e monitoramento de IA
"""

from flask import Blueprint, request, jsonify
from services.ai_credits_manager import ai_credits_manager
from functools import wraps
import jwt
from config import Config

ai_credits_bp = Blueprint('ai_credits', __name__)

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'error': 'Token é obrigatório'}), 401
        try:
            if token.startswith('Bearer '):
                token = token[7:]
            data = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
            current_user_id = data['user_id']
        except:
            return jsonify({'error': 'Token inválido'}), 401
        return f(current_user_id, *args, **kwargs)
    return decorated

@ai_credits_bp.route('/ai-credits/dashboard', methods=['GET'])
def get_ai_dashboard():
    """Obtém dados do dashboard de IA para o cockpit"""
    try:
        dashboard_data = ai_credits_manager.get_ai_dashboard_data()
        return jsonify({
            'success': True,
            'data': dashboard_data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@ai_credits_bp.route('/ai-credits/user/<user_id>', methods=['GET'])
def get_user_credits(user_id):
    """Obtém créditos de um usuário específico"""
    try:
        credits_info = ai_credits_manager.get_user_credits(user_id)
        return jsonify({
            'success': True,
            'data': credits_info
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@ai_credits_bp.route('/ai-credits/user', methods=['POST'])
def create_user_credits():
    """Cria conta de créditos para novo usuário"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        plan_id = data.get('plan_id')
        
        if not user_id or not plan_id:
            return jsonify({
                'success': False,
                'error': 'user_id e plan_id são obrigatórios'
            }), 400
        
        result = ai_credits_manager.create_user_credits(user_id, plan_id)
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@ai_credits_bp.route('/ai-credits/process-task', methods=['POST'])
@token_required
def process_ai_task(current_user_id):
    """Processa uma tarefa de IA e deduz créditos"""
    try:
        data = request.get_json()
        task = data.get('task', '')
        context = data.get('context', '')
        task_type = data.get('task_type', 'general')
        
        # Obter melhor provedor de IA
        ai_recommendation = ai_credits_manager.get_best_ai_provider(
            current_user_id, task, context
        )
        
        if 'error' in ai_recommendation:
            return jsonify({
                'success': False,
                'error': ai_recommendation['error'],
                'action': ai_recommendation.get('action')
            }), 400
        
        # Simular processamento (aqui seria a chamada real para a IA)
        estimated_tokens = ai_recommendation['estimated_tokens']
        
        # Deduzir créditos
        deduction_result = ai_credits_manager.deduct_credits(
            current_user_id,
            ai_recommendation['provider'],
            estimated_tokens,
            task_type,
            ai_recommendation['complexity']
        )
        
        return jsonify({
            'success': True,
            'ai_provider': ai_recommendation['provider'],
            'complexity': ai_recommendation['complexity'],
            'tokens_used': estimated_tokens,
            'credits_deducted': deduction_result['credits_deducted'],
            'cost_brl': deduction_result['cost_brl'],
            'is_free': ai_recommendation['provider_info'].is_free
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@ai_credits_bp.route('/ai-credits/plans', methods=['GET'])
def get_plans():
    """Lista todos os planos disponíveis"""
    try:
        plans_data = {}
        for plan_id, plan in ai_credits_manager.plans.items():
            plans_data[plan_id] = {
                'plan_id': plan.plan_id,
                'plan_name': plan.plan_name,
                'plan_value': plan.plan_value,
                'total_credits': plan.total_credits,
                'ai_budget_percentage': plan.ai_budget_percentage,
                'ai_budget_value': plan.ai_budget_value,
                'credits_per_real': plan.credits_per_real
            }
        
        return jsonify({
            'success': True,
            'plans': plans_data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@ai_credits_bp.route('/ai-credits/providers', methods=['GET'])
def get_ai_providers():
    """Lista todos os provedores de IA"""
    try:
        providers_data = {}
        for provider_id, provider in ai_credits_manager.ai_providers.items():
            providers_data[provider_id] = {
                'name': provider.name,
                'is_free': provider.is_free,
                'cost_per_token': provider.cost_per_token,
                'daily_limit': provider.daily_limit,
                'monthly_limit': provider.monthly_limit,
                'status': provider.status
            }
        
        return jsonify({
            'success': True,
            'providers': providers_data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@ai_credits_bp.route('/ai-credits/stats/daily', methods=['GET'])
def get_daily_stats():
    """Obtém estatísticas diárias detalhadas"""
    try:
        import sqlite3
        from datetime import datetime, timedelta
        
        days = request.args.get('days', 7, type=int)
        
        conn = sqlite3.connect(ai_credits_manager.db_path)
        cursor = conn.cursor()
        
        # Últimos N dias
        dates = []
        for i in range(days):
            date = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
            dates.append(date)
        
        stats_by_date = {}
        for date in dates:
            cursor.execute('''
                SELECT ai_provider, total_requests, total_tokens, total_cost_brl,
                       free_requests, paid_requests
                FROM daily_stats WHERE date = ?
            ''', (date,))
            
            daily_data = cursor.fetchall()
            stats_by_date[date] = [
                {
                    'provider': row[0],
                    'requests': row[1],
                    'tokens': row[2],
                    'cost_brl': row[3],
                    'free_requests': row[4],
                    'paid_requests': row[5]
                }
                for row in daily_data
            ]
        
        conn.close()
        
        return jsonify({
            'success': True,
            'stats_by_date': stats_by_date
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@ai_credits_bp.route('/ai-credits/simulate-upgrade', methods=['POST'])
def simulate_plan_upgrade():
    """Simula upgrade de plano e calcula novos créditos"""
    try:
        data = request.get_json()
        current_plan = data.get('current_plan')
        new_plan = data.get('new_plan')
        
        if current_plan not in ai_credits_manager.plans or new_plan not in ai_credits_manager.plans:
            return jsonify({
                'success': False,
                'error': 'Plano inválido'
            }), 400
        
        current = ai_credits_manager.plans[current_plan]
        new = ai_credits_manager.plans[new_plan]
        
        upgrade_cost = new.plan_value - current.plan_value
        additional_credits = new.total_credits - current.total_credits
        additional_budget = new.ai_budget_value - current.ai_budget_value
        
        return jsonify({
            'success': True,
            'upgrade_simulation': {
                'current_plan': current.plan_name,
                'new_plan': new.plan_name,
                'upgrade_cost': upgrade_cost,
                'additional_credits': additional_credits,
                'additional_ai_budget': additional_budget,
                'total_credits_after': new.total_credits,
                'cost_per_additional_credit': upgrade_cost / additional_credits if additional_credits > 0 else 0
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
