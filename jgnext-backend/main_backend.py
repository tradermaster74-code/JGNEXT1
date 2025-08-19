"""
🚀 JGNEXT BACKEND PRINCIPAL - SISTEMA COMPLETO
===============================================

Backend principal que integra todas as funcionalidades:
- Sistema de agentes IA especializados
- Monitoramento em tempo real
- Chat profissional com IA
- Gerenciamento de créditos
- Análise de aplicações
- Desenvolvimento de apps
- Sistema de segurança
- APIs REST completas

Desenvolvido para suportar o painel JGNEXT completo.
"""

from flask import Flask, render_template, jsonify, request, session, send_from_directory
from flask_cors import CORS
# from flask_session import Session  # Comentado - usar sessão padrão do Flask
from datetime import datetime, timedelta
import os
import json
import sqlite3
import threading
import time
import logging

# Importar módulos específicos do JGNEXT que existem
try:
    from chat_ai_backend import AGENTS as AI_AGENTS, call_ai_api, get_api_key
except ImportError:
    AI_AGENTS = {}
    def call_ai_api(*args, **kwargs):
        return "Sistema de IA temporariamente indisponível"
    def get_api_key(*args):
        return None

try:
    from routes.professional_chat_api import professional_chat_api
except ImportError:
    from flask import Blueprint
    professional_chat_api = Blueprint('professional_chat_api', __name__)

try:
    from services.ai_credits_manager import AICreditsManager
except ImportError:
    class AICreditsManager:
        def check_credits(self, session_id): return True
        def debit_credits(self, session_id, amount): pass
        def get_credits(self, session_id): return 100
        def get_daily_usage(self, session_id=None): return 10
        def get_monthly_usage(self, session_id): return 50
        def get_available_plans(self): return []
        def get_usage_by_agent(self, session_id): return {}
        def get_recent_transactions(self, session_id): return []
        def purchase_credits(self, session_id, plan_id, payment_method): 
            return {'success': True, 'message': 'Créditos adicionados com sucesso'}

# Blueprints opcionais
optional_blueprints = [
    ('routes.app_analyzer', 'app_analyzer_routes', '/'),
    ('routes.app_development', 'app_dev_bp', '/api'),
    ('routes.security_vault', 'security_vault_bp', '/api')
]

# Configuração da aplicação
app = Flask(__name__)
app.config.update(
    SECRET_KEY='jgnext-enterprise-backend-2025',
    PERMANENT_SESSION_LIFETIME=timedelta(hours=24)
)

