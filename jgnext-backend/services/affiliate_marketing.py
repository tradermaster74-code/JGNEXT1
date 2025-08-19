"""
🛍️ JGNEXT - SISTEMA DE AFILIADOS E MARKETPLACE
==============================================

Integração completa com programas de afiliados e fornecedores
"""

import os
import json
import requests
import hashlib
import hmac
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from decimal import Decimal
from urllib.parse import urlencode
import base64

@dataclass
class AffiliateProgram:
    """Programa de afiliados"""
    id: str
    name: str
    platform: str
    commission_rate: float
    cookie_duration: int  # dias
    api_endpoint: str
    auth_type: str
    credentials: Dict[str, str]
    status: str

@dataclass
class Product:
    """Produto para afiliação"""
    id: str
    platform: str
    name: str
    description: str
    price: Decimal
    commission: Decimal
    category: str
    image_url: str
    affiliate_url: str
    tracking_id: str

@dataclass
class Commission:
    """Comissão de afiliado"""
    id: str
    affiliate_id: str
    product_id: str
    platform: str
    sale_amount: Decimal
    commission_amount: Decimal
    commission_rate: float
    sale_date: str
    status: str  # pending, confirmed, paid

class MercadoLivreAffiliate:
    """Integração com Mercado Livre"""
    
    def __init__(self, app_id: str, secret_key: str):
        self.app_id = app_id
        self.secret_key = secret_key
        self.api_base = 'https://api.mercadolibre.com'
        self.affiliate_base = 'https://affiliate-api.mercadolibre.com'
    
    def authenticate(self) -> Dict[str, Any]:
        """Autenticação OAuth com Mercado Livre"""
        
        try:
            auth_url = f"{self.api_base}/oauth/token"
            data = {
                'grant_type': 'client_credentials',
                'client_id': self.app_id,
                'client_secret': self.secret_key
            }
            
            response = requests.post(auth_url, data=data)
            
            if response.status_code == 200:
                return {
                    'success': True,
                    'token': response.json()['access_token']
                }
            else:
                return {
                    'success': False,
                    'error': f'Erro na autenticação: {response.status_code}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro na autenticação: {str(e)}'
            }
    
    def search_products(self, query: str, limit: int = 50) -> Dict[str, Any]:
        """Busca produtos no Mercado Livre"""
        
        try:
            auth_result = self.authenticate()
            if not auth_result['success']:
                return auth_result
            
            headers = {
                'Authorization': f"Bearer {auth_result['token']}"
            }
            
            params = {
                'q': query,
                'limit': limit,
                'category': 'all'
            }
            
            response = requests.get(
                f"{self.api_base}/sites/MLB/search",
                headers=headers,
                params=params
            )
            
            if response.status_code == 200:
                data = response.json()
                products = []
                
                for item in data.get('results', []):
                    product = Product(
                        id=item['id'],
                        platform='mercadolivre',
                        name=item['title'],
                        description=item.get('condition', ''),
                        price=Decimal(str(item['price'])),
                        commission=Decimal(str(item['price'])) * Decimal('0.05'),  # 5% estimado
                        category=item.get('category_id', ''),
                        image_url=item.get('thumbnail', ''),
                        affiliate_url=self.generate_affiliate_url(item['permalink']),
                        tracking_id=str(uuid.uuid4())
                    )
                    products.append(asdict(product))
                
                return {
                    'success': True,
                    'products': products,
                    'total': len(products)
                }
            else:
                return {
                    'success': False,
                    'error': f'Erro na busca: {response.status_code}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro na busca: {str(e)}'
            }
    
    def generate_affiliate_url(self, product_url: str) -> str:
        """Gera URL de afiliado"""
        
        tracking_id = f"jgnext_{uuid.uuid4().hex[:8]}"
        return f"{product_url}?utm_source=jgnext&utm_medium=affiliate&utm_campaign={tracking_id}"

