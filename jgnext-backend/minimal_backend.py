"""
🚀 JGNEXT - Backend Mínimo para Teste
"""

from flask import Flask, jsonify
import json

app = Flask(__name__)

@app.route('/')
def home():
    return jsonify({
        'status': 'success',
        'message': 'JGNEXT Backend funcionando!',
        'version': '1.0.0-minimal'
    })

@app.route('/api/test')
def test():
    return jsonify({
        'test': 'OK',
        'backend': 'funcionando',
        'timestamp': '2025-08-14'
    })

@app.route('/api/agents')
def agents():
    # Dados simulados
    agents = [
        {'id': 1, 'name': 'Gabriel Silva', 'type': 'integrador', 'status': 'ativo'},
        {'id': 2, 'name': 'Humberto Silva', 'type': 'financeiro', 'status': 'ativo'},
        {'id': 3, 'name': 'Luna Salles', 'type': 'planejadora', 'status': 'ativo'},
        {'id': 4, 'name': 'Iris Mendel', 'type': 'marketing', 'status': 'ativo'},
        {'id': 5, 'name': 'Diego Martins', 'type': 'executor', 'status': 'ativo'},
        {'id': 6, 'name': 'Valen Torres', 'type': 'seguranca', 'status': 'ativo'}
    ]
    
    return jsonify({
        'status': 'success',
        'agents': agents,
        'total': len(agents)
    })

@app.route('/api/metrics')
def metrics():
    import psutil
    
    return jsonify({
        'cpu': psutil.cpu_percent(),
        'memory': psutil.virtual_memory().percent,
        'timestamp': '2025-08-14T15:30:00Z'
    })

if __name__ == '__main__':
    print("🚀 JGNEXT Backend Mínimo - Porta 5000")
    print("URLs:")
    print("  http://localhost:5000/")
    print("  http://localhost:5000/api/test")
    print("  http://localhost:5000/api/agents")
    print("  http://localhost:5000/api/metrics")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