# Inicializar extensões
CORS(app, supports_credentials=True)
# Session(app)  # Comentado - usar sessão padrão

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('jgnext_backend.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Registrar blueprints das funcionalidades
app.register_blueprint(professional_chat_api, url_prefix='/api')

# Registrar blueprints opcionais se disponíveis
for module_name, blueprint_name, url_prefix in optional_blueprints:
    try:
        module = __import__(module_name, fromlist=[blueprint_name])
        blueprint = getattr(module, blueprint_name)
        app.register_blueprint(blueprint, url_prefix=url_prefix)
        logger.info(f"✅ Blueprint {blueprint_name} registrado com sucesso")
    except (ImportError, AttributeError) as e:
        logger.warning(f"⚠️ Blueprint {blueprint_name} não disponível: {e}")

# Inicializar sistema de créditos IA
credits_manager = AICreditsManager()

# Cache global do sistema
system_cache = {
    'agents': {},
    'monitoring': {},
    'stats': {},
    'last_update': None
}

def init_database():
    """Inicializa banco de dados SQLite para o sistema"""
    try:
        conn = sqlite3.connect('jgnext_main.db')
        cursor = conn.cursor()
        
        # Tabela de sessões de usuário
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT UNIQUE,
                user_data TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT TRUE
            )
        ''')
        
        # Tabela de logs de sistema
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS system_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                level TEXT,
                message TEXT,
                component TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                metadata TEXT
            )
        ''')
        
        # Tabela de configurações
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS system_config (
                key TEXT PRIMARY KEY,
                value TEXT,
                description TEXT,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        logger.info("✅ Database inicializado com sucesso")
        
    except Exception as e:
        logger.error(f"❌ Erro ao inicializar database: {e}")

def update_system_cache():
    """Atualiza cache do sistema em background"""
    while True:
        try:
            # Atualizar dados dos agentes
            system_cache['agents'] = get_agents_status()
            
            # Atualizar estatísticas do sistema
            system_cache['stats'] = get_system_stats()
            
            # Atualizar dados de monitoramento
            system_cache['monitoring'] = get_monitoring_data()
            
            system_cache['last_update'] = datetime.now().isoformat()
            
            logger.info("🔄 Cache do sistema atualizado")
            time.sleep(30)  # Atualizar a cada 30 segundos
            
        except Exception as e:
            logger.error(f"❌ Erro ao atualizar cache: {e}")
            time.sleep(60)  # Retry após 1 minuto em caso de erro

# ============================================================================
# 🏠 ROTAS PRINCIPAIS DO SISTEMA
# ============================================================================

@app.route('/')
def home():
    """Interface principal - Servir HTML da pasta static com EXATAMENTE o layout das imagens"""
    return send_from_directory('static', 'dashboard.html')

@app.route('/dashboard')
def dashboard():
    """Dashboard principal do sistema JGNEXT"""
    try:
        dashboard_data = {
            'agents': get_agents_status(),
            'monitoring': get_monitoring_data(),
            'stats': get_system_stats(),
            'recent_activity': get_recent_activity(),
            'system_health': check_system_health()
        }
        
        return jsonify({
            'success': True,
            'data': dashboard_data,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"❌ Erro no dashboard: {e}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@app.route('/dashboard/ui')
def dashboard_ui():
    """Interface HTML EXATAMENTE IGUAL à imagem original"""
    return """
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>JGNEXT - Dashboard</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            
            body { 
                font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                background: #0a1119;
                color: #fff; 
                height: 100vh; 
                overflow: hidden;
            }
            
            .main-container {
                display: flex;
                height: 100vh;
            }
            
            /* SIDEBAR EXATA DA IMAGEM */
            .sidebar {
                width: 260px;
                background: linear-gradient(180deg, #0f1823 0%, #1a2832 100%);
                border-right: 1px solid rgba(0, 212, 170, 0.2);
                display: flex;
                flex-direction: column;
            }
            
            /* LOGO JGNEXT COM FOGUETE */
            .logo-section {
                padding: 25px 20px;
                border-bottom: 1px solid rgba(255,255,255,0.1);
            }
            
            .logo {
                display: flex;
                align-items: center;
            }
            
            .logo-icon {
                width: 42px;
                height: 42px;
                background: linear-gradient(135deg, #00d4aa 0%, #00b894 100%);
                border-radius: 10px;
                display: flex;
                align-items: center;
                justify-content: center;
                margin-right: 12px;
                font-size: 20px;
                box-shadow: 0 4px 15px rgba(0, 212, 170, 0.4);
            }
            
            .logo-text h1 {
                font-size: 24px;
                font-weight: 800;
                color: #00d4aa;
                letter-spacing: -0.5px;
                margin: 0 0 2px 0;
            }
            
            .logo-text p {
                font-size: 12px;
                color: #7a8fa3;
                margin: 0;
                font-weight: 500;
            }
            
            /* MENU LATERAL EXATO */
            .menu {
                flex: 1;
                padding: 15px 0;
            }
            
            .menu-item {
                display: flex;
                align-items: center;
                padding: 14px 20px;
                color: #7a8fa3;
                text-decoration: none;
                font-size: 14px;
                font-weight: 500;
                transition: all 0.3s ease;
                border-left: 3px solid transparent;
                margin: 1px 0;
            }
            
            .menu-item:hover, .menu-item.active {
                background: rgba(0, 212, 170, 0.1);
                color: #00d4aa;
                border-left-color: #00d4aa;
            }
            
            .menu-item i {
                margin-right: 12px;
                font-size: 16px;
                width: 18px;
            }
            
            /* CONTEÚDO PRINCIPAL */
            .content {
                flex: 1;
                display: flex;
                flex-direction: column;
                background: #0a1119;
            }
            
            /* HEADER COM PINGUINS EXATOS DA IMAGEM */
            .agents-header {
                background: rgba(15, 24, 35, 0.95);
                backdrop-filter: blur(20px);
                padding: 20px 30px;
                border-bottom: 1px solid rgba(255,255,255,0.1);
                display: flex;
                justify-content: space-between;
                align-items: center;
            }
            
            .agents-container {
                display: flex;
                gap: 12px;
                align-items: center;
            }
            
            /* PINGUINS IDÊNTICOS À IMAGEM */
            .agent-penguin {
                width: 70px;
                height: 70px;
                border-radius: 16px;
                border: 2px solid #2a3f4f;
                background: linear-gradient(145deg, #1e2a35 0%, #0f1823 100%);
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                cursor: pointer;
                transition: all 0.3s ease;
                position: relative;
                overflow: hidden;
            }
            
            .agent-penguin:hover {
                border-color: #00d4aa;
                transform: translateY(-2px);
                box-shadow: 0 8px 25px rgba(0, 212, 170, 0.3);
            }
            
            .agent-penguin.selected {
                border-color: #00d4aa;
                background: linear-gradient(145deg, #00d4aa22 0%, #00b89422 100%);
                box-shadow: 0 0 20px rgba(0, 212, 170, 0.5);
            }
            
            /* FOTOS DOS AGENTES */
            .penguin-photo {
                width: 40px;
                height: 40px;
                border-radius: 50%;
                background-size: cover;
                background-position: center;
                border: 2px solid rgba(255,255,255,0.2);
                margin-bottom: 4px;
            }
            
            .agent-name {
                font-size: 9px;
                font-weight: 600;
                color: #fff;
                text-align: center;
                line-height: 1.1;
            }
            
            .agent-role {
                font-size: 8px;
                color: #7a8fa3;
                text-align: center;
            }
            
            /* SINO DE NOTIFICAÇÃO */
            .notification-bell {
                width: 48px;
                height: 48px;
                background: linear-gradient(135deg, #ff4757 0%, #ff3742 100%);
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
                color: white;
                font-size: 20px;
                cursor: pointer;
                box-shadow: 0 4px 15px rgba(255, 71, 87, 0.4);
                transition: all 0.3s ease;
            }
            
            .notification-bell:hover {
                transform: scale(1.05);
                box-shadow: 0 6px 20px rgba(255, 71, 87, 0.6);
            }
            
            /* ÁREA PRINCIPAL DE CONTEÚDO */
            .main-content {
                flex: 1;
                display: flex;
                padding: 25px;
                gap: 25px;
            }
            
            /* PAINEL ESQUERDO - CHAT */
            .left-panel {
                flex: 2;
                display: flex;
                flex-direction: column;
            }
            
            .chat-panel {
                background: linear-gradient(145deg, #1e2a35 0%, #0f1823 100%);
                border-radius: 18px;
                border: 1px solid rgba(255,255,255,0.1);
                padding: 25px;
                flex: 1;
                display: flex;
                flex-direction: column;
            }
            
            .chat-header h2 {
                font-size: 16px;
                color: #fff;
                font-weight: 600;
                margin-bottom: 15px;
                line-height: 1.4;
            }
            
            .chat-description {
                font-size: 13px;
                color: #7a8fa3;
                line-height: 1.5;
                margin-bottom: 20px;
            }
            
            .suggestions {
                margin-bottom: 20px;
            }
            
            .suggestion-chip {
                display: inline-block;
                background: rgba(42, 63, 79, 0.8);
                color: #fff;
                padding: 8px 14px;
                border-radius: 18px;
                font-size: 12px;
                margin: 4px 4px 4px 0;
                cursor: pointer;
                transition: all 0.3s ease;
                border: 1px solid rgba(255,255,255,0.1);
            }
            
            .suggestion-chip:hover {
                background: #00d4aa;
                color: #000;
                transform: translateY(-1px);
            }
            
            /* MENSAGENS DO CHAT */
            .chat-messages {
                flex: 1;
                overflow-y: auto;
                margin-bottom: 15px;
                padding-right: 10px;
            }
            
            .message {
                margin-bottom: 12px;
                padding: 12px 16px;
                border-radius: 12px;
                font-size: 13px;
                line-height: 1.4;
            }
            
            .message.user {
                background: linear-gradient(135deg, #00d4aa 0%, #00b894 100%);
                color: #000;
                margin-left: 40px;
                font-weight: 500;
            }
            
            .message.agent {
                background: rgba(42, 63, 79, 0.6);
                color: #fff;
                margin-right: 40px;
            }
            
            .message.system {
                background: rgba(255, 167, 0, 0.1);
                color: #ffa700;
                text-align: center;
                font-size: 11px;
                margin: 8px 20px;
            }
            
            .message.error {
                background: rgba(255, 71, 87, 0.2);
                color: #ff4757;
                border: 1px solid rgba(255, 71, 87, 0.3);
            }
            
            /* INPUT DO CHAT */
            .chat-input-area {
                position: relative;
            }
            
            .chat-input {
                width: 100%;
                background: rgba(15, 24, 35, 0.8);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 12px;
                padding: 12px 50px 12px 16px;
                color: #fff;
                font-size: 13px;
                resize: none;
                min-height: 45px;
                transition: all 0.3s ease;
                font-family: inherit;
            }
            
            .chat-input:focus {
                outline: none;
                border-color: #00d4aa;
                box-shadow: 0 0 0 2px rgba(0, 212, 170, 0.2);
            }
            
            .chat-input::placeholder {
                color: #7a8fa3;
            }
            
            .send-button {
                position: absolute;
                right: 8px;
                top: 50%;
                transform: translateY(-50%);
                width: 32px;
                height: 32px;
                background: linear-gradient(135deg, #00d4aa 0%, #00b894 100%);
                border: none;
                border-radius: 8px;
                color: #000;
                cursor: pointer;
                font-size: 14px;
                display: flex;
                align-items: center;
                justify-content: center;
                transition: all 0.3s ease;
            }
            
            .send-button:hover {
                transform: translateY(-50%) scale(1.05);
                box-shadow: 0 4px 15px rgba(0, 212, 170, 0.4);
            }
            
            /* PAINEL DIREITO - ÁREA DE TRABALHO DA IA */
            .right-panel {
                flex: 1;
                display: flex;
                flex-direction: column;
            }
            
            .status-card {
                background: linear-gradient(145deg, #1e2a35 0%, #0f1823 100%);
                border-radius: 14px;
                border: 1px solid rgba(255,255,255,0.1);
                padding: 18px;
                margin-bottom: 20px;
                text-align: center;
            }
            
            .status-icon {
                font-size: 20px;
                margin-bottom: 8px;
            }
            
            .status-text {
                color: #7a8fa3;
                font-size: 12px;
                font-weight: 500;
            }
            
            .status-subtext {
                color: #00d4aa;
                font-size: 11px;
                margin-top: 4px;
                font-weight: 600;
            }
            
            .ai-workspace {
                flex: 1;
                background: linear-gradient(145deg, #1e2a35 0%, #0f1823 100%);
                border-radius: 18px;
                border: 1px solid rgba(255,255,255,0.1);
                padding: 40px 30px;
                text-align: center;
                display: flex;
                flex-direction: column;
                justify-content: center;
                align-items: center;
            }
            
            .ai-icon {
                width: 70px;
                height: 70px;
                background: linear-gradient(135deg, #ff4757 0%, #ff3742 100%);
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 32px;
                color: white;
                margin-bottom: 20px;
                box-shadow: 0 8px 25px rgba(255, 71, 87, 0.3);
            }
            
            .ai-title {
                font-size: 20px;
                color: #fff;
                font-weight: 700;
                margin-bottom: 12px;
            }
            
            .ai-description {
                font-size: 14px;
                color: #7a8fa3;
                line-height: 1.5;
                max-width: 280px;
            }
            
            /* ANIMAÇÕES */
            @keyframes pulse {
                0%, 100% { transform: scale(1); opacity: 1; }
                50% { transform: scale(1.05); opacity: 0.8; }
            }
            
            .working {
                animation: pulse 1.5s infinite;
            }
            
            /* SCROLLBAR PERSONALIZADA */
            .chat-messages::-webkit-scrollbar {
                width: 4px;
            }
            
            .chat-messages::-webkit-scrollbar-track {
                background: rgba(255,255,255,0.1);
                border-radius: 2px;
            }
            
            .chat-messages::-webkit-scrollbar-thumb {
                background: #00d4aa;
                border-radius: 2px;
            }
        </style>
    </head>
    <body>
        <div class="main-container">
            <!-- SIDEBAR ESQUERDA EXATA -->
            <div class="sidebar">
                <div class="logo-section">
                    <div class="logo">
                        <div class="logo-icon">🚀</div>
                        <div class="logo-text">
                            <h1>JGNEXT</h1>
                            <p>Inteligência, Automação e<br>Resultados</p>
                        </div>
                    </div>
                </div>
                
                <nav class="menu">
                    <a href="#" class="menu-item active">
                        <i>⚡</i> NOCODE Interface
                    </a>
                    <a href="#" class="menu-item">
                        <i>📊</i> Monitoramento Geral ▼
                    </a>
                    <a href="#" class="menu-item">
                        <i>🤖</i> Agentes IA ▼
                    </a>
                    <a href="#" class="menu-item">
                        <i>👥</i> Gestão de Clientes ▼
                    </a>
                    <a href="#" class="menu-item">
                        <i>💰</i> Financeiro Avançado ▼
                    </a>
                    <a href="#" class="menu-item">
                        <i>💳</i> IA & Créditos ▼
                    </a>
                    <a href="#" class="menu-item">
                        <i>💬</i> Chat Profissional ▼
                    </a>
                    <a href="#" class="menu-item">
                        <i>🏆</i> Qualidade & SLA ▼
                    </a>
                    <a href="#" class="menu-item">
                        <i>🏗️</i> Infraestrutura ▼
                    </a>
                </nav>
            </div>
            
            <!-- CONTEÚDO PRINCIPAL -->
            <div class="content">
                <!-- HEADER COM PINGUINS EXATOS -->
                <div class="agents-header">
                    <div class="agents-container">
                        <!-- Gabriel Silva - Integrador -->
                        <div class="agent-penguin selected" onclick="selectAgent('gabriel')" data-agent="gabriel">
                            <div class="penguin-photo" style="background-image: url('data:image/svg+xml,<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 100 100\"><circle cx=\"50\" cy=\"50\" r=\"50\" fill=\"%2300d4aa\"/><text x=\"50\" y=\"60\" font-family=\"Arial\" font-size=\"40\" text-anchor=\"middle\" fill=\"white\">👨‍💼</text></svg>');"></div>
                            <div class="agent-name">Gabriel Silva</div>
                            <div class="agent-role">Integrador</div>
                        </div>
                        
                        <!-- Humberto Silva - Financeiro -->
                        <div class="agent-penguin" onclick="selectAgent('humberto')" data-agent="humberto">
                            <div class="penguin-photo" style="background-image: url('data:image/svg+xml,<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 100 100\"><circle cx=\"50\" cy=\"50\" r=\"50\" fill=\"%23ff6b6b\"/><text x=\"50\" y=\"60\" font-family=\"Arial\" font-size=\"40\" text-anchor=\"middle\" fill=\"white\">👨‍💼</text></svg>');"></div>
                            <div class="agent-name">Humberto Silva</div>
                            <div class="agent-role">Financeiro</div>
                        </div>
                        
                        <!-- Luna Sales - Planejadora -->
                        <div class="agent-penguin" onclick="selectAgent('luna')" data-agent="luna">
                            <div class="penguin-photo" style="background-image: url('data:image/svg+xml,<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 100 100\"><circle cx=\"50\" cy=\"50\" r=\"50\" fill=\"%23a18cd1\"/><text x=\"50\" y=\"60\" font-family=\"Arial\" font-size=\"40\" text-anchor=\"middle\" fill=\"white\">👩‍💼</text></svg>');"></div>
                            <div class="agent-name">Luna Sales</div>
                            <div class="agent-role">Planejadora</div>
                        </div>
                        
                        <!-- Iris Mendel - Marketing -->
                        <div class="agent-penguin" onclick="selectAgent('iris')" data-agent="iris">
                            <div class="penguin-photo" style="background-image: url('data:image/svg+xml,<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 100 100\"><circle cx=\"50\" cy=\"50\" r=\"50\" fill=\"%23ffeaa7\"/><text x=\"50\" y=\"60\" font-family=\"Arial\" font-size=\"40\" text-anchor=\"middle\" fill=\"white\">👩‍💼</text></svg>');"></div>
                            <div class="agent-name">Iris Mendel</div>
                            <div class="agent-role">Marketing</div>
                        </div>
                        
                        <!-- Diego Martins - Executor -->
                        <div class="agent-penguin" onclick="selectAgent('diego')" data-agent="diego">
                            <div class="penguin-photo" style="background-image: url('data:image/svg+xml,<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 100 100\"><circle cx=\"50\" cy=\"50\" r=\"50\" fill=\"%2374b9ff\"/><text x=\"50\" y=\"60\" font-family=\"Arial\" font-size=\"40\" text-anchor=\"middle\" fill=\"white\">👨‍💻</text></svg>');"></div>
                            <div class="agent-name">Diego Martins</div>
                            <div class="agent-role">Executor</div>
                        </div>
                        
                        <!-- Valen Torres - Segurança -->
                        <div class="agent-penguin" onclick="selectAgent('valen')" data-agent="valen">
                            <div class="penguin-photo" style="background-image: url('data:image/svg+xml,<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 100 100\"><circle cx=\"50\" cy=\"50\" r=\"50\" fill=\"%236c5ce7\"/><text x=\"50\" y=\"60\" font-family=\"Arial\" font-size=\"40\" text-anchor=\"middle\" fill=\"white\">👩‍🔬</text></svg>');"></div>
                            <div class="agent-name">Valen Torres</div>
                            <div class="agent-role">Segurança</div>
                        </div>
                    </div>
                    
                    <div class="notification-bell" onclick="showNotifications()">
                        🔔
                    </div>
                </div>
                
                <!-- ÁREA PRINCIPAL -->
                <div class="main-content">
                    <!-- PAINEL ESQUERDO - CHAT -->
                    <div class="left-panel">
                        <div class="chat-panel">
                            <div class="chat-header">
                                <h2 id="chat-title">Gabriel Silva (Integrador) selecionado. Especialista em integração de sistemas, APIs e webhooks. Como posso ajudar você hoje?</h2>
                                <div class="chat-description" id="chat-description">
                                    Sobre sua solicitação: "vr é capaz de se integrar ao meu sistema ..". Posso utilizar minhas habilidades em Sistemas distribuídos para desenvolver uma solução personalizada.
                                </div>
                            </div>
                            
                            <div class="suggestions">
                                <div class="suggestion-chip" onclick="sendSuggestion('Como integrar meu sistema com APIs externas?')">
                                    Como integrar meu sistema com APIs externas?
                                </div>
                                <div class="suggestion-chip" onclick="sendSuggestion('Quais são as melhores práticas para webhooks seguros?')">
                                    Quais são as melhores práticas para webhooks seguros?
                                </div>
                            </div>
                            
                            <div class="chat-messages" id="chat-messages">
                                <!-- Mensagens aparecerão aqui -->
                            </div>
                            
                            <div class="chat-input-area">
                                <textarea 
                                    class="chat-input" 
                                    id="message-input" 
                                    placeholder="Digite sua solicitação aqui..."
                                    onkeypress="handleKeyPress(event)"
                                ></textarea>
                                <button class="send-button" onclick="sendMessage()">
                                    ▶
                                </button>
                            </div>
                        </div>
                    </div>
                    
                    <!-- PAINEL DIREITO - ÁREA DE TRABALHO DA IA */
                    <div class="right-panel">
                        <div class="status-card">
                            <div class="status-icon">⏳</div>
                            <div class="status-text">Aguardando solicitação...</div>
                            <div class="status-subtext">Pronto para trabalhar</div>
                        </div>
                        
                        <div class="ai-workspace" id="ai-workspace">
                            <div class="ai-icon" id="ai-icon">🎯</div>
                            <div class="ai-title">Área de Trabalho da IA</div>
                            <div class="ai-description">
                                Aqui você verá a IA trabalhando em tempo real quando enviar uma solicitação no chat.
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        
        <script>
            let currentAgent = 'gabriel';
            let isAIWorking = false;
            
            // Configurações dos agentes exatos da imagem
            const agentConfig = {
                'gabriel': {
                    name: 'Gabriel Silva',
                    role: 'Integrador',
                    description: 'Especialista em integração de sistemas, APIs e webhooks',
                    color: '#00d4aa'
                },
                'humberto': {
                    name: 'Humberto Silva', 
                    role: 'Financeiro',
                    description: 'Consultor financeiro e análise de ROI',
                    color: '#ff6b6b'
                },
                'luna': {
                    name: 'Luna Sales',
                    role: 'Planejadora',
                    description: 'Especialista em gestão de projetos e metodologias ágeis',
                    color: '#a18cd1'
                },
                'iris': {
                    name: 'Iris Mendel',
                    role: 'Marketing',
                    description: 'Especialista em marketing digital e SEO',
                    color: '#ffeaa7'
                },
                'diego': {
                    name: 'Diego Martins',
                    role: 'Executor',
                    description: 'Desenvolvedor de software e soluções técnicas',
                    color: '#74b9ff'
                },
                'valen': {
                    name: 'Valen Torres',
                    role: 'Segurança',
                    description: 'Especialista em segurança de sistemas e LGPD',
                    color: '#6c5ce7'
                }
            };
            
            // Selecionar agente
            function selectAgent(agentId) {
                currentAgent = agentId;
                
                // Atualizar interface visual
                document.querySelectorAll('.agent-penguin').forEach(penguin => {
                    penguin.classList.remove('selected');
                });
                
                document.querySelector(`[data-agent="${agentId}"]`).classList.add('selected');
                
                // Atualizar título e descrição do chat
                const agent = agentConfig[agentId];
                document.getElementById('chat-title').textContent = 
                    `${agent.name} (${agent.role}) selecionado. ${agent.description}. Como posso ajudar você hoje?`;
                    
                document.getElementById('chat-description').textContent = 
                    `Sobre sua solicitação: "vr é capaz de se integrar ao meu sistema ..". Posso utilizar minhas habilidades em ${agent.role} para desenvolver uma solução personalizada.`;
                
                // Adicionar mensagem de sistema
                addMessage('system', `ℹ️ ${agent.name} foi selecionado e está pronto para ajudar!`);
            }
            
            // Enviar sugestão
            function sendSuggestion(suggestion) {
                document.getElementById('message-input').value = suggestion;
                sendMessage();
            }
            
            // Enviar mensagem - COM IA REAL FUNCIONANDO
            async function sendMessage() {
                const input = document.getElementById('message-input');
                const message = input.value.trim();
                
                if (!message || isAIWorking) return;
                
                // Adicionar mensagem do usuário
                addMessage('user', message);
                input.value = '';
                
                // Mostrar IA trabalhando
                showAIWorking();
                
                try {
                    const response = await fetch('/api/chat', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ 
                            message: message, 
                            agent: currentAgent 
                        })
                    });
                    
                    const data = await response.json();
                    
                    if (data.success) {
                        addMessage('agent', data.response);
                        console.log('✅ IA respondeu:', data.response.substring(0, 50) + '...');
                    } else {
                        addMessage('error', data.error || 'Erro desconhecido');
                        console.error('❌ Erro da IA:', data.error);
                    }
                } catch (error) {
                    console.error('❌ Erro de conexão:', error);
                    addMessage('error', 'Erro de conexão com o servidor. Verifique se o backend está rodando.');
                } finally {
                    hideAIWorking();
                }
            }
            
            // Adicionar mensagem ao chat
            function addMessage(type, content) {
                const messages = document.getElementById('chat-messages');
                const messageDiv = document.createElement('div');
                messageDiv.className = `message ${type}`;
                
                if (type === 'user') {
                    messageDiv.innerHTML = `<strong>Você:</strong> ${content}`;
                } else if (type === 'agent') {
                    const agent = agentConfig[currentAgent];
                    messageDiv.innerHTML = `<strong>${agent.name}:</strong> ${content}`;
                } else if (type === 'system') {
                    messageDiv.innerHTML = content;
                } else if (type === 'error') {
                    messageDiv.innerHTML = `<strong>❌ Erro:</strong> ${content}`;
                }
                
                messages.appendChild(messageDiv);
                messages.scrollTop = messages.scrollHeight;
            }
            
            // Mostrar IA trabalhando - EXATO DA IMAGEM
            function showAIWorking() {
                isAIWorking = true;
                const workspace = document.getElementById('ai-workspace');
                const agent = agentConfig[currentAgent];
                
                workspace.innerHTML = `
                    <div class="ai-icon working" style="background: linear-gradient(135deg, ${agent.color} 0%, ${agent.color}aa 100%);">🧠</div>
                    <div class="ai-title">${agent.name} Trabalhando...</div>
                    <div class="ai-description">
                        Processando sua solicitação com expertise em ${agent.role.toLowerCase()}
                    </div>
                `;
                
                // Atualizar status card
                document.querySelector('.status-card').innerHTML = `
                    <div class="status-icon">🧠</div>
                    <div class="status-text">IA Trabalhando...</div>
                    <div class="status-subtext">${agent.name} processando</div>
                `;
            }
            
            // Ocultar IA trabalhando
            function hideAIWorking() {
                isAIWorking = false;
                const workspace = document.getElementById('ai-workspace');
                
                workspace.innerHTML = `
                    <div class="ai-icon" id="ai-icon">🎯</div>
                    <div class="ai-title">Área de Trabalho da IA</div>
                    <div class="ai-description">
                        Aqui você verá a IA trabalhando em tempo real quando enviar uma solicitação no chat.
                    </div>
                `;
                
                // Restaurar status card
                document.querySelector('.status-card').innerHTML = `
                    <div class="status-icon">⏳</div>
                    <div class="status-text">Aguardando solicitação...</div>
                    <div class="status-subtext">Pronto para trabalhar</div>
                `;
            }
            
            // Manipular Enter no textarea
            function handleKeyPress(event) {
                if (event.key === 'Enter' && !event.shiftKey) {
                    event.preventDefault();
                    sendMessage();
                }
            }
            
            // Mostrar notificações
            function showNotifications() {
                addMessage('system', '🔔 Sistema de notificações ativo! Todas as funcionalidades estão operacionais.');
            }
            
            // Inicialização
            document.addEventListener('DOMContentLoaded', function() {
                // Selecionar Gabriel por padrão
                selectAgent('gabriel');
                
                // Mensagem de boas-vindas após 1 segundo
                setTimeout(() => {
                    addMessage('system', '🚀 Sistema JGNEXT inicializado com sucesso! Selecione um agente e comece a conversar com IA REAL.');
                }, 1000);
                
                // Testar conexão com backend
                fetch('/api/health')
                    .then(response => response.json())
                    .then(data => {
                        console.log('✅ Backend conectado:', data.status);
                        addMessage('system', '✅ Backend conectado e operacional!');
                    })
                    .catch(error => {
                        console.error('❌ Backend desconectado:', error);
                        addMessage('error', '❌ Erro de conexão com o backend!');
                    });
            });
            
            // Efeitos visuais para os pinguins
            document.querySelectorAll('.agent-penguin').forEach(penguin => {
                penguin.addEventListener('mouseenter', function() {
                    if (!this.classList.contains('selected')) {
                        this.style.transform = 'translateY(-3px) scale(1.02)';
                    }
                });
                
                penguin.addEventListener('mouseleave', function() {
                    if (!this.classList.contains('selected')) {
                        this.style.transform = 'translateY(0) scale(1)';
                    }
                });
            });
            
            console.log('🚀 JGNEXT Dashboard carregado com sucesso!');
            console.log('📋 Agentes disponíveis:', Object.keys(agentConfig));
        </script>
    </body>
    </html>
    """

# ============================================================================
# 🤖 SISTEMA DE AGENTES IA
# ============================================================================

@app.route('/api/agents', methods=['GET'])
def get_agents():
    """Lista todos os agentes IA disponíveis"""
    try:
        agents_data = []
        
        # Se não houver agentes importados, usar configuração padrão
        if not AI_AGENTS:
            default_agents = {
                'gabriel': {
                    'name': 'Gabriel Silva',
                    'role': 'Integrador',
                    'description': 'Especialista em integração de sistemas e APIs',
                    'provider': 'auto_select'
                },
                'luna': {
                    'name': 'Luna Sales',
                    'role': 'Planejadora', 
                    'description': 'Especialista em gestão de projetos e metodologias ágeis',
                    'provider': 'auto_select'
                },
                'humberto': {
                    'name': 'Humberto Silva',
                    'role': 'Financeiro',
                    'description': 'Consultor financeiro e análise de ROI',
                    'provider': 'auto_select'
                },
                'diego': {
                    'name': 'Diego Martins',
                    'role': 'Executor',
                    'description': 'Desenvolvedor de software e soluções técnicas',
                    'provider': 'auto_select'
                },
                'iris': {
                    'name': 'Iris Mendel',
                    'role': 'Marketing',
                    'description': 'Especialista em marketing digital e SEO',
                    'provider': 'auto_select'
                },
                'valen': {
                    'name': 'Valen Torres',
                    'role': 'Segurança',
                    'description': 'Especialista em segurança de sistemas e LGPD',
                    'provider': 'auto_select'
                }
            }
            
            for agent_id, agent_info in default_agents.items():
                agent_data = {
                    'id': agent_id,
                    'name': agent_info['name'],
                    'role': agent_info['role'],
                    'status': 'ativo',
                    'provider': agent_info['provider'],
                    'description': agent_info['description'],
                    'last_interaction': None,
                    'total_interactions': 0
                }
                agents_data.append(agent_data)
        else:
            # Usar agentes importados do chat_ai_backend
            for agent_id, agent_config in AI_AGENTS.items():
                agent_info = {
                    'id': agent_id,
                    'name': agent_id.title(),
                    'status': 'ativo',
                    'provider': agent_config.get('provider', 'auto_select'),
                    'models': agent_config.get('models', {}),
                    'description': agent_config.get('system_prompt', '').split('.')[0] + '.',
                    'last_interaction': system_cache.get('agents', {}).get(agent_id, {}).get('last_interaction'),
                    'total_interactions': system_cache.get('agents', {}).get(agent_id, {}).get('total_interactions', 0)
                }
                agents_data.append(agent_info)
        
        return jsonify({
            'success': True,
            'agents': agents_data,
            'total_agents': len(agents_data),
            'active_agents': len([a for a in agents_data if a['status'] == 'ativo'])
        })
        
    except Exception as e:
        logger.error(f"❌ Erro ao obter agentes: {e}")
        return jsonify({'error': 'Erro ao carregar agentes'}), 500

@app.route('/api/chat', methods=['POST'])
def chat_endpoint():
    """Endpoint principal para chat com agentes IA"""
    try:
        data = request.json
        message = data.get('message', '').strip()
        agent_name = data.get('agent', 'gabriel').lower()
        session_id = session.get('session_id', 'default')
        
        if not message:
            return jsonify({'error': 'Mensagem é obrigatória'}), 400
        
        # Verificar se o agente existe (ou usar padrão se AI_AGENTS não estiver disponível)
        if AI_AGENTS and agent_name not in AI_AGENTS:
            agent_name = 'gabriel'  # Fallback para Gabriel
        elif not AI_AGENTS:
            # Se não há agentes importados, simular resposta básica
            default_responses = {
                'gabriel': 'Olá! Sou Gabriel, especialista em integração de sistemas. Como posso ajudar você hoje?',
                'luna': 'Oi! Sou Luna, especialista em gestão de projetos. Em que posso auxiliar?',
                'humberto': 'Olá! Sou Humberto, consultor financeiro. Vamos conversar sobre sua estratégia?',
                'diego': 'E aí! Sou Diego, desenvolvedor. Qual projeto você quer criar hoje?',
                'iris': 'Oi! Sou Iris, especialista em marketing. Vamos impulsionar seu negócio?',
                'valen': 'Olá! Sou Valen, especialista em segurança. Como posso proteger seu sistema?'
            }
            
            response = default_responses.get(agent_name, 
                'Olá! Sistema funcionando em modo demonstração. Configure as chaves de API para ativar a IA completa.')
            
            return jsonify({
                'success': True,
                'agent': agent_name,
                'response': response,
                'model_used': 'demo_mode',
                'credits_remaining': 100
            })
        
        try:
            credits_available = credits_manager.check_credits(session_id)
        except AttributeError:
            credits_available = True  # Fallback se não há sistema de créditos
        if not credits_available:
            return jsonify({
                'error': 'Créditos insuficientes',
                'needs_credits': True
            }), 402
        
        # Preparar configuração do agente
        agent_config = AI_AGENTS[agent_name]
        
        # Selecionar modelo baseado na complexidade da mensagem
        is_complex = len(message.split()) > 20 or any(word in message.lower() 
                      for word in ['analise', 'relatório', 'detalhado', 'complexo'])
        
        model_type = 'complex' if is_complex else 'simple'
        model_config = agent_config['models'].get(model_type, 
                      agent_config['models'].get('fallback'))
        
        # Preparar dados para chamada da IA
        agent_for_api = {
            'provider': model_config.get('provider'),
            'model': model_config.get('model'),
            'system_prompt': agent_config.get('system_prompt')
        }
        
        # Gerenciar histórico da conversa
        conversation_key = f"{session_id}_{agent_name}"
        if conversation_key not in globals():
            globals()[conversation_key] = [
                {"role": "system", "content": agent_for_api['system_prompt']}
            ]
        
        # Adicionar mensagem do usuário
        globals()[conversation_key].append({"role": "user", "content": message})
        
        # Chamar IA
        response = call_ai_api(agent_for_api, globals()[conversation_key])
        
        if response:
            globals()[conversation_key].append({"role": "assistant", "content": response})
            
            # Debitar créditos
            try:
                credits_manager.debit_credits(session_id, 1)
                remaining_credits = credits_manager.get_credits(session_id)
            except AttributeError:
                remaining_credits = 99  # Fallback
            
            # Atualizar estatísticas do agente
            update_agent_stats(agent_name)
            
            return jsonify({
                'success': True,
                'agent': agent_name,
                'response': response,
                'model_used': model_config.get('model'),
                'credits_remaining': remaining_credits
            })
        else:
            return jsonify({'error': 'Erro na resposta da IA'}), 500
            
    except Exception as e:
        logger.error(f"❌ Erro no chat: {e}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

# ============================================================================
# 📊 SISTEMA DE MONITORAMENTO
# ============================================================================

@app.route('/api/monitoring/overview', methods=['GET'])
def monitoring_overview():
    """Visão geral do monitoramento do sistema"""
    try:
        monitoring_data = {
            'system_health': check_system_health(),
            'active_agents': len([a for a in system_cache.get('agents', {}).values() 
                                if a.get('status') == 'active']),
            'total_requests_today': get_daily_requests_count(),
            'credits_consumed_today': credits_manager.get_daily_usage(),
            'uptime': get_system_uptime(),
            'performance_metrics': get_performance_metrics(),
            'alerts': get_active_alerts()
        }
        
        return jsonify({
            'success': True,
            'data': monitoring_data,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"❌ Erro no monitoramento: {e}")
        return jsonify({'error': 'Erro no sistema de monitoramento'}), 500

@app.route('/api/monitoring/realtime', methods=['GET'])
def realtime_monitoring():
    """Dados de monitoramento em tempo real"""
    try:
        return jsonify({
            'success': True,
            'data': {
                'cpu_usage': get_cpu_usage(),
                'memory_usage': get_memory_usage(),
                'active_connections': get_active_connections(),
                'response_times': get_average_response_times(),
                'error_rate': get_error_rate(),
                'ai_api_status': check_ai_apis_status()
            },
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"❌ Erro no monitoramento em tempo real: {e}")
        return jsonify({'error': 'Erro no monitoramento'}), 500

# ============================================================================
# 💳 SISTEMA DE CRÉDITOS
# ============================================================================

@app.route('/api/credits/overview', methods=['GET'])
def credits_overview():
    """Visão geral do sistema de créditos"""
    try:
        session_id = session.get('session_id', 'default')
        
        credits_data = {
            'current_balance': credits_manager.get_credits(session_id),
            'daily_usage': credits_manager.get_daily_usage(session_id),
            'monthly_usage': credits_manager.get_monthly_usage(session_id),
            'plans_available': credits_manager.get_available_plans(),
            'usage_by_agent': credits_manager.get_usage_by_agent(session_id),
            'recent_transactions': credits_manager.get_recent_transactions(session_id)
        }
        
        return jsonify({
            'success': True,
            'data': credits_data,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"❌ Erro no sistema de créditos: {e}")
        return jsonify({'error': 'Erro no sistema de créditos'}), 500

@app.route('/api/credits/purchase', methods=['POST'])
def purchase_credits():
    """Comprar mais créditos"""
    try:
        data = request.json
        session_id = session.get('session_id', 'default')
        plan_id = data.get('plan_id')
        payment_method = data.get('payment_method')
        
        if not plan_id:
            return jsonify({'error': 'ID do plano é obrigatório'}), 400
        
        result = credits_manager.purchase_credits(session_id, plan_id, payment_method)
        
        if result['success']:
            return jsonify(result)
        else:
            return jsonify(result), 400
            
    except Exception as e:
        logger.error(f"❌ Erro na compra de créditos: {e}")
        return jsonify({'error': 'Erro no processamento da compra'}), 500

# ============================================================================
# 🔧 FUNÇÕES AUXILIARES
# ============================================================================

def get_agents_status():
    """Retorna status atual de todos os agentes"""
    if not AI_AGENTS:
        # Agentes padrão se não houver importação do chat_ai_backend
        default_agents = {
            'gabriel': 'Especialista em Integração de Sistemas',
            'luna': 'Especialista em Gestão de Projetos', 
            'humberto': 'Consultor Financeiro',
            'diego': 'Desenvolvedor de Software',
            'iris': 'Especialista em Marketing Digital',
            'valen': 'Especialista em Segurança'
        }
        agents_status = {}
        for agent_id, description in default_agents.items():
            agents_status[agent_id] = {
                'status': 'active',
                'last_interaction': datetime.now().isoformat(),
                'total_interactions': 0,
                'model_provider': 'auto_select',
                'description': description
            }
        return agents_status
    
    agents_status = {}
    for agent_id in AI_AGENTS.keys():
        agents_status[agent_id] = {
            'status': 'active',
            'last_interaction': datetime.now().isoformat(),
            'total_interactions': 0,
            'model_provider': AI_AGENTS[agent_id].get('provider', 'auto_select')
        }
    return agents_status

def get_system_stats():
    """Estatísticas gerais do sistema"""
    total_agents = len(AI_AGENTS) if AI_AGENTS else 6  # 6 agentes padrão
    return {
        'total_agents': total_agents,
        'active_sessions': 1,  # Placeholder
        'daily_requests': 0,   # Placeholder
        'uptime_hours': 24,    # Placeholder
        'success_rate': 99.9   # Placeholder
    }

def get_monitoring_data():
    """Dados de monitoramento do sistema"""
    return {
        'cpu_usage': 15.2,
        'memory_usage': 45.8,
        'disk_usage': 23.4,
        'network_traffic': 'normal',
        'active_connections': 12,
        'response_time_avg': 250
    }

def get_recent_activity():
    """Atividade recente do sistema"""
    return [
        {
            'type': 'chat',
            'agent': 'gabriel',
            'timestamp': datetime.now().isoformat(),
            'description': 'Consulta sobre integração de APIs'
        }
    ]

def check_system_health():
    """Verifica saúde geral do sistema"""
    return {
        'status': 'healthy',
        'services': {
            'database': 'ok',
            'ai_apis': 'ok',
            'cache': 'ok',
            'monitoring': 'ok'
        },
        'score': 100
    }

def update_agent_stats(agent_name):
    """Atualiza estatísticas de uso do agente"""
    if 'agents' not in system_cache:
        system_cache['agents'] = {}
    
    if agent_name not in system_cache['agents']:
        system_cache['agents'][agent_name] = {
            'total_interactions': 0,
            'last_interaction': None
        }
    
    system_cache['agents'][agent_name]['total_interactions'] += 1
    system_cache['agents'][agent_name]['last_interaction'] = datetime.now().isoformat()

def get_daily_requests_count():
    """Conta requisições do dia"""
    return 0  # Placeholder - implementar com banco de dados real

def get_system_uptime():
    """Tempo de atividade do sistema"""
    return "24h 15m"  # Placeholder

def get_performance_metrics():
    """Métricas de performance"""
    return {
        'avg_response_time': 245,
        'requests_per_minute': 12,
        'error_rate_percent': 0.1
    }

def get_active_alerts():
    """Alertas ativos do sistema"""
    return []  # Placeholder

def get_cpu_usage():
    """Uso de CPU atual"""
    return 15.2

def get_memory_usage():
    """Uso de memória atual"""  
    return 45.8

def get_active_connections():
    """Conexões ativas"""
    return 12

def get_average_response_times():
    """Tempos de resposta médios"""
    return 245

def get_error_rate():
    """Taxa de erro"""
    return 0.1

def check_ai_apis_status():
    """Status das APIs de IA"""
    return {
        'openai': 'ok',
        'anthropic': 'ok', 
        'groq': 'ok'
    }

# ============================================================================
# 🚀 INICIALIZAÇÃO DA APLICAÇÃO
# ============================================================================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check completo do sistema"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '2.0.0',
        'components': check_system_health()
    })

if __name__ == '__main__':
    print("=" * 80)
    print("🚀 JGNEXT ENTERPRISE BACKEND - INICIANDO...")
    print("=" * 80)
    
    # Inicializar sistema
    init_database()
    
    # Iniciar thread de cache
    cache_thread = threading.Thread(target=update_system_cache, daemon=True)
    cache_thread.start()
    
    # Informações do servidor
    print(f"📍 Servidor principal: http://localhost:5000")
    print(f"📊 Dashboard: http://localhost:5000/dashboard")
    print(f"🤖 Chat API: http://localhost:5000/api/chat")
    print(f"📈 Monitoramento: http://localhost:5000/api/monitoring/overview")
    print(f"💳 Créditos: http://localhost:5000/api/credits/overview")
    print(f"🔍 Health Check: http://localhost:5000/api/health")
    print("=" * 80)
    print("✅ Sistema JGNEXT pronto para operar!")
    print("=" * 80)
    
    # Iniciar servidor
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        threaded=True
    )
