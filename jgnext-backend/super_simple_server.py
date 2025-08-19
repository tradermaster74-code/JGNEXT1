from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import random
import time
from urllib.parse import parse_qs, urlparse
import logging

# Configuração de logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

# Porta do servidor
PORT = 5001

# Respostas por agente
AGENT_RESPONSES = {
    "gabriel": [
        "Olá! Sou Gabriel, especialista em integração. Como posso ajudar você hoje?",
        "Entendi sua solicitação. Posso criar uma integração completa entre seus sistemas para automatizar esse fluxo de trabalho.",
        "Do ponto de vista técnico, essa integração é viável usando APIs RESTful e webhooks para manter a sincronização em tempo real.",
        "Posso implementar conectores personalizados que sincronizarão seus dados automaticamente entre todas as plataformas."
    ],
    "luna": [
        "Olá! Aqui é Luna, especialista em planejamento de projetos. Como posso ajudar?",
        "Entendi seu projeto. Posso criar um cronograma detalhado com marcos claros e métricas de acompanhamento.",
        "Para gerenciar esse projeto, recomendo uma abordagem ágil com sprints de duas semanas e revisões periódicas.",
        "Vamos estruturar um plano de execução com prazos realistas e distribuição adequada de recursos para garantir o sucesso."
    ],
    "humberto": [
        "Olá! Humberto aqui, consultor financeiro. Como posso ajudar com suas finanças?",
        "Entendi sua situação financeira. Posso desenvolver um plano completo com projeções de ROI e análise de viabilidade.",
        "Baseado nos números que você compartilhou, posso criar um modelo financeiro com diferentes cenários de investimento.",
        "Vamos analisar a estrutura de custos e receitas para identificar oportunidades de otimização e crescimento sustentável."
    ],
    "diego": [
        "E aí! Diego aqui, desenvolvedor. Como posso ajudar com seu código?",
        "Entendi seu desafio técnico. Posso desenvolver uma arquitetura robusta e escalável para sua aplicação.",
        "Vou criar uma solução técnica usando as melhores práticas de código limpo e padrões de design modernos.",
        "Implementarei uma solução modular que permitirá fácil manutenção e expansão futura de funcionalidades."
    ],
    "iris": [
        "Olá! Iris aqui, especialista em marketing digital. Como posso impulsionar seu negócio?",
        "Entendi seus objetivos de marketing. Posso criar uma estratégia completa para aumentar sua visibilidade online.",
        "Vou desenvolver uma campanha multicanal focada em SEO, conteúdo e redes sociais para maximizar seu alcance.",
        "Minha estratégia incluirá análise de dados para otimização contínua e aumento progressivo das taxas de conversão."
    ],
    "valen": [
        "Olá! Sou Valen, especialista em segurança. Como posso proteger seus sistemas?",
        "Entendi suas preocupações com segurança. Vou implementar um sistema robusto de proteção de dados.",
        "Minha abordagem incluirá múltiplas camadas de segurança, desde criptografia até monitoramento de ameaças.",
        "Implementarei protocolos de segurança em conformidade com LGPD e outras regulamentações aplicáveis."
    ]
}

class SimpleHTTPRequestHandler(BaseHTTPRequestHandler):
    def _set_headers(self, content_type="application/json"):
        self.send_response(200)
        self.send_header('Content-type', content_type)
        self.send_header('Access-Control-Allow-Origin', '*')  # Permitir CORS
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def do_OPTIONS(self):
        self._set_headers()
        
    def do_GET(self):
        if self.path == '/':
            self._set_headers()
            response = json.dumps({
                "status": "ok",
                "message": "Servidor JGNEXT em execução",
                "timestamp": time.time()
            })
            self.wfile.write(response.encode('utf-8'))
        elif self.path == '/api/health':
            self._set_headers()
            response = json.dumps({
                "status": "ok",
                "uptime": "100%",
                "timestamp": time.time()
            })
            self.wfile.write(response.encode('utf-8'))
        else:
            self._set_headers()
            response = json.dumps({
                "error": "Endpoint não encontrado",
                "path": self.path
            })
            self.wfile.write(response.encode('utf-8'))
    
    def do_POST(self):
        if self.path == '/api/chat':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                data = json.loads(post_data.decode('utf-8'))
                agent = data.get('agent', 'gabriel')
                message = data.get('message', '')
                
                logger.info(f"Mensagem recebida para {agent}: {message[:30]}...")
                
                # Simular processamento
                time.sleep(0.5)
                
                # Selecionar uma resposta aleatória para o agente
                if agent in AGENT_RESPONSES:
                    responses = AGENT_RESPONSES[agent]
                    response = random.choice(responses)
                    
                    # Personalizar com a mensagem do usuário se for relevante
                    if len(message) > 0 and random.random() > 0.5:
                        response += f" Sobre sua mensagem '{message}', posso oferecer soluções personalizadas."
                else:
                    response = f"Olá! Sou um agente da JGNEXT. Como posso ajudar com sua solicitação: '{message}'?"
                
                # Enviar resposta
                self._set_headers()
                response_data = {
                    "agent": agent,
                    "response": response,
                    "timestamp": time.time()
                }
                self.wfile.write(json.dumps(response_data).encode('utf-8'))
                
            except Exception as e:
                logger.error(f"Erro no processamento: {str(e)}")
                self._set_headers()
                error_response = {
                    "error": str(e),
                    "message": "Ocorreu um erro ao processar sua solicitação."
                }
                self.wfile.write(json.dumps(error_response).encode('utf-8'))
        else:
            self._set_headers()
            response = json.dumps({
                "error": "Endpoint não encontrado",
                "path": self.path
            })
            self.wfile.write(response.encode('utf-8'))

def run_server(port=PORT):
    server_address = ('', port)
    httpd = HTTPServer(server_address, SimpleHTTPRequestHandler)
    print(f"\n{'=' * 70}")
    print(f"🚀 SERVIDOR JGNEXT INICIADO - VERSÃO SUPER SIMPLIFICADA")
    print(f"{'=' * 70}")
    print(f"📡 Servidor rodando em http://localhost:{port}")
    print(f"🕒 Iniciado em {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"💬 API de chat disponível em http://localhost:{port}/api/chat (POST)")
    print(f"🔍 Verificação de saúde em http://localhost:{port}/api/health (GET)")
    print(f"{'=' * 70}\n")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor encerrado.")
    finally:
        httpd.server_close()

if __name__ == '__main__':
    run_server()
