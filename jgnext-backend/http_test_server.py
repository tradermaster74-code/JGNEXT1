import http.server
import socketserver
import os

PORT = 5000

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            html = """
            <h1>🚀 JGNEXT Backend Test Server</h1>
            <p>Servidor funcionando na porta 5000!</p>
            <p><a href="/cockpit">Ir para Cockpit</a></p>
            <p><a href="/test">Página de Teste</a></p>
            """
            self.wfile.write(html.encode())
        elif self.path == '/cockpit':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            try:
                with open('templates/cockpit_dashboard_original.html', 'r', encoding='utf-8') as f:
                    html = f.read()
                self.wfile.write(html.encode())
            except Exception as e:
                error_html = f"""
                <h1>🚨 Erro ao carregar template</h1>
                <p>Erro: {str(e)}</p>
                <p>Mas o servidor HTTP está funcionando!</p>
                <p><a href="/">Voltar</a></p>
                """
                self.wfile.write(error_html.encode())
        elif self.path == '/test':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            html = """
            <h1>✅ Teste de Conectividade</h1>
            <p>Se você vê esta página, o servidor está funcionando!</p>
            <p><a href="/">Voltar para Home</a></p>
            """
            self.wfile.write(html.encode())
        else:
            super().do_GET()

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    with socketserver.TCPServer(("", PORT), MyHTTPRequestHandler) as httpd:
        print(f"🚀 Servidor HTTP iniciado na porta {PORT}")
        print(f"📍 Acesse: http://localhost:{PORT}")
        print(f"📍 Cockpit: http://localhost:{PORT}/cockpit")
        print("⏹️  Pressione Ctrl+C para parar")
        httpd.serve_forever()
