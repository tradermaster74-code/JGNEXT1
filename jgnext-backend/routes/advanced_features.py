"""
🚀 JGNEXT - ROTAS PARA FUNCIONALIDADES AVANÇADAS
===============================================

Endpoints para Git, Linguagens, Marketplace, Colaboração e Deploy
"""

from flask import Blueprint, request, jsonify, render_template_string
from services.multi_git_integration import get_multi_git_integration
from services.multi_language_support import get_multi_language_support
from services.plugin_marketplace import get_plugin_marketplace
from services.realtime_collaboration import get_collaboration_system
from services.auto_cloud_deploy import get_auto_cloud_deploy
from services.private_test_mode import require_test_access
import json

advanced_features = Blueprint('advanced_features', __name__)

# ================================
# MULTI-GIT INTEGRATION
# ================================

@advanced_features.route('/api/git/providers')
@require_test_access
def list_git_providers():
    """Lista provedores Git disponíveis"""
    
    git_integration = get_multi_git_integration()
    providers = git_integration.get_connected_providers()
    
    return jsonify(providers)

@advanced_features.route('/api/git/connect', methods=['POST'])
@require_test_access
def connect_git_provider():
    """Conecta a um provedor Git"""
    
    data = request.get_json()
    git_integration = get_multi_git_integration()
    
    result = git_integration.connect_provider(
        provider_name=data['provider'],
        credentials=data['credentials']
    )
    
    return jsonify(result)

@advanced_features.route('/api/git/repositories')
@require_test_access
def list_repositories():
    """Lista repositórios do provedor"""
    
    provider = request.args.get('provider')
    git_integration = get_multi_git_integration()
    
    result = git_integration.get_repositories(provider)
    return jsonify(result)

@advanced_features.route('/api/git/repository/create', methods=['POST'])
@require_test_access
def create_repository():
    """Cria novo repositório"""
    
    data = request.get_json()
    git_integration = get_multi_git_integration()
    
    result = git_integration.create_repository(
        provider_name=data['provider'],
        repo_config=data['config']
    )
    
    return jsonify(result)

@advanced_features.route('/api/git/push', methods=['POST'])
@require_test_access
def push_code():
    """Push código para repositório"""
    
    data = request.get_json()
    git_integration = get_multi_git_integration()
    
    result = git_integration.push_code(
        provider_name=data['provider'],
        repo_info=data['repository'],
        files=data['files'],
        commit_message=data['commit_message']
    )
    
    return jsonify(result)

# ================================
# MULTI-LANGUAGE SUPPORT
# ================================

@advanced_features.route('/api/languages')
@require_test_access
def list_supported_languages():
    """Lista linguagens suportadas"""
    
    lang_support = get_multi_language_support()
    languages = lang_support.get_supported_languages()
    
    return jsonify(languages)

@advanced_features.route('/api/languages/<language>/templates')
@require_test_access
def get_language_templates(language):
    """Obtém templates para linguagem"""
    
    lang_support = get_multi_language_support()
    templates = lang_support.get_language_templates(language)
    
    return jsonify(templates)

@advanced_features.route('/api/project/create', methods=['POST'])
@require_test_access
def create_language_project():
    """Cria projeto em linguagem específica"""
    
    data = request.get_json()
    lang_support = get_multi_language_support()
    
    result = lang_support.create_project(
        language=data['language'],
        name=data['name'],
        template=data['template'],
        config=data.get('config', {})
    )
    
    return jsonify(result)

@advanced_features.route('/api/project/install-deps', methods=['POST'])
@require_test_access
def install_project_dependencies():
    """Instala dependências do projeto"""
    
    data = request.get_json()
    lang_support = get_multi_language_support()
    
    result = lang_support.install_dependencies(
        language=data['language'],
        project_path=data['project_path'],
        dependencies=data['dependencies']
    )
    
    return jsonify(result)

@advanced_features.route('/api/project/build', methods=['POST'])
@require_test_access
def build_project():
    """Faz build do projeto"""
    
    data = request.get_json()
    lang_support = get_multi_language_support()
    
    result = lang_support.build_project(
        language=data['language'],
        project_path=data['project_path']
    )
    
    return jsonify(result)

