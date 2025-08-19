import http.server
import socketserver
import json
from datetime import datetime
import os
import threading
import time

PORT = 8081

class SimpleHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=os.getcwd(), **kwargs)
    
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()
    
    def do_GET(self):
        if self.path == '/':
            self.path = '/test_connectivity.html'
        elif self.path == '/api/status':
            self.send_json({'status': 'online', 'time': datetime.now().isoformat()})
            return
        super().do_GET()
    
    def do_POST(self):
        if self.path == '/api/chat':
            try:
                length = int(self.headers['Content-Length'])
                data = json.loads(self.rfile.read(length).decode('utf-8'))
                
                response = {
                    'success': True,
                    'response': f"Recebi: {data.get('message', '')}",
                    'agent': {'name': 'Teste', 'emoji': '🤖'},
                    'timestamp': datetime.now().isoformat()
                }
                
                self.send_json(response)
            except Exception as e:
                self.send_json({'success': False, 'error': str(e)}, 500)
        else:
            self.send_json({'error': 'Not found'}, 404)
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()
    
    def send_json(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))

def start_server():
    os.chdir("c:/Projeto JGNEXT1/jgnext-backend")
    
    try:
        with socketserver.TCPServer(("", PORT), SimpleHandler) as httpd:
            print(f"🚀 Servidor rodando em http://localhost:{PORT}")
            print(f"📊 Teste: http://localhost:{PORT}")
            print(f"🎛️ Cockpit: http://localhost:{PORT}/cockpit_dashboard_v3.html")
            httpd.serve_forever()
    except Exception as e:
        print(f"❌ Erro: {e}")

if __name__ == "__main__":
    start_server()
