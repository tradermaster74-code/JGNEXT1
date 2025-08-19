"""
🛍️ JGNEXT - ROTAS DO SISTEMA DE AFILIADOS
==========================================

API endpoints para integração com programas de afiliados
"""

from flask import Blueprint, request, jsonify, render_template_string
from services.affiliate_marketing import get_affiliate_system
from decimal import Decimal
import json

affiliate_bp = Blueprint('affiliate', __name__, url_prefix='/affiliate')

@affiliate_bp.route('/dashboard')
def affiliate_dashboard():
    """Dashboard do sistema de afiliados"""
    
    dashboard_html = """
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>🛍️ JGNEXT - Sistema de Afiliados</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body { 
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }
            .container { 
                max-width: 1400px; 
                margin: 0 auto; 
                background: white; 
                border-radius: 20px; 
                box-shadow: 0 20px 40px rgba(0,0,0,0.1);
                overflow: hidden;
            }
            .header { 
                background: linear-gradient(135deg, #ff6b6b, #4ecdc4);
                color: white; 
                padding: 30px; 
                text-align: center; 
            }
            .header h1 { 
                font-size: 2.5rem; 
                margin-bottom: 10px;
                text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
            }
            .content { 
                padding: 40px; 
            }
            .section { 
                margin-bottom: 40px; 
                padding: 30px; 
                border-radius: 15px; 
                box-shadow: 0 5px 15px rgba(0,0,0,0.08);
            }
            .platforms { background: linear-gradient(135deg, #ffecd2, #fcb69f); }
            .search { background: linear-gradient(135deg, #a8edea, #fed6e3); }
            .tracking { background: linear-gradient(135deg, #d299c2, #fef9d7); }
            .stats { background: linear-gradient(135deg, #89f7fe, #66a6ff); }
            .config { background: linear-gradient(135deg, #fdbb2d, #22c1c3); }
            
            .platforms-grid { 
                display: grid; 
                grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); 
                gap: 20px; 
                margin-top: 20px; 
            }
            .platform-card { 
                background: white; 
                padding: 20px; 
                border-radius: 10px; 
                box-shadow: 0 5px 15px rgba(0,0,0,0.1);
                border-left: 5px solid #4ecdc4;
            }
            .platform-card h4 { 
                color: #333; 
                margin-bottom: 10px; 
            }
            .platform-status { 
                display: inline-block; 
                padding: 5px 10px; 
                border-radius: 20px; 
                font-size: 0.8rem; 
                font-weight: bold; 
            }
            .status-active { background: #4ecdc4; color: white; }
            .status-inactive { background: #ff6b6b; color: white; }
            
            .input-group { 
                margin: 15px 0; 
            }
            .input-group label { 
                display: block; 
                margin-bottom: 5px; 
                font-weight: bold; 
                color: #333; 
            }
            .input-group input, .input-group select, .input-group textarea { 
                width: 100%; 
                padding: 12px; 
                border: 2px solid #ddd; 
                border-radius: 8px; 
                font-size: 1rem;
                transition: border-color 0.3s;
            }
            .input-group input:focus, .input-group select:focus, .input-group textarea:focus { 
                border-color: #4ecdc4; 
                outline: none; 
            }
            
            .btn { 
                background: linear-gradient(135deg, #4ecdc4, #44a08d); 
                color: white; 
                border: none; 
                padding: 12px 25px; 
                border-radius: 25px; 
                cursor: pointer; 
                font-size: 1rem; 
                font-weight: bold;
                transition: transform 0.3s;
                margin: 5px;
            }
            .btn:hover { 
                transform: translateY(-2px); 
                box-shadow: 0 5px 15px rgba(0,0,0,0.2);
            }
            .btn-search { background: linear-gradient(135deg, #667eea, #764ba2); }
            .btn-config { background: linear-gradient(135deg, #f093fb, #f5576c); }
            .btn-track { background: linear-gradient(135deg, #4facfe, #00f2fe); }
            
            .results { 
                margin-top: 20px; 
                padding: 20px; 
                background: #f8f9fa; 
                border-radius: 10px; 
                border-left: 5px solid #4ecdc4;
            }
            .product-card { 
                background: white; 
                margin: 10px 0; 
                padding: 20px; 
                border-radius: 10px; 
                box-shadow: 0 3px 10px rgba(0,0,0,0.1);
                display: flex;
                align-items: center;
                gap: 20px;
            }
            .product-image { 
                width: 80px; 
                height: 80px; 
                border-radius: 10px; 
                object-fit: cover; 
            }
            .product-info { 
                flex: 1; 
            }
            .product-platform { 
                background: #4ecdc4; 
                color: white; 
                padding: 3px 8px; 
                border-radius: 15px; 
                font-size: 0.8rem; 
                display: inline-block; 
                margin-bottom: 5px; 
            }
            .product-price { 
                font-size: 1.2rem; 
                font-weight: bold; 
                color: #2c3e50; 
            }
            .product-commission { 
                color: #27ae60; 
                font-weight: bold; 
            }
            
            .stats-grid { 
                display: grid; 
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); 
                gap: 20px; 
                margin-top: 20px; 
            }
            .stat-card { 
                background: white; 
                padding: 20px; 
                border-radius: 10px; 
                text-align: center; 
                box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            }
            .stat-value { 
                font-size: 2rem; 
                font-weight: bold; 
                color: #4ecdc4; 
            }
            .stat-label { 
                color: #666; 
                margin-top: 5px; 
            }
            
            .config-section { 
                margin: 20px 0; 
                padding: 20px; 
                background: white; 
                border-radius: 10px; 
                box-shadow: 0 3px 10px rgba(0,0,0,0.1);
            }
            
            @media (max-width: 768px) {
                .platforms-grid { grid-template-columns: 1fr; }
                .stats-grid { grid-template-columns: repeat(2, 1fr); }
                .product-card { flex-direction: column; text-align: center; }
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🛍️ Sistema de Afiliados JGNEXT</h1>
                <p>Integração completa com programas de afiliados e marketplace</p>
            </div>
            
            <div class="content">
                <!-- Seção de Plataformas -->
                <div class="section platforms">
                    <h2>🏪 Plataformas Disponíveis</h2>
                    <div class="platforms-grid">
                        <div class="platform-card">
                            <h4>🛒 Mercado Livre</h4>
                            <span class="platform-status status-inactive">Não Configurado</span>
                            <p>Comissão: 5% | Cookie: 30 dias</p>
                        </div>
                        <div class="platform-card">
                            <h4>📦 Amazon Associates</h4>
                            <span class="platform-status status-inactive">Não Configurado</span>
                            <p>Comissão: 8% | Cookie: 24 horas</p>
                        </div>
                        <div class="platform-card">
                            <h4>🛍️ Shopee</h4>
                            <span class="platform-status status-inactive">Não Configurado</span>
                            <p>Comissão: 10% | Cookie: 7 dias</p>
                        </div>
                        <div class="platform-card">
                            <h4>🎓 Hotmart</h4>
                            <span class="platform-status status-inactive">Não Configurado</span>
                            <p>Comissão: 50% | Cookie: 30 dias</p>
                        </div>
                        <div class="platform-card">
                            <h4>💡 Eduzz</h4>
                            <span class="platform-status status-inactive">Não Configurado</span>
                            <p>Comissão: 40% | Cookie: 30 dias</p>
                        </div>
                        <div class="platform-card">
                            <h4>🚀 Monetizze</h4>
                            <span class="platform-status status-inactive">Não Configurado</span>
                            <p>Comissão: 45% | Cookie: 30 dias</p>
                        </div>
                        <div class="platform-card">
                            <h4>🥝 Kiwify</h4>
                            <span class="platform-status status-inactive">Não Configurado</span>
                            <p>Comissão: 30% | Cookie: 30 dias</p>
                        </div>
                        <div class="platform-card">
                            <h4>🎯 Braip</h4>
                            <span class="platform-status status-inactive">Não Configurado</span>
                            <p>Comissão: 50% | Cookie: 30 dias</p>
                        </div>
                        <div class="platform-card">
                            <h4>⚡ Kirvano</h4>
                            <span class="platform-status status-inactive">Não Configurado</span>
                            <p>Comissão: 40% | Cookie: 30 dias</p>
                        </div>
                    </div>
                </div>
                
                <!-- Seção de Configuração -->
                <div class="section config">
                    <h2>⚙️ Configurar Plataforma</h2>
                    <div class="input-group">
                        <label>Selecionar Plataforma:</label>
                        <select id="platformSelect">
                            <option value="">Escolha uma plataforma...</option>
                            <option value="mercadolivre">Mercado Livre</option>
                            <option value="amazon">Amazon Associates</option>
                            <option value="shopee">Shopee</option>
                            <option value="hotmart">Hotmart</option>
                            <option value="eduzz">Eduzz</option>
                            <option value="monetizze">Monetizze</option>
                            <option value="kiwify">Kiwify</option>
                            <option value="braip">Braip</option>
                            <option value="kirvano">Kirvano</option>
                        </select>
                    </div>
                    
                    <div id="configForm" style="display: none;">
                        <div id="credentialsFields"></div>
                        <button class="btn btn-config" onclick="configurePlatform()">Configurar Plataforma</button>
                    </div>
                </div>
                
                <!-- Seção de Busca -->
                <div class="section search">
                    <h2>🔍 Buscar Produtos</h2>
                    <div class="input-group">
                        <label>Termo de Busca:</label>
                        <input type="text" id="searchQuery" placeholder="Ex: smartphone, curso python, ebook marketing...">
                    </div>
                    <div class="input-group">
                        <label>Plataformas:</label>
                        <select id="searchPlatforms" multiple>
                            <option value="mercadolivre">Mercado Livre</option>
                            <option value="amazon">Amazon</option>
                            <option value="shopee">Shopee</option>
                            <option value="hotmart">Hotmart</option>
                            <option value="eduzz">Eduzz</option>
                            <option value="monetizze">Monetizze</option>
                        </select>
                    </div>
                    <button class="btn btn-search" onclick="searchProducts()">Buscar Produtos</button>
                    
                    <div id="searchResults" class="results" style="display: none;">
                        <h3>Resultados da Busca</h3>
                        <div id="productsList"></div>
                    </div>
                </div>
                
                <!-- Seção de Tracking -->
                <div class="section tracking">
                    <h2>📊 Gerar Link de Rastreamento</h2>
                    <div class="input-group">
                        <label>ID do Produto:</label>
                        <input type="text" id="trackProductId" placeholder="ID do produto">
                    </div>
                    <div class="input-group">
                        <label>Plataforma:</label>
                        <select id="trackPlatform">
                            <option value="">Selecione...</option>
                            <option value="mercadolivre">Mercado Livre</option>
                            <option value="amazon">Amazon</option>
                            <option value="shopee">Shopee</option>
                            <option value="hotmart">Hotmart</option>
                            <option value="eduzz">Eduzz</option>
                            <option value="monetizze">Monetizze</option>
                        </select>
                    </div>
                    <div class="input-group">
                        <label>ID do Usuário:</label>
                        <input type="text" id="trackUserId" placeholder="Seu ID de afiliado">
                    </div>
                    <button class="btn btn-track" onclick="generateTrackingLink()">Gerar Link</button>
                    
                    <div id="trackingResult" class="results" style="display: none;">
                        <h3>Link de Rastreamento Gerado</h3>
                        <div id="trackingLink"></div>
                    </div>
                </div>
                
                <!-- Seção de Estatísticas -->
                <div class="section stats">
                    <h2>📈 Estatísticas</h2>
                    <div class="input-group">
                        <label>ID do Usuário:</label>
                        <input type="text" id="statsUserId" placeholder="Seu ID de afiliado">
                    </div>
                    <button class="btn" onclick="getStats()">Ver Estatísticas</button>
                    
                    <div id="statsResults" class="results" style="display: none;">
                        <div class="stats-grid">
                            <div class="stat-card">
                                <div class="stat-value" id="totalClicks">0</div>
                                <div class="stat-label">Total de Cliques</div>
                            </div>
                            <div class="stat-card">
                                <div class="stat-value" id="totalConversions">0</div>
                                <div class="stat-label">Conversões</div>
                            </div>
                            <div class="stat-card">
                                <div class="stat-value" id="totalCommissions">R$ 0,00</div>
                                <div class="stat-label">Comissões</div>
                            </div>
                            <div class="stat-card">
                                <div class="stat-value" id="conversionRate">0%</div>
                                <div class="stat-label">Taxa de Conversão</div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        
        <script>
            // Configurações de credenciais por plataforma
            const platformCredentials = {
                mercadolivre: [
                    { name: 'app_id', label: 'App ID', type: 'text' },
                    { name: 'secret_key', label: 'Secret Key', type: 'password' }
                ],
                amazon: [
                    { name: 'access_key', label: 'Access Key', type: 'text' },
                    { name: 'secret_key', label: 'Secret Key', type: 'password' },
                    { name: 'associate_tag', label: 'Associate Tag', type: 'text' }
                ],
                shopee: [
                    { name: 'partner_id', label: 'Partner ID', type: 'text' },
                    { name: 'partner_key', label: 'Partner Key', type: 'password' }
                ],
                hotmart: [
                    { name: 'client_id', label: 'Client ID', type: 'text' },
                    { name: 'client_secret', label: 'Client Secret', type: 'password' },
                    { name: 'basic_token', label: 'Basic Token', type: 'password' }
                ],
                eduzz: [
                    { name: 'email', label: 'Email', type: 'email' },
                    { name: 'public_key', label: 'Public Key', type: 'text' },
                    { name: 'api_key', label: 'API Key', type: 'password' }
                ],
                monetizze: [
                    { name: 'token', label: 'Token', type: 'password' },
                    { name: 'email', label: 'Email', type: 'email' }
                ]
            };
            
            // Mostrar campos de configuração
            document.getElementById('platformSelect').addEventListener('change', function() {
                const platform = this.value;
                const configForm = document.getElementById('configForm');
                const credentialsFields = document.getElementById('credentialsFields');
                
                if (platform && platformCredentials[platform]) {
                    credentialsFields.innerHTML = '';
                    
                    platformCredentials[platform].forEach(field => {
                        const div = document.createElement('div');
                        div.className = 'input-group';
                        div.innerHTML = `
                            <label>${field.label}:</label>
                            <input type="${field.type}" id="${field.name}" name="${field.name}" placeholder="${field.label}">
                        `;
                        credentialsFields.appendChild(div);
                    });
                    
                    configForm.style.display = 'block';
                } else {
                    configForm.style.display = 'none';
                }
            });
            
            // Configurar plataforma
            async function configurePlatform() {
                const platform = document.getElementById('platformSelect').value;
                if (!platform) return;
                
                const credentials = {};
                platformCredentials[platform].forEach(field => {
                    credentials[field.name] = document.getElementById(field.name).value;
                });
                
                try {
                    const response = await fetch('/affiliate/configure', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ platform, credentials })
                    });
                    
                    const result = await response.json();
                    alert(result.success ? result.message : result.error);
                    
                    if (result.success) {
                        location.reload();
                    }
                } catch (error) {
                    alert('Erro ao configurar plataforma: ' + error.message);
                }
            }
            
            // Buscar produtos
            async function searchProducts() {
                const query = document.getElementById('searchQuery').value;
                const platformSelect = document.getElementById('searchPlatforms');
                const platforms = Array.from(platformSelect.selectedOptions).map(option => option.value);
                
                if (!query) {
                    alert('Digite um termo de busca');
                    return;
                }
                
                try {
                    const response = await fetch('/affiliate/search', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ query, platforms })
                    });
                    
                    const result = await response.json();
                    
                    if (result.success) {
                        displaySearchResults(result);
                    } else {
                        alert('Erro na busca: ' + result.error);
                    }
                } catch (error) {
                    alert('Erro na busca: ' + error.message);
                }
            }
            
            // Exibir resultados da busca
            function displaySearchResults(result) {
                const resultsDiv = document.getElementById('searchResults');
                const productsList = document.getElementById('productsList');
                
                productsList.innerHTML = '';
                
                result.products.forEach(product => {
                    const productDiv = document.createElement('div');
                    productDiv.className = 'product-card';
                    productDiv.innerHTML = `
                        <img src="${product.image_url || '/static/default-product.png'}" alt="${product.name}" class="product-image">
                        <div class="product-info">
                            <div class="product-platform">${product.platform}</div>
                            <h4>${product.name}</h4>
                            <p>${product.description}</p>
                            <div class="product-price">R$ ${parseFloat(product.price).toFixed(2)}</div>
                            <div class="product-commission">Comissão: R$ ${parseFloat(product.commission).toFixed(2)}</div>
                        </div>
                        <button class="btn btn-track" onclick="quickTrack('${product.id}', '${product.platform}')">
                            Gerar Link
                        </button>
                    `;
                    productsList.appendChild(productDiv);
                });
                
                resultsDiv.style.display = 'block';
            }
            
            // Gerar link de rastreamento rápido
            function quickTrack(productId, platform) {
                document.getElementById('trackProductId').value = productId;
                document.getElementById('trackPlatform').value = platform;
                document.getElementById('trackUserId').focus();
            }
            
            // Gerar link de rastreamento
            async function generateTrackingLink() {
                const productId = document.getElementById('trackProductId').value;
                const platform = document.getElementById('trackPlatform').value;
                const userId = document.getElementById('trackUserId').value;
                
                if (!productId || !platform || !userId) {
                    alert('Preencha todos os campos');
                    return;
                }
                
                try {
                    const response = await fetch('/affiliate/track', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ product_id: productId, platform, user_id: userId })
                    });
                    
                    const result = await response.json();
                    
                    if (result.success) {
                        const trackingDiv = document.getElementById('trackingResult');
                        const linkDiv = document.getElementById('trackingLink');
                        
                        linkDiv.innerHTML = `
                            <p><strong>Link de Rastreamento:</strong></p>
                            <input type="text" value="${result.tracking_url}" style="width: 100%; padding: 10px; margin: 10px 0;" readonly>
                            <button class="btn" onclick="copyToClipboard('${result.tracking_url}')">Copiar Link</button>
                            <p><strong>ID de Rastreamento:</strong> ${result.tracking_id}</p>
                        `;
                        
                        trackingDiv.style.display = 'block';
                    } else {
                        alert('Erro ao gerar link: ' + result.error);
                    }
                } catch (error) {
                    alert('Erro ao gerar link: ' + error.message);
                }
            }
            
            // Copiar para clipboard
            function copyToClipboard(text) {
                navigator.clipboard.writeText(text).then(() => {
                    alert('Link copiado para o clipboard!');
                });
            }
            
            // Obter estatísticas
            async function getStats() {
                const userId = document.getElementById('statsUserId').value;
                
                if (!userId) {
                    alert('Digite o ID do usuário');
                    return;
                }
                
                try {
                    const response = await fetch(`/affiliate/stats/${userId}`);
                    const result = await response.json();
                    
                    if (result.success) {
                        document.getElementById('totalClicks').textContent = result.summary.total_clicks;
                        document.getElementById('totalConversions').textContent = result.summary.total_conversions;
                        document.getElementById('totalCommissions').textContent = `R$ ${result.summary.total_commissions.toFixed(2)}`;
                        document.getElementById('conversionRate').textContent = `${result.summary.conversion_rate}%`;
                        
                        document.getElementById('statsResults').style.display = 'block';
                    } else {
                        alert('Erro ao obter estatísticas: ' + result.error);
                    }
                } catch (error) {
                    alert('Erro ao obter estatísticas: ' + error.message);
                }
            }
            
            // Carregar status das plataformas ao carregar a página
            window.addEventListener('load', async function() {
                try {
                    const response = await fetch('/affiliate/platforms');
                    const result = await response.json();
                    
                    if (result.success) {
                        result.platforms.forEach(platform => {
                            const statusElements = document.querySelectorAll(`.platform-card h4`);
                            statusElements.forEach(element => {
                                if (element.textContent.includes(platform.name)) {
                                    const statusSpan = element.nextElementSibling;
                                    if (platform.configured) {
                                        statusSpan.textContent = 'Configurado';
                                        statusSpan.className = 'platform-status status-active';
                                    }
                                }
                            });
                        });
                    }
                } catch (error) {
                    console.error('Erro ao carregar plataformas:', error);
                }
            });
        </script>
    </body>
    </html>
    """
    
    return dashboard_html

