# Importações simples - só o essencial
import http.server
import socketserver
import json
import random
import time

# Configuração básica
PORT = 5001
RESPONSES = {
    "gabriel": "Olá! Sou Gabriel, especialista em integração da JGNEXT. Como posso ajudar você hoje?",
    "luna": "Olá! Luna aqui, especialista em planejamento de projetos da JGNEXT. Como posso ajudar?",
    "humberto": "Olá! Humberto aqui, consultor financeiro da JGNEXT. Como posso ajudá-lo?",
    "diego": "E aí! Diego aqui, desenvolvedor da JGNEXT. Como posso ajudar com seu projeto?",
    "iris": "Olá! Iris aqui, especialista em marketing digital da JGNEXT. Como posso impulsionar seu negócio?",
    "valen": "Olá! Sou Valen, especialista em segurança digital da JGNEXT. Como posso proteger seus sistemas?"
}

# Classe simplificada de handler
class ChatHandler(http.server.SimpleHTTPRequestHandler):
    # Permitir CORS
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()
    
    # Tratar OPTIONS para CORS
    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()
    
    # Tratar POST (API de chat)
    def do_POST(self):
        if self.path == '/api/chat':
            # Ler dados do POST
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                # Decodificar JSON
                data = json.loads(post_data.decode('utf-8'))
                agent = data.get('agent', 'gabriel')
                message = data.get('message', '')
                
                print(f"Mensagem recebida para {agent}: {message}")
                
                # Preparar resposta simples
                base_response = RESPONSES.get(agent, RESPONSES["gabriel"])
                response = base_response
                
                # Personalizar resposta com a mensagem
                if len(message) > 0:
                    response += f" Entendi sua mensagem sobre '{message}'. Posso ajudar com isso!"
                
                # Enviar resposta
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                
                response_data = {
                    "agent": agent,
                    "response": response,
                    "timestamp": time.time()
                }
                self.wfile.write(json.dumps(response_data).encode('utf-8'))
                
            except Exception as e:
                # Tratar erros
                print(f"Erro: {str(e)}")
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                error_data = {"error": str(e)}
                self.wfile.write(json.dumps(error_data).encode('utf-8'))
        else:
            # Para outros endpoints
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok"}).encode('utf-8'))
    
    # Tratar GET (saúde e outros endpoints)
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        response = {"status": "ok", "server": "JGNEXT Chat API", "time": time.time()}
        self.wfile.write(json.dumps(response).encode('utf-8'))

# Função principal
def start_server():
    handler = ChatHandler
    
    # Garantir que porta 5001 funciona
    try:
        httpd = socketserver.TCPServer(("", PORT), handler)
        print(f"🚀 Servidor rodando na porta {PORT}")
        httpd.serve_forever()
    except Exception as e:
        print(f"Erro na porta {PORT}: {e}")
        # Tentar porta alternativa
        alt_port = 5000
        print(f"Tentando porta alternativa {alt_port}")
        httpd = socketserver.TCPServer(("", alt_port), handler)
        print(f"🚀 Servidor rodando na porta {alt_port}")
        httpd.serve_forever()

# Iniciar o servidor
if __name__ == "__main__":
    print("\n=== SERVIDOR JGNEXT - VERSÃO ULTRA SIMPLES ===")
    print("Este servidor apenas simula respostas para o chat")
    print("================================================\n")
    start_server()