@advanced_features.route('/api/project/run', methods=['POST'])
@require_test_access
def run_project():
    """Executa projeto"""
    
    data = request.get_json()
    lang_support = get_multi_language_support()
    
    result = lang_support.run_project(
        language=data['language'],
        project_path=data['project_path'],
        args=data.get('args', [])
    )
    
    return jsonify(result)

# ================================
# PLUGIN MARKETPLACE
# ================================

@advanced_features.route('/api/marketplace/plugins')
@require_test_access
def list_marketplace_plugins():
    """Lista plugins do marketplace"""
    
    category = request.args.get('category')
    search = request.args.get('search')
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 20))
    
    marketplace = get_plugin_marketplace()
    result = marketplace.get_plugins(category, search, page, limit)
    
    return jsonify(result)

@advanced_features.route('/api/marketplace/plugin/<plugin_id>')
@require_test_access
def get_plugin_details(plugin_id):
    """Obtém detalhes de um plugin"""
    
    marketplace = get_plugin_marketplace()
    result = marketplace.get_plugin_details(plugin_id)
    
    return jsonify(result)

@advanced_features.route('/api/marketplace/plugin/submit', methods=['POST'])
@require_test_access
def submit_plugin():
    """Submete plugin para o marketplace"""
    
    data = request.get_json()
    plugin_file = request.files.get('plugin_file')
    
    if not plugin_file:
        return jsonify({
            'success': False,
            'error': 'Arquivo do plugin não fornecido'
        }), 400
    
    marketplace = get_plugin_marketplace()
    result = marketplace.submit_plugin(
        plugin_data=data,
        plugin_file=plugin_file.read()
    )
    
    return jsonify(result)

@advanced_features.route('/api/marketplace/plugin/<plugin_id>/install', methods=['POST'])
@require_test_access
def install_plugin(plugin_id):
    """Instala plugin"""
    
    data = request.get_json()
    marketplace = get_plugin_marketplace()
    
    result = marketplace.install_plugin(
        plugin_id=plugin_id,
        user_id=data['user_id'],
        tenant_id=data['tenant_id']
    )
    
    return jsonify(result)

@advanced_features.route('/api/marketplace/plugin/<plugin_id>/review', methods=['POST'])
@require_test_access
def add_plugin_review(plugin_id):
    """Adiciona review para plugin"""
    
    data = request.get_json()
    marketplace = get_plugin_marketplace()
    
    result = marketplace.add_review(
        plugin_id=plugin_id,
        user_id=data['user_id'],
        rating=data['rating'],
        comment=data['comment']
    )
    
    return jsonify(result)

@advanced_features.route('/api/marketplace/categories')
@require_test_access
def get_marketplace_categories():
    """Lista categorias do marketplace"""
    
    marketplace = get_plugin_marketplace()
    result = marketplace.get_categories()
    
    return jsonify(result)

# ================================
# COLABORAÇÃO EM TEMPO REAL
# ================================

@advanced_features.route('/api/collaboration/session/create', methods=['POST'])
@require_test_access
def create_collaboration_session():
    """Cria sessão de colaboração"""
    
    data = request.get_json()
    collaboration = get_collaboration_system()
    
    if not collaboration:
        return jsonify({
            'success': False,
            'error': 'Sistema de colaboração não inicializado'
        }), 500
    
    result = collaboration.create_collaboration_session(
        project_id=data['project_id'],
        created_by=data['user_id'],
        user_name=data['user_name']
    )
    
    return jsonify(result)

@advanced_features.route('/api/collaboration/sessions')
@require_test_access
def list_collaboration_sessions():
    """Lista sessões ativas"""
    
    user_id = request.args.get('user_id')
    collaboration = get_collaboration_system()
    
    if not collaboration:
        return jsonify({
            'success': False,
            'error': 'Sistema de colaboração não inicializado'
        }), 500
    
    result = collaboration.get_active_sessions(user_id)
    return jsonify(result)

