#!/usr/bin/env python3
"""
🔧 JGNEXT - Rotas Completas de Integração
APIs para créditos IA, Stripe real, modo teste e monitoramento
"""

from flask import Blueprint, request, jsonify, render_template_string
from datetime import datetime
from services.ai_credit_manager import ai_credit_manager
from services.stripe_integration import stripe_manager, stripe_real_bp
from services.private_test_mode import require_test_access, api_require_test_access, private_test_mode
from services.intelligent_monitor import intelligent_monitor, get_monitoring_dashboard

# Blueprint principal
integration_bp = Blueprint('integration', __name__, url_prefix='/api')

# === ROTAS DE CRÉDITOS IA ===

@integration_bp.route('/credits/balance/<tenant_id>', methods=['GET'])
@api_require_test_access
def get_credit_balance(tenant_id):
    """Consulta saldo de créditos de um tenant"""
    
    try:
        balance = ai_credit_manager._get_tenant_credit_balance(tenant_id)
        status = ai_credit_manager.check_credit_levels(tenant_id)
        
        return jsonify({
            'success': True,
            'tenant_id': tenant_id,
            'balance': balance,
            'status': status,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@integration_bp.route('/credits/consume', methods=['POST'])
@api_require_test_access
def consume_credits():
    """Consome créditos de uma chamada IA"""
    
    try:
        data = request.get_json()
        
        required_fields = ['tenant_id', 'tokens_used']
        if not all(field in data for field in required_fields):
            return jsonify({
                'error': 'Campos obrigatórios: tenant_id, tokens_used'
            }), 400
        
        result = ai_credit_manager.consume_credits(
            tenant_id=data['tenant_id'],
            tokens_used=data['tokens_used'],
            provider=data.get('provider', 'groq')
        )
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@integration_bp.route('/credits/analytics/<tenant_id>', methods=['GET'])
@api_require_test_access
def get_credit_analytics(tenant_id):
    """Retorna analytics de uso de créditos"""
    
    try:
        analytics = ai_credit_manager.get_credit_analytics(tenant_id)
        return jsonify({
            'success': True,
            'analytics': analytics
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@integration_bp.route('/credits/process-payment', methods=['POST'])
@api_require_test_access
def process_payment_to_credits():
    """Processa pagamento e compra créditos automaticamente"""
    
    try:
        data = request.get_json()
        
        required_fields = ['tenant_id', 'amount_paid', 'stripe_payment_id']
        if not all(field in data for field in required_fields):
            return jsonify({
                'error': 'Campos obrigatórios: tenant_id, amount_paid, stripe_payment_id'
            }), 400
        
        result = ai_credit_manager.process_payment_to_credits(data)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# === ROTAS DE MONITORAMENTO ===

@integration_bp.route('/monitoring/dashboard', methods=['GET'])
@api_require_test_access
def monitoring_dashboard():
    """Dados do dashboard de monitoramento"""
    
    try:
        data = get_monitoring_dashboard()
        return jsonify({
            'success': True,
            'dashboard': data
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@integration_bp.route('/monitoring/start', methods=['POST'])
@api_require_test_access
def start_monitoring():
    """Inicia o monitoramento"""
    
    try:
        intelligent_monitor.start_monitoring()
        
        return jsonify({
            'success': True,
            'message': 'Monitoramento iniciado',
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@integration_bp.route('/monitoring/stop', methods=['POST']) 
@api_require_test_access
def stop_monitoring():
    """Para o monitoramento"""
    
    try:
        intelligent_monitor.stop_monitoring()
        
        return jsonify({
            'success': True,
            'message': 'Monitoramento parado',
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@integration_bp.route('/monitoring/alerts', methods=['GET'])
@api_require_test_access
def get_alerts():
    """Lista alertas recentes"""
    
    try:
        from extensions import db
        from datetime import timedelta
        
        # Buscar alertas das últimas 24h
        alerts = db.session.execute("""
            SELECT id, type, severity, message, tenant_id, value, created_at, resolved
            FROM system_alerts 
            WHERE created_at >= ?
            ORDER BY created_at DESC
            LIMIT 50
        """, (datetime.utcnow() - timedelta(hours=24),)).fetchall()
        
        alert_list = []
        for alert in alerts:
            alert_list.append({
                'id': alert[0],
                'type': alert[1],
                'severity': alert[2],
                'message': alert[3],
                'tenant_id': alert[4],
                'value': alert[5],
                'created_at': alert[6],
                'resolved': bool(alert[7])
            })
        
        return jsonify({
            'success': True,
            'alerts': alert_list,
            'total': len(alert_list)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# === ROTAS DE STATUS ===

@integration_bp.route('/status/private-mode', methods=['GET'])
def private_mode_status():
    """Status do modo privado"""
    
    return jsonify({
        'private_mode_active': private_test_mode.is_private_mode,
        'test_tenant_prefix': private_test_mode.test_tenant_prefix,
        'total_test_tenants': len(private_test_mode.test_tenants),
        'has_ip_whitelist': len(private_test_mode.allowed_ips) > 0
    })

@integration_bp.route('/status/system', methods=['GET'])
@api_require_test_access
def system_status():
    """Status geral do sistema"""
    
    try:
        # Status dos serviços principais
        monitoring_data = get_monitoring_dashboard()
        
        # Contar tenants ativos
        from extensions import db
        active_tenants = db.session.execute(
            "SELECT COUNT(*) FROM tenant WHERE status = 'active'"
        ).scalar() or 0
        
        # Total de créditos em circulação
        total_credits = db.session.execute(
            "SELECT COALESCE(SUM(ai_credits), 0) FROM tenant"
        ).scalar() or 0
        
        return jsonify({
            'success': True,
            'system': {
                'status': 'operational',
                'private_mode': private_test_mode.is_private_mode,
                'monitoring_active': intelligent_monitor.is_monitoring,
                'active_tenants': active_tenants,
                'total_ai_credits': total_credits,
                'last_check': datetime.utcnow().isoformat()
            },
            'monitoring': monitoring_data
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# === ROTAS DE ADMINISTRAÇÃO ===

@integration_bp.route('/admin/tenants', methods=['GET'])
@api_require_test_access  
def list_tenants():
    """Lista todos os tenants (admin)"""
    
    try:
        from extensions import db
        
        tenants = db.session.execute("""
            SELECT id, name, status, subscription_plan, ai_credits, 
                   custom_domain, created_at
            FROM tenant 
            ORDER BY created_at DESC
        """).fetchall()
        
        tenant_list = []
        for tenant in tenants:
            tenant_list.append({
                'id': tenant[0],
                'name': tenant[1],
                'status': tenant[2],
                'subscription_plan': tenant[3],
                'ai_credits': tenant[4] or 0,
                'custom_domain': tenant[5],
                'created_at': tenant[6]
            })
        
        return jsonify({
            'success': True,
            'tenants': tenant_list,
            'total': len(tenant_list)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@integration_bp.route('/admin/grant-credits', methods=['POST'])
@api_require_test_access
def grant_credits():
    """Concede créditos manualmente a um tenant (admin)"""
    
    try:
        data = request.get_json()
        
        required_fields = ['tenant_id', 'credits']
        if not all(field in data for field in required_fields):
            return jsonify({
                'error': 'Campos obrigatórios: tenant_id, credits'
            }), 400
        
        tenant_id = data['tenant_id']
        credits = int(data['credits'])
        reason = data.get('reason', 'Concessão manual do admin')
        
        # Atualizar créditos
        ai_credit_manager._update_tenant_credits(tenant_id, credits)
        
        # Log da operação
        from extensions import db
        db.session.execute("""
            INSERT INTO admin_actions (action_type, tenant_id, details, performed_at)
            VALUES (?, ?, ?, ?)
        """, (
            'grant_credits',
            tenant_id,
            f'Concedidos {credits} créditos - {reason}',
            datetime.utcnow()
        ))
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'tenant_id': tenant_id,
            'credits_granted': credits,
            'new_balance': ai_credit_manager._get_tenant_credit_balance(tenant_id),
            'reason': reason
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# === PÁGINA DE DASHBOARD DE MONITORAMENTO ===

@integration_bp.route('/dashboard/monitoring', methods=['GET'])
@require_test_access
def monitoring_dashboard_page():
    """Página HTML do dashboard de monitoramento"""
    
    return render_template_string("""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>JGNEXT - Dashboard de Monitoramento 24/7</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #0a0a0a;
            color: #ffffff;
            line-height: 1.6;
        }
        
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            text-align: center;
            box-shadow: 0 2px 10px rgba(0,0,0,0.3);
        }
        
        .header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        
        .header .subtitle {
            font-size: 1.2em;
            opacity: 0.9;
        }
        
        .dashboard {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            padding: 20px;
            max-width: 1400px;
            margin: 0 auto;
        }
        
        .card {
            background: linear-gradient(145deg, #1a1a1a, #2a2a2a);
            border-radius: 15px;
            padding: 20px;
            box-shadow: 0 8px 25px rgba(0,0,0,0.3);
            border: 1px solid #333;
        }
        
        .card h3 {
            color: #4CAF50;
            margin-bottom: 15px;
            font-size: 1.3em;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .metric {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin: 10px 0;
            padding: 10px;
            background: rgba(255,255,255,0.05);
            border-radius: 8px;
        }
        
        .metric-value {
            font-weight: bold;
            font-size: 1.1em;
        }
        
        .status-good { color: #4CAF50; }
        .status-warning { color: #FF9800; }
        .status-critical { color: #F44336; }
        
        .progress-bar {
            width: 100%;
            height: 8px;
            background: #333;
            border-radius: 4px;
            overflow: hidden;
            margin: 10px 0;
        }
        
        .progress-fill {
            height: 100%;
            transition: width 0.3s ease;
            border-radius: 4px;
        }
        
        .progress-good { background: #4CAF50; }
        .progress-warning { background: #FF9800; }
        .progress-critical { background: #F44336; }
        
        .alert {
            margin: 10px 0;
            padding: 15px;
            border-radius: 8px;
            border-left: 4px solid;
        }
        
        .alert-warning {
            background: rgba(255, 152, 0, 0.1);
            border-color: #FF9800;
        }
        
        .alert-critical {
            background: rgba(244, 67, 54, 0.1);
            border-color: #F44336;
        }
        
        .timestamp {
            font-size: 0.9em;
            opacity: 0.7;
            margin-top: 20px;
            text-align: center;
        }
        
        .auto-refresh {
            position: fixed;
            top: 20px;
            right: 20px;
            background: rgba(76, 175, 80, 0.2);
            padding: 10px 20px;
            border-radius: 25px;
            border: 1px solid #4CAF50;
            font-size: 0.9em;
        }
        
        @keyframes pulse {
            0% { opacity: 1; }
            50% { opacity: 0.5; }
            100% { opacity: 1; }
        }
        
        .pulse { animation: pulse 2s infinite; }
    </style>
</head>
<body>
    <div class="header">
        <h1>🔥 JGNEXT Monitor 24/7</h1>
        <div class="subtitle">Sistema Inteligente de Monitoramento</div>
    </div>
    
    <div class="auto-refresh pulse">
        🔄 Auto-refresh: 30s
    </div>
    
    <div class="dashboard" id="dashboard">
        <div class="card">
            <h3>⚡ Carregando...</h3>
            <p>Buscando dados do sistema...</p>
        </div>
    </div>
    
    <script>
        async function loadDashboard() {
            try {
                const response = await fetch('/api/monitoring/dashboard');
                const data = await response.json();
                
                if (data.success) {
                    renderDashboard(data.dashboard);
                } else {
                    showError(data.error);
                }
            } catch (error) {
                showError('Erro ao carregar dashboard: ' + error.message);
            }
        }
        
        function renderDashboard(data) {
            const dashboard = document.getElementById('dashboard');
            dashboard.innerHTML = '';
            
            // Sistema
            if (data.system) {
                dashboard.appendChild(createSystemCard(data.system));
            }
            
            // Serviços
            if (data.services && data.services.length > 0) {
                dashboard.appendChild(createServicesCard(data.services));
            }
            
            // IA Usage
            if (data.ai_usage && data.ai_usage.length > 0) {
                dashboard.appendChild(createAICard(data.ai_usage));
            }
            
            // Alertas
            if (data.alerts && data.alerts.length > 0) {
                dashboard.appendChild(createAlertsCard(data.alerts));
            }
            
            // Status do monitoramento
            if (data.monitoring_status) {
                dashboard.appendChild(createMonitoringCard(data.monitoring_status));
            }
        }
        
        function createSystemCard(system) {
            const card = document.createElement('div');
            card.className = 'card';
            
            const cpuClass = system.cpu_percent > 80 ? 'status-critical' : 
                           system.cpu_percent > 60 ? 'status-warning' : 'status-good';
            const memClass = system.memory_percent > 85 ? 'status-critical' : 
                           system.memory_percent > 70 ? 'status-warning' : 'status-good';
            
            card.innerHTML = `
                <h3>🖥️ Sistema</h3>
                <div class="metric">
                    <span>CPU</span>
                    <span class="metric-value ${cpuClass}">${system.cpu_percent.toFixed(1)}%</span>
                </div>
                <div class="progress-bar">
                    <div class="progress-fill ${cpuClass.replace('status-', 'progress-')}" 
                         style="width: ${system.cpu_percent}%"></div>
                </div>
                
                <div class="metric">
                    <span>Memória</span>
                    <span class="metric-value ${memClass}">${system.memory_percent.toFixed(1)}%</span>
                </div>
                <div class="progress-bar">
                    <div class="progress-fill ${memClass.replace('status-', 'progress-')}" 
                         style="width: ${system.memory_percent}%"></div>
                </div>
                
                <div class="metric">
                    <span>Disco</span>
                    <span class="metric-value">${system.disk_percent.toFixed(1)}%</span>
                </div>
                
                <div class="metric">
                    <span>Conexões</span>
                    <span class="metric-value">${system.active_connections}</span>
                </div>
                
                <div class="metric">
                    <span>Load Avg</span>
                    <span class="metric-value">${system.load_average.toFixed(2)}</span>
                </div>
            `;
            
            return card;
        }
        
        function createServicesCard(services) {
            const card = document.createElement('div');
            card.className = 'card';
            
            let servicesHtml = '<h3>🔧 Serviços</h3>';
            
            services.forEach(service => {
                const statusClass = service.status === 'running' ? 'status-good' : 
                                  service.status === 'stopped' ? 'status-critical' : 'status-warning';
                const statusIcon = service.status === 'running' ? '✅' : 
                                 service.status === 'stopped' ? '❌' : '⚠️';
                
                servicesHtml += `
                    <div class="metric">
                        <span>${statusIcon} ${service.name}</span>
                        <span class="metric-value ${statusClass}">${service.status}</span>
                    </div>
                `;
            });
            
            card.innerHTML = servicesHtml;
            return card;
        }
        
        function createAICard(aiUsage) {
            const card = document.createElement('div');
            card.className = 'card';
            
            let aiHtml = '<h3>🤖 Uso de IA</h3>';
            
            aiUsage.slice(0, 5).forEach(usage => {
                const creditsClass = usage.credits_remaining < 100 ? 'status-critical' : 
                                   usage.credits_remaining < 500 ? 'status-warning' : 'status-good';
                
                aiHtml += `
                    <div class="metric">
                        <span>${usage.tenant_id}</span>
                        <span class="metric-value ${creditsClass}">${usage.credits_remaining} créditos</span>
                    </div>
                `;
            });
            
            card.innerHTML = aiHtml;
            return card;
        }
        
        function createAlertsCard(alerts) {
            const card = document.createElement('div');
            card.className = 'card';
            
            let alertsHtml = '<h3>🚨 Alertas</h3>';
            
            alerts.slice(0, 5).forEach(alert => {
                const alertClass = alert.severity === 'critical' ? 'alert-critical' : 'alert-warning';
                
                alertsHtml += `
                    <div class="alert ${alertClass}">
                        <strong>${alert.type}</strong><br>
                        ${alert.message}
                    </div>
                `;
            });
            
            card.innerHTML = alertsHtml;
            return card;
        }
        
        function createMonitoringCard(status) {
            const card = document.createElement('div');
            card.className = 'card';
            
            const statusClass = status.active ? 'status-good' : 'status-critical';
            const statusIcon = status.active ? '✅' : '❌';
            
            card.innerHTML = `
                <h3>📊 Monitor Status</h3>
                <div class="metric">
                    <span>Status</span>
                    <span class="metric-value ${statusClass}">${statusIcon} ${status.active ? 'Ativo' : 'Inativo'}</span>
                </div>
                <div class="metric">
                    <span>Uptime</span>
                    <span class="metric-value">${status.uptime_hours}h</span>
                </div>
                <div class="metric">
                    <span>Auto-restart</span>
                    <span class="metric-value">${status.auto_restart_enabled ? '✅ Ativo' : '❌ Inativo'}</span>
                </div>
            `;
            
            return card;
        }
        
        function showError(error) {
            const dashboard = document.getElementById('dashboard');
            dashboard.innerHTML = `
                <div class="card">
                    <h3>❌ Erro</h3>
                    <p>${error}</p>
                </div>
            `;
        }
        
        // Carregar dashboard inicial
        loadDashboard();
        
        // Auto-refresh a cada 30 segundos
        setInterval(loadDashboard, 30000);
    </script>
</body>
</html>
    """)

# Função para registrar todas as rotas
def register_integration_routes(app):
    """Registra todas as rotas de integração"""
    
    # Registrar blueprint principal
    app.register_blueprint(integration_bp)
    
    # Registrar blueprint do Stripe
    app.register_blueprint(stripe_real_bp)
    
    # Iniciar monitoramento automaticamente
    intelligent_monitor.start_monitoring()
    
    app.logger.info("🔗 Rotas de integração registradas com sucesso")
    app.logger.info("   ✅ Créditos IA")
    app.logger.info("   ✅ Stripe real") 
    app.logger.info("   ✅ Modo teste privado")
    app.logger.info("   ✅ Monitoramento 24/7")
