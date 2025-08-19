"""
🚀 SERVIDOR SIMPLES PARA TESTE DO CHAT
=====================================
Servidor Flask simplificado para testar chat profissional
"""

from flask import Flask, render_template, request, jsonify
import json
import asyncio
from datetime import datetime
import random

app = Flask(__name__)

# Simulação dos agentes para teste
agents_info = {
    'gabriel': {'name': 'Gabriel Silva', 'role': 'Integrador', 'emoji': '🔧'},
    'humberto': {'name': 'Humberto Silva', 'role': 'Financeiro', 'emoji': '💰'},
    'luna': {'name': 'Luna Salles', 'role': 'Planejadora', 'emoji': '📋'},
    'iris': {'name': 'Iris Mendel', 'role': 'Marketing', 'emoji': '🚀'},
    'diego': {'name': 'Diego Martins', 'role': 'Executor', 'emoji': '💻'},
    'valen': {'name': 'Valen Torres', 'role': 'Segurança', 'emoji': '🛡️'}
}

def determine_agent(message):
    """Determina o agente ideal baseado na mensagem"""
    message_lower = message.lower()
    
    if any(word in message_lower for word in ['integra', 'conecta', 'api', 'webhook', 'crm', 'erp']):
        return 'gabriel'
    elif any(word in message_lower for word in ['custo', 'roi', 'lucro', 'financeiro', 'preço']):
        return 'humberto'
    elif any(word in message_lower for word in ['plano', 'roadmap', 'estratégia', 'cronograma']):
        return 'luna'
    elif any(word in message_lower for word in ['marketing', 'vendas', 'campanha', 'cliente']):
        return 'iris'
    elif any(word in message_lower for word in ['código', 'desenvolv', 'implementa', 'programa']):
        return 'diego'
    elif any(word in message_lower for word in ['segurança', 'proteção', 'backup', 'firewall']):
        return 'valen'
    
    return 'gabriel'  # Padrão

def generate_response(agent_id, message):
    """Gera resposta simulada do agente"""
    
    agent = agents_info[agent_id]
    
    responses = {
        'gabriel': f"""🔧 **Entendi perfeitamente!** 

Vou analisar sua solicitação: "{message[:60]}..."

**Solução em desenvolvimento:**
- 📡 Configurando APIs de integração
- 🔄 Criando webhooks automáticos  
- 📊 Implementando sincronização

**Benefícios esperados:**
- ⚡ Redução de 70% no tempo manual
- 🔗 Integração em tempo real
- 📈 Aumento de eficiência

**Executando implementação...**""",
        
        'humberto': f"""💰 **Análise financeira iniciada!**

Processando: "{message[:60]}..."

**Cálculos em tempo real:**
- 💵 Investimento estimado: R$ {random.randint(5,50):,}.000
- 📈 ROI projetado: {random.randint(200,500)}%
- ⏱️ Payback: {random.randint(2,6)} meses

**Cenários:**
- 🟢 Otimista: Retorno em {random.randint(1,3)} meses
- 🟡 Realista: Retorno em {random.randint(3,6)} meses
- 🔴 Pessimista: Retorno em {random.randint(6,12)} meses

**Recomendação: APROVAR projeto!**""",
        
        'luna': f"""📋 **Roadmap estratégico criado!**

Analisando: "{message[:60]}..."

**Plano de execução:**
```
🎯 FASE 1 (Semanas 1-2): Análise & Planejamento
🔧 FASE 2 (Semanas 3-6): Implementação Core  
🚀 FASE 3 (Semanas 7-8): Deploy & Otimização
```

**Marcos importantes:**
- ✅ Semana 2: Protótipo aprovado
- ⚡ Semana 4: Versão beta funcional
- 🎉 Semana 8: Produção completa

**Próximos passos definidos!**""",
        
        'iris': f"""🚀 **Estratégia de marketing ativada!**

Desenvolvendo para: "{message[:60]}..."

**Campanha criada:**
- 🎯 Público: Empresas B2B médias
- 📱 Canais: LinkedIn + Google Ads
- 💰 Budget: R$ {random.randint(5,20):,}

**Funil de conversão:**
- 👀 Impressões: {random.randint(10,50):,}k
- 🖱️ Clicks: {random.randint(500,2000):,} (CTR {random.randint(3,8)}%)
- 📧 Leads: {random.randint(50,300):,} (CR {random.randint(10,25)}%)

**ROI esperado: {random.randint(300,800)}%**""",
        
        'diego': f"""💻 **Desenvolvimento em andamento!**

Implementando: "{message[:60]}..."

**Arquitetura definida:**
```python
# API sendo criada
@app.route('/api/solution')
def create_solution():
    return process_request()
```

**Stack técnico:**
- 🏗️ Backend: Python/Flask
- 💾 Database: PostgreSQL
- 🔐 Auth: JWT + 2FA
- 📡 API: REST + WebSocket

**Performance target: <200ms**""",
        
        'valen': f"""🛡️ **Auditoria de segurança iniciada!**

Analisando: "{message[:60]}..."

**Scan de vulnerabilidades:**
- 🟢 Criptografia: AES-256 ✓
- 🟡 Firewall: Configurando...
- 🔴 2FA: Implementação necessária
- 🟢 Backup: Criptografado ✓

**Proteções implementadas:**
- 🚨 Monitoramento 24/7
- 🔒 WAF configurado
- 📊 SIEM ativo

**Sistema sendo fortificado...**"""
    }
    
    return responses.get(agent_id, responses['gabriel'])

