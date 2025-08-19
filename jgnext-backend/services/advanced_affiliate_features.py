"""
🛍️ JGNEXT - INTEGRAÇÕES ADICIONAIS DE AFILIADOS
===============================================

Implementações para Kiwify, Braip, Kirvano e outras plataformas
"""

import requests
import hashlib
import hmac
import json
import base64
from datetime import datetime
from typing import Dict, List, Any
from decimal import Decimal
from dataclasses import asdict
import uuid

class KiwifyAffiliate:
    """Integração com Kiwify"""
    
    def __init__(self, api_key: str, secret_key: str):
        self.api_key = api_key
        self.secret_key = secret_key
        self.api_base = 'https://dashboard.kiwify.com.br/api'
    
    def authenticate(self) -> Dict[str, Any]:
        """Autenticação com Kiwify"""
        
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            response = requests.get(f"{self.api_base}/v1/auth/validate", headers=headers)
            
            if response.status_code == 200:
                return {
                    'success': True,
                    'token': self.api_key
                }
            else:
                return {
                    'success': False,
                    'error': f'Erro na autenticação Kiwify: {response.status_code}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro Kiwify: {str(e)}'
            }
    
    def get_products(self) -> Dict[str, Any]:
        """Lista produtos Kiwify"""
        
        try:
            auth_result = self.authenticate()
            if not auth_result['success']:
                return auth_result
            
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            response = requests.get(f"{self.api_base}/v1/products", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                products = []
                
                for item in data.get('data', []):
                    from services.affiliate_marketing import Product
                    
                    product = Product(
                        id=str(item['id']),
                        platform='kiwify',
                        name=item['name'],
                        description=item.get('description', ''),
                        price=Decimal(str(item.get('price', 0))) / 100,  # Kiwify em centavos
                        commission=Decimal(str(item.get('commission_percentage', 30))) / 100,
                        category=item.get('category', 'digital'),
                        image_url=item.get('cover_image', ''),
                        affiliate_url=self.generate_affiliate_url(item['slug']),
                        tracking_id=str(uuid.uuid4())
                    )
                    products.append(asdict(product))
                
                return {
                    'success': True,
                    'products': products
                }
            else:
                return {
                    'success': False,
                    'error': f'Erro Kiwify products: {response.status_code}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro Kiwify: {str(e)}'
            }
    
    def generate_affiliate_url(self, product_slug: str) -> str:
        """Gera URL de afiliado Kiwify"""
        
        return f"https://kiwify.com.br/{product_slug}?afid={self.api_key}"
    
    def create_affiliate_link(self, product_id: str, affiliate_id: str) -> Dict[str, Any]:
        """Cria link de afiliado específico"""
        
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            data = {
                'product_id': product_id,
                'affiliate_id': affiliate_id,
                'redirect_to': 'checkout'
            }
            
            response = requests.post(
                f"{self.api_base}/v1/affiliate-links",
                headers=headers,
                json=data
            )
            
            if response.status_code == 201:
                result = response.json()
                return {
                    'success': True,
                    'affiliate_link': result['data']['url'],
                    'tracking_code': result['data']['code']
                }
            else:
                return {
                    'success': False,
                    'error': f'Erro ao criar link Kiwify: {response.status_code}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro Kiwify link: {str(e)}'
            }

class BraipAffiliate:
    """Integração com Braip"""
    
    def __init__(self, email: str, token: str, secret_key: str):
        self.email = email
        self.token = token
        self.secret_key = secret_key
        self.api_base = 'https://api.braip.com'
    
    def authenticate(self) -> Dict[str, Any]:
        """Autenticação com Braip"""
        
        try:
            timestamp = str(int(datetime.now().timestamp()))
            
            # Gerar hash de autenticação
            auth_string = f"{self.email}{self.token}{timestamp}"
            auth_hash = hashlib.md5(auth_string.encode()).hexdigest()
            
            auth_data = {
                'email': self.email,
                'token': self.token,
                'timestamp': timestamp,
                'hash': auth_hash
            }
            
            response = requests.post(f"{self.api_base}/auth", json=auth_data)
            
            if response.status_code == 200:
                result = response.json()
                return {
                    'success': True,
                    'session_token': result.get('session_token')
                }
            else:
                return {
                    'success': False,
                    'error': f'Erro na autenticação Braip: {response.status_code}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro Braip auth: {str(e)}'
            }
    
    def get_products(self) -> Dict[str, Any]:
        """Lista produtos Braip"""
        
        try:
            auth_result = self.authenticate()
            if not auth_result['success']:
                return auth_result
            
            headers = {
                'Authorization': f"Bearer {auth_result['session_token']}",
                'Content-Type': 'application/json'
            }
            
            response = requests.get(f"{self.api_base}/products", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                products = []
                
                for item in data.get('products', []):
                    from services.affiliate_marketing import Product
                    
                    product = Product(
                        id=str(item['id']),
                        platform='braip',
                        name=item['name'],
                        description=item.get('description', ''),
                        price=Decimal(str(item.get('price', 0))),
                        commission=Decimal(str(item.get('commission_amount', 0))),
                        category=item.get('category', 'digital'),
                        image_url=item.get('image_url', ''),
                        affiliate_url=self.generate_affiliate_url(item['id']),
                        tracking_id=str(uuid.uuid4())
                    )
                    products.append(asdict(product))
                
                return {
                    'success': True,
                    'products': products
                }
            else:
                return {
                    'success': False,
                    'error': f'Erro Braip products: {response.status_code}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro Braip: {str(e)}'
            }
    
    def generate_affiliate_url(self, product_id: str) -> str:
        """Gera URL de afiliado Braip"""
        
        return f"https://go.braip.com/{product_id}?af={self.token}"
    
    def get_commissions(self, start_date: str = None, end_date: str = None) -> Dict[str, Any]:
        """Obtém comissões do Braip"""
        
        try:
            auth_result = self.authenticate()
            if not auth_result['success']:
                return auth_result
            
            headers = {
                'Authorization': f"Bearer {auth_result['session_token']}",
                'Content-Type': 'application/json'
            }
            
            params = {}
            if start_date:
                params['start_date'] = start_date
            if end_date:
                params['end_date'] = end_date
            
            response = requests.get(
                f"{self.api_base}/commissions",
                headers=headers,
                params=params
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'success': True,
                    'commissions': data.get('commissions', []),
                    'total_amount': data.get('total_amount', 0)
                }
            else:
                return {
                    'success': False,
                    'error': f'Erro Braip commissions: {response.status_code}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro Braip commissions: {str(e)}'
            }

class KirvanoAffiliate:
    """Integração com Kirvano"""
    
    def __init__(self, api_key: str, secret: str):
        self.api_key = api_key
        self.secret = secret
        self.api_base = 'https://api.kirvano.com/v1'
    
    def authenticate(self) -> Dict[str, Any]:
        """Autenticação com Kirvano"""
        
        try:
            timestamp = str(int(datetime.now().timestamp()))
            
            # Gerar assinatura HMAC
            message = f"{self.api_key}{timestamp}"
            signature = hmac.new(
                self.secret.encode(),
                message.encode(),
                hashlib.sha256
            ).hexdigest()
            
            headers = {
                'X-API-Key': self.api_key,
                'X-Timestamp': timestamp,
                'X-Signature': signature,
                'Content-Type': 'application/json'
            }
            
            response = requests.get(f"{self.api_base}/auth/verify", headers=headers)
            
            if response.status_code == 200:
                return {
                    'success': True,
                    'headers': headers
                }
            else:
                return {
                    'success': False,
                    'error': f'Erro na autenticação Kirvano: {response.status_code}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro Kirvano auth: {str(e)}'
            }
    
    def get_products(self) -> Dict[str, Any]:
        """Lista produtos Kirvano"""
        
        try:
            auth_result = self.authenticate()
            if not auth_result['success']:
                return auth_result
            
            response = requests.get(
                f"{self.api_base}/products",
                headers=auth_result['headers']
            )
            
            if response.status_code == 200:
                data = response.json()
                products = []
                
                for item in data.get('data', []):
                    from services.affiliate_marketing import Product
                    
                    product = Product(
                        id=str(item['id']),
                        platform='kirvano',
                        name=item['title'],
                        description=item.get('description', ''),
                        price=Decimal(str(item.get('price', 0))),
                        commission=Decimal(str(item.get('commission_rate', 40))) / 100,
                        category=item.get('category', 'digital'),
                        image_url=item.get('thumbnail', ''),
                        affiliate_url=self.generate_affiliate_url(item['slug']),
                        tracking_id=str(uuid.uuid4())
                    )
                    products.append(asdict(product))
                
                return {
                    'success': True,
                    'products': products
                }
            else:
                return {
                    'success': False,
                    'error': f'Erro Kirvano products: {response.status_code}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro Kirvano: {str(e)}'
            }
    
    def generate_affiliate_url(self, product_slug: str) -> str:
        """Gera URL de afiliado Kirvano"""
        
        return f"https://kirvano.com/{product_slug}?ref={self.api_key}"
    
    def create_checkout_link(self, product_id: str, affiliate_id: str, customer_data: Dict = None) -> Dict[str, Any]:
        """Cria link de checkout personalizado"""
        
        try:
            auth_result = self.authenticate()
            if not auth_result['success']:
                return auth_result
            
            payload = {
                'product_id': product_id,
                'affiliate_id': affiliate_id,
                'customer_data': customer_data or {},
                'redirect_success': 'https://jgnext.com/success',
                'redirect_cancel': 'https://jgnext.com/cancel'
            }
            
            response = requests.post(
                f"{self.api_base}/checkout/create",
                headers=auth_result['headers'],
                json=payload
            )
            
            if response.status_code == 201:
                result = response.json()
                return {
                    'success': True,
                    'checkout_url': result['data']['checkout_url'],
                    'session_id': result['data']['session_id']
                }
            else:
                return {
                    'success': False,
                    'error': f'Erro checkout Kirvano: {response.status_code}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro Kirvano checkout: {str(e)}'
            }

class AdvancedAffiliateFeatures:
    """Recursos avançados para sistema de afiliados"""
    
    def __init__(self):
        self.integrations = {
            'kiwify': None,
            'braip': None,
            'kirvano': None
        }
    
    def setup_kiwify(self, api_key: str, secret_key: str):
        """Configura integração Kiwify"""
        self.integrations['kiwify'] = KiwifyAffiliate(api_key, secret_key)
    
    def setup_braip(self, email: str, token: str, secret_key: str):
        """Configura integração Braip"""
        self.integrations['braip'] = BraipAffiliate(email, token, secret_key)
    
    def setup_kirvano(self, api_key: str, secret: str):
        """Configura integração Kirvano"""
        self.integrations['kirvano'] = KirvanoAffiliate(api_key, secret)
    
    def bulk_product_import(self, platforms: List[str]) -> Dict[str, Any]:
        """Importação em massa de produtos"""
        
        all_products = []
        import_results = {}
        
        for platform in platforms:
            if platform in self.integrations and self.integrations[platform]:
                try:
                    integration = self.integrations[platform]
                    result = integration.get_products()
                    
                    if result['success']:
                        products = result['products']
                        all_products.extend(products)
                        import_results[platform] = {
                            'success': True,
                            'count': len(products)
                        }
                    else:
                        import_results[platform] = {
                            'success': False,
                            'error': result['error']
                        }
                        
                except Exception as e:
                    import_results[platform] = {
                        'success': False,
                        'error': str(e)
                    }
            else:
                import_results[platform] = {
                    'success': False,
                    'error': 'Integração não configurada'
                }
        
        return {
            'success': True,
            'total_products': len(all_products),
            'products': all_products,
            'import_results': import_results
        }
    
    def smart_commission_calculator(self, product_price: Decimal, platform: str, volume_tier: str = 'basic') -> Dict[str, Any]:
        """Calculadora inteligente de comissões"""
        
        # Taxas base por plataforma
        base_rates = {
            'kiwify': 0.30,
            'braip': 0.50,
            'kirvano': 0.40,
            'hotmart': 0.50,
            'eduzz': 0.40,
            'monetizze': 0.45
        }
        
        # Multiplicadores por volume
        volume_multipliers = {
            'basic': 1.0,
            'bronze': 1.1,
            'silver': 1.2,
            'gold': 1.3,
            'platinum': 1.5
        }
        
        base_rate = base_rates.get(platform, 0.30)
        multiplier = volume_multipliers.get(volume_tier, 1.0)
        
        final_rate = base_rate * multiplier
        commission_amount = product_price * Decimal(str(final_rate))
        
        return {
            'success': True,
            'product_price': float(product_price),
            'platform': platform,
            'base_commission_rate': base_rate,
            'volume_tier': volume_tier,
            'volume_multiplier': multiplier,
            'final_commission_rate': final_rate,
            'commission_amount': float(commission_amount),
            'net_profit': float(commission_amount * Decimal('0.85'))  # Desconta taxas
        }
    
    def performance_analytics(self, affiliate_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analytics avançado de performance"""
        
        try:
            # Análise de performance por plataforma
            platform_performance = {}
            total_revenue = Decimal('0')
            total_clicks = 0
            total_conversions = 0
            
            for platform, data in affiliate_data.get('platform_stats', {}).items():
                clicks = data.get('clicks', 0)
                conversions = data.get('conversions', 0)
                commissions = Decimal(str(data.get('commissions', 0)))
                
                conversion_rate = (conversions / clicks * 100) if clicks > 0 else 0
                avg_commission = (commissions / conversions) if conversions > 0 else Decimal('0')
                
                platform_performance[platform] = {
                    'clicks': clicks,
                    'conversions': conversions,
                    'conversion_rate': round(conversion_rate, 2),
                    'total_commissions': float(commissions),
                    'avg_commission_per_sale': float(avg_commission),
                    'revenue_per_click': float(commissions / clicks) if clicks > 0 else 0
                }
                
                total_revenue += commissions
                total_clicks += clicks
                total_conversions += conversions
            
            # Top performing platforms
            top_platforms = sorted(
                platform_performance.items(),
                key=lambda x: x[1]['total_commissions'],
                reverse=True
            )[:3]
            
            # Recomendações
            recommendations = []
            
            for platform, perf in platform_performance.items():
                if perf['conversion_rate'] < 2:
                    recommendations.append(f"Melhorar estratégia para {platform} - baixa conversão")
                if perf['clicks'] > 100 and perf['conversions'] == 0:
                    recommendations.append(f"Revisar links de {platform} - muitos cliques sem conversão")
                if perf['conversion_rate'] > 10:
                    recommendations.append(f"Expandir investimento em {platform} - alta performance")
            
            return {
                'success': True,
                'summary': {
                    'total_revenue': float(total_revenue),
                    'total_clicks': total_clicks,
                    'total_conversions': total_conversions,
                    'overall_conversion_rate': round((total_conversions / total_clicks * 100) if total_clicks > 0 else 0, 2),
                    'avg_revenue_per_click': float(total_revenue / total_clicks) if total_clicks > 0 else 0
                },
                'platform_performance': platform_performance,
                'top_platforms': [{'platform': p[0], **p[1]} for p in top_platforms],
                'recommendations': recommendations
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro na análise: {str(e)}'
            }
    
    def fraud_detection(self, clicks_data: List[Dict]) -> Dict[str, Any]:
        """Sistema de detecção de fraude"""
        
        suspicious_activities = []
        fraud_score = 0
        
        # Análise de padrões suspeitos
        ip_counts = {}
        user_agent_counts = {}
        click_intervals = []
        
        for i, click in enumerate(clicks_data):
            ip = click.get('ip_address', '')
            user_agent = click.get('user_agent', '')
            timestamp = click.get('timestamp', '')
            
            # Contar IPs
            ip_counts[ip] = ip_counts.get(ip, 0) + 1
            
            # Contar User Agents
            user_agent_counts[user_agent] = user_agent_counts.get(user_agent, 0) + 1
            
            # Calcular intervalos entre cliques
            if i > 0:
                try:
                    current_time = datetime.fromisoformat(timestamp)
                    prev_time = datetime.fromisoformat(clicks_data[i-1]['timestamp'])
                    interval = (current_time - prev_time).total_seconds()
                    click_intervals.append(interval)
                except:
                    pass
        
        # Detectar atividades suspeitas
        
        # 1. Muitos cliques do mesmo IP
        for ip, count in ip_counts.items():
            if count > 50:  # Mais de 50 cliques do mesmo IP
                suspicious_activities.append(f"IP suspeito: {ip} com {count} cliques")
                fraud_score += 20
        
        # 2. Cliques muito rápidos
        quick_clicks = [interval for interval in click_intervals if interval < 2]  # Menos de 2 segundos
        if len(quick_clicks) > len(click_intervals) * 0.3:  # Mais de 30% dos cliques são muito rápidos
            suspicious_activities.append(f"Padrão de cliques suspeito: {len(quick_clicks)} cliques muito rápidos")
            fraud_score += 30
        
        # 3. User Agents suspeitos
        for ua, count in user_agent_counts.items():
            if 'bot' in ua.lower() or 'crawler' in ua.lower():
                suspicious_activities.append(f"User Agent suspeito: {ua}")
                fraud_score += 10
        
        # 4. Muitos cliques sem conversão
        total_clicks = len(clicks_data)
        conversions = sum(1 for click in clicks_data if click.get('converted', False))
        if total_clicks > 1000 and conversions == 0:
            suspicious_activities.append("Muitos cliques sem nenhuma conversão")
            fraud_score += 25
        
        # Classificação do risco
        if fraud_score >= 50:
            risk_level = 'HIGH'
        elif fraud_score >= 25:
            risk_level = 'MEDIUM'
        elif fraud_score >= 10:
            risk_level = 'LOW'
        else:
            risk_level = 'CLEAN'
        
        return {
            'success': True,
            'fraud_score': fraud_score,
            'risk_level': risk_level,
            'suspicious_activities': suspicious_activities,
            'analysis': {
                'total_clicks': total_clicks,
                'unique_ips': len(ip_counts),
                'unique_user_agents': len(user_agent_counts),
                'avg_click_interval': sum(click_intervals) / len(click_intervals) if click_intervals else 0
            },
            'recommendations': self._get_fraud_recommendations(risk_level, suspicious_activities)
        }
    
    def _get_fraud_recommendations(self, risk_level: str, suspicious_activities: List[str]) -> List[str]:
        """Gera recomendações baseadas no nível de risco"""
        
        recommendations = []
        
        if risk_level == 'HIGH':
            recommendations.extend([
                "Suspender pagamentos até investigação",
                "Implementar captcha nos links",
                "Revisar todos os cliques manualmente",
                "Bloquear IPs suspeitos"
            ])
        elif risk_level == 'MEDIUM':
            recommendations.extend([
                "Monitorar de perto as conversões",
                "Implementar rate limiting",
                "Validar cliques com analytics externos",
                "Considerar período de quarentena para pagamentos"
            ])
        elif risk_level == 'LOW':
            recommendations.extend([
                "Monitoramento contínuo",
                "Implementar alertas automáticos",
                "Revisar relatórios semanalmente"
            ])
        else:
            recommendations.append("Tráfego aparenta estar limpo - continuar monitoramento normal")
        
        return recommendations

# Instância global dos recursos avançados
advanced_features = AdvancedAffiliateFeatures()

def get_advanced_features():
    """Retorna instância dos recursos avançados"""
    return advanced_features
