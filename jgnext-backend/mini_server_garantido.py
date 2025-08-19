#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Servidor avançado e interativo para o JGNEXT Chat
Desenvolvido para oferecer respostas dinâmicas e personalizadas
"""

import http.server
import socketserver
import json
import time
import random
import threading
import os
import sys
import logging
import re
from datetime import datetime
from collections import defaultdict

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("mini_server_log.txt"),
        logging.StreamHandler(sys.stdout)
    ]
)

# Porta do servidor
PORT = 5001

# Informações sobre ferramentas e habilidades dos agentes
AGENT_TOOLS = {
    "gabriel": ["Integração de APIs", "Webhooks", "ETL", "Sistemas distribuídos", "Interoperabilidade", "Middleware", "ESB"],
    "luna": ["Gerenciamento de projetos", "Metodologias ágeis", "Scrum", "Kanban", "PMBOK", "Gestão de recursos", "Cronogramas"],
    "humberto": ["Análise financeira", "ROI", "Modelagem financeira", "Precificação", "Análise de riscos", "Viabilidade econômica"],
    "diego": ["Arquitetura de software", "DevOps", "CI/CD", "Cloud computing", "Microsserviços", "Código limpo", "Design patterns"],
    "iris": ["Marketing digital", "SEO", "Gestão de redes sociais", "Copywriting", "Analytics", "Conversão", "Funis"],
    "valen": ["Segurança digital", "Criptografia", "Pentesting", "Análise de vulnerabilidades", "LGPD", "ISO 27001"]
}

# Respostas avançadas e interativas por agente
RESPOSTAS = {
    "gabriel": [
        "Analisando sua necessidade de integração, posso sugerir algumas abordagens: **(1)** APIs REST para comunicação síncrona, **(2)** Webhooks para eventos assíncronos, ou **(3)** Um middleware centralizado. Qual dessas abordagens seria mais adequada para seu cenário específico?\n\nPodemos desenvolver uma solução personalizada utilizando ferramentas como Apache Camel, MuleSoft ou desenvolver conectores customizados conforme sua necessidade.",
        
        "Para conectar sistemas heterogêneos como os que você descreve, precisamos implementar uma camada de abstração eficiente. Recomendo uma arquitetura de *microserviços* com *API Gateway* para gerenciar o roteamento e autenticação centralizada.\n\nPosso elaborar um diagrama de arquitetura e um plano de implementação faseado, começando pelos fluxos de dados mais críticos. Quais são os requisitos de latência e throughput para essa integração?",
        
        "Após analisar seus requisitos, identifico que podemos utilizar uma abordagem de **API-First** com documentação OpenAPI/Swagger. Isso facilitaria tanto o desenvolvimento quanto a manutenção das integrações.\n\nRecomendo também implementar um sistema de observabilidade com métricas, logs centralizados e rastreamento distribuído para garantir a confiabilidade das integrações. Podemos começar modelando os principais fluxos de dados e criar um protótipo funcional em 2 semanas.",
        
        "Para garantir escalabilidade e resiliência nas integrações que você precisa, sugiro implementar um sistema baseado em **mensageria assíncrona** com Apache Kafka ou RabbitMQ como backbone de comunicação.\n\nEssa abordagem nos permite desacoplar os sistemas, implementar retry policies robustas e garantir que nenhum dado seja perdido mesmo em cenários de falha. Posso preparar uma POC em containers Docker para demonstrar a viabilidade técnica em seu ambiente."
    ],
    "luna": [
        "Analisando os requisitos do seu projeto, identifico três possíveis abordagens de gerenciamento: **(1)** Scrum para desenvolvimento iterativo com entregas incrementais, **(2)** Kanban para fluxo contínuo e visibilidade das tarefas, ou **(3)** Uma abordagem híbrida Scrumban para combinar o melhor dos dois mundos.\n\nConsiderando a complexidade e duração estimada, recomendo iniciarmos com sprints de duas semanas e cerimônias ágeis adaptadas ao seu contexto organizacional. Podemos ajustar o framework conforme o projeto evolui.",
        
        "Com base na análise do seu projeto, vou estruturar um plano de execução em três fases principais:\n\n**1. Iniciação e Planejamento:** Definição de escopo, requisitos e arquitetura básica (2 semanas)\n**2. Implementação Iterativa:** Sprints de desenvolvimento com entregas incrementais (8-12 semanas)\n**3. Validação e Transição:** Testes integrados, documentação e treinamento (2-4 semanas)\n\nCada fase terá marcos específicos com critérios de aceitação mensuráveis que nos permitirão ajustar o curso conforme avançamos.",
    ],
    "humberto": [
        "Olá! Sou Humberto, consultor financeiro da JGNEXT. Como posso auxiliar com suas questões financeiras?",
        "Entendo sua situação financeira. Posso desenvolver um plano completo com projeções de ROI e análise de viabilidade.",
        "Vamos criar um modelo financeiro com diferentes cenários de investimento para você avaliar as melhores opções.",
        "Analisarei sua estrutura de custos e receitas para identificar oportunidades de otimização e crescimento sustentável."
    ],
    "diego": [
        "E aí! Diego aqui, desenvolvedor da JGNEXT. Como posso ajudar com seu projeto de software?",
        "Entendo seu desafio técnico. Vou desenvolver uma arquitetura robusta e escalável para sua aplicação.",
        "Posso implementar uma solução técnica utilizando as melhores práticas de código limpo e padrões de design modernos.",
        "Vou criar uma solução modular que permitirá fácil manutenção e expansão futura das funcionalidades."
    ],
    "valen": [
        "Olá! Sou Valen, especialista em segurança digital da JGNEXT. Como posso proteger seus sistemas?",
        "Entendo suas preocupações com segurança. Implementarei um sistema robusto de proteção de dados e monitoramento.",
        "Minha abordagem inclui múltiplas camadas de segurança, desde criptografia até monitoramento contínuo de ameaças.",
        "Vou implementar protocolos de segurança em conformidade com LGPD e outras regulamentações aplicáveis ao seu negócio."
    ]
}

# Armazenar histórico de conversas por sessão
CONVERSATIONS = defaultdict(list)

# Tópicos e especialidades para roteamento inteligente de agentes (em português)
AGENT_TOPICS = {
    "gabriel": ["integração", "conectar", "sistemas", "apis", "webhook", "sincronização", "pipeline", "dados", "interface", "comunicação"],
    "luna": ["projeto", "gerenciamento", "prazo", "cronograma", "metodologia", "ágil", "scrum", "sprint", "entrega", "planejamento"],
    "humberto": ["financeiro", "investimento", "custo", "orçamento", "roi", "payback", "viabilidade", "receita", "lucro", "despesa"],
    "diego": ["código", "desenvolvimento", "software", "programação", "arquitetura", "implementação", "tecnologia", "bug", "framework"],
    "iris": ["marketing", "campanha", "mídia", "social", "vendas", "conversão", "tráfego", "cliente", "lead", "público"],
    "valen": ["segurança", "proteção", "vulnerabilidade", "hacker", "criptografia", "acesso", "risco", "lgpd", "privacidade", "invasão"]
}

class AdvancedChatHandler(http.server.SimpleHTTPRequestHandler):
    """Manipulador HTTP avançado para respostas de chat interativas"""
    
    def do_OPTIONS(self):
        """Lidar com requisições OPTIONS (CORS)"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, X-Client-Version, X-Request-Context')
        self.end_headers()
    
    def do_GET(self):
        """Lidar com requisições GET"""
        if self.path == '/api/health':
            # Verificação de saúde
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            stats = {
                "status": "ok",
                "version": "2.0.0",
                "uptime": time.time() - start_time,
                "sessions": len(CONVERSATIONS),
                "total_messages": sum(len(msgs) for msgs in CONVERSATIONS.values())
            }
            
            self.wfile.write(json.dumps(stats).encode())
            return
        
        # Página de status avançada
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        
        # Contagem de mensagens por agente
        agent_counts = defaultdict(int)
        for session in CONVERSATIONS.values():
            for msg in session:
                if 'agent' in msg:
                    agent_counts[msg['agent']] += 1
        
        status_html = f"""
        <html>
        <head>
            <title>JGNEXT Advanced Chat Server</title>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <style>
                body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; padding: 20px; line-height: 1.6; color: #333; background-color: #f8f9fa; }}
                .container {{ max-width: 1200px; margin: 0 auto; }}
                h1 {{ color: #0066cc; margin-bottom: 30px; }}
                .status-card {{ background-color: white; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); padding: 20px; margin-bottom: 20px; }}
                .status-header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px; }}
                .status-indicator {{ display: inline-block; width: 12px; height: 12px; background-color: #10b981; border-radius: 50%; margin-right: 8px; }}
                .status-title {{ font-size: 18px; font-weight: 600; margin: 0; }}
                .status-detail {{ display: flex; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid #eee; }}
                .status-detail:last-child {{ border-bottom: none; }}
                .agents-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 15px; margin-top: 20px; }}
                .agent-card {{ background-color: white; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); padding: 15px; }}
                .agent-name {{ font-size: 16px; font-weight: 600; margin-top: 0; color: #0066cc; }}
                .tools-list {{ margin-top: 10px; padding-left: 20px; }}
                .tools-list li {{ margin-bottom: 5px; }}
                .api-usage {{ background-color: white; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); padding: 20px; margin-top: 20px; }}
                pre {{ background-color: #f5f7f9; padding: 15px; border-radius: 5px; overflow-x: auto; }}
                .refresh {{ display: inline-block; margin-top: 20px; padding: 8px 16px; background-color: #0066cc; color: white; text-decoration: none; border-radius: 4px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>JGNEXT Chat Advanced Server</h1>
                
                <div class="status-card">
                    <div class="status-header">
                        <h2 class="status-title"><span class="status-indicator"></span> Status do Servidor</h2>
                        <span>{time.strftime('%Y-%m-%d %H:%M:%S')}</span>
                    </div>
                    
                    <div class="status-detail">
                        <strong>Status:</strong>
                        <span>Online e funcionando</span>
                    </div>
                    
                    <div class="status-detail">
                        <strong>Versão:</strong>
                        <span>2.0.0 (Interativa)</span>
                    </div>
                    
                    <div class="status-detail">
                        <strong>Porta:</strong>
                        <span>{PORT}</span>
                    </div>
                    
                    <div class="status-detail">
                        <strong>Tempo online:</strong>
                        <span>{int((time.time() - start_time) / 60)} minutos</span>
                    </div>
                    
                    <div class="status-detail">
                        <strong>Sessões ativas:</strong>
                        <span>{len(CONVERSATIONS)}</span>
                    </div>
                    
                    <div class="status-detail">
                        <strong>Total de mensagens:</strong>
                        <span>{sum(len(msgs) for msgs in CONVERSATIONS.values())}</span>
                    </div>
                </div>
                
                <h2>Agentes Disponíveis</h2>
                <div class="agents-grid">
                    {"".join([f'''
                    <div class="agent-card">
                        <h3 class="agent-name">{agent.capitalize()}</h3>
                        <p><strong>Mensagens:</strong> {agent_counts.get(agent, 0)}</p>
                        <p><strong>Ferramentas:</strong></p>
                        <ul class="tools-list">
                            {" ".join([f"<li>{tool}</li>" for tool in tools[:3]])}
                        </ul>
                    </div>
                    ''' for agent, tools in AGENT_TOOLS.items()])}
                </div>
                
                <div class="api-usage">
                    <h2>Como usar a API</h2>
                    <p>Envie requisições POST para <code>/api/chat</code> com um JSON contendo:</p>
                    <pre>{{
  "agent": "nome_do_agente",
  "message": "mensagem a ser processada",
  "session_id": "id_único_da_sessão",
  "history": [array_de_mensagens_anteriores] // opcional
}}</pre>
                </div>
                
                <a href="/" class="refresh">Atualizar Status</a>
            </div>
        </body>
        </html>
        """
        self.wfile.write(status_html.encode())
    
    def analyze_best_agent(self, message, current_agent=None):
        """Analisar mensagem e determinar o melhor agente para responder"""
        if not message:
            return current_agent or 'gabriel'
            
        message = message.lower()
        scores = {agent: 0 for agent in AGENT_TOPICS}
        
        # Analisar palavras-chave no texto
        for agent, topics in AGENT_TOPICS.items():
            for topic in topics:
                if topic in message:
                    scores[agent] += 1
        
        # Encontrar o agente com maior pontuação
        best_agent = current_agent or 'gabriel'
        max_score = 0
        
        for agent, score in scores.items():
            if score > max_score:
                max_score = score
                best_agent = agent
        
        # Manter o agente atual se não houver correspondência clara
        return best_agent if max_score > 0 else (current_agent or 'gabriel')
    
    def generate_contextual_response(self, agent, message, history=None):
        """Gerar resposta contextual baseada no histórico e na mensagem atual"""
        if agent not in RESPOSTAS:
            agent = 'gabriel'
            
        # Selecionar uma resposta base
        base_response = random.choice(RESPOSTAS[agent])
        
        # Extrair palavras-chave da mensagem
        keywords = [word for word in re.findall(r'\b\w{4,}\b', message.lower()) 
                   if word not in ['como', 'para', 'você', 'pode', 'quero', 'sobre', 'isso']]
        
        # Personalizar resposta com base nas palavras-chave
        if keywords:
            key_topics = ', '.join(keywords[:3])
            topic_intro = f"\n\nEm relação aos tópicos de *{key_topics}* que você mencionou, "
            
            # Selecionar ferramentas relevantes
            relevant_tools = []
            for tool in AGENT_TOOLS[agent]:
                if any(kw in tool.lower() for kw in keywords):
                    relevant_tools.append(tool)
            
            if relevant_tools:
                tools_text = f"posso aplicar minha expertise em {', '.join(relevant_tools[:2])} "
                base_response = base_response + topic_intro + tools_text + "para desenvolver uma solução personalizada."
        
                # Adicionar pergunta proativa em português
        proactive_questions = [
            "Quais são suas principais prioridades para este projeto?",
            "Que outros aspectos você gostaria que eu detalhasse?",
            "Poderia compartilhar mais informações sobre seu cenário específico?",
            "Quais são os principais desafios que você está enfrentando neste momento?",
            "Como você visualiza a implementação desta solução em sua organização?"
        ]
        response = base_response + f"\n\n{random.choice(proactive_questions)}"
        
        # Gerar sugestões de perguntas relacionadas
        suggestions = self.generate_suggestions(agent, message, keywords)
        
        return response, suggestions
    
    def generate_suggestions(self, agent, message, keywords):
        """Gerar sugestões de perguntas relacionadas"""
        # Base de sugestões por agente em português brasileiro
        agent_suggestions = {
            "gabriel": [
                "Como posso integrar meu sistema com APIs externas?",
                "Quais são as melhores práticas para webhooks seguros?",
                "Como implementar filas de mensagens para integrações assíncronas?"
            ],
            "luna": [
                "Como estruturar um projeto ágil desde o início?",
                "Quais métricas devo monitorar em um projeto?",
                "Como gerenciar stakeholders em projetos complexos?"
            ],
            "humberto": [
                "Como calcular o ROI para este investimento?",
                "Quais fatores financeiros devo considerar no projeto?",
                "Como apresentar uma análise de viabilidade convincente?"
            ],
            "diego": [
                "Qual arquitetura recomenda para minha aplicação?",
                "Como implementar CI/CD no meu projeto?",
                "Quais padrões de código devo seguir?"
            ],
            "iris": [
                "Como melhorar o SEO do meu site?",
                "Quais estratégias de marketing digital são mais efetivas?",
                "Como otimizar meu funil de conversão?"
            ],
            "valen": [
                "Como implementar uma estratégia de segurança eficaz?",
                "O que preciso para estar em conformidade com a LGPD?",
                "Como proteger meus dados contra vazamentos?"
            ]
        }
        
        # Selecionar sugestões base do agente
        suggestions = agent_suggestions.get(agent, agent_suggestions['gabriel'])[:2]
        
        # Adicionar sugestão baseada nas palavras-chave
        if keywords:
            keyword = random.choice(keywords)
            custom_suggestion = f"Pode detalhar mais sobre {keyword} no contexto do meu projeto?"
            suggestions.append(custom_suggestion)
        
        return suggestions[:3]
    
    def do_POST(self):
        """Lidar com requisições POST"""
        if self.path == '/api/chat':
            try:
                # Ler o corpo da requisição
                content_length = int(self.headers['Content-Length'])
                post_data = self.rfile.read(content_length)
                data = json.loads(post_data.decode('utf-8'))
                
                # Extrair dados da requisição
                agent = data.get('agent', 'gabriel').lower()
                message = data.get('message', '')
                session_id = data.get('session_id', f'session_{int(time.time())}')
                history = data.get('history', [])
                
                # Log da mensagem recebida
                logging.info(f"Mensagem recebida do agente {agent}: {message[:50]}...")
                
                # Analisar se deve mudar o agente com base no conteúdo
                suggested_agent = self.analyze_best_agent(message, agent)
                if suggested_agent != agent:
                    logging.info(f"Alterando agente de {agent} para {suggested_agent} com base no conteúdo")
                    agent = suggested_agent
                
                # Armazenar mensagem no histórico da sessão
                CONVERSATIONS[session_id].append({
                    'type': 'user',
                    'message': message,
                    'timestamp': time.time()
                })
                
                # Gerar tempo de processamento variável baseado na complexidade da mensagem
                processing_time = min(3.0, 0.5 + (len(message) * 0.01) + random.uniform(0.2, 1.0))
                time.sleep(processing_time)
                
                # Gerar resposta contextual
                response, suggestions = self.generate_contextual_response(
                    agent, message, CONVERSATIONS.get(session_id, [])
                )
                
                # Armazenar resposta no histórico da sessão
                CONVERSATIONS[session_id].append({
                    'type': 'ai',
                    'agent': agent,
                    'message': response,
                    'timestamp': time.time()
                })
                
                # Enviar resposta
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                
                response_data = {
                    "agent": agent,
                    "response": response,
                    "suggestions": suggestions,
                    "session_id": session_id,
                    "timestamp": time.time()
                }
                
                self.wfile.write(json.dumps(response_data).encode())
                logging.info(f"Resposta enviada para {session_id}: {response[:50]}...")
                
            except Exception as e:
                # Em caso de erro, garantir uma resposta
                logging.error(f"Erro no processamento: {str(e)}")
                self.send_response(200)  # Sempre retorna 200 mesmo em erro
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                
                fallback_response = {
                    "agent": "sistema",
                    "response": "Desculpe, tive um pequeno problema ao processar sua solicitação. Estou continuamente aprendendo e melhorando. Poderia reformular sua pergunta para que eu possa entendê-la melhor?",
                    "suggestions": [
                        "Pode explicar de outra forma?",
                        "Vamos tentar uma abordagem diferente",
                        "Preciso de mais detalhes para ajudar"
                    ],
                    "session_id": session_id if 'session_id' in locals() else "fallback_session",
                    "timestamp": time.time()
                }
                
                self.wfile.write(json.dumps(fallback_response).encode())
        else:
            # Caminho desconhecido
            self.send_response(404)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({"error": "Endpoint não encontrado"}).encode())

