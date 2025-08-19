from flask import Flask, jsonify
import psutil
from datetime import datetime

app = Flask(__name__)

@app.route('/')
def home():
    return jsonify({
        'status': 'success',
        'message': 'JGNEXT Monitoring funcionando!',
        'timestamp': datetime.utcnow().isoformat(),
        'system': {
            'cpu': psutil.cpu_percent(interval=0.1),
            'memory': psutil.virtual_memory().percent
        }
    })

if __name__ == '__main__':
    print("Servidor iniciando na porta 5001...")
    app.run(host='0.0.0.0', port=5001, debug=True)