@affiliate_bp.route('/platforms')
def get_platforms():
    """Lista plataformas disponíveis"""
    
    try:
        affiliate_system = get_affiliate_system()
        result = affiliate_system.get_available_platforms()
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro ao listar plataformas: {str(e)}'
        }), 500

@affiliate_bp.route('/configure', methods=['POST'])
def configure_platform():
    """Configura credenciais de uma plataforma"""
    
    try:
        data = request.get_json()
        platform = data.get('platform')
        credentials = data.get('credentials', {})
        
        if not platform or not credentials:
            return jsonify({
                'success': False,
                'error': 'Plataforma e credenciais são obrigatórios'
            }), 400
        
        affiliate_system = get_affiliate_system()
        result = affiliate_system.configure_platform(platform, credentials)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro na configuração: {str(e)}'
        }), 500

@affiliate_bp.route('/search', methods=['POST'])
def search_products():
    """Busca produtos em múltiplas plataformas"""
    
    try:
        data = request.get_json()
        query = data.get('query', '')
        platforms = data.get('platforms', [])
        limit = data.get('limit', 50)
        
        if not query:
            return jsonify({
                'success': False,
                'error': 'Termo de busca é obrigatório'
            }), 400
        
        affiliate_system = get_affiliate_system()
        result = affiliate_system.search_products(query, platforms, limit)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro na busca: {str(e)}'
        }), 500