# Tempo de início do servidor para cálculo de uptime
start_time = time.time()

def start_server():
    """Iniciar o servidor HTTP"""
    try:
        # Criar servidor com reuso de porta
        socketserver.TCPServer.allow_reuse_address = True
        with socketserver.TCPServer(("", PORT), AdvancedChatHandler) as httpd:
            print(f"Servidor avançado iniciado na porta {PORT}")
            logging.info(f"Servidor avançado iniciado na porta {PORT}")
            
            # Iniciar servidor
            httpd.serve_forever()
    except Exception as e:
        logging.error(f"Erro ao iniciar servidor: {str(e)}")
        print(f"Erro ao iniciar servidor: {str(e)}")
        
        # Aguardar e tentar novamente
        time.sleep(5)
        start_server()

def keep_alive():
    """Função para manter o servidor vivo mesmo após erros"""
    while True:
        try:
            start_server()
        except KeyboardInterrupt:
            logging.info("Servidor encerrado pelo usuário")
            break
        except Exception as e:
            logging.critical(f"Erro crítico no servidor: {str(e)}")
            logging.info("Tentando reiniciar em 5 segundos...")
            time.sleep(5)

def clean_old_sessions():
    """Limpar sessões antigas periodicamente para economizar memória"""
    while True:
        try:
            time.sleep(3600)  # Verificar a cada hora
            
            now = time.time()
            expired_sessions = []
            
            # Identificar sessões expiradas (mais de 24 horas de inatividade)
            for session_id, messages in CONVERSATIONS.items():
                if messages:
                    last_message = max(msg.get('timestamp', 0) for msg in messages)
                    if now - last_message > 86400:  # 24 horas
                        expired_sessions.append(session_id)
            
            # Remover sessões expiradas
            for session_id in expired_sessions:
                if session_id in CONVERSATIONS:
                    del CONVERSATIONS[session_id]
                    logging.info(f"Sessão expirada removida: {session_id}")
            
            if expired_sessions:
                logging.info(f"Limpeza: {len(expired_sessions)} sessões antigas removidas")
                
        except Exception as e:
            logging.error(f"Erro ao limpar sessões: {str(e)}")

if __name__ == "__main__":
    print("Iniciando Servidor Avançado JGNEXT...")
    logging.info("Iniciando Servidor Avançado JGNEXT...")
    
    # Iniciar servidor em uma thread separada
    server_thread = threading.Thread(target=keep_alive)
    server_thread.daemon = True
    server_thread.start()
    
    # Iniciar limpeza de sessões em uma thread separada
    cleanup_thread = threading.Thread(target=clean_old_sessions)
    cleanup_thread.daemon = True
    cleanup_thread.start()
    
    try:
        # Manter o programa principal vivo
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        print("\nEncerrando servidor...")
        sys.exit(0)
