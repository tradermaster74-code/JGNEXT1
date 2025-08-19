"""
🌐 ROTAS API - SISTEMAS EXTERNOS E AUTOMAÇÃO
=========================================

APIs REST para gerenciamento de sistemas externos e automação
"""

from flask import Blueprint, request, jsonify
from services.external_systems_manager import external_systems_manager
from services.integration_automator import integration_automator
import asyncio
import uuid
from datetime import datetime

# Blueprint para sistemas externos
external_systems_bp = Blueprint('external_systems', __name__, url_prefix='/api/external-systems')

# ENDPOINTS - GESTÃO DE PAGAMENTOS

@external_systems_bp.route('/payment/create-subscription', methods=['POST'])
def create_subscription():
    """Cria plano de assinatura automaticamente"""
    
    try:
        data = request.get_json()
        
        platform = data.get('platform', 'mercado_pago')
        plan_config = data.get('plan_config', {})
        client_config = data.get('client_config', {})
        
        if platform == 'mercado_pago':
            result = external_systems_manager.create_subscription_plan_mercado_pago(plan_config)
        elif platform == 'stripe':
            result = external_systems_manager.create_subscription_plan_stripe(plan_config)
        else:
            return jsonify({
                'success': False,
                'error': 'Plataforma não suportada'
            }), 400
        
        # Se automação está habilitada, criar assinatura para cliente específico
        if client_config.get('client_id') and result.get('success'):
            client_config['plan_type'] = plan_config.get('plan_type', 'premium')
            
            if platform == 'mercado_pago':
                auto_result = asyncio.run(
                    integration_automator.auto_create_mercado_pago_subscription(client_config)
                )
            elif platform == 'stripe':
                auto_result = asyncio.run(
                    integration_automator.auto_create_stripe_subscription(client_config)
                )
            
            result['client_subscription'] = auto_result
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@external_systems_bp.route('/payment/subscriptions', methods=['GET'])
def list_subscriptions():
    """Lista todas as assinaturas ativas"""
    
    try:
        platform = request.args.get('platform')
        client_id = request.args.get('client_id')
        
        # Buscar assinaturas baseado nos filtros
        subscriptions = []
        
        # Implementar busca nas assinaturas salvas
        # Por enquanto retorna exemplo
        
        return jsonify({
            'success': True,
            'subscriptions': subscriptions,
            'total': len(subscriptions)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ENDPOINTS - MONITORAMENTO DE VPS

@external_systems_bp.route('/vps/monitor', methods=['POST'])
def monitor_vps():
    """Monitora saúde de VPS"""
    
    try:
        data = request.get_json()
        vps_config = data.get('vps_config', {})
        
        health_data = external_systems_manager.monitor_vps_health(vps_config)
        
        return jsonify({
            'success': True,
            'health_data': health_data
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@external_systems_bp.route('/vps/monitor-client/<client_id>', methods=['POST'])
def monitor_client_vps(client_id):
    """Monitora VPS de um cliente específico"""
    
    try:
        result = asyncio.run(integration_automator.auto_monitor_client_vps(client_id))
        
        return jsonify({
            'success': True,
            'monitoring_result': result
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@external_systems_bp.route('/vps/health-status', methods=['GET'])
def get_vps_health_status():
    """Retorna status de saúde de todas as VPS"""
    
    try:
        # Buscar dados de saúde salvos
        health_summary = {
            'total_vps': 0,
            'healthy': 0,
            'warning': 0,
            'critical': 0,
            'systems': []
        }
        
        for vps_id, health_data in external_systems_manager.health_checks.items():
            health_summary['total_vps'] += 1
            status = health_data.get('status', 'unknown')
            
            if status == 'healthy':
                health_summary['healthy'] += 1
            elif status == 'warning':
                health_summary['warning'] += 1
            elif status == 'critical':
                health_summary['critical'] += 1
            
            health_summary['systems'].append({
                'vps_id': vps_id,
                'status': status,
                'last_check': health_data.get('timestamp'),
                'alerts': len(health_data.get('alerts', []))
            })
        
        return jsonify({
            'success': True,
            'health_summary': health_summary
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ENDPOINTS - CRÉDITOS DE IA

@external_systems_bp.route('/ai-credits/purchase', methods=['POST'])
def purchase_ai_credits():
    """Compra créditos de IA automaticamente"""
    
    try:
        data = request.get_json()
        
        provider = data.get('provider', 'openai')
        amount = data.get('amount', 100)
        
        result = external_systems_manager.auto_purchase_ai_credits(provider, amount)
        
        return jsonify({
            'success': True,
            'purchase_result': result
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@external_systems_bp.route('/ai-credits/auto-manage', methods=['POST'])
def auto_manage_ai_credits():
    """Gerencia automaticamente créditos de IA para todos os clientes"""
    
    try:
        result = asyncio.run(integration_automator.auto_manage_ai_credits())
        
        return jsonify({
            'success': True,
            'management_result': result
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@external_systems_bp.route('/ai-credits/usage', methods=['GET'])
def get_ai_credits_usage():
    """Retorna uso de créditos de IA"""
    
    try:
        client_id = request.args.get('client_id')
        provider = request.args.get('provider')
        
        usage_data = external_systems_manager.monitor_ai_credit_usage()
        
        # Filtrar por cliente ou provedor se especificado
        if client_id:
            # Implementar filtro por cliente
            pass
            
        if provider:
            usage_data['providers'] = {
                k: v for k, v in usage_data['providers'].items() 
                if k == provider
            }
        
        return jsonify({
            'success': True,
            'usage_data': usage_data
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ENDPOINTS - DASHBOARD E MONITORAMENTO

@external_systems_bp.route('/dashboard/real-time', methods=['GET'])
def get_real_time_dashboard():
    """Retorna dados do dashboard em tempo real"""
    
    try:
        dashboard_data = external_systems_manager.get_real_time_dashboard_data()
        
        return jsonify({
            'success': True,
            'dashboard': dashboard_data
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@external_systems_bp.route('/dashboard/automation', methods=['GET'])
def get_automation_dashboard():
    """Retorna dados do dashboard de automação"""
    
    try:
        automation_dashboard = integration_automator.get_automation_dashboard()
        
        return jsonify({
            'success': True,
            'automation_dashboard': automation_dashboard
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@external_systems_bp.route('/systems/health-check', methods=['GET'])
def health_check_all_systems():
    """Verifica saúde de todos os sistemas externos"""
    
    try:
        # Forçar verificação de saúde
        external_systems_manager._check_all_systems_health()
        
        # Retornar status atual
        systems_status = {}
        for system_name, system in external_systems_manager.systems.items():
            systems_status[system_name] = {
                'name': system.name,
                'type': system.type,
                'status': system.status,
                'last_check': system.last_check.isoformat() if system.last_check else None
            }
        
        return jsonify({
            'success': True,
            'systems_status': systems_status,
            'total_systems': len(systems_status),
            'healthy_systems': len([s for s in systems_status.values() if s['status'] == 'healthy'])
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ENDPOINTS - CONFIGURAÇÃO E AUTOMAÇÃO

@external_systems_bp.route('/automation/rules', methods=['GET'])
def get_automation_rules():
    """Retorna regras de automação"""
    
    try:
        return jsonify({
            'success': True,
            'automation_rules': integration_automator.automation_rules
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@external_systems_bp.route('/automation/rules', methods=['PUT'])
def update_automation_rules():
    """Atualiza regras de automação"""
    
    try:
        data = request.get_json()
        
        # Atualizar regras
        for category, rules in data.items():
            if category in integration_automator.automation_rules:
                integration_automator.automation_rules[category].update(rules)
        
        return jsonify({
            'success': True,
            'message': 'Regras de automação atualizadas',
            'automation_rules': integration_automator.automation_rules
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@external_systems_bp.route('/client/<client_id>/systems', methods=['POST'])
def add_client_system():
    """Adiciona sistema para monitoramento de cliente"""
    
    try:
        client_id = request.view_args['client_id']
        data = request.get_json()
        
        system_config = data.get('system_config', {})
        system_id = system_config.get('id', str(uuid.uuid4()))
        
        # Adicionar sistema ao cliente
        if client_id not in integration_automator.client_systems:
            integration_automator.client_systems[client_id] = {}
        
        integration_automator.client_systems[client_id][system_id] = system_config
        
        return jsonify({
            'success': True,
            'client_id': client_id,
            'system_id': system_id,
            'message': 'Sistema adicionado para monitoramento'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@external_systems_bp.route('/client/<client_id>/systems', methods=['GET'])
def get_client_systems(client_id):
    """Lista sistemas de um cliente"""
    
    try:
        client_systems = integration_automator.client_systems.get(client_id, {})
        
        return jsonify({
            'success': True,
            'client_id': client_id,
            'systems': client_systems,
            'total_systems': len(client_systems)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ENDPOINTS - WEBHOOKS

@external_systems_bp.route('/webhooks/mercado-pago', methods=['POST'])
def mercado_pago_webhook():
    """Webhook para notificações do Mercado Pago"""
    
    try:
        data = request.get_json()
        
        # Processar notificação do Mercado Pago
        notification_type = data.get('type')
        
        if notification_type == 'payment':
            # Processar pagamento
            payment_id = data.get('data', {}).get('id')
            # Implementar processamento do pagamento
            
        elif notification_type == 'subscription':
            # Processar assinatura
            subscription_id = data.get('data', {}).get('id')
            # Implementar processamento da assinatura
        
        return jsonify({'success': True})
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@external_systems_bp.route('/webhooks/stripe', methods=['POST'])
def stripe_webhook():
    """Webhook para notificações do Stripe"""
    
    try:
        data = request.get_json()
        
        # Processar notificação do Stripe
        event_type = data.get('type')
        
        if event_type == 'invoice.payment_succeeded':
            # Processar pagamento bem-sucedido
            pass
        elif event_type == 'customer.subscription.updated':
            # Processar atualização de assinatura
            pass
        
        return jsonify({'success': True})
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == "__main__":
    print("🌐 JGNEXT External Systems API - Rotas Configuradas!")
    print("📊 Endpoints Disponíveis:")
    print("   💰 /api/external-systems/payment/* - Gestão de pagamentos")
    print("   🖥️ /api/external-systems/vps/* - Monitoramento de VPS")
    print("   🤖 /api/external-systems/ai-credits/* - Gestão de créditos IA")
    print("   📈 /api/external-systems/dashboard/* - Dashboards em tempo real")
    print("   ⚙️ /api/external-systems/automation/* - Configuração de automação")
    print("   👤 /api/external-systems/client/* - Gestão de sistemas de clientes")
    print("   🔗 /api/external-systems/webhooks/* - Webhooks de integração")
