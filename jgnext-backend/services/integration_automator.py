"""
🎯 JGNEXT INTEGRATION AUTOMATOR - AÇÕES AUTÔNOMAS
===============================================

Sistema de automação para integração e ações autônomas em sistemas externos
"""

import os
import requests
import json
import uuid
import asyncio
import aiohttp
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import subprocess
import schedule
import time
import boto3
import digitalocean
from google.cloud import compute_v1
import stripe as stripe_lib
import mercadopago

class JGNEXTIntegrationAutomator:
    """Automação completa para integrações externas"""
    
    def __init__(self):
        self.active_integrations = {}
        self.automation_rules = {}
        self.action_history = {}
        self.client_systems = {}
        
        # Configurar clientes de API
        self._setup_api_clients()
        
        # Configurar regras de automação
        self._setup_automation_rules()
    
    def _setup_api_clients(self):
        """Configura clientes de API para todos os serviços"""
        
        # Mercado Pago
        if os.getenv('MERCADO_PAGO_ACCESS_TOKEN'):
            self.mp_client = mercadopago.SDK(os.getenv('MERCADO_PAGO_ACCESS_TOKEN'))
        
        # Stripe
        if os.getenv('STRIPE_SECRET_KEY'):
            stripe_lib.api_key = os.getenv('STRIPE_SECRET_KEY')
            self.stripe_client = stripe_lib
        
        # AWS
        if os.getenv('AWS_ACCESS_KEY_ID'):
            self.aws_ec2 = boto3.client(
                'ec2',
                aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
                aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
                region_name=os.getenv('AWS_REGION', 'us-east-1')
            )
            
            self.aws_cloudwatch = boto3.client(
                'cloudwatch',
                aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
                aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
                region_name=os.getenv('AWS_REGION', 'us-east-1')
            )
        
        # DigitalOcean
        if os.getenv('DIGITAL_OCEAN_TOKEN'):
            self.do_client = digitalocean.Manager(token=os.getenv('DIGITAL_OCEAN_TOKEN'))
        
        # Google Cloud
        if os.getenv('GOOGLE_CLOUD_CREDENTIALS'):
            os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = os.getenv('GOOGLE_CLOUD_CREDENTIALS')
            self.gcp_compute = compute_v1.InstancesClient()
    
    def _setup_automation_rules(self):
        """Configura regras de automação"""
        
        self.automation_rules = {
            'payment_automation': {
                'auto_create_plans': True,
                'auto_process_payments': True,
                'auto_handle_refunds': True,
                'auto_suspend_on_failure': True
            },
            'infrastructure_automation': {
                'auto_scale_on_load': True,
                'auto_restart_on_failure': True,
                'auto_backup_on_schedule': True,
                'auto_update_security': True
            },
            'ai_credits_automation': {
                'auto_purchase_on_low': True,
                'auto_optimize_usage': True,
                'auto_switch_providers': True,
                'threshold_percentage': 20
            },
            'monitoring_automation': {
                'auto_alert_on_issues': True,
                'auto_create_tickets': True,
                'auto_escalate_critical': True,
                'auto_generate_reports': True
            }
        }
    
    # AUTOMAÇÃO DE PAGAMENTOS - MERCADO PAGO
    
    async def auto_create_mercado_pago_subscription(self, client_config: Dict[str, Any]) -> Dict[str, Any]:
        """Cria automaticamente assinatura no Mercado Pago para cliente"""
        
        client_id = client_config.get('client_id')
        plan_type = client_config.get('plan_type', 'premium')
        
        print(f"💰 Criando assinatura automática MP para cliente: {client_id}")
        
        # Configurações do plano baseado no tipo
        plan_configs = {
            'basic': {
                'amount': 97.00,
                'description': 'Plano Básico JGNEXT',
                'frequency': 1,
                'frequency_type': 'months'
            },
            'premium': {
                'amount': 297.00,
                'description': 'Plano Premium JGNEXT',
                'frequency': 1,
                'frequency_type': 'months'
            },
            'enterprise': {
                'amount': 997.00,
                'description': 'Plano Enterprise JGNEXT',
                'frequency': 1,
                'frequency_type': 'months'
            }
        }
        
        plan_config = plan_configs.get(plan_type, plan_configs['basic'])
        plan_config.update({
            'client_id': client_id,
            'external_id': f"jgnext_sub_{client_id}_{uuid.uuid4().hex[:8]}",
            'back_url': f"https://jgnext.com/payment/success?client_id={client_id}",
            'notification_url': f"https://jgnext.com/webhooks/mercado_pago"
        })
        
        try:
            # Criar assinatura usando SDK do Mercado Pago
            subscription_data = {
                "reason": plan_config['description'],
                "auto_recurring": {
                    "frequency": plan_config['frequency'],
                    "frequency_type": plan_config['frequency_type'],
                    "transaction_amount": plan_config['amount'],
                    "currency_id": "BRL"
                },
                "payer_email": client_config.get('email'),
                "back_url": plan_config['back_url'],
                "external_reference": plan_config['external_id']
            }
            
            subscription_response = self.mp_client.subscription().create(subscription_data)
            
            if subscription_response["status"] == 201:
                subscription = subscription_response["response"]
                
                # Salvar na base de dados
                await self._save_client_subscription(client_id, 'mercado_pago', subscription)
                
                # Registrar ação
                self._log_automation_action('mercado_pago_subscription_created', {
                    'client_id': client_id,
                    'subscription_id': subscription['id'],
                    'plan_type': plan_type,
                    'amount': plan_config['amount']
                })
                
                print(f"✅ Assinatura MP criada: {subscription['id']}")
                
                return {
                    'success': True,
                    'platform': 'mercado_pago',
                    'subscription_id': subscription['id'],
                    'payment_url': subscription['init_point'],
                    'client_id': client_id,
                    'plan_type': plan_type
                }
            else:
                print(f"❌ Erro ao criar assinatura MP: {subscription_response}")
                return {'success': False, 'error': subscription_response}
                
        except Exception as e:
            print(f"❌ Erro na automação MP: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    # AUTOMAÇÃO DE PAGAMENTOS - STRIPE
    
    async def auto_create_stripe_subscription(self, client_config: Dict[str, Any]) -> Dict[str, Any]:
        """Cria automaticamente assinatura no Stripe para cliente"""
        
        client_id = client_config.get('client_id')
        plan_type = client_config.get('plan_type', 'premium')
        
        print(f"💳 Criando assinatura automática Stripe para cliente: {client_id}")
        
        try:
            # 1. Criar ou buscar cliente no Stripe
            customer_data = {
                'email': client_config.get('email'),
                'name': client_config.get('name'),
                'metadata': {
                    'jgnext_client_id': client_id,
                    'plan_type': plan_type
                }
            }
            
            customer = self.stripe_client.Customer.create(**customer_data)
            
            # 2. Buscar ID do preço baseado no plano
            price_ids = {
                'basic': 'price_basic_monthly',
                'premium': 'price_premium_monthly',
                'enterprise': 'price_enterprise_monthly'
            }
            
            price_id = price_ids.get(plan_type, price_ids['premium'])
            
            # 3. Criar assinatura
            subscription = self.stripe_client.Subscription.create(
                customer=customer.id,
                items=[{'price': price_id}],
                payment_behavior='default_incomplete',
                expand=['latest_invoice.payment_intent'],
                metadata={
                    'jgnext_client_id': client_id,
                    'plan_type': plan_type
                }
            )
            
            # Salvar na base de dados
            await self._save_client_subscription(client_id, 'stripe', {
                'customer_id': customer.id,
                'subscription_id': subscription.id,
                'subscription': subscription
            })
            
            # Registrar ação
            self._log_automation_action('stripe_subscription_created', {
                'client_id': client_id,
                'customer_id': customer.id,
                'subscription_id': subscription.id,
                'plan_type': plan_type
            })
            
            print(f"✅ Assinatura Stripe criada: {subscription.id}")
            
            return {
                'success': True,
                'platform': 'stripe',
                'customer_id': customer.id,
                'subscription_id': subscription.id,
                'payment_intent_secret': subscription.latest_invoice.payment_intent.client_secret,
                'client_id': client_id,
                'plan_type': plan_type
            }
            
        except Exception as e:
            print(f"❌ Erro na automação Stripe: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    # MONITORAMENTO AUTÔNOMO DE VPS CLIENTES
    
    async def auto_monitor_client_vps(self, client_id: str) -> Dict[str, Any]:
        """Monitora automaticamente VPS de clientes"""
        
        print(f"🖥️ Monitoramento automático VPS cliente: {client_id}")
        
        client_systems = self.client_systems.get(client_id, {})
        monitoring_result = {
            'client_id': client_id,
            'timestamp': datetime.now().isoformat(),
            'systems_monitored': 0,
            'healthy_systems': 0,
            'systems_with_issues': 0,
            'actions_taken': [],
            'alerts_generated': []
        }
        
        for system_id, system_config in client_systems.items():
            try:
                # Monitorar sistema baseado no provedor
                provider = system_config.get('provider', '').lower()
                
                if provider == 'aws':
                    system_health = await self._monitor_aws_instance(system_config)
                elif provider == 'digitalocean':
                    system_health = await self._monitor_digitalocean_droplet(system_config)
                elif provider == 'google':
                    system_health = await self._monitor_google_instance(system_config)
                else:
                    system_health = await self._monitor_generic_vps(system_config)
                
                monitoring_result['systems_monitored'] += 1
                
                # Avaliar saúde e tomar ações
                if system_health.get('status') == 'healthy':
                    monitoring_result['healthy_systems'] += 1
                else:
                    monitoring_result['systems_with_issues'] += 1
                    
                    # Ações automáticas baseadas em problemas
                    actions = await self._take_automatic_vps_actions(
                        client_id, system_id, system_health, system_config
                    )
                    monitoring_result['actions_taken'].extend(actions)
                
                # Gerar alertas se necessário
                if system_health.get('alerts'):
                    monitoring_result['alerts_generated'].extend(system_health['alerts'])
                
            except Exception as e:
                print(f"❌ Erro ao monitorar sistema {system_id}: {str(e)}")
                monitoring_result['alerts_generated'].append({
                    'system_id': system_id,
                    'severity': 'error',
                    'message': f"Erro no monitoramento: {str(e)}"
                })
        
        # Salvar resultado do monitoramento
        await self._save_monitoring_result(client_id, monitoring_result)
        
        return monitoring_result
    
    async def _monitor_aws_instance(self, system_config: Dict[str, Any]) -> Dict[str, Any]:
        """Monitora instância AWS EC2"""
        
        instance_id = system_config.get('instance_id')
        
        try:
            # Buscar informações da instância
            response = self.aws_ec2.describe_instances(InstanceIds=[instance_id])
            instance = response['Reservations'][0]['Instances'][0]
            
            # Buscar métricas do CloudWatch
            end_time = datetime.utcnow()
            start_time = end_time - timedelta(minutes=10)
            
            cpu_metrics = self.aws_cloudwatch.get_metric_statistics(
                Namespace='AWS/EC2',
                MetricName='CPUUtilization',
                Dimensions=[{'Name': 'InstanceId', 'Value': instance_id}],
                StartTime=start_time,
                EndTime=end_time,
                Period=300,
                Statistics=['Average']
            )
            
            # Calcular estado de saúde
            health_data = {
                'instance_id': instance_id,
                'state': instance['State']['Name'],
                'instance_type': instance['InstanceType'],
                'launch_time': instance['LaunchTime'].isoformat(),
                'cpu_utilization': cpu_metrics['Datapoints'][-1]['Average'] if cpu_metrics['Datapoints'] else 0,
                'status': 'healthy' if instance['State']['Name'] == 'running' else 'warning',
                'alerts': []
            }
            
            # Verificar alertas
            if health_data['cpu_utilization'] > 80:
                health_data['alerts'].append({
                    'type': 'high_cpu',
                    'severity': 'warning',
                    'message': f"Alta utilização de CPU: {health_data['cpu_utilization']:.1f}%"
                })
            
            if instance['State']['Name'] != 'running':
                health_data['alerts'].append({
                    'type': 'instance_not_running',
                    'severity': 'critical',
                    'message': f"Instância não está executando: {instance['State']['Name']}"
                })
                health_data['status'] = 'critical'
            
            return health_data
            
        except Exception as e:
            return {
                'instance_id': instance_id,
                'status': 'error',
                'error': str(e),
                'alerts': [{
                    'type': 'monitoring_error',
                    'severity': 'error',
                    'message': f"Erro ao monitorar: {str(e)}"
                }]
            }
    
    async def _take_automatic_vps_actions(self, client_id: str, system_id: str, 
                                        system_health: Dict[str, Any], 
                                        system_config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Toma ações automáticas baseadas na saúde do VPS"""
        
        actions_taken = []
        
        for alert in system_health.get('alerts', []):
            action_type = alert.get('type')
            severity = alert.get('severity')
            
            # Ações para alta utilização de CPU
            if action_type == 'high_cpu' and self.automation_rules['infrastructure_automation']['auto_scale_on_load']:
                action = await self._auto_scale_instance(client_id, system_id, system_config)
                actions_taken.append(action)
            
            # Ações para instância parada
            elif action_type == 'instance_not_running' and self.automation_rules['infrastructure_automation']['auto_restart_on_failure']:
                action = await self._auto_restart_instance(client_id, system_id, system_config)
                actions_taken.append(action)
            
            # Ações para problemas críticos
            elif severity == 'critical' and self.automation_rules['monitoring_automation']['auto_alert_on_issues']:
                action = await self._send_critical_alert(client_id, system_id, alert)
                actions_taken.append(action)
        
        return actions_taken
    
    # COMPRA AUTOMÁTICA DE CRÉDITOS DE IA
    
    async def auto_manage_ai_credits(self) -> Dict[str, Any]:
        """Gerencia automaticamente créditos de IA para todos os clientes"""
        
        print("🤖 Gerenciamento automático de créditos de IA...")
        
        management_result = {
            'timestamp': datetime.now().isoformat(),
            'clients_processed': 0,
            'credits_purchased': 0,
            'total_spent': 0,
            'actions_taken': []
        }
        
        # Verificar uso de créditos para cada cliente
        for client_id in self.client_systems.keys():
            try:
                usage_data = await self._check_client_ai_usage(client_id)
                
                # Verificar se precisa comprar créditos
                if self._should_auto_purchase_credits(usage_data):
                    purchase_result = await self._auto_purchase_client_credits(client_id, usage_data)
                    
                    if purchase_result.get('success'):
                        management_result['credits_purchased'] += purchase_result.get('credits_amount', 0)
                        management_result['total_spent'] += purchase_result.get('amount_spent', 0)
                        management_result['actions_taken'].append(purchase_result)
                
                management_result['clients_processed'] += 1
                
            except Exception as e:
                print(f"❌ Erro ao gerenciar créditos para cliente {client_id}: {str(e)}")
                management_result['actions_taken'].append({
                    'client_id': client_id,
                    'action': 'error',
                    'error': str(e)
                })
        
        return management_result
    
    async def _auto_purchase_client_credits(self, client_id: str, usage_data: Dict[str, Any]) -> Dict[str, Any]:
        """Compra automaticamente créditos para um cliente"""
        
        # Calcular quantidade necessária
        current_usage = usage_data.get('monthly_usage', 0)
        remaining_credits = usage_data.get('remaining_credits', 0)
        
        # Comprar créditos suficientes para 2 meses
        credits_needed = (current_usage * 2) - remaining_credits
        
        if credits_needed <= 0:
            return {'success': False, 'reason': 'Sufficient credits available'}
        
        # Calcular custo (exemplo: $0.002 por token)
        cost_per_credit = 0.002
        total_cost = credits_needed * cost_per_credit
        
        try:
            # Simular compra de créditos (integração real dependeria do provedor)
            purchase_result = {
                'success': True,
                'client_id': client_id,
                'provider': usage_data.get('provider', 'openai'),
                'credits_purchased': credits_needed,
                'amount_spent': total_cost,
                'timestamp': datetime.now().isoformat(),
                'transaction_id': str(uuid.uuid4())
            }
            
            # Registrar compra
            self._log_automation_action('ai_credits_purchased', purchase_result)
            
            print(f"✅ Créditos comprados para {client_id}: {credits_needed} créditos (${total_cost:.2f})")
            
            return purchase_result
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    # DASHBOARD E RELATÓRIOS
    
    def get_automation_dashboard(self) -> Dict[str, Any]:
        """Retorna dados do dashboard de automação"""
        
        dashboard = {
            'timestamp': datetime.now().isoformat(),
            'overview': {
                'total_clients': len(self.client_systems),
                'active_integrations': len(self.active_integrations),
                'automation_rules_active': sum(1 for rule_group in self.automation_rules.values() 
                                             for rule in rule_group.values() if rule),
                'actions_taken_today': len([a for a in self.action_history.values() 
                                          if a.get('timestamp', '').startswith(datetime.now().date().isoformat())])
            },
            'payment_automation': {
                'subscriptions_created_today': self._count_today_actions('subscription_created'),
                'payments_processed_today': self._count_today_actions('payment_processed'),
                'total_revenue_today': self._calculate_today_revenue()
            },
            'infrastructure_automation': {
                'vps_monitored': sum(len(systems) for systems in self.client_systems.values()),
                'auto_actions_taken': self._count_today_actions('vps_action'),
                'systems_auto_scaled': self._count_today_actions('auto_scaled'),
                'systems_auto_restarted': self._count_today_actions('auto_restarted')
            },
            'ai_credits_automation': {
                'credits_purchased_today': self._count_today_actions('ai_credits_purchased'),
                'total_spent_today': self._calculate_today_ai_spending(),
                'clients_with_auto_purchase': len([c for c in self.client_systems.keys() 
                                                 if self._has_auto_purchase_enabled(c)])
            },
            'recent_actions': self._get_recent_automation_actions(10)
        }
        
        return dashboard
    
    def _log_automation_action(self, action_type: str, action_data: Dict[str, Any]):
        """Registra ação de automação"""
        
        action_id = str(uuid.uuid4())
        self.action_history[action_id] = {
            'id': action_id,
            'type': action_type,
            'timestamp': datetime.now().isoformat(),
            'data': action_data
        }
    
    def _count_today_actions(self, action_type: str) -> int:
        """Conta ações de um tipo específico realizadas hoje"""
        
        today = datetime.now().date().isoformat()
        return len([a for a in self.action_history.values() 
                   if a.get('type') == action_type and a.get('timestamp', '').startswith(today)])
    
    async def _save_client_subscription(self, client_id: str, platform: str, subscription_data: Dict[str, Any]):
        """Salva dados de assinatura do cliente"""
        
        # Implementar salvamento em banco de dados
        subscription_file = f'client_subscriptions_{client_id}.json'
        
        try:
            if os.path.exists(subscription_file):
                with open(subscription_file, 'r') as f:
                    subscriptions = json.load(f)
            else:
                subscriptions = []
            
            subscriptions.append({
                'platform': platform,
                'timestamp': datetime.now().isoformat(),
                'data': subscription_data
            })
            
            with open(subscription_file, 'w') as f:
                json.dump(subscriptions, f, indent=2)
                
        except Exception as e:
            print(f"❌ Erro ao salvar assinatura: {str(e)}")

# Instância global
integration_automator = JGNEXTIntegrationAutomator()

if __name__ == "__main__":
    print("🎯 JGNEXT Integration Automator - Ações Autônomas!")
    print("🚀 Funcionalidades de Automação:")
    print("   💰 Criação automática de assinaturas (MP + Stripe)")
    print("   🖥️ Monitoramento autônomo de VPS de clientes")
    print("   🤖 Compra automática de créditos de IA")
    print("   ⚡ Ações automáticas em problemas críticos")
    print("   📊 Dashboard de automação em tempo real")
    print("   🔄 Integração com AWS, DigitalOcean, Google Cloud")
    print("   🚨 Alertas e escalation automático")