@affiliate_bp.route('/track', methods=['POST'])
def generate_tracking():
    """Gera link de rastreamento"""
    
    try:
        data = request.get_json()
        product_id = data.get('product_id')
        platform = data.get('platform')
        user_id = data.get('user_id')
        
        if not all([product_id, platform, user_id]):
            return jsonify({
                'success': False,
                'error': 'Todos os campos são obrigatórios'
            }), 400
        
        affiliate_system = get_affiliate_system()
        result = affiliate_system.generate_tracking_link(product_id, platform, user_id)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro no tracking: {str(e)}'
        }), 500

@affiliate_bp.route('/click/<tracking_id>')
def track_click(tracking_id):
    """Registra clique e redireciona"""
    
    try:
        affiliate_system = get_affiliate_system()
        result = affiliate_system.track_click(tracking_id)
        
        if result['success']:
            return f"""
            <html>
            <head>
                <meta http-equiv="refresh" content="0; URL={result['redirect_url']}">
            </head>
            <body>
                <p>Redirecionando para o produto...</p>
                <p>Cliques registrados: {result['clicks']}</p>
            </body>
            </html>
            """
        else:
            return jsonify(result), 404
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro no tracking: {str(e)}'
        }), 500

@affiliate_bp.route('/commission', methods=['POST'])
def register_commission():
    """Registra comissão de venda"""
    
    try:
        data = request.get_json()
        tracking_id = data.get('tracking_id')
        sale_amount = Decimal(str(data.get('sale_amount', 0)))
        commission_amount = Decimal(str(data.get('commission_amount', 0)))
        
        if not tracking_id or sale_amount <= 0:
            return jsonify({
                'success': False,
                'error': 'Dados de comissão inválidos'
            }), 400
        
        affiliate_system = get_affiliate_system()
        result = affiliate_system.register_commission(tracking_id, sale_amount, commission_amount)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro ao registrar comissão: {str(e)}'
        }), 500

