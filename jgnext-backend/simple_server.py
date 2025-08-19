#!/usr/bin/env python3
"""
🚀 JGNEXT - Servidor HTTP Simples para Cockpit
Serve o arquivo cockpit_dashboard_v3.html diretamente
"""

import http.server
import socketserver
import webbrowser
import os
import json
from urllib.parse import urlparse, parse_qs
import threading
import time

class CockpitHandler(http.server.SimpleHTTPRequestHandler):
    """Handler customizado para servir o cockpit e APIs"""
    
    def do_GET(self):
        """Handle GET requests"""
        if self.path.startswith('/api/'):
            self.handle_api_request()
        else:
            # Servir arquivos estáticos
            super().do_GET()
    
    def handle_api_request(self):
        """Handle API requests para o cockpit"""
        
        # Mock data para demonstração
        mock_data = {
            '/api/cockpit/dashboard/summary': {
                'total_agents': 6,
                'online_agents': 6,
                'total_clients': 150,
                'active_clients': 87,
                'total_revenue': 45000,
                'ai_credits_used': 12500
            },
            '/api/cockpit/agents/status': {
                'agents': [
                    {
                        'id': 'gabriel',
                        'name': 'Gabriel Silva',
                        'role': 'Integrador',
                        'status': 'online',
                        'last_activity': '2025-08-14T16:30:00',
                        'task_count': 5,
                        'avatar': 'static/penguin1.png'
                    },
                    {
                        'id': 'humberto',
                        'name': 'Humberto Silva', 
                        'role': 'Financeiro',
                        'status': 'online',
                        'last_activity': '2025-08-14T16:25:00',
                        'task_count': 3,
                        'avatar': 'static/penguin2.png'
                    },
                    {
                        'id': 'luna',
                        'name': 'Luna Salles',
                        'role': 'Planejadora', 
                        'status': 'online',
                        'last_activity': '2025-08-14T16:28:00',
                        'task_count': 7,
                        'avatar': 'static/penguin3.png'
                    },
                    {
                        'id': 'iris',
                        'name': 'Iris Mendel',
                        'role': 'Marketing',
                        'status': 'online', 
                        'last_activity': '2025-08-14T16:20:00',
                        'task_count': 4,
                        'avatar': 'static/penguin4.png'
                    },
                    {
                        'id': 'diego',
                        'name': 'Diego Martins',
                        'role': 'Executor',
                        'status': 'online',
                        'last_activity': '2025-08-14T16:32:00', 
                        'task_count': 6,
                        'avatar': 'static/penguin5.png'
                    },
                    {
                        'id': 'valen',
                        'name': 'Valen Torres',
                        'role': 'Segurança',
                        'status': 'online',
                        'last_activity': '2025-08-14T16:18:00',
                        'task_count': 2,
                        'avatar': 'static/penguin6.png'
                    }
                ]
            },
            '/api/cockpit/clients/overview': {
                'clients': [
                    {
                        'name': 'Empresa ABC',
                        'status': 'active',
                        'plan': 'Premium', 
                        'credits': 5000,
                        'last_access': '2025-08-14T16:00:00'
                    },
                    {
                        'name': 'StartupXYZ',
                        'status': 'active',
                        'plan': 'Starter',
                        'credits': 1200,
                        'last_access': '2025-08-14T15:45:00'
                    },
                    {
                        'name': 'Corp Solutions',
                        'status': 'active', 
                        'plan': 'Enterprise',
                        'credits': 15000,
                        'last_access': '2025-08-14T16:15:00'
                    }
                ]
            },
            '/api/cockpit/financial/health': {
                'mrr': 12500,
                'churn_rate': 2.5,
                'lifetime_value': 4500,
                'revenue_trend': [
                    {'month': 'Jan', 'revenue': 8500},
                    {'month': 'Fev', 'revenue': 9200},
                    {'month': 'Mar', 'revenue': 10800},
                    {'month': 'Abr', 'revenue': 11200},
                    {'month': 'Mai', 'revenue': 12500}
                ]
            },
            '/api/cockpit/ai/usage': {
                'total_requests': 2540,
                'monthly_cost': 340.50,
                'avg_response_time': 145.2,
                'usage_by_service': {
                    'OpenAI': 1200,
                    'Claude': 800,
                    'Groq': 540
                }
            },
            '/api/cockpit/alerts/active': {
                'alerts': [
                    {
                        'id': 'alert-1',
                        'level': 'info',
                        'message': 'Sistema funcionando normalmente',
                        'created_at': '2025-08-14T16:30:00'
                    }
                ]
            },
            '/api/cockpit/metrics/realtime': {
                'cpu_usage': 25,
                'memory_usage': 68,
                'disk_usage': 45,
                'network_io': {
                    'bytes_sent': 1024000,
                    'bytes_recv': 2048000
                }
            }
        }
        
        # Buscar dados mock para a rota
        response_data = mock_data.get(self.path, {'error': 'Endpoint not found'})
        
        # Enviar resposta JSON
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        
        self.wfile.write(json.dumps(response_data).encode())
    
    def do_POST(self):
        """Handle POST requests"""
        if self.path.startswith('/api/'):
            # Para POSTs, retornar sucesso simples
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            response = {'success': True, 'message': 'Operação realizada com sucesso'}
            self.wfile.write(json.dumps(response).encode())
        else:
            self.send_error(404)
    
    def do_OPTIONS(self):
        """Handle OPTIONS for CORS"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

def start_server():
    """Iniciar o servidor HTTP"""
    PORT = 8080
    
    # Mudar para o diretório do projeto
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    print(f"""
🚀 JGNEXT Cockpit Server Iniciado!

📍 Servidor rodando em: http://localhost:{PORT}
🎯 Cockpit Dashboard: http://localhost:{PORT}/cockpit_dashboard_v3.html#monitoramento

🔗 URL Alternativa (File): file:///C:/Projeto%20JGNEXT1/jgnext-backend/cockpit_dashboard_v3.html#monitoramento

📊 APIs Disponíveis:
   • /api/cockpit/dashboard/summary
   • /api/cockpit/agents/status  
   • /api/cockpit/clients/overview
   • /api/cockpit/financial/health
   • /api/cockpit/ai/usage
   • /api/cockpit/alerts/active
   • /api/cockpit/metrics/realtime

🔄 Atualizando a cada 5 segundos...
""")
    
    # Iniciar servidor
    with socketserver.TCPServer(("", PORT), CockpitHandler) as httpd:
        # Abrir browser automaticamente após 2 segundos
        def open_browser():
            time.sleep(2)
            webbrowser.open(f'http://localhost:{PORT}/cockpit_dashboard_v3.html#monitoramento')
        
        browser_thread = threading.Thread(target=open_browser)
        browser_thread.daemon = True
        browser_thread.start()
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n🛑 Servidor interrompido pelo usuário")
            httpd.shutdown()

if __name__ == "__main__":
    start_server()