@app.route('/')
@app.route('/cockpit')
def cockpit():
    """Página principal do cockpit"""
    return render_template('cockpit_dashboard_v3.html')

@app.route('/api/chat/message', methods=['POST'])
def chat_message():
    """Endpoint para mensagens do chat"""
    
    try:
        data = request.get_json()
        
        if not data or 'message' not in data:
            return jsonify({
                'success': False,
                'error': 'Mensagem é obrigatória'
            }), 400
        
        message = data.get('message', '').strip()
        user_id = data.get('user_id', 'user_demo')
        agent_id = data.get('agent_id')
        
        if not message:
            return jsonify({
                'success': False,
                'error': 'Mensagem não pode estar vazia'
            }), 400
        
        # Determinar agente se não especificado
        if not agent_id:
            agent_id = determine_agent(message)
        
        # Gerar resposta
        agent_info = agents_info[agent_id]
        response_message = generate_response(agent_id, message)
        
        # Simular ações
        actions = [
            f"Analisando solicitação: {message[:30]}...",
            f"Consultando base de conhecimento...",
            f"Preparando solução personalizada...",
            f"Executando implementação...",
            f"Validando resultados..."
        ]
        
        # Simular progresso
        execution_progress = [
            {'step': 'Análise inicial', 'status': 'completed', 'time': '2s'},
            {'step': 'Processamento', 'status': 'in_progress', 'time': '8s'},
            {'step': 'Implementação', 'status': 'pending', 'time': '15s'},
            {'step': 'Validação', 'status': 'pending', 'time': '5s'}
        ]
        
        # Workspace updates
        workspace_updates = [
            {'action': actions[0], 'status': 'completed', 'progress': 100},
            {'action': actions[1], 'status': 'completed', 'progress': 100},
            {'action': actions[2], 'status': 'in_progress', 'progress': 75},
            {'action': actions[3], 'status': 'pending', 'progress': 0}
        ]
        
        # Sugestões
        suggestions = [
            f"Otimizar {agent_info['role'].lower()} do sistema",
            f"Implementar monitoramento automático",
            f"Criar documentação técnica",
            f"Configurar backup automático"
        ]
        
        return jsonify({
            'success': True,
            'agent': agent_info,
            'message': response_message,
            'actions': actions,
            'workspace_updates': workspace_updates,
            'suggested_next': suggestions,
            'execution_progress': execution_progress,
            'session_info': {
                'user_id': user_id,
                'agent_id': agent_id,
                'timestamp': datetime.now().isoformat()
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro interno: {str(e)}',
            'fallback_message': 'Desculpe, ocorreu um erro. Tente novamente.'
        }), 500

@app.route('/api/chat/agents', methods=['GET'])
def get_agents():
    """Lista agentes disponíveis"""
    
    agents = {}
    for agent_id, info in agents_info.items():
        agents[agent_id] = {
            'name': info['name'],
            'role': info['role'],
            'specialty': f"Especialista em {info['role']}",
            'description': f"Especialista em {info['role'].lower()}",
            'avatar': info['emoji'],
            'status': 'online'
        }
    
    return jsonify({
        'success': True,
        'agents': agents,
        'default_agent': 'gabriel'
    })

if __name__ == '__main__':
    print("🚀 SERVIDOR DE TESTE DO CHAT PROFISSIONAL")
    print("=" * 50)
    print("📍 URL: http://localhost:5000/cockpit")
    print("🤖 Chat: Seção NoCode Interface")
    print("⚡ Funcionalidades:")
    print("   ✅ Chat profissional estilo GitHub Copilot")
    print("   ✅ 6 agentes especializados")
    print("   ✅ Respostas em tempo real")
    print("   ✅ Workspace interativo")
    print("   ✅ Suporte a Enter e botões")
    print("=" * 50)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
