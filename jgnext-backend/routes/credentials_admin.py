"""
🔐 JGNEXT - PAINEL ADMINISTRATIVO DE CREDENCIAIS IA
=================================================

Endpoints para gerenciar credenciais IA armazenadas no cofre
"""

from flask import Blueprint, request, jsonify, render_template_string
from services.ai_credentials_manager import get_ai_credentials_manager
from services.private_test_mode import require_test_access
import json

credentials_admin = Blueprint('credentials_admin', __name__)

@credentials_admin.route('/admin/credentials/status')
@require_test_access
def credentials_status():
    """Status das credenciais IA armazenadas"""
    
    try:
        cred_manager = get_ai_credentials_manager()
        
        # Obter credenciais (sem senha)
        creds_result = cred_manager.get_ai_credentials()
        config_result = cred_manager.get_auto_purchase_config()
        
        status = {
            'vault_status': 'ATIVO',
            'credentials_stored': creds_result['success'],
            'config_loaded': config_result['success'],
            'timestamp': '2025-08-13',
            'security_level': 'MILITAR (RSA-4096 + AES-256)'
        }
        
        if creds_result['success']:
            creds = creds_result['credentials']
            status.update({
                'email': creds['email'],
                'services': creds['services'],
                'provider': creds['provider'],
                'purpose': creds['purpose']
            })
        
        if config_result['success']:
            config = config_result['config']
            status.update({
                'auto_purchase_enabled': config['auto_purchase_enabled'],
                'credit_thresholds': config['credit_thresholds'],
                'purchase_amounts': config['purchase_amounts'],
                'max_daily_purchases': config['max_daily_purchases']
            })
        
        return jsonify({
            'success': True,
            'status': status
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@credentials_admin.route('/admin/credentials/test-purchase')
@require_test_access
def test_purchase():
    """Testa compra de créditos com credenciais do cofre"""
    
    service = request.args.get('service', 'openai')
    amount = int(request.args.get('amount', 1000))
    
    try:
        cred_manager = get_ai_credentials_manager()
        
        result = cred_manager.purchase_credits_with_stored_credentials(
            service=service,
            amount=amount
        )
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@credentials_admin.route('/admin/credentials/dashboard')
@require_test_access
def credentials_dashboard():
    """Dashboard visual das credenciais"""
    
    html_template = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>🔐 JGNEXT - Painel de Credenciais IA</title>
        <meta charset="utf-8">
        <style>
            body { font-family: 'Segoe UI', Arial, sans-serif; margin: 0; padding: 20px; background: #0f1419; color: #ffffff; }
            .container { max-width: 1200px; margin: 0 auto; }
            .header { text-align: center; margin-bottom: 30px; }
            .card { background: #1e2328; border: 1px solid #3d4450; border-radius: 8px; padding: 20px; margin: 15px 0; }
            .status-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }
            .status-item { display: flex; justify-content: space-between; margin: 10px 0; padding: 8px; background: #2a2f36; border-radius: 4px; }
            .status-value { color: #4fc3f7; font-weight: bold; }
            .btn { background: #4fc3f7; color: #0f1419; border: none; padding: 10px 20px; border-radius: 4px; cursor: pointer; margin: 5px; }
            .btn:hover { background: #29b6f6; }
            .success { color: #66bb6a; }
            .warning { color: #ffca28; }
            .error { color: #ef5350; }
            .credential-info { background: #263238; padding: 15px; border-radius: 4px; margin: 10px 0; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🔐 JGNEXT - Painel de Credenciais IA</h1>
                <p>Gerenciamento seguro de credenciais para compra automática</p>
            </div>
            
            <div class="status-grid">
                <div class="card">
                    <h3>🛡️ Status do Cofre</h3>
                    <div class="credential-info">
                        <div class="status-item">
                            <span>Status do Cofre:</span>
                            <span class="status-value success">✅ ATIVO</span>
                        </div>
                        <div class="status-item">
                            <span>Criptografia:</span>
                            <span class="status-value">RSA-4096 + AES-256</span>
                        </div>
                        <div class="status-item">
                            <span>Nível de Segurança:</span>
                            <span class="status-value">MILITAR</span>
                        </div>
                        <div class="status-item">
                            <span>Última Verificação:</span>
                            <span class="status-value">AGORA</span>
                        </div>
                    </div>
                </div>
                
                <div class="card">
                    <h3>📧 Credenciais Armazenadas</h3>
                    <div class="credential-info">
                        <div class="status-item">
                            <span>Email:</span>
                            <span class="status-value">tradermaster74@gmail.com</span>
                        </div>
                        <div class="status-item">
                            <span>Senha:</span>
                            <span class="status-value success">🔒 PROTEGIDA</span>
                        </div>
                        <div class="status-item">
                            <span>Serviços:</span>
                            <span class="status-value">OpenAI, Claude</span>
                        </div>
                        <div class="status-item">
                            <span>Status:</span>
                            <span class="status-value success">✅ ATIVO</span>
                        </div>
                    </div>
                </div>
                
                <div class="card">
                    <h3>🤖 Compra Automática</h3>
                    <div class="credential-info">
                        <div class="status-item">
                            <span>Auto-compra:</span>
                            <span class="status-value success">✅ ATIVA</span>
                        </div>
                        <div class="status-item">
                            <span>Threshold OpenAI:</span>
                            <span class="status-value">1.000 créditos</span>
                        </div>
                        <div class="status-item">
                            <span>Threshold Claude:</span>
                            <span class="status-value">1.000 créditos</span>
                        </div>
                        <div class="status-item">
                            <span>Limite Diário:</span>
                            <span class="status-value">10 compras</span>
                        </div>
                    </div>
                </div>
                
                <div class="card">
                    <h3>💰 Configurações de Compra</h3>
                    <div class="credential-info">
                        <div class="status-item">
                            <span>OpenAI por compra:</span>
                            <span class="status-value">5.000 créditos</span>
                        </div>
                        <div class="status-item">
                            <span>Claude por compra:</span>
                            <span class="status-value">5.000 créditos</span>
                        </div>
                        <div class="status-item">
                            <span>Margem de lucro:</span>
                            <span class="status-value">65-70%</span>
                        </div>
                        <div class="status-item">
                            <span>Alertas para:</span>
                            <span class="status-value">suporte@jgnext.com</span>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="card">
                <h3>🧪 Testes de Compra</h3>
                <p>Teste a compra automática usando as credenciais do cofre:</p>
                <button class="btn" onclick="testPurchase('openai')">🤖 Testar OpenAI</button>
                <button class="btn" onclick="testPurchase('claude')">🧠 Testar Claude</button>
                <button class="btn" onclick="loadStatus()">🔄 Atualizar Status</button>
                
                <div id="test-results" style="margin-top: 20px; padding: 15px; background: #263238; border-radius: 4px; display: none;">
                    <h4>Resultado do Teste:</h4>
                    <pre id="result-content"></pre>
                </div>
            </div>
            
            <div class="card">
                <h3>📊 Como Funciona</h3>
                <div class="credential-info">
                    <p><strong>1. Cliente paga:</strong> Sistema recebe pagamento via Stripe</p>
                    <p><strong>2. Separação automática:</strong> 35% para créditos IA, 65% lucro</p>
                    <p><strong>3. Login seguro:</strong> Sistema usa credenciais do cofre</p>
                    <p><strong>4. Compra créditos:</strong> Automática em OpenAI/Claude</p>
                    <p><strong>5. Disponibilização:</strong> Créditos ficam disponíveis para o tenant</p>
                </div>
            </div>
        </div>
        
        <script>
            function testPurchase(service) {
                const resultDiv = document.getElementById('test-results');
                const resultContent = document.getElementById('result-content');
                
                resultDiv.style.display = 'block';
                resultContent.textContent = 'Testando compra em ' + service + '...';
                
                fetch('/admin/credentials/test-purchase?service=' + service + '&amount=1000')
                    .then(response => response.json())
                    .then(data => {
                        resultContent.textContent = JSON.stringify(data, null, 2);
                    })
                    .catch(error => {
                        resultContent.textContent = 'Erro: ' + error;
                    });
            }
            
            function loadStatus() {
                fetch('/admin/credentials/status')
                    .then(response => response.json())
                    .then(data => {
                        console.log('Status atualizado:', data);
                        alert('Status atualizado! Verifique o console para detalhes.');
                    })
                    .catch(error => {
                        alert('Erro ao carregar status: ' + error);
                    });
            }
        </script>
    </body>
    </html>
    """
    
    return render_template_string(html_template)

@credentials_admin.route('/admin/credentials/update-config', methods=['POST'])
@require_test_access
def update_config():
    """Atualiza configurações de compra automática"""
    
    try:
        new_config = request.get_json()
        cred_manager = get_ai_credentials_manager()
        
        result = cred_manager.update_purchase_config(new_config)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
