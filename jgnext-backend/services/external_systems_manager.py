"""
🌐 JGNEXT EXTERNAL SYSTEMS MANAGER - AUTONOMIA TOTAL
===================================================

Sistema completo para integração e automação de sistemas externos
"""

import os
import requests
import json
import uuid
import asyncio
import aiohttp
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import schedule
import time
import psutil
import paramiko
from dataclasses import dataclass

@dataclass
class ExternalSystem:
    """Definição de sistema externo"""
    name: str
    type: str
    api_key: str
    secret_key: str
    base_url: str
    status: str = 'unknown'
    last_check: Optional[datetime] = None

class JGNEXTExternalSystemsManager:
    """Gerenciador de sistemas externos com autonomia total"""
    
    def __init__(self):
        self.systems = {}
        self.monitoring_active = False
        self.health_checks = {}
        self.integration_logs = {}
        self.auto_actions = {}
        
        # Configurar sistemas externos
        self._setup_external_systems()
        
        # Iniciar monitoramento automático
        self._start_monitoring()
    
    def _setup_external_systems(self):
        """Configura todos os sistemas externos"""
        
        # Sistemas de Pagamento
        self.systems['mercado_pago'] = ExternalSystem(
            name='Mercado Pago',
            type='payment',
            api_key=os.getenv('MERCADO_PAGO_ACCESS_TOKEN', ''),
            secret_key=os.getenv('MERCADO_PAGO_SECRET_KEY', ''),
            base_url='https://api.mercadopago.com'
        )
        
        self.systems['stripe'] = ExternalSystem(
            name='Stripe',
            type='payment',
            api_key=os.getenv('STRIPE_PUBLISHABLE_KEY', ''),
            secret_key=os.getenv('STRIPE_SECRET_KEY', ''),
            base_url='https://api.stripe.com/v1'
        )
        
        self.systems['paypal'] = ExternalSystem(
            name='PayPal',
            type='payment',
            api_key=os.getenv('PAYPAL_CLIENT_ID', ''),
            secret_key=os.getenv('PAYPAL_CLIENT_SECRET', ''),
            base_url='https://api.paypal.com'
        )
        
        # Sistemas de IA
        self.systems['openai'] = ExternalSystem(
            name='OpenAI',
            type='ai_credits',
            api_key=os.getenv('OPENAI_API_KEY', ''),
            secret_key='',
            base_url='https://api.openai.com/v1'
        )
        
        self.systems['anthropic'] = ExternalSystem(
            name='Anthropic Claude',
            type='ai_credits',
            api_key=os.getenv('ANTHROPIC_API_KEY', ''),
            secret_key='',
            base_url='https://api.anthropic.com'
        )
        
        self.systems['google_ai'] = ExternalSystem(
            name='Google AI',
            type='ai_credits',
            api_key=os.getenv('GOOGLE_AI_API_KEY', ''),
            secret_key='',
            base_url='https://generativelanguage.googleapis.com'
        )
        
        # VPS e Infraestrutura
        self.systems['digital_ocean'] = ExternalSystem(
            name='DigitalOcean',
            type='infrastructure',
            api_key=os.getenv('DIGITAL_OCEAN_TOKEN', ''),
            secret_key='',
            base_url='https://api.digitalocean.com/v2'
        )
        
        self.systems['aws'] = ExternalSystem(
            name='AWS',
            type='infrastructure',
            api_key=os.getenv('AWS_ACCESS_KEY_ID', ''),
            secret_key=os.getenv('AWS_SECRET_ACCESS_KEY', ''),
            base_url='https://ec2.amazonaws.com'
        )
        
        self.systems['google_cloud'] = ExternalSystem(
            name='Google Cloud',
            type='infrastructure',
            api_key=os.getenv('GOOGLE_CLOUD_API_KEY', ''),
            secret_key='',
            base_url='https://compute.googleapis.com'
        )
        
        # Sistemas de Monitoramento
        self.systems['uptimerobot'] = ExternalSystem(
            name='UptimeRobot',
            type='monitoring',
            api_key=os.getenv('UPTIMEROBOT_API_KEY', ''),
            secret_key='',
            base_url='https://api.uptimerobot.com/v2'
        )
        
        self.systems['pingdom'] = ExternalSystem(
            name='Pingdom',
            type='monitoring',
            api_key=os.getenv('PINGDOM_API_KEY', ''),
            secret_key='',
            base_url='https://api.pingdom.com/api/3.1'
        )
    
    # SISTEMA DE PAGAMENTOS - AUTONOMIA TOTAL
    
    def create_subscription_plan_mercado_pago(self, plan_config: Dict[str, Any]) -> Dict[str, Any]:
        """Cria plano de assinatura no Mercado Pago automaticamente"""
        
        print(f"💰 Criando plano de assinatura no Mercado Pago...")
        
        mp_system = self.systems['mercado_pago']
        
        # Configuração do plano
        plan_data = {
            "auto_recurring": {
                "frequency": plan_config.get('frequency', 1),
                "frequency_type": plan_config.get('frequency_type', 'months'),
                "repetitions": plan_config.get('repetitions', 12),
                "transaction_amount": plan_config.get('amount'),
                "currency_id": plan_config.get('currency', 'BRL')
            },
            "back_url": plan_config.get('back_url', 'https://jgnext.com/success'),
            "reason": plan_config.get('description', 'Assinatura JGNEXT'),
            "external_reference": plan_config.get('external_id', str(uuid.uuid4()))
        }
        
        try:
            headers = {
                'Authorization': f'Bearer {mp_system.api_key}',
                'Content-Type': 'application/json'
            }
            
            response = requests.post(
                f'{mp_system.base_url}/preapproval',
                headers=headers,
                json=plan_data
            )
            
            if response.status_code == 201:
                result = response.json()
                
                # Salvar configuração do plano
                self._save_subscription_plan('mercado_pago', result)
                
                print(f"✅ Plano criado no Mercado Pago: {result['id']}")
                
                return {
                    'success': True,
                    'platform': 'mercado_pago',
                    'plan_id': result['id'],
                    'payment_url': result['init_point'],
                    'sandbox_url': result.get('sandbox_init_point'),
                    'external_reference': plan_data['external_reference']
                }
            else:
                print(f"❌ Erro ao criar plano MP: {response.text}")
                return {'success': False, 'error': response.text}
                
        except Exception as e:
            print(f"❌ Erro na integração MP: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def create_subscription_plan_stripe(self, plan_config: Dict[str, Any]) -> Dict[str, Any]:
        """Cria plano de assinatura no Stripe automaticamente"""
        
        print(f"💳 Criando plano de assinatura no Stripe...")
        
        stripe_system = self.systems['stripe']
        
        try:
            # 1. Criar produto
            product_data = {
                'name': plan_config.get('name', 'JGNEXT Subscription'),
                'description': plan_config.get('description', 'Assinatura da plataforma JGNEXT'),
                'type': 'service'
            }
            
            headers = {
                'Authorization': f'Bearer {stripe_system.secret_key}',
                'Content-Type': 'application/x-www-form-urlencoded'
            }
            
            # Criar produto
            product_response = requests.post(
                f'{stripe_system.base_url}/products',
                headers=headers,
                data=product_data
            )
            
            if product_response.status_code != 200:
                return {'success': False, 'error': 'Failed to create product'}
            
            product = product_response.json()
            
            # 2. Criar preço/plano
            price_data = {
                'unit_amount': int(plan_config.get('amount', 0) * 100),  # Centavos
                'currency': plan_config.get('currency', 'brl').lower(),
                'recurring[interval]': plan_config.get('interval', 'month'),
                'recurring[interval_count]': plan_config.get('interval_count', 1),
                'product': product['id']
            }
            
            price_response = requests.post(
                f'{stripe_system.base_url}/prices',
                headers=headers,
                data=price_data
            )
            
            if price_response.status_code == 200:
                price = price_response.json()
                
                # Salvar configuração
                plan_result = {
                    'product_id': product['id'],
                    'price_id': price['id'],
                    'product': product,
                    'price': price
                }
                
                self._save_subscription_plan('stripe', plan_result)
                
                print(f"✅ Plano criado no Stripe: {price['id']}")
                
                return {
                    'success': True,
                    'platform': 'stripe',
                    'product_id': product['id'],
                    'price_id': price['id'],
                    'plan_data': plan_result
                }
            else:
                print(f"❌ Erro ao criar preço Stripe: {price_response.text}")
                return {'success': False, 'error': price_response.text}
                
        except Exception as e:
            print(f"❌ Erro na integração Stripe: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    # MONITORAMENTO DE VPS - AUTONOMIA TOTAL
    
    def monitor_vps_health(self, vps_config: Dict[str, Any]) -> Dict[str, Any]:
        """Monitora saúde de VPS automaticamente"""
        
        vps_id = vps_config.get('id', 'unknown')
        print(f"🖥️ Monitorando saúde da VPS: {vps_id}")
        
        health_data = {
            'vps_id': vps_id,
            'timestamp': datetime.now().isoformat(),
            'status': 'checking',
            'metrics': {},
            'alerts': [],
            'actions_taken': []
        }
        
        try:
            # Monitoramento local (se for VPS da JGNEXT)
            if vps_config.get('type') == 'local':
                health_data['metrics'] = self._check_local_vps_health()
            
            # Monitoramento via SSH (VPS remotas)
            elif vps_config.get('type') == 'remote':
                health_data['metrics'] = self._check_remote_vps_health(vps_config)
            
            # Monitoramento via API (DigitalOcean, AWS, etc.)
            elif vps_config.get('type') == 'cloud':
                health_data['metrics'] = self._check_cloud_vps_health(vps_config)
            
            # Avaliar métricas e tomar ações
            health_data['alerts'] = self._evaluate_vps_metrics(health_data['metrics'])
            health_data['actions_taken'] = self._take_automatic_actions(health_data['alerts'], vps_config)
            
            # Determinar status geral
            critical_alerts = [a for a in health_data['alerts'] if a.get('severity') == 'critical']
            if critical_alerts:
                health_data['status'] = 'critical'
            elif health_data['alerts']:
                health_data['status'] = 'warning'
            else:
                health_data['status'] = 'healthy'
            
            # Salvar dados de monitoramento
            self.health_checks[vps_id] = health_data
            
            print(f"✅ Monitoramento VPS concluído: {health_data['status']}")
            
            return health_data
            
        except Exception as e:
            health_data['status'] = 'error'
            health_data['error'] = str(e)
            print(f"❌ Erro no monitoramento VPS: {str(e)}")
            return health_data
    
    def _check_local_vps_health(self) -> Dict[str, Any]:
        """Verifica saúde da VPS local"""
        
        return {
            'cpu_usage': psutil.cpu_percent(interval=1),
            'memory_usage': psutil.virtual_memory().percent,
            'disk_usage': psutil.disk_usage('/').percent,
            'network_connections': len(psutil.net_connections()),
            'boot_time': psutil.boot_time(),
            'load_average': os.getloadavg() if hasattr(os, 'getloadavg') else [0, 0, 0],
            'processes': len(psutil.pids()),
            'disk_io': psutil.disk_io_counters()._asdict() if psutil.disk_io_counters() else {},
            'network_io': psutil.net_io_counters()._asdict() if psutil.net_io_counters() else {}
        }
    
    def _check_remote_vps_health(self, vps_config: Dict[str, Any]) -> Dict[str, Any]:
        """Verifica saúde de VPS remota via SSH"""
        
        try:
            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            
            ssh.connect(
                hostname=vps_config['host'],
                username=vps_config['username'],
                password=vps_config.get('password'),
                key_filename=vps_config.get('key_file'),
                port=vps_config.get('port', 22)
            )
            
            # Comandos para coletar métricas
            commands = {
                'cpu_usage': "top -bn1 | grep 'Cpu(s)' | awk '{print $2}' | cut -d'%' -f1",
                'memory_usage': "free | grep Mem | awk '{printf \"%.2f\", ($3/$2) * 100.0}'",
                'disk_usage': "df -h / | awk 'NR==2{print $5}' | cut -d'%' -f1",
                'uptime': "uptime -p",
                'load_average': "uptime | awk -F'load average:' '{print $2}'",
                'processes': "ps aux | wc -l"
            }
            
            metrics = {}
            for metric, command in commands.items():
                stdin, stdout, stderr = ssh.exec_command(command)
                result = stdout.read().decode().strip()
                metrics[metric] = result
            
            ssh.close()
            
            return metrics
            
        except Exception as e:
            return {'error': str(e)}
    
    def _check_cloud_vps_health(self, vps_config: Dict[str, Any]) -> Dict[str, Any]:
        """Verifica saúde de VPS na nuvem via API"""
        
        provider = vps_config.get('provider', '').lower()
        
        if provider == 'digitalocean':
            return self._check_digitalocean_droplet(vps_config)
        elif provider == 'aws':
            return self._check_aws_instance(vps_config)
        elif provider == 'google':
            return self._check_google_instance(vps_config)
        else:
            return {'error': 'Unsupported provider'}
    
    # COMPRA AUTOMÁTICA DE CRÉDITOS DE IA
    
    def auto_purchase_ai_credits(self, provider: str, amount: float) -> Dict[str, Any]:
        """Compra créditos de IA automaticamente"""
        
        print(f"🤖 Comprando créditos de IA: {provider} - ${amount}")
        
        purchase_result = {
            'provider': provider,
            'amount': amount,
            'timestamp': datetime.now().isoformat(),
            'status': 'processing',
            'transaction_id': str(uuid.uuid4()),
            'credits_added': 0
        }
        
        try:
            if provider.lower() == 'openai':
                result = self._purchase_openai_credits(amount)
            elif provider.lower() == 'anthropic':
                result = self._purchase_anthropic_credits(amount)
            elif provider.lower() == 'google':
                result = self._purchase_google_ai_credits(amount)
            else:
                result = {'success': False, 'error': 'Unsupported provider'}
            
            purchase_result.update(result)
            
            if result.get('success'):
                purchase_result['status'] = 'completed'
                print(f"✅ Créditos adquiridos com sucesso!")
            else:
                purchase_result['status'] = 'failed'
                print(f"❌ Falha na compra de créditos: {result.get('error')}")
            
            # Salvar histórico de compras
            self._save_credit_purchase(purchase_result)
            
            return purchase_result
            
        except Exception as e:
            purchase_result['status'] = 'error'
            purchase_result['error'] = str(e)
            print(f"❌ Erro na compra de créditos: {str(e)}")
            return purchase_result
    
    def monitor_ai_credit_usage(self) -> Dict[str, Any]:
        """Monitora uso de créditos de IA e compra automaticamente quando necessário"""
        
        print("📊 Monitorando uso de créditos de IA...")
        
        monitoring_result = {
            'timestamp': datetime.now().isoformat(),
            'providers': {},
            'actions_taken': []
        }
        
        # Verificar cada provedor de IA
        for system_name, system in self.systems.items():
            if system.type == 'ai_credits':
                usage_data = self._check_ai_credit_usage(system)
                monitoring_result['providers'][system_name] = usage_data
                
                # Verificar se precisa comprar mais créditos
                if self._should_purchase_credits(usage_data):
                    purchase_amount = self._calculate_credit_purchase_amount(usage_data)
                    purchase_result = self.auto_purchase_ai_credits(system_name, purchase_amount)
                    monitoring_result['actions_taken'].append(purchase_result)
        
        return monitoring_result
    
    # MONITORAMENTO CONTÍNUO E DASHBOARD
    
    def _start_monitoring(self):
        """Inicia monitoramento automático contínuo"""
        
        if self.monitoring_active:
            return
        
        print("🔄 Iniciando monitoramento automático...")
        
        # Agendar tarefas automáticas
        schedule.every(5).minutes.do(self._check_all_systems_health)
        schedule.every(15).minutes.do(self.monitor_ai_credit_usage)
        schedule.every(1).hour.do(self._check_payment_systems)
        schedule.every(6).hours.do(self._generate_monitoring_report)
        schedule.every(1).day.do(self._cleanup_old_logs)
        
        self.monitoring_active = True
        
        # Executar monitoramento em thread separada
        import threading
        monitoring_thread = threading.Thread(target=self._run_monitoring_loop)
        monitoring_thread.daemon = True
        monitoring_thread.start()
    
    def _run_monitoring_loop(self):
        """Loop principal de monitoramento"""
        
        while self.monitoring_active:
            try:
                schedule.run_pending()
                time.sleep(60)  # Verificar a cada minuto
            except Exception as e:
                print(f"❌ Erro no loop de monitoramento: {str(e)}")
                time.sleep(60)
    
    def _check_all_systems_health(self):
        """Verifica saúde de todos os sistemas"""
        
        print("🔍 Verificando saúde de todos os sistemas...")
        
        for system_name, system in self.systems.items():
            try:
                if system.type == 'payment':
                    health = self._check_payment_system_health(system)
                elif system.type == 'ai_credits':
                    health = self._check_ai_system_health(system)
                elif system.type == 'infrastructure':
                    health = self._check_infrastructure_health(system)
                elif system.type == 'monitoring':
                    health = self._check_monitoring_system_health(system)
                else:
                    health = {'status': 'unknown'}
                
                system.status = health.get('status', 'unknown')
                system.last_check = datetime.now()
                
                # Salvar resultado
                self.health_checks[system_name] = {
                    'system': system_name,
                    'timestamp': datetime.now().isoformat(),
                    'health': health
                }
                
            except Exception as e:
                print(f"❌ Erro ao verificar {system_name}: {str(e)}")
    
    def get_real_time_dashboard_data(self) -> Dict[str, Any]:
        """Retorna dados em tempo real para o dashboard"""
        
        dashboard_data = {
            'timestamp': datetime.now().isoformat(),
            'overall_status': 'healthy',
            'systems_overview': {},
            'recent_activities': [],
            'alerts': [],
            'metrics': {},
            'integrations_status': {}
        }
        
        # Status geral dos sistemas
        for system_name, system in self.systems.items():
            dashboard_data['systems_overview'][system_name] = {
                'name': system.name,
                'type': system.type,
                'status': system.status,
                'last_check': system.last_check.isoformat() if system.last_check else None
            }
        
        # Métricas em tempo real
        dashboard_data['metrics'] = {
            'total_systems': len(self.systems),
            'healthy_systems': len([s for s in self.systems.values() if s.status == 'healthy']),
            'systems_with_issues': len([s for s in self.systems.values() if s.status in ['warning', 'critical']]),
            'monitoring_uptime': self._calculate_monitoring_uptime(),
            'total_integrations': len(self.integration_logs),
            'successful_integrations': len([l for l in self.integration_logs.values() if l.get('status') == 'success'])
        }
        
        # Determinar status geral
        critical_systems = [s for s in self.systems.values() if s.status == 'critical']
        warning_systems = [s for s in self.systems.values() if s.status == 'warning']
        
        if critical_systems:
            dashboard_data['overall_status'] = 'critical'
        elif warning_systems:
            dashboard_data['overall_status'] = 'warning'
        else:
            dashboard_data['overall_status'] = 'healthy'
        
        # Atividades recentes
        dashboard_data['recent_activities'] = self._get_recent_activities()
        
        # Alertas ativos
        dashboard_data['alerts'] = self._get_active_alerts()
        
        return dashboard_data
    
    def _save_subscription_plan(self, platform: str, plan_data: Dict[str, Any]):
        """Salva configuração de plano de assinatura"""
        
        plans_file = f'subscription_plans_{platform}.json'
        
        try:
            if os.path.exists(plans_file):
                with open(plans_file, 'r') as f:
                    plans = json.load(f)
            else:
                plans = []
            
            plans.append({
                'timestamp': datetime.now().isoformat(),
                'platform': platform,
                'plan_data': plan_data
            })
            
            with open(plans_file, 'w') as f:
                json.dump(plans, f, indent=2)
                
        except Exception as e:
            print(f"❌ Erro ao salvar plano: {str(e)}")
    
    def _calculate_monitoring_uptime(self) -> float:
        """Calcula uptime do sistema de monitoramento"""
        
        # Implementação simplificada
        return 99.9  # 99.9% de uptime
    
    def _get_recent_activities(self) -> List[Dict[str, Any]]:
        """Retorna atividades recentes"""
        
        activities = []
        
        # Adicionar atividades dos logs
        for log_id, log_data in list(self.integration_logs.items())[-10:]:
            activities.append({
                'timestamp': log_data.get('timestamp'),
                'type': 'integration',
                'description': f"Integração com {log_data.get('system', 'unknown')}",
                'status': log_data.get('status', 'unknown')
            })
        
        return sorted(activities, key=lambda x: x['timestamp'], reverse=True)
    
    def _get_active_alerts(self) -> List[Dict[str, Any]]:
        """Retorna alertas ativos"""
        
        alerts = []
        
        for system_name, system in self.systems.items():
            if system.status in ['warning', 'critical']:
                alerts.append({
                    'system': system_name,
                    'severity': 'critical' if system.status == 'critical' else 'warning',
                    'message': f"Sistema {system.name} com status: {system.status}",
                    'timestamp': system.last_check.isoformat() if system.last_check else None
                })
        
        return alerts

# Instância global
external_systems_manager = JGNEXTExternalSystemsManager()

if __name__ == "__main__":
    print("🌐 JGNEXT External Systems Manager - Autonomia Total!")
    print("🎯 Funcionalidades:")
    print("   💰 Criação automática de planos de assinatura")
    print("   🖥️ Monitoramento de VPS em tempo real")
    print("   🤖 Compra automática de créditos de IA")
    print("   📊 Dashboard em tempo real")
    print("   🔄 Monitoramento contínuo 24/7")
    print("   🚨 Alertas e ações automáticas")
    print("   🔗 Integração com múltiplos provedores")