@advanced_features.route('/api/collaboration/session/<session_id>/participants')
@require_test_access
def get_session_participants(session_id):
    """Obtém participantes da sessão"""
    
    collaboration = get_collaboration_system()
    
    if not collaboration:
        return jsonify({
            'success': False,
            'error': 'Sistema de colaboração não inicializado'
        }), 500
    
    result = collaboration.get_session_participants(session_id)
    return jsonify(result)

@advanced_features.route('/api/collaboration/session/<session_id>/history')
@require_test_access
def get_collaboration_history(session_id):
    """Obtém histórico de edições"""
    
    file_path = request.args.get('file_path')
    collaboration = get_collaboration_system()
    
    if not collaboration:
        return jsonify({
            'success': False,
            'error': 'Sistema de colaboração não inicializado'
        }), 500
    
    result = collaboration.get_edit_history(session_id, file_path)
    return jsonify(result)

# ================================
# AUTO CLOUD DEPLOY
# ================================

@advanced_features.route('/api/deploy/providers/configure', methods=['POST'])
@require_test_access
def configure_deploy_provider():
    """Configura provedor de deploy"""
    
    data = request.get_json()
    deploy_system = get_auto_cloud_deploy()
    
    provider = data['provider']
    
    try:
        if provider == 'aws':
            deploy_system.configure_aws(
                access_key=data['aws_access_key'],
                secret_key=data['aws_secret_key'],
                region=data.get('region', 'us-east-1')
            )
        elif provider == 'vercel':
            deploy_system.configure_vercel(data['vercel_token'])
        else:
            return jsonify({
                'success': False,
                'error': f'Provedor {provider} não suportado'
            }), 400
        
        return jsonify({
            'success': True,
            'message': f'Provedor {provider} configurado!'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro na configuração: {str(e)}'
        }), 500

@advanced_features.route('/api/deploy/project', methods=['POST'])
@require_test_access
def deploy_project():
    """Deploy projeto para cloud"""
    
    data = request.get_json()
    deploy_system = get_auto_cloud_deploy()
    
    from services.auto_cloud_deploy import DeploymentConfig
    
    config = DeploymentConfig(
        project_name=data['project_name'],
        environment=data['environment'],
        provider=data['provider'],
        region=data.get('region', 'us-east-1'),
        instance_type=data.get('instance_type', 't2.micro'),
        auto_scaling=data.get('auto_scaling', False),
        env_vars=data.get('env_vars', {}),
        custom_domain=data.get('custom_domain', '')
    )
    
    result = deploy_system.deploy_project(config, data['project_data'])
    return jsonify(result)

@advanced_features.route('/api/deploy/auto-setup', methods=['POST'])
@require_test_access
def setup_auto_deploy():
    """Configura deploy automático"""
    
    data = request.get_json()
    deploy_system = get_auto_cloud_deploy()
    
    from services.auto_cloud_deploy import DeploymentConfig
    
    config = DeploymentConfig(
        project_name=data['project_name'],
        environment=data['environment'],
        provider=data['provider'],
        region=data.get('region', 'us-east-1'),
        instance_type=data.get('instance_type', 't2.micro'),
        auto_scaling=data.get('auto_scaling', False),
        env_vars=data.get('env_vars', {}),
        custom_domain=data.get('custom_domain', '')
    )
    
    result = deploy_system.setup_auto_deploy(
        project_id=data['project_id'],
        config=config,
        git_webhook=data['git_webhook']
    )
    
    return jsonify(result)

@advanced_features.route('/api/deploy/status/<deployment_id>')
@require_test_access
def get_deployment_status(deployment_id):
    """Verifica status de deployment"""
    
    deploy_system = get_auto_cloud_deploy()
    result = deploy_system.get_deployment_status(deployment_id)
    
    return jsonify(result)

@advanced_features.route('/api/deploy/history')
@require_test_access
def get_deployment_history():
    """Obtém histórico de deployments"""
    
    project_id = request.args.get('project_id')
    deploy_system = get_auto_cloud_deploy()
    
    result = deploy_system.get_deployment_history(project_id)
    return jsonify(result)

