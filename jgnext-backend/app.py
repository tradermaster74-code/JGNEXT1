from flask import Flask, render_template, jsonify

app = Flask(__name__)
app.config['SECRET_KEY'] = 'super-secret-key'

@app.route('/')
def index():
    return "<h1>🚀 JGNEXT Backend Funcionando!</h1><p><a href='/cockpit'>Ir para Cockpit</a></p><p><a href='/test'>Teste Template</a></p>"

@app.route('/test')
def test_template():
    """Template de teste para verificar se Flask está funcionando"""
    return render_template('test_cockpit.html')

@app.route('/cockpit')
@app.route('/dashboard-cockpit')  
def dashboard_cockpit():
    """Dashboard principal estilo cockpit - ENTERPRISE LEVEL"""
    return render_template('cockpit_enterprise.html')

@app.route('/api/agents/penguins')
def get_agents_with_penguins():
    """Endpoint para obter dados dos agentes com seus pinguins"""
    agents_data = [
        {
            'id': 1, 'name': 'Gabriel Silva', 'email': 'gabriel@jgnext.com',
            'role': 'Integrador', 'penguin_image': '/static/penguin1.png',
            'color': '#DDA0DD', 'status': 'ativo', 'skills_count': 20,
            'greeting': 'Olá! Sou Gabriel Silva, especialista em integrações. Posso fazer um diagnóstico rápido do seu cenário atual sem compromisso!'
        },
        {
            'id': 2, 'name': 'Humberto Silva', 'email': 'humberto@jgnext.com', 
            'role': 'Financeiro', 'penguin_image': '/static/penguin2.png',
            'color': '#FFEAA7', 'status': 'ativo', 'skills_count': 10,
            'greeting': 'Oi! Humberto aqui, especialista em finanças e crescimento sustentável. Vamos otimizar seus resultados!'
        },
        {
            'id': 3, 'name': 'Luna Salles', 'email': 'luna@jgnext.com',
            'role': 'Planejadora', 'penguin_image': '/static/penguin3.png', 
            'color': '#FF6B9D', 'status': 'ativo', 'skills_count': 15,
            'greeting': 'Olá! Luna aqui! Adoro criar estratégias personalizadas que realmente funcionam. Qual seu maior desafio?'
        },
        {
            'id': 4, 'name': 'Iris Mendel', 'email': 'iris@jgnext.com',
            'role': 'Marketing', 'penguin_image': '/static/penguin4.png',
            'color': '#96CEB4', 'status': 'ativo', 'skills_count': 14,
            'greeting': 'Oi! Iris aqui, especialista em marketing e vendas. Vamos turbinar sua presença digital!'
        },
        {
            'id': 5, 'name': 'Diego Martins', 'email': 'diego@jgnext.com',
            'role': 'Executor', 'penguin_image': '/static/penguin5.png',
            'color': '#4ECDC4', 'status': 'ativo', 'skills_count': 12,
            'greeting': 'E aí! Diego aqui, o cara da execução! Transformo ideias em realidade com máxima eficiência.'
        },
        {
            'id': 6, 'name': 'Valen Torres', 'email': 'valen@jgnext.com', 
            'role': 'Segurança', 'penguin_image': '/static/penguin6.png',
            'color': '#45B7D1', 'status': 'ativo', 'skills_count': 18,
            'greeting': 'Olá! Valen aqui, especialista em segurança e performance. Sua operação precisa estar blindada!'
        }
    ]
    
    return jsonify({
        'success': True,
        'agents': agents_data,
        'logo_url': '/static/jgnext_logo_dark.png'
    })

if __name__ == "__main__":
    print("🚀 JGNEXT Backend - Versão Limpa")
    print("📍 Servidor rodando em: http://localhost:5000") 
    print("📍 Cockpit disponível em: http://localhost:5000/cockpit")
    app.run(host='0.0.0.0', port=5000, debug=True)