class AmazonAffiliate:
    """Integração com Amazon Associates"""
    
    def __init__(self, access_key: str, secret_key: str, associate_tag: str):
        self.access_key = access_key
        self.secret_key = secret_key
        self.associate_tag = associate_tag
        self.api_base = 'https://webservices.amazon.com.br/paapi5'
    
    def search_products(self, keywords: str, limit: int = 10) -> Dict[str, Any]:
        """Busca produtos na Amazon"""
        
        try:
            # Usando Amazon PA-API 5.0
            payload = {
                'Keywords': keywords,
                'Resources': [
                    'Images.Primary.Medium',
                    'ItemInfo.Title',
                    'ItemInfo.Features',
                    'Offers.Listings.Price'
                ],
                'SearchIndex': 'All',
                'ItemCount': limit,
                'PartnerTag': self.associate_tag,
                'PartnerType': 'Associates',
                'Marketplace': 'www.amazon.com.br'
            }
            
            headers = self._get_headers(payload)
            
            response = requests.post(
                f"{self.api_base}/searchitems",
                headers=headers,
                json=payload
            )
            
            if response.status_code == 200:
                data = response.json()
                products = []
                
                for item in data.get('SearchResult', {}).get('Items', []):
                    product = Product(
                        id=item['ASIN'],
                        platform='amazon',
                        name=item['ItemInfo']['Title']['DisplayValue'],
                        description=', '.join(item.get('ItemInfo', {}).get('Features', {}).get('DisplayValues', [])),
                        price=self._extract_price(item),
                        commission=self._extract_price(item) * Decimal('0.08'),  # 8% estimado
                        category='',
                        image_url=item.get('Images', {}).get('Primary', {}).get('Medium', {}).get('URL', ''),
                        affiliate_url=item['DetailPageURL'],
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
                    'error': f'Erro Amazon API: {response.status_code}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro Amazon: {str(e)}'
            }
    
    def _get_headers(self, payload: Dict[str, Any]) -> Dict[str, str]:
        """Gera headers de autenticação para Amazon PA-API"""
        
        # Implementar assinatura AWS4
        timestamp = datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
        
        return {
            'Content-Type': 'application/json; charset=utf-8',
            'X-Amz-Target': 'com.amazon.paapi5.v1.ProductAdvertisingAPIv1.SearchItems',
            'X-Amz-Date': timestamp
        }
    
    def _extract_price(self, item: Dict[str, Any]) -> Decimal:
        """Extrai preço do item Amazon"""
        
        try:
            offers = item.get('Offers', {}).get('Listings', [])
            if offers:
                price_info = offers[0].get('Price', {})
                if 'Amount' in price_info:
                    return Decimal(str(price_info['Amount']))
            return Decimal('0')
        except:
            return Decimal('0')

class ShopeeAffiliate:
    """Integração com Shopee Affiliate"""
    
    def __init__(self, partner_id: str, partner_key: str):
        self.partner_id = partner_id
        self.partner_key = partner_key
        self.api_base = 'https://partner.shopeemobile.com/api/v2'
    
    def search_products(self, keyword: str, limit: int = 20) -> Dict[str, Any]:
        """Busca produtos no Shopee"""
        
        try:
            timestamp = int(datetime.now().timestamp())
            path = '/affiliate/v3/product/search'
            
            params = {
                'keyword': keyword,
                'limit': limit,
                'offset': 0,
                'sort': 'pop'
            }
            
            # Gerar assinatura
            base_string = f"{self.partner_id}{path}{timestamp}"
            signature = hmac.new(
                self.partner_key.encode(),
                base_string.encode(),
                hashlib.sha256
            ).hexdigest()
            
            headers = {
                'Content-Type': 'application/json'
            }
            
            url = f"{self.api_base}{path}"
            url += f"?partner_id={self.partner_id}&timestamp={timestamp}&sign={signature}"
            
            response = requests.post(url, headers=headers, json=params)
            
            if response.status_code == 200:
                data = response.json()
                products = []
                
                for item in data.get('response', {}).get('products', []):
                    product = Product(
                        id=str(item['item_id']),
                        platform='shopee',
                        name=item['item_name'],
                        description=item.get('item_description', ''),
                        price=Decimal(str(item['price_min'])) / 100,  # Shopee usa centavos
                        commission=Decimal(str(item.get('commission_rate', 5))) / 100,
                        category=item.get('category_name', ''),
                        image_url=item.get('image', ''),
                        affiliate_url=self.generate_affiliate_url(item['item_id'], item['shop_id']),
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
                    'error': f'Erro Shopee: {response.status_code}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro Shopee: {str(e)}'
            }
    
    def generate_affiliate_url(self, item_id: str, shop_id: str) -> str:
        """Gera URL de afiliado Shopee"""
        
        return f"https://shopee.com.br/product/{shop_id}/{item_id}?affiliate_id={self.partner_id}"