@affiliate_bp.route('/stats/<user_id>')
def get_affiliate_stats(user_id):
    """Obtém estatísticas do afiliado"""
    
    try:
        affiliate_system = get_affiliate_system()
        result = affiliate_system.get_affiliate_stats(user_id)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro nas estatísticas: {str(e)}'
        }), 500

@affiliate_bp.route('/webhook/<platform>', methods=['POST'])
def webhook_handler(platform):
    """Handler para webhooks de plataformas"""
    
    try:
        data = request.get_json()
        
        # Processar webhook específico da plataforma
        if platform == 'hotmart':
            # Webhook do Hotmart
            if data.get('event') == 'PURCHASE_COMPLETE':
                tracking_id = data.get('data', {}).get('tracking_id')
                sale_amount = Decimal(str(data.get('data', {}).get('purchase', {}).get('price', 0)))
                commission_amount = Decimal(str(data.get('data', {}).get('commission', {}).get('value', 0)))
                
                if tracking_id:
                    affiliate_system = get_affiliate_system()
                    result = affiliate_system.register_commission(tracking_id, sale_amount, commission_amount)
                    return jsonify(result)
        
        elif platform == 'eduzz':
            # Webhook do Eduzz
            if data.get('status') == 'approved':
                tracking_id = data.get('tracking_id')
                sale_amount = Decimal(str(data.get('trans_value', 0)))
                commission_amount = Decimal(str(data.get('commission_value', 0)))
                
                if tracking_id:
                    affiliate_system = get_affiliate_system()
                    result = affiliate_system.register_commission(tracking_id, sale_amount, commission_amount)
                    return jsonify(result)
        
        elif platform == 'monetizze':
            # Webhook do Monetizze
            if data.get('tipoEvento') == 'COMPRA_CONFIRMADA':
                tracking_id = data.get('tracking_id')
                sale_amount = Decimal(str(data.get('valor', 0)))
                commission_amount = Decimal(str(data.get('comissao', 0)))
                
                if tracking_id:
                    affiliate_system = get_affiliate_system()
                    result = affiliate_system.register_commission(tracking_id, sale_amount, commission_amount)
                    return jsonify(result)
        
        return jsonify({'success': True, 'message': 'Webhook processado'})
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro no webhook: {str(e)}'
        }), 500

@affiliate_bp.route('/export/<user_id>')
def export_data(user_id):
    """Exporta dados do afiliado"""
    
    try:
        affiliate_system = get_affiliate_system()
        stats = affiliate_system.get_affiliate_stats(user_id)
        
        if not stats['success']:
            return jsonify(stats), 404
        
        # Criar CSV com os dados
        import csv
        import io
        from flask import make_response
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Cabeçalho
        writer.writerow(['Data', 'Produto', 'Plataforma', 'Valor Venda', 'Comissão', 'Status'])
        
        # Dados
        for commission in stats['recent_commissions']:
            writer.writerow([
                commission['sale_date'],
                commission['product_id'],
                commission['platform'],
                f"R$ {commission['sale_amount']}",
                f"R$ {commission['commission_amount']}",
                commission['status']
            ])
        
        output.seek(0)
        
        response = make_response(output.getvalue())
        response.headers['Content-Type'] = 'text/csv'
        response.headers['Content-Disposition'] = f'attachment; filename=affiliate_data_{user_id}.csv'
        
        return response
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro na exportação: {str(e)}'
        }), 500
