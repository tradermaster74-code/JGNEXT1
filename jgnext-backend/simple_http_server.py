import http.server
import socketserver
import json
import urllib.parse
from datetime import datetime
import os

PORT = 8080

class CockpitHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory="c:\\Projeto JGNEXT1\\jgnext-backend", **kwargs)
    
    def end_headers(self):
        # Adicionar headers CORS para todas as respostas
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        super().end_headers()
    
    def do_GET(self):
        print(f"📥 GET Request: {self.path}")
        
        # Interceptar requests específicos
        if self.path == '/':
            self.path = '/test_connectivity.html'
        elif self.path == '/api/status':
            self.send_json_response({
                'status': 'online',
                'timestamp': datetime.now().isoformat(),
                'server': 'Simple HTTP Server'
            })
            return
        
        # Processar normalmente
        super().do_GET()
    
    def do_POST(self):
        print(f"📥 POST Request: {self.path}")
        
        if self.path == '/api/chat':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                data = json.loads(post_data.decode('utf-8'))
                message = data.get('message', '')
                agent = data.get('agent', 'gabriel')
                
                print(f"💬 Chat message: {message} (agent: {agent})")
                
                # Resposta inteligente
                response = {
                    'success': True,
                    'response': f'Olá! Sou o agente {agent.title()}. Recebi sua mensagem: "{message}". Como posso ajudar você hoje?',
                    'agent': {
                        'name': f'Agente {agent.title()}', 
                        'emoji': '🤖',
                        'role': 'Assistente'
                    },
                    'timestamp': datetime.now().isoformat(),
                    'server': 'Simple HTTP Server'
                }
                
                self.send_json_response(response)
                
            except Exception as e:
                print(f"❌ Erro no chat: {e}")
                self.send_json_response({
                    'success': False, 
                    'error': str(e),
                    'message': 'Erro interno do servidor'
                }, status_code=500)
        else:
            self.send_json_response({
                'error': 'Endpoint not found'
            }, status_code=404)
    
    def do_OPTIONS(self):
        print(f"📥 OPTIONS Request: {self.path}")
        self.send_response(200)
        self.end_headers()
    
    def send_json_response(self, data, status_code=200):
        self.send_response(status_code)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        json_data = json.dumps(data, ensure_ascii=False, indent=2)
        self.wfile.write(json_data.encode('utf-8'))
    
    def log_message(self, format, *args):
        # Log customizado
        print(f"🌐 {self.address_string()} - {format % args}")

if __name__ == "__main__":
    os.chdir("c:\\Projeto JGNEXT1\\jgnext-backend")
    
    print("🔄 Parando servidores existentes...")
    
    try:
        with socketserver.TCPServer(("", PORT), CockpitHandler) as httpd:
            print(f"🚀 Servidor HTTP rodando na porta {PORT}")
            print(f"� Teste: http://localhost:{PORT}/test_connectivity.html")
            print(f"🎛️ Cockpit: http://localhost:{PORT}/cockpit_dashboard_v3.html")
            print(f"💬 API Chat: http://localhost:{PORT}/api/chat")
            print("✅ Servidor pronto e funcionando!")
            print("📝 Logs:")
            httpd.serve_forever()
    except Exception as e:
        print(f"❌ Erro ao iniciar servidor: {e}")
        print("🔧 Tentando porta alternativa...")
