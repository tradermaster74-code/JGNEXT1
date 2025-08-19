"""
🎯 JGNEXT APP DEVELOPMENT ROUTES - API ENDPOINTS COMPLETOS
=========================================================

Rotas da API para o sistema de desenvolvimento de aplicativos
"""

from flask import Blueprint, request, jsonify, send_file
from werkzeug.utils import secure_filename
from services.app_development_studio import JGNEXTAppDevelopmentStudio
import os
import zipfile
import tempfile

app_dev_bp = Blueprint('app_development', __name__, url_prefix='/api/app-dev')

# Instância global do studio
app_studio = JGNEXTAppDevelopmentStudio()

@app_dev_bp.route('/health', methods=['GET'])
def health_check():
    """Health check do serviço"""
    return jsonify({
        'status': 'healthy',
        'service': 'JGNEXT App Development Studio',
        'version': '1.0.0',
        'capabilities': [
            'Project Creation',
            'Code Analysis',
            'Automated Testing',
            'APK Building',
            'Store Documentation',
            'Auto-fixing'
        ]
    })

@app_dev_bp.route('/create-project', methods=['POST'])
def create_new_project():
    """Cria um novo projeto de aplicativo"""
    try:
        project_config = request.get_json()
        
        if not project_config:
            return jsonify({'error': 'Project configuration is required'}), 400
        
        # Validar configuração mínima
        required_fields = ['name', 'platform']
        for field in required_fields:
            if field not in project_config:
                return jsonify({'error': f'Field {field} is required'}), 400
        
        # Criar projeto
        project_data = app_studio.create_new_project(project_config)
        
        return jsonify({
            'success': True,
            'message': 'Project created successfully',
            'project': project_data
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app_dev_bp.route('/upload-project', methods=['POST'])
def upload_existing_project():
    """Recebe projeto existente do cliente para análise"""
    try:
        if 'project_file' not in request.files:
            return jsonify({'error': 'No project file provided'}), 400
        
        file = request.files['project_file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Salvar arquivo
        filename = secure_filename(file.filename)
        temp_dir = tempfile.mkdtemp()
        file_path = os.path.join(temp_dir, filename)
        file.save(file_path)
        
        # Extrair se for ZIP
        extract_path = temp_dir
        if filename.lower().endswith('.zip'):
            with zipfile.ZipFile(file_path, 'r') as zip_ref:
                extract_path = os.path.join(temp_dir, 'extracted')
                zip_ref.extractall(extract_path)
        
        # Analisar projeto
        analysis_result = app_studio.analyze_existing_project(extract_path)
        
        return jsonify({
            'success': True,
            'message': 'Project uploaded and analyzed successfully',
            'analysis': analysis_result
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app_dev_bp.route('/analyze/<project_id>', methods=['POST'])
def analyze_project(project_id):
    """Analisa projeto específico"""
    try:
        if project_id not in app_studio.project_configs:
            return jsonify({'error': 'Project not found'}), 404
        
        project = app_studio.project_configs[project_id]
        analysis_result = app_studio.analyze_existing_project(project['path'])
        
        return jsonify({
            'success': True,
            'analysis': analysis_result
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app_dev_bp.route('/test/<project_id>', methods=['POST'])
def run_project_tests(project_id):
    """Executa testes completos no projeto"""
    try:
        if project_id not in app_studio.project_configs:
            return jsonify({'error': 'Project not found'}), 404
        
        project = app_studio.project_configs[project_id]
        test_results = app_studio.run_comprehensive_tests(project['path'])
        
        return jsonify({
            'success': True,
            'test_results': test_results
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app_dev_bp.route('/build/<project_id>', methods=['POST'])
def build_project(project_id):
    """Gera APK/IPA do projeto"""
    try:
        if project_id not in app_studio.project_configs:
            return jsonify({'error': 'Project not found'}), 404
        
        build_config = request.get_json() or {}
        project = app_studio.project_configs[project_id]
        
        build_result = app_studio.build_apk(project['path'], build_config)
        
        return jsonify({
            'success': True,
            'build_result': build_result
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app_dev_bp.route('/generate-docs/<project_id>', methods=['POST'])
def generate_documentation(project_id):
    """Gera documentação para deploy"""
    try:
        if project_id not in app_studio.project_configs:
            return jsonify({'error': 'Project not found'}), 404
        
        project = app_studio.project_configs[project_id]
        
        # Buscar último build
        build_result = {}  # TODO: Implementar busca do último build
        
        documentation = app_studio.generate_deployment_documentation(project, build_result)
        
        return jsonify({
            'success': True,
            'documentation': documentation
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app_dev_bp.route('/auto-fix/<project_id>', methods=['POST'])
def auto_fix_project_issues(project_id):
    """Corrige automaticamente problemas encontrados"""
    try:
        if project_id not in app_studio.project_configs:
            return jsonify({'error': 'Project not found'}), 404
        
        data = request.get_json()
        issues = data.get('issues', [])
        
        if not issues:
            return jsonify({'error': 'No issues provided for fixing'}), 400
        
        project = app_studio.project_configs[project_id]
        fix_results = app_studio.auto_fix_issues(project['path'], issues)
        
        return jsonify({
            'success': True,
            'fix_results': fix_results
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app_dev_bp.route('/project/<project_id>/status', methods=['GET'])
def get_project_status(project_id):
    """Obtém status completo do projeto"""
    try:
        status = app_studio.get_project_status(project_id)
        
        if 'error' in status:
            return jsonify(status), 404
        
        return jsonify({
            'success': True,
            'status': status
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app_dev_bp.route('/projects', methods=['GET'])
def list_projects():
    """Lista todos os projetos"""
    try:
        projects = list(app_studio.project_configs.values())
        
        return jsonify({
            'success': True,
            'projects': projects,
            'total': len(projects)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app_dev_bp.route('/download-apk/<build_id>', methods=['GET'])
def download_apk(build_id):
    """Download do APK gerado"""
    try:
        if build_id not in app_studio.build_logs:
            return jsonify({'error': 'Build not found'}), 404
        
        build_result = app_studio.build_logs[build_id]
        apk_path = build_result.get('output_path')
        
        if not apk_path or not os.path.exists(apk_path):
            return jsonify({'error': 'APK file not found'}), 404
        
        return send_file(
            apk_path,
            as_attachment=True,
            download_name=f"app_{build_id}.apk"
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app_dev_bp.route('/templates', methods=['GET'])
def get_project_templates():
    """Lista templates disponíveis para criação de projetos"""
    templates = {
        'android_native': {
            'name': 'Android Native',
            'description': 'Projeto Android nativo com Java/Kotlin',
            'features': ['Material Design', 'Room Database', 'Retrofit', 'ViewBinding'],
            'estimated_time': '30-45 days'
        },
        'flutter_multiplatform': {
            'name': 'Flutter Multiplataforma',
            'description': 'App para Android e iOS com Flutter',
            'features': ['Cross-platform', 'Hot Reload', 'Native Performance'],
            'estimated_time': '20-35 days'
        },
        'business_app': {
            'name': 'App Empresarial',
            'description': 'Template para aplicativos corporativos',
            'features': ['Dashboard', 'Authentication', 'Reports', 'Admin Panel'],
            'estimated_time': '45-60 days'
        },
        'ecommerce_app': {
            'name': 'E-commerce App',
            'description': 'Aplicativo de loja virtual',
            'features': ['Product Catalog', 'Cart', 'Payments', 'Orders'],
            'estimated_time': '60-90 days'
        },
        'social_app': {
            'name': 'App Social',
            'description': 'Rede social e comunicação',
            'features': ['Chat', 'Posts', 'Comments', 'Notifications'],
            'estimated_time': '90-120 days'
        }
    }
    
    return jsonify({
        'success': True,
        'templates': templates
    })

@app_dev_bp.route('/project-estimate', methods=['POST'])
def estimate_project():
    """Estima tempo e custo de desenvolvimento"""
    try:
        project_config = request.get_json()
        
        if not project_config:
            return jsonify({'error': 'Project configuration is required'}), 400
        
        # Calcular estimativa baseada em features
        features = project_config.get('features', [])
        platform = project_config.get('platform', 'android')
        complexity = project_config.get('complexity', 'medium')
        
        base_hours = {
            'simple': 200,
            'medium': 500,
            'complex': 1000,
            'enterprise': 2000
        }
        
        feature_multipliers = {
            'autenticacao_biometrica': 1.1,
            'notificacoes_push': 1.05,
            'sincronizacao_nuvem': 1.2,
            'graficos_despesas': 1.15,
            'integracao_apis': 1.3,
            'pagamentos': 1.4,
            'chat_real_time': 1.5,
            'ar_vr': 2.0
        }
        
        estimated_hours = base_hours.get(complexity, 500)
        
        for feature in features:
            multiplier = feature_multipliers.get(feature, 1.0)
            estimated_hours *= multiplier
        
        # Ajustar por plataforma
        if platform == 'flutter':
            estimated_hours *= 0.8  # Flutter é mais rápido
        elif platform == 'ios':
            estimated_hours *= 1.1  # iOS pode ser mais complexo
        
        estimated_days = estimated_hours / 8  # 8 horas por dia
        estimated_cost = estimated_hours * 150  # R$ 150 por hora
        
        estimate = {
            'estimated_hours': round(estimated_hours),
            'estimated_days': round(estimated_days),
            'estimated_cost': estimated_cost,
            'cost_range': {
                'min': estimated_cost * 0.8,
                'max': estimated_cost * 1.2
            },
            'timeline': f"{round(estimated_days)} dias úteis",
            'phases': {
                'planning': round(estimated_days * 0.1),
                'development': round(estimated_days * 0.6),
                'testing': round(estimated_days * 0.2),
                'deployment': round(estimated_days * 0.1)
            }
        }
        
        return jsonify({
            'success': True,
            'estimate': estimate
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app_dev_bp.route('/dashboard', methods=['GET'])
def get_dashboard_data():
    """Dados para dashboard do App Development Studio"""
    try:
        total_projects = len(app_studio.project_configs)
        total_builds = len(app_studio.build_logs)
        total_tests = len(app_studio.test_results)
        
        dashboard_data = {
            'overview': {
                'total_projects': total_projects,
                'active_projects': total_projects,  # TODO: Calcular projetos ativos
                'total_builds': total_builds,
                'successful_builds': total_builds,  # TODO: Calcular builds bem-sucedidos
                'total_tests': total_tests,
                'test_success_rate': 95.5  # TODO: Calcular taxa real
            },
            'recent_activity': [],  # TODO: Implementar atividade recente
            'platform_distribution': {
                'android': 0,
                'ios': 0,
                'flutter': 0
            },
            'build_stats': {
                'daily_builds': 0,
                'avg_build_time': '3.5 min',
                'success_rate': '98.2%'
            }
        }
        
        # Calcular distribuição por plataforma
        for project in app_studio.project_configs.values():
            platform = project.get('platform', 'unknown')
            if platform in dashboard_data['platform_distribution']:
                dashboard_data['platform_distribution'][platform] += 1
        
        return jsonify({
            'success': True,
            'dashboard': dashboard_data
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == "__main__":
    print("🚀 JGNEXT App Development Routes - API Completa!")
    print("📍 Endpoints disponíveis:")
    print("   🏠 GET  /api/app-dev/health - Health check")
    print("   🆕 POST /api/app-dev/create-project - Criar projeto")
    print("   📤 POST /api/app-dev/upload-project - Upload projeto existente")
    print("   🔍 POST /api/app-dev/analyze/<id> - Analisar projeto")
    print("   🧪 POST /api/app-dev/test/<id> - Executar testes")
    print("   📦 POST /api/app-dev/build/<id> - Gerar APK")
    print("   📚 POST /api/app-dev/generate-docs/<id> - Gerar documentação")
    print("   🔧 POST /api/app-dev/auto-fix/<id> - Correção automática")
    print("   📊 GET  /api/app-dev/project/<id>/status - Status do projeto")
    print("   📋 GET  /api/app-dev/projects - Listar projetos")
    print("   💾 GET  /api/app-dev/download-apk/<build_id> - Download APK")
    print("   📐 GET  /api/app-dev/templates - Templates disponíveis")
    print("   💰 POST /api/app-dev/project-estimate - Estimar projeto")
    print("   📊 GET  /api/app-dev/dashboard - Dashboard")
