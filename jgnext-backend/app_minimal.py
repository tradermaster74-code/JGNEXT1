from flask import Flask, render_template, request, jsonify
from flask_babel import Babel, _
import json
from extensions import db, migrate, cors, jwt
from models.agent import AIAgent

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///jgnext.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'super-secret-key'

# Configuração de Babel/I18N
app.config['BABEL_DEFAULT_LOCALE'] = 'en'
app.config['BABEL_SUPPORTED_LOCALES'] = [
    'en', 'es', 'pt', 'fr', 'de', 'it', 'nl', 'ru', 'zh', 'ja', 'ko',
    'ar', 'tr', 'hi', 'id', 'pl', 'vi', 'th'
]
Babel(app)

@app.before_request
def set_language():
    lang = request.args.get('lang')
    if lang and lang in app.config['BABEL_SUPPORTED_LOCALES']:
        request.accept_languages = lang

db.init_app(app)
migrate.init_app(app, db)
cors.init_app(app)
jwt.init_app(app)

@app.route('/')
def index():
    """Homepage"""
    return "<h1>🚀 JGNEXT Backend Funcionando!</h1><p><a href='/cockpit'>Ir para Cockpit</a></p>"

@app.route('/cockpit')
@app.route('/dashboard-cockpit')
def dashboard_cockpit():
    """Dashboard principal estilo cockpit"""
    try:
        return render_template('cockpit_dashboard_v3_fixed.html')
    except Exception as e:
        return f"""
        <h1>🚨 Erro no Template</h1>
        <p><strong>Erro:</strong> {str(e)}</p>
        <p>Mas o servidor está funcionando!</p>
        <p><a href='/'>Voltar para Home</a></p>
        """

@app.route('/api/agents/penguins')
def get_agents_with_penguins():
    """Endpoint para obter dados dos agentes com seus pinguins"""
    try:
        # Dados mockados dos 6 agentes pinguim
        agents_data = [
            {
                'id': 1,
                'name': 'Luna Salles',
                'email': 'luna@jgnext.com',
                'role': 'Customer Success Manager',
                'penguin_image': '/static/penguin1.png',
                'color': '#FF6B9D',
                'status': 'ativo',
                'skills_count': 15
            },
            {
                'id': 2,
                'name': 'Diego Martins',
                'email': 'diego@jgnext.com',
                'role': 'Project Manager',
                'penguin_image': '/static/penguin2.png',
                'color': '#4ECDC4',
                'status': 'ativo',
                'skills_count': 12
            },
            {
                'id': 3,
                'name': 'Valen Torres',
                'email': 'valen@jgnext.com',
                'role': 'Innovation Lead',
                'penguin_image': '/static/penguin3.png',
                'color': '#45B7D1',
                'status': 'ativo',
                'skills_count': 18
            },
            {
                'id': 4,
                'name': 'Iris Mendel',
                'email': 'iris@jgnext.com',
                'role': 'Marketing Lead',
                'penguin_image': '/static/penguin4.png',
                'color': '#96CEB4',
                'status': 'ativo',
                'skills_count': 14
            },
            {
                'id': 5,
                'name': 'Humberto',
                'email': 'humberto@jgnext.com',
                'role': 'Administrative Manager',
                'penguin_image': '/static/penguin5.png',
                'color': '#FFEAA7',
                'status': 'ativo',
                'skills_count': 10
            },
            {
                'id': 6,
                'name': 'Gabriel Silva',
                'email': 'gabriel@jgnext.com',
                'role': 'Technical Lead',
                'penguin_image': '/static/penguin6.png',
                'color': '#DDA0DD',
                'status': 'ativo',
                'skills_count': 20
            }
        ]
        
        return jsonify({
            'success': True,
            'agents': agents_data,
            'logo_url': '/static/jgnext_logo_dark.png'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == "__main__":
    print("🚀 JGNEXT Backend - Versão Simplificada")
    print("📍 Servidor rodando em: http://localhost:5000")
    print("📍 Cockpit disponível em: http://localhost:5000/cockpit")
    print("📍 API Pinguins disponível em: http://localhost:5000/api/agents/penguins")
    app.run(host='0.0.0.0', port=5000, debug=True)
