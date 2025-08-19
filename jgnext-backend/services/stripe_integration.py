#!/usr/bin/env python3
"""
💳 JGNEXT - Integração Real do Stripe
Sistema completo de pagamentos com planos reais e webhooks
"""

import stripe
import os
import json
import logging
from datetime import datetime
from decimal import Decimal
from flask import Blueprint, request, jsonify, current_app
from extensions import db
from models.tenant import Tenant
from services.ai_credit_manager import ai_credit_manager

# Configurar Stripe
stripe.api_key = os.getenv('STRIPE_SECRET_KEY', 'sk_test_...')  # Usar chave real em produção

# Blueprint para Stripe
stripe_real_bp = Blueprint('stripe_real', __name__, url_prefix='/api/stripe')

class JGNEXTStripeManager:
    """Gerenciador completo do Stripe para JGNEXT"""
    
    # Planos reais do Stripe com price_ids fornecidos
    PLANS = {
        'starter': {
            'name': 'Starter Mensal',
            'price_id': 'price_1NtQ1sLkCXHTxj2GsUtWpvKj',
            'amount': 2900,  # $29.00
            'currency': 'usd',
            'features': [
                '3 Agentes IA',
                '10.000 tokens/mês',
                'Suporte básico',
                'Dashboard básico'
            ],
            'limits': {
                'agents': 3,
                'monthly_tokens': 10000,
                'storage_gb': 1
            }
        },
        'professional': {
            'name': 'Profissional Mensal',
            'price_id': 'price_1NtQ2kLkCXHTxj2GDoWbWcpJ',
            'amount': 7900,  # $79.00
            'currency': 'usd',
            'features': [
                '10 Agentes IA',
                '50.000 tokens/mês',
                'Suporte prioritário',
                'Analytics avançado',
                'Integrações API'
            ],
            'limits': {
                'agents': 10,
                'monthly_tokens': 50000,
                'storage_gb': 5
            }
        },
        'business': {
            'name': 'Empresarial Mensal',
            'price_id': 'price_1NtQ3GLkCXHTxj2G7Rz1GKL6',
            'amount': 19900,  # $199.00
            'currency': 'usd',
            'features': [
                '25 Agentes IA',
                '200.000 tokens/mês',
                'Suporte 24/7',
                'White-label',
                'Subdomínio personalizado',
                'Backup automático'
            ],
            'limits': {
                'agents': 25,
                'monthly_tokens': 200000,
                'storage_gb': 20
            }
        },
        'advanced': {
            'name': 'Avançado Mensal',
            'price_id': 'price_1NtQ3vLkCXHTxj2GsRHeq1Ed',
            'amount': 49900,  # $499.00
            'currency': 'usd',
            'features': [
                '100 Agentes IA',
                '1.000.000 tokens/mês',
                'Suporte dedicado',
                'Implementação personalizada',
                'SLA 99.9%',
                'Acesso a APIs premium'
            ],
            'limits': {
                'agents': 100,
                'monthly_tokens': 1000000,
                'storage_gb': 100
            }
        },
        'enterprise': {
            'name': 'Enterprise',
            'price_id': None,  # Via contato
            'amount': None,
            'currency': 'usd',
            'features': [
                'Agentes ilimitados',
                'Tokens ilimitados',
                'Suporte 24/7 dedicado',
                'Infraestrutura dedicada',
                'Customização completa',
                'Contrato anual'
            ],
            'limits': {
                'agents': -1,  # Ilimitado
                'monthly_tokens': -1,
                'storage_gb': -1
            }
        }
    }
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.webhook_secret = os.getenv('STRIPE_WEBHOOK_SECRET')
    
    def create_checkout_session(self, plan_key: str, tenant_id: str, 
                               success_url: str, cancel_url: str) -> Dict:
        """Cria sessão de checkout do Stripe"""
        
        try:
            plan = self.PLANS.get(plan_key)
            
            if not plan or not plan['price_id']:
                return {
                    'success': False,
                    'error': 'Plano inválido ou Enterprise (contato necessário)'
                }
            
            # Criar sessão de checkout
            session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=[{
                    'price': plan['price_id'],
                    'quantity': 1,
                }],
                mode='subscription',  # Assinatura recorrente
                success_url=f"{success_url}?session_id={{CHECKOUT_SESSION_ID}}",
                cancel_url=cancel_url,
                metadata={
                    'tenant_id': tenant_id,
                    'plan_key': plan_key,
                    'jgnext_integration': 'true'
                },
                subscription_data={
                    'metadata': {
                        'tenant_id': tenant_id,
                        'plan_key': plan_key
                    }
                },
                allow_promotion_codes=True,  # Permitir cupons
                billing_address_collection='required',
                customer_email=None  # Será preenchido pelo cliente
            )
            
            self.logger.info(f"✅ Checkout criado para {tenant_id} - Plano: {plan_key}")
            
            return {
                'success': True,
                'checkout_url': session.url,
                'session_id': session.id,
                'plan': plan,
                'amount': plan['amount']
            }
            
        except stripe.error.StripeError as e:
            self.logger.error(f"❌ Erro Stripe: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        except Exception as e:
            self.logger.error(f"❌ Erro geral: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def handle_webhook(self, payload: str, signature: str) -> Dict:
        """Processa webhooks do Stripe"""
        
        try:
            # Verificar assinatura do webhook
            event = stripe.Webhook.construct_event(
                payload, signature, self.webhook_secret
            )
            
            self.logger.info(f"📡 Webhook recebido: {event['type']}")
            
            # Processar diferentes tipos de eventos
            if event['type'] == 'checkout.session.completed':
                return self._handle_checkout_completed(event['data']['object'])
            
            elif event['type'] == 'invoice.payment_succeeded':
                return self._handle_payment_succeeded(event['data']['object'])
            
            elif event['type'] == 'invoice.payment_failed':
                return self._handle_payment_failed(event['data']['object'])
            
            elif event['type'] == 'customer.subscription.updated':
                return self._handle_subscription_updated(event['data']['object'])
            
            elif event['type'] == 'customer.subscription.deleted':
                return self._handle_subscription_canceled(event['data']['object'])
            
            else:
                self.logger.info(f"⚪ Evento não processado: {event['type']}")
                return {'success': True, 'processed': False}
                
        except stripe.error.SignatureVerificationError as e:
            self.logger.error(f"❌ Assinatura webhook inválida: {e}")
            return {'success': False, 'error': 'Invalid signature'}
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao processar webhook: {e}")
            return {'success': False, 'error': str(e)}
    
    def _handle_checkout_completed(self, session) -> Dict:
        """Processa checkout completado"""
        
        try:
            tenant_id = session['metadata'].get('tenant_id')
            plan_key = session['metadata'].get('plan_key')
            subscription_id = session.get('subscription')
            
            self.logger.info(f"🎉 Checkout completado: {tenant_id} - {plan_key}")
            
            # Buscar dados da assinatura
            subscription = stripe.Subscription.retrieve(subscription_id)
            amount_paid = subscription['items']['data'][0]['price']['unit_amount'] / 100  # Converter centavos
            
            # Processar pagamento para créditos IA (35% do valor)
            credit_result = ai_credit_manager.process_payment_to_credits({
                'tenant_id': tenant_id,
                'amount_paid': Decimal(str(amount_paid)),
                'currency': 'usd',
                'stripe_payment_id': session['payment_intent'],
                'plan_name': plan_key
            })
            
            # Atualizar tenant com plano ativo
            self._activate_tenant_plan(tenant_id, plan_key, subscription_id)
            
            # Criar/liberar subdomínio
            subdomain_result = self._setup_tenant_subdomain(tenant_id)
            
            return {
                'success': True,
                'tenant_id': tenant_id,
                'plan_activated': plan_key,
                'credits_purchased': credit_result.get('credits_purchased', 0),
                'subdomain': subdomain_result.get('subdomain'),
                'subscription_id': subscription_id
            }
            
        except Exception as e:
            self.logger.error(f"❌ Erro no checkout: {e}")
            return {'success': False, 'error': str(e)}
    
    def _handle_payment_succeeded(self, invoice) -> Dict:
        """Processa pagamento recorrente bem-sucedido"""
        
        try:
            subscription_id = invoice['subscription']
            subscription = stripe.Subscription.retrieve(subscription_id)
            
            tenant_id = subscription['metadata'].get('tenant_id')
            plan_key = subscription['metadata'].get('plan_key')
            amount_paid = invoice['amount_paid'] / 100
            
            self.logger.info(f"💰 Pagamento recorrente: {tenant_id} - ${amount_paid}")
            
            # Processar renovação de créditos IA
            credit_result = ai_credit_manager.process_payment_to_credits({
                'tenant_id': tenant_id,
                'amount_paid': Decimal(str(amount_paid)),
                'currency': 'usd',
                'stripe_payment_id': invoice['payment_intent'],
                'plan_name': plan_key
            })
            
            # Renovar limites do plano
            self._renew_tenant_limits(tenant_id, plan_key)
            
            return {
                'success': True,
                'type': 'recurring_payment',
                'tenant_id': tenant_id,
                'credits_added': credit_result.get('credits_purchased', 0)
            }
            
        except Exception as e:
            self.logger.error(f"❌ Erro no pagamento recorrente: {e}")
            return {'success': False, 'error': str(e)}
    
    def _handle_payment_failed(self, invoice) -> Dict:
        """Processa falha de pagamento"""
        
        try:
            subscription_id = invoice['subscription']
            subscription = stripe.Subscription.retrieve(subscription_id)
            tenant_id = subscription['metadata'].get('tenant_id')
            
            self.logger.warning(f"⚠️ Pagamento falhou: {tenant_id}")
            
            # Suspender funcionalidades premium temporariamente
            self._suspend_tenant_premium_features(tenant_id)
            
            # Notificar admin
            self._notify_payment_failure(tenant_id, invoice['amount_due'] / 100)
            
            return {
                'success': True,
                'type': 'payment_failed',
                'tenant_id': tenant_id,
                'action': 'premium_suspended'
            }
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao processar falha: {e}")
            return {'success': False, 'error': str(e)}
    
    def _activate_tenant_plan(self, tenant_id: str, plan_key: str, subscription_id: str):
        """Ativa plano do tenant"""
        
        try:
            tenant = Tenant.query.filter_by(id=tenant_id).first()
            
            if tenant:
                plan = self.PLANS[plan_key]
                
                # Atualizar dados do tenant
                tenant.subscription_plan = plan_key
                tenant.subscription_id = subscription_id
                tenant.subscription_status = 'active'
                tenant.plan_limits = json.dumps(plan['limits'])
                tenant.plan_activated_at = datetime.utcnow()
                
                # Resetar contadores mensais
                tenant.monthly_tokens_used = 0
                tenant.monthly_reset_date = datetime.utcnow().replace(day=1)
                
                db.session.commit()
                
                self.logger.info(f"✅ Plano {plan_key} ativado para {tenant_id}")
                
            else:
                self.logger.warning(f"⚠️ Tenant {tenant_id} não encontrado")
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao ativar plano: {e}")
    
    def _setup_tenant_subdomain(self, tenant_id: str) -> Dict:
        """Configura subdomínio do tenant"""
        
        try:
            # Gerar subdomínio baseado no tenant_id
            subdomain = f"empresa{tenant_id[:8]}.jgnext.com"
            
            # Atualizar tenant com subdomínio
            tenant = Tenant.query.filter_by(id=tenant_id).first()
            if tenant:
                tenant.custom_domain = subdomain
                tenant.domain_active = True
                db.session.commit()
            
            # TODO: Configurar DNS automático
            # - Adicionar registro CNAME no provedor DNS
            # - Configurar certificado SSL
            # - Atualizar nginx/proxy reverso
            
            self.logger.info(f"🌐 Subdomínio configurado: {subdomain}")
            
            return {
                'success': True,
                'subdomain': subdomain,
                'status': 'configured'
            }
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao configurar subdomínio: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _renew_tenant_limits(self, tenant_id: str, plan_key: str):
        """Renova limites mensais do tenant"""
        
        try:
            tenant = Tenant.query.filter_by(id=tenant_id).first()
            
            if tenant:
                # Resetar contadores mensais
                tenant.monthly_tokens_used = 0
                tenant.monthly_reset_date = datetime.utcnow()
                
                # Aplicar novos limites se plano mudou
                plan = self.PLANS[plan_key]
                tenant.plan_limits = json.dumps(plan['limits'])
                
                db.session.commit()
                
                self.logger.info(f"🔄 Limites renovados para {tenant_id}")
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao renovar limites: {e}")
    
    def _suspend_tenant_premium_features(self, tenant_id: str):
        """Suspende funcionalidades premium por falha de pagamento"""
        
        try:
            tenant = Tenant.query.filter_by(id=tenant_id).first()
            
            if tenant:
                tenant.subscription_status = 'payment_failed'
                tenant.premium_features_active = False
                
                # Aplicar limites básicos
                basic_limits = {
                    'agents': 1,
                    'monthly_tokens': 1000,
                    'storage_gb': 0.1
                }
                tenant.plan_limits = json.dumps(basic_limits)
                
                db.session.commit()
                
                self.logger.info(f"⛔ Funcionalidades premium suspensas: {tenant_id}")
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao suspender premium: {e}")
    
    def _notify_payment_failure(self, tenant_id: str, amount: float):
        """Notifica admin sobre falha de pagamento"""
        
        try:
            # Log crítico
            self.logger.critical(f"🚨 PAGAMENTO FALHOU: {tenant_id} - ${amount}")
            
            # Salvar no banco de alertas
            db.engine.execute("""
                INSERT INTO admin_alerts (tenant_id, alert_type, message, severity, created_at)
                VALUES (?, ?, ?, ?, ?)
            """, (
                tenant_id,
                'payment_failed',
                f'Falha no pagamento de ${amount} para tenant {tenant_id}',
                'high',
                datetime.utcnow()
            ))
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao notificar falha: {e}")

# Instância global
stripe_manager = JGNEXTStripeManager()

# Rotas da API

@stripe_real_bp.route('/create-checkout', methods=['POST'])
def create_checkout():
    """Cria sessão de checkout do Stripe"""
    
    try:
        data = request.get_json()
        
        required_fields = ['plan', 'tenant_id']
        if not all(field in data for field in required_fields):
            return jsonify({
                'error': 'Campos obrigatórios: plan, tenant_id'
            }), 400
        
        plan_key = data['plan']
        tenant_id = data['tenant_id']
        
        # URLs de redirecionamento
        base_url = request.host_url.rstrip('/')
        success_url = data.get('success_url', f"{base_url}/payment/success")
        cancel_url = data.get('cancel_url', f"{base_url}/payment/cancel")
        
        # Criar checkout
        result = stripe_manager.create_checkout_session(
            plan_key=plan_key,
            tenant_id=tenant_id,
            success_url=success_url,
            cancel_url=cancel_url
        )
        
        if result['success']:
            return jsonify(result)
        else:
            return jsonify(result), 400
            
    except Exception as e:
        current_app.logger.error(f"❌ Erro no checkout: {e}")
        return jsonify({'error': str(e)}), 500

@stripe_real_bp.route('/webhook', methods=['POST'])
def stripe_webhook():
    """Endpoint para webhooks do Stripe"""
    
    try:
        payload = request.get_data()
        signature = request.headers.get('Stripe-Signature')
        
        if not signature:
            return jsonify({'error': 'Missing signature'}), 400
        
        # Processar webhook
        result = stripe_manager.handle_webhook(payload, signature)
        
        if result['success']:
            return jsonify(result)
        else:
            return jsonify(result), 400
            
    except Exception as e:
        current_app.logger.error(f"❌ Erro no webhook: {e}")
        return jsonify({'error': str(e)}), 500

@stripe_real_bp.route('/plans', methods=['GET'])
def get_plans():
    """Lista planos disponíveis"""
    
    try:
        plans = {}
        
        for key, plan in stripe_manager.PLANS.items():
            plans[key] = {
                'name': plan['name'],
                'amount': plan['amount'],
                'currency': plan['currency'],
                'features': plan['features'],
                'limits': plan['limits'],
                'has_price_id': plan['price_id'] is not None
            }
        
        return jsonify({
            'success': True,
            'plans': plans,
            'total_plans': len(plans)
        })
        
    except Exception as e:
        current_app.logger.error(f"❌ Erro ao buscar planos: {e}")
        return jsonify({'error': str(e)}), 500

@stripe_real_bp.route('/subscription/<tenant_id>', methods=['GET'])
def get_subscription_status(tenant_id):
    """Retorna status da assinatura do tenant"""
    
    try:
        tenant = Tenant.query.filter_by(id=tenant_id).first()
        
        if not tenant:
            return jsonify({'error': 'Tenant não encontrado'}), 404
        
        # Buscar dados do Stripe se tiver subscription_id
        stripe_data = None
        if hasattr(tenant, 'subscription_id') and tenant.subscription_id:
            try:
                subscription = stripe.Subscription.retrieve(tenant.subscription_id)
                stripe_data = {
                    'status': subscription['status'],
                    'current_period_end': subscription['current_period_end'],
                    'cancel_at_period_end': subscription['cancel_at_period_end']
                }
            except stripe.error.StripeError:
                pass
        
        return jsonify({
            'success': True,
            'tenant_id': tenant_id,
            'subscription_plan': getattr(tenant, 'subscription_plan', 'free'),
            'subscription_status': getattr(tenant, 'subscription_status', 'inactive'),
            'plan_limits': json.loads(getattr(tenant, 'plan_limits', '{}')),
            'ai_credits': getattr(tenant, 'ai_credits', 0),
            'monthly_tokens_used': getattr(tenant, 'monthly_tokens_used', 0),
            'stripe_data': stripe_data
        })
        
    except Exception as e:
        current_app.logger.error(f"❌ Erro ao buscar assinatura: {e}")
        return jsonify({'error': str(e)}), 500
