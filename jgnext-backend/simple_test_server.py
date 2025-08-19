from flask import Flask, render_template

app = Flask(__name__)

@app.route('/cockpit')
def dashboard_cockpit():
    """Dashboard principal estilo cockpit - TESTE"""
    try:
        return render_template('cockpit_dashboard_v3_fixed.html')
    except Exception as e:
        return f"<h1>Erro no template: {str(e)}</h1><p>Servidor funcionando, mas problema com template.</p>"

@app.route('/')
def home():
    return "<h1>🚀 JGNEXT Backend Funcionando!</h1><p><a href='/cockpit'>Ir para Cockpit</a></p>"

if __name__ == "__main__":
    print("🚀 Iniciando servidor de teste...")
    print("📍 Servidor rodando em: http://localhost:5000")
    print("📍 Cockpit disponível em: http://localhost:5000/cockpit")
    app.run(host='0.0.0.0', port=5000, debug=True)