class HotmartAffiliate:
    """Integração com Hotmart"""
    
    def __init__(self, client_id: str, client_secret: str, basic_token: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self.basic_token = basic_token
        self.api_base = 'https://developers.hotmart.com'
    
    def authenticate(self) -> Dict[str, Any]:
        """Autenticação OAuth2 Hotmart"""
        
        try:
            auth_url = f"{self.api_base}/payments/api/oauth/token"
            
            headers = {
                'Authorization': f'Basic {self.basic_token}',
                'Content-Type': 'application/json'
            }
            
            data = {
                'grant_type': 'client_credentials',
                'client_id': self.client_id,
                'client_secret': self.client_secret
            }
            
            response = requests.post(auth_url, headers=headers, json=data)
            
            if response.status_code == 200:
                return {
                    'success': True,
                    'token': response.json()['access_token']
                }
            else:
                return {
                    'success': False,
                    'error': f'Erro Hotmart auth: {response.status_code}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro Hotmart: {str(e)}'
            }
    
    def get_products(self) -> Dict[str, Any]:
        """Lista produtos Hotmart"""
        
        try:
            auth_result = self.authenticate()
            if not auth_result['success']:
                return auth_result
            
            headers = {
                'Authorization': f"Bearer {auth_result['token']}",
                'Content-Type': 'application/json'
            }
            
            response = requests.get(
                f"{self.api_base}/affiliate/api/v2/products",
                headers=headers
            )
            
            if response.status_code == 200:
                data = response.json()
                products = []
                
                for item in data.get('items', []):
                    product = Product(
                        id=str(item['id']),
                        platform='hotmart',
                        name=item['name'],
                        description=item.get('description', ''),
                        price=Decimal(str(item.get('price', 0))),
                        commission=Decimal(str(item.get('commission_percentage', 0))) / 100,
                        category=item.get('category', ''),
                        image_url=item.get('image_url', ''),
                        affiliate_url=item.get('affiliate_link', ''),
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
                    'error': f'Erro Hotmart products: {response.status_code}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro Hotmart: {str(e)}'
            }

class EduzzAffiliate:
    """Integração com Eduzz"""
    
    def __init__(self, email: str, public_key: str, api_key: str):
        self.email = email
        self.public_key = public_key
        self.api_key = api_key
        self.api_base = 'https://api.eduzz.com'
    
    def get_products(self) -> Dict[str, Any]:
        """Lista produtos Eduzz"""
        
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            response = requests.get(
                f"{self.api_base}/affiliate/products",
                headers=headers
            )
            
            if response.status_code == 200:
                data = response.json()
                products = []
                
                for item in data.get('data', []):
                    product = Product(
                        id=str(item['id']),
                        platform='eduzz',
                        name=item['name'],
                        description=item.get('description', ''),
                        price=Decimal(str(item.get('price', 0))),
                        commission=Decimal(str(item.get('commission_value', 0))),
                        category=item.get('category', ''),
                        image_url=item.get('image', ''),
                        affiliate_url=f"https://go.eduzz.com/{item['slug']}?a={self.public_key}",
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
                    'error': f'Erro Eduzz: {response.status_code}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro Eduzz: {str(e)}'
            }

class MonetizzeAffiliate:
    """Integração com Monetizze"""
    
    def __init__(self, token: str, email: str):
        self.token = token
        self.email = email
        self.api_base = 'https://api.monetizze.com.br/v2'
    
    def get_products(self) -> Dict[str, Any]:
        """Lista produtos Monetizze"""
        
        try:
            headers = {
                'Authorization': f'Bearer {self.token}',
                'Content-Type': 'application/json'
            }
            
            response = requests.get(
                f"{self.api_base}/products",
                headers=headers
            )
            
            if response.status_code == 200:
                data = response.json()
                products = []
                
                for item in data.get('data', []):
                    product = Product(
                        id=str(item['id']),
                        platform='monetizze',
                        name=item['name'],
                        description=item.get('description', ''),
                        price=Decimal(str(item.get('price', 0))),
                        commission=Decimal(str(item.get('commission', 0))),
                        category=item.get('category', ''),
                        image_url=item.get('image', ''),
                        affiliate_url=item.get('affiliate_link', ''),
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
                    'error': f'Erro Monetizze: {response.status_code}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro Monetizze: {str(e)}'
            }

class AffiliateMarketingSystem:
    """Sistema central de marketing de afiliados"""
    
    def __init__(self):
        self.affiliates = {}
        self.products_cache = {}
        self.commissions = []
        self.tracking_links = {}
        
        # Configuração das plataformas
        self.platforms = {
            'mercadolivre': {
                'name': 'Mercado Livre',
                'commission_rate': 0.05,
                'cookie_duration': 30
            },
            'amazon': {
                'name': 'Amazon Associates',
                'commission_rate': 0.08,
                'cookie_duration': 24
            },
            'shopee': {
                'name': 'Shopee Affiliate',
                'commission_rate': 0.10,
                'cookie_duration': 7
            },
            'hotmart': {
                'name': 'Hotmart',
                'commission_rate': 0.50,
                'cookie_duration': 30
            },
            'eduzz': {
                'name': 'Eduzz',
                'commission_rate': 0.40,
                'cookie_duration': 30
            },
            'monetizze': {
                'name': 'Monetizze',
                'commission_rate': 0.45,
                'cookie_duration': 30
            },
            'kiwify': {
                'name': 'Kiwify',
                'commission_rate': 0.30,
                'cookie_duration': 30
            },
            'braip': {
                'name': 'Braip',
                'commission_rate': 0.50,
                'cookie_duration': 30
            },
            'kirvano': {
                'name': 'Kirvano',
                'commission_rate': 0.40,
                'cookie_duration': 30
            }
        }
    
    def configure_platform(self, platform: str, credentials: Dict[str, str]) -> Dict[str, Any]:
        """Configura credenciais de uma plataforma"""
        
        try:
            if platform == 'mercadolivre':
                self.affiliates[platform] = MercadoLivreAffiliate(
                    app_id=credentials['app_id'],
                    secret_key=credentials['secret_key']
                )
            elif platform == 'amazon':
                self.affiliates[platform] = AmazonAffiliate(
                    access_key=credentials['access_key'],
                    secret_key=credentials['secret_key'],
                    associate_tag=credentials['associate_tag']
                )
            elif platform == 'shopee':
                self.affiliates[platform] = ShopeeAffiliate(
                    partner_id=credentials['partner_id'],
                    partner_key=credentials['partner_key']
                )
            elif platform == 'hotmart':
                self.affiliates[platform] = HotmartAffiliate(
                    client_id=credentials['client_id'],
                    client_secret=credentials['client_secret'],
                    basic_token=credentials['basic_token']
                )
            elif platform == 'eduzz':
                self.affiliates[platform] = EduzzAffiliate(
                    email=credentials['email'],
                    public_key=credentials['public_key'],
                    api_key=credentials['api_key']
                )
            elif platform == 'monetizze':
                self.affiliates[platform] = MonetizzeAffiliate(
                    token=credentials['token'],
                    email=credentials['email']
                )
            elif platform == 'kiwify':
                from services.advanced_affiliate_features import KiwifyAffiliate
                self.affiliates[platform] = KiwifyAffiliate(
                    api_key=credentials['api_key'],
                    secret_key=credentials['secret_key']
                )
            elif platform == 'braip':
                from services.advanced_affiliate_features import BraipAffiliate
                self.affiliates[platform] = BraipAffiliate(
                    email=credentials['email'],
                    token=credentials['token'],
                    secret_key=credentials['secret_key']
                )
            elif platform == 'kirvano':
                from services.advanced_affiliate_features import KirvanoAffiliate
                self.affiliates[platform] = KirvanoAffiliate(
                    api_key=credentials['api_key'],
                    secret=credentials['secret']
                )
            else:
                return {
                    'success': False,
                    'error': f'Plataforma {platform} não suportada'
                }
            
            return {
                'success': True,
                'message': f'Plataforma {platform} configurada com sucesso!'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro ao configurar {platform}: {str(e)}'
            }
    
    def search_products(self, query: str, platforms: List[str] = None, limit: int = 50) -> Dict[str, Any]:
        """Busca produtos em múltiplas plataformas"""
        
        if platforms is None:
            platforms = list(self.affiliates.keys())
        
        all_products = []
        results_by_platform = {}
        
        for platform in platforms:
            if platform not in self.affiliates:
                continue
            
            try:
                affiliate = self.affiliates[platform]
                
                if hasattr(affiliate, 'search_products'):
                    result = affiliate.search_products(query, limit)
                elif hasattr(affiliate, 'get_products'):
                    result = affiliate.get_products()
                else:
                    continue
                
                if result['success']:
                    products = result['products']
                    all_products.extend(products)
                    results_by_platform[platform] = {
                        'count': len(products),
                        'products': products
                    }
                else:
                    results_by_platform[platform] = {
                        'count': 0,
                        'error': result['error']
                    }
                    
            except Exception as e:
                results_by_platform[platform] = {
                    'count': 0,
                    'error': f'Erro na busca: {str(e)}'
                }
        
        # Cache dos resultados
        cache_key = f"{query}_{'-'.join(platforms)}"
        self.products_cache[cache_key] = {
            'products': all_products,
            'timestamp': datetime.now().isoformat(),
            'expires_at': (datetime.now() + timedelta(hours=1)).isoformat()
        }
        
        return {
            'success': True,
            'query': query,
            'total_products': len(all_products),
            'platforms_searched': len(platforms),
            'results_by_platform': results_by_platform,
            'products': all_products
        }
    
    def generate_tracking_link(self, product_id: str, platform: str, user_id: str) -> Dict[str, Any]:
        """Gera link de rastreamento personalizado"""
        
        try:
            tracking_id = f"jgnext_{user_id}_{platform}_{uuid.uuid4().hex[:8]}"
            
            # Encontrar o produto
            product = None
            for cache_data in self.products_cache.values():
                for p in cache_data['products']:
                    if p['id'] == product_id and p['platform'] == platform:
                        product = p
                        break
                if product:
                    break
            
            if not product:
                return {
                    'success': False,
                    'error': 'Produto não encontrado'
                }
            
            # Gerar URL de tracking
            base_url = product['affiliate_url']
            tracking_params = {
                'utm_source': 'jgnext',
                'utm_medium': 'affiliate',
                'utm_campaign': tracking_id,
                'utm_content': user_id
            }
            
            if '?' in base_url:
                tracking_url = f"{base_url}&{urlencode(tracking_params)}"
            else:
                tracking_url = f"{base_url}?{urlencode(tracking_params)}"
            
            # Salvar tracking
            self.tracking_links[tracking_id] = {
                'product_id': product_id,
                'platform': platform,
                'user_id': user_id,
                'original_url': base_url,
                'tracking_url': tracking_url,
                'created_at': datetime.now().isoformat(),
                'clicks': 0,
                'conversions': 0
            }
            
            return {
                'success': True,
                'tracking_id': tracking_id,
                'tracking_url': tracking_url,
                'product': product
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro ao gerar tracking: {str(e)}'
            }
    
    def track_click(self, tracking_id: str) -> Dict[str, Any]:
        """Registra clique no link de afiliado"""
        
        try:
            if tracking_id not in self.tracking_links:
                return {
                    'success': False,
                    'error': 'Link de tracking não encontrado'
                }
            
            # Incrementar contador de cliques
            self.tracking_links[tracking_id]['clicks'] += 1
            self.tracking_links[tracking_id]['last_click'] = datetime.now().isoformat()
            
            # Retornar URL de redirecionamento
            return {
                'success': True,
                'redirect_url': self.tracking_links[tracking_id]['tracking_url'],
                'clicks': self.tracking_links[tracking_id]['clicks']
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro no tracking: {str(e)}'
            }
    
    def register_commission(self, tracking_id: str, sale_amount: Decimal, commission_amount: Decimal) -> Dict[str, Any]:
        """Registra comissão de venda"""
        
        try:
            if tracking_id not in self.tracking_links:
                return {
                    'success': False,
                    'error': 'Link de tracking não encontrado'
                }
            
            tracking_data = self.tracking_links[tracking_id]
            
            commission = Commission(
                id=str(uuid.uuid4()),
                affiliate_id=tracking_data['user_id'],
                product_id=tracking_data['product_id'],
                platform=tracking_data['platform'],
                sale_amount=sale_amount,
                commission_amount=commission_amount,
                commission_rate=float(commission_amount / sale_amount),
                sale_date=datetime.now().isoformat(),
                status='confirmed'
            )
            
            self.commissions.append(commission)
            
            # Incrementar conversões
            self.tracking_links[tracking_id]['conversions'] += 1
            
            return {
                'success': True,
                'commission': asdict(commission),
                'message': 'Comissão registrada com sucesso!'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro ao registrar comissão: {str(e)}'
            }
    
    def get_affiliate_stats(self, user_id: str) -> Dict[str, Any]:
        """Obtém estatísticas do afiliado"""
        
        try:
            # Filtrar dados do usuário
            user_links = {k: v for k, v in self.tracking_links.items() if v['user_id'] == user_id}
            user_commissions = [c for c in self.commissions if c.affiliate_id == user_id]
            
            # Calcular estatísticas
            total_clicks = sum(link['clicks'] for link in user_links.values())
            total_conversions = sum(link['conversions'] for link in user_links.values())
            total_commissions = sum(c.commission_amount for c in user_commissions)
            
            conversion_rate = (total_conversions / total_clicks * 100) if total_clicks > 0 else 0
            
            # Estatísticas por plataforma
            platform_stats = {}
            for platform in self.platforms.keys():
                platform_links = [l for l in user_links.values() if l['platform'] == platform]
                platform_commissions = [c for c in user_commissions if c.platform == platform]
                
                platform_stats[platform] = {
                    'clicks': sum(l['clicks'] for l in platform_links),
                    'conversions': sum(l['conversions'] for l in platform_links),
                    'commissions': sum(c.commission_amount for c in platform_commissions),
                    'links_count': len(platform_links)
                }
            
            return {
                'success': True,
                'user_id': user_id,
                'summary': {
                    'total_clicks': total_clicks,
                    'total_conversions': total_conversions,
                    'total_commissions': float(total_commissions),
                    'conversion_rate': round(conversion_rate, 2),
                    'active_links': len(user_links)
                },
                'platform_stats': platform_stats,
                'recent_commissions': [asdict(c) for c in user_commissions[-10:]]
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro nas estatísticas: {str(e)}'
            }
    
    def get_available_platforms(self) -> Dict[str, Any]:
        """Lista plataformas disponíveis"""
        
        platforms_info = []
        for platform_id, platform_data in self.platforms.items():
            platforms_info.append({
                'id': platform_id,
                'name': platform_data['name'],
                'commission_rate': platform_data['commission_rate'],
                'cookie_duration': platform_data['cookie_duration'],
                'configured': platform_id in self.affiliates,
                'status': 'active' if platform_id in self.affiliates else 'not_configured'
            })
        
        return {
            'success': True,
            'platforms': platforms_info,
            'configured_count': len(self.affiliates),
            'total_count': len(self.platforms)
        }

# Instância global
affiliate_system = AffiliateMarketingSystem()

def get_affiliate_system():
    """Retorna instância do sistema de afiliados"""
    return affiliate_system