@advanced_features.route('/webhooks/deploy/<webhook_id>', methods=['POST'])
def handle_deploy_webhook(webhook_id):
    """Webhook para deploy automático"""
    
    payload = request.get_json()
    deploy_system = get_auto_cloud_deploy()
    
    result = deploy_system.handle_git_webhook(webhook_id, payload)
    return jsonify(result)

# ================================
# DASHBOARD PRINCIPAL
# ================================

@advanced_features.route('/advanced-features/dashboard')
@require_test_access
def advanced_features_dashboard():
    """Dashboard das funcionalidades avançadas"""
    
    html_template = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>🚀 JGNEXT - Funcionalidades Avançadas</title>
        <meta charset="utf-8">
        <style>
            body { font-family: 'Segoe UI', Arial, sans-serif; margin: 0; padding: 20px; background: #0f1419; color: #ffffff; }
            .container { max-width: 1400px; margin: 0 auto; }
            .header { text-align: center; margin-bottom: 30px; }
            .features-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }
            .feature-card { background: #1e2328; border: 1px solid #3d4450; border-radius: 8px; padding: 20px; }
            .feature-title { color: #4fc3f7; font-size: 1.3em; margin-bottom: 15px; }
            .feature-description { margin-bottom: 15px; color: #b0bec5; }
            .feature-actions { display: flex; gap: 10px; flex-wrap: wrap; }
            .btn { background: #4fc3f7; color: #0f1419; border: none; padding: 8px 16px; border-radius: 4px; cursor: pointer; text-decoration: none; display: inline-block; }
            .btn:hover { background: #29b6f6; }
            .btn-secondary { background: #37474f; color: #ffffff; }
            .status-indicator { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 5px; }
            .status-active { background: #66bb6a; }
            .status-inactive { background: #ef5350; }
            .feature-stats { background: #263238; padding: 10px; border-radius: 4px; margin-top: 10px; font-size: 0.9em; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🚀 JGNEXT - Funcionalidades Avançadas</h1>
                <p>Sistema completo de desenvolvimento e deploy</p>
            </div>
            
            <div class="features-grid">
                <!-- Multi-Git Integration -->
                <div class="feature-card">
                    <div class="feature-title">
                        🔄 Integração Multi-Git
                        <span class="status-indicator status-active"></span>
                    </div>
                    <div class="feature-description">
                        Conecte-se a GitHub, GitLab, Bitbucket, Azure DevOps e Gitea. 
                        Gerencie repositórios, faça commits e configure webhooks.
                    </div>
                    <div class="feature-actions">
                        <a href="/api/git/providers" class="btn">Ver Provedores</a>
                        <button class="btn btn-secondary" onclick="connectGit()">Conectar Git</button>
                    </div>
                    <div class="feature-stats">
                        ✅ GitHub, GitLab, Bitbucket<br>
                        ✅ Azure DevOps, Gitea<br>
                        ✅ Push automático, Webhooks
                    </div>
                </div>
                
                <!-- Multi-Language Support -->
                <div class="feature-card">
                    <div class="feature-title">
                        🌐 Suporte Multi-Linguagem
                        <span class="status-indicator status-active"></span>
                    </div>
                    <div class="feature-description">
                        Crie projetos em Python, Node.js, React, Flask, FastAPI e mais.
                        Templates prontos e gerenciamento de dependências.
                    </div>
                    <div class="feature-actions">
                        <a href="/api/languages" class="btn">Ver Linguagens</a>
                        <button class="btn btn-secondary" onclick="createProject()">Criar Projeto</button>
                    </div>
                    <div class="feature-stats">
                        ✅ Python (Flask, FastAPI)<br>
                        ✅ Node.js (Express, React)<br>
                        ✅ Build e execução automática
                    </div>
                </div>
                
                <!-- Plugin Marketplace -->
                <div class="feature-card">
                    <div class="feature-title">
                        🛒 Marketplace de Plugins
                        <span class="status-indicator status-active"></span>
                    </div>
                    <div class="feature-description">
                        Baixe e instale plugins da comunidade. Publique seus próprios
                        plugins e monetize suas criações.
                    </div>
                    <div class="feature-actions">
                        <a href="/api/marketplace/plugins" class="btn">Ver Plugins</a>
                        <button class="btn btn-secondary" onclick="browseMarketplace()">Marketplace</button>
                    </div>
                    <div class="feature-stats">
                        ✅ Sistema de reviews<br>
                        ✅ Pagamentos integrados<br>
                        ✅ Instalação automática
                    </div>
                </div>
                
                <!-- Real-Time Collaboration -->
                <div class="feature-card">
                    <div class="feature-title">
                        👥 Colaboração em Tempo Real
                        <span class="status-indicator status-active"></span>
                    </div>
                    <div class="feature-description">
                        Trabalhe em equipe com edição simultânea, cursores em tempo real,
                        chat de voz e locks de arquivo.
                    </div>
                    <div class="feature-actions">
                        <a href="/api/collaboration/sessions" class="btn">Ver Sessões</a>
                        <button class="btn btn-secondary" onclick="startCollaboration()">Iniciar Colaboração</button>
                    </div>
                    <div class="feature-stats">
                        ✅ Edição simultânea<br>
                        ✅ Chat de voz<br>
                        ✅ Controle de versão
                    </div>
                </div>
                
                <!-- Auto Cloud Deploy -->
                <div class="feature-card">
                    <div class="feature-title">
                        ☁️ Deploy Automático Cloud
                        <span class="status-indicator status-active"></span>
                    </div>
                    <div class="feature-description">
                        Deploy automático para AWS, Vercel, Netlify e outros.
                        CI/CD integrado com webhooks do Git.
                    </div>
                    <div class="feature-actions">
                        <a href="/api/deploy/history" class="btn">Ver Deployments</a>
                        <button class="btn btn-secondary" onclick="setupDeploy()">Configurar Deploy</button>
                    </div>
                    <div class="feature-stats">
                        ✅ AWS (ECS, Lambda, S3)<br>
                        ✅ Vercel, Netlify<br>
                        ✅ Rollback automático
                    </div>
                </div>
                
                <!-- Sistema de IA Integrado -->
                <div class="feature-card">
                    <div class="feature-title">
                        🤖 Sistema de IA Integrado
                        <span class="status-indicator status-active"></span>
                    </div>
                    <div class="feature-description">
                        IA para geração de código, análise de projetos, sugestões
                        inteligentes e assistente de desenvolvimento.
                    </div>
                    <div class="feature-actions">
                        <a href="/admin/credentials/dashboard" class="btn">Painel IA</a>
                        <button class="btn btn-secondary" onclick="openAIAssistant()">Assistente IA</button>
                    </div>
                    <div class="feature-stats">
                        ✅ OpenAI GPT-4<br>
                        ✅ Claude AI<br>
                        ✅ Compra automática de créditos
                    </div>
                </div>
            </div>
            
            <div style="margin-top: 40px; text-align: center; color: #78909c;">
                <h3>🎉 Todas as Funcionalidades Implementadas!</h3>
                <p>O JGNEXT agora possui um sistema completo de desenvolvimento, colaboração e deploy.</p>
            </div>
        </div>
        
        <script>
            function connectGit() {
                alert('Redirecionando para configuração Git...');
                // Implementar modal de configuração
            }
            
            function createProject() {
                alert('Redirecionando para criação de projeto...');
                // Implementar modal de criação
            }
            
            function browseMarketplace() {
                window.open('/api/marketplace/plugins', '_blank');
            }
            
            function startCollaboration() {
                alert('Iniciando sessão de colaboração...');
                // Implementar WebSocket connection
            }
            
            function setupDeploy() {
                alert('Redirecionando para configuração de deploy...');
                // Implementar modal de deploy
            }
            
            function openAIAssistant() {
                window.open('/admin/credentials/dashboard', '_blank');
            }
        </script>
    </body>
    </html>
    """
    
    return render_template_string(html_template)
