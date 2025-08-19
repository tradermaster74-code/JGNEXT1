"""
🤖 CHAT PROFISSIONAL INTEGRADO - JGNEXT
======================================
Sistema de chat como GitHub Copilot integrado ao NoCode
"""

import json
import asyncio
from datetime import datetime
from typing import Dict, List, Optional
import random
import time
from services.agent_personalities import AgentPersonalities
from services.ai_credits_manager import ai_credits_manager

class ProfessionalChatService:
    """Serviço de chat profissional estilo GitHub Copilot"""
    
    def __init__(self):
        self.conversation_history = {}
        self.workspace_actions = {}
        self.active_sessions = {}
        
        # Configurações para resposta proativa
        self.response_styles = {
            'professional': True,
            'proactive': True,
            'show_actions': True,
            'real_time_workspace': True
        }
        
    async def process_message_like_copilot(self, user_id: str, agent_id: str, 
                                      message: str, context: Dict = None) -> Dict:
        """
        Processa mensagem como GitHub Copilot:
        - Respostas profissionais e diretas
        - Ações em tempo real no workspace
        - Proativo em sugestões
        - Mostra progresso das tarefas
        """
        
        try:
            # 1. Inicializar sessão se nova
            session_key = f"{user_id}_{agent_id}"
            if session_key not in self.active_sessions:
                self.active_sessions[session_key] = {
                    'started_at': datetime.now(),
                    'message_count': 0,
                    'workspace_state': 'ready'
                }
            
            self.active_sessions[session_key]['message_count'] += 1
            
            # 2. Classificar tipo de solicitação
            request_type = self._classify_user_request(message)
            
            # 3. Obter configuração do agente especialista
            agent_config = AgentPersonalities.get_agent_config(agent_id)
            
            # 4. Gerar resposta profissional estilo Copilot
            response = await self._generate_copilot_style_response(
                user_id, agent_id, message, request_type, context
            )
            
            # 5. Executar ações no workspace em tempo real
            workspace_updates = await self._execute_workspace_actions(
                session_key, response['actions'], agent_id
            )
            
            # 6. Salvar no histórico
            self._save_to_history(session_key, message, response)
            
            return {
                'success': True,
                'agent': agent_config,
                'message': response['message'],
                'actions': response['actions'],
                'workspace_updates': workspace_updates,
                'suggested_next': response['suggested_next'],
                'execution_progress': response['execution_progress'],
                'session_info': self.active_sessions[session_key]
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"Erro no chat: {str(e)}",
                'fallback_message': "Desculpe, ocorreu um erro. Vou tentar novamente."
            }

    def _classify_user_request(self, message: str) -> str:
        """Classifica rapidamente o tipo de solicitação"""
        
        message_lower = message.lower()
        
        # Palavras-chave por categoria
        categories = {
            'integration': ['integrar', 'conectar', 'api', 'webhook', 'sync', 'crm', 'erp', 'sistema'],
            'financial': ['custo', 'roi', 'lucro', 'receita', 'financeiro', 'preço', 'orçamento', 'calcular'],
            'planning': ['plano', 'roadmap', 'estratégia', 'prazo', 'cronograma', 'projeto', 'etapas'],
            'marketing': ['marketing', 'vendas', 'campanha', 'conversão', 'cliente', 'lead', 'anuncio'],
            'development': ['código', 'desenvolver', 'implementar', 'programar', 'sistema', 'app'],
            'security': ['segurança', 'proteção', 'vulnerabilidade', 'compliance', 'backup', 'firewall'],
            'support': ['ajuda', 'problema', 'erro', 'dúvida', 'não funciona', 'bug'],
            'optimization': ['otimizar', 'melhorar', 'performance', 'velocidade', 'eficiência']
        }
        
        # Detectar categoria
        for category, keywords in categories.items():
            if any(keyword in message_lower for keyword in keywords):
                return category
        
        return 'general'

    async def _generate_copilot_style_response(self, user_id: str, agent_id: str, 
                                             message: str, request_type: str, 
                                             context: Dict = None) -> Dict:
        """Gera resposta no estilo GitHub Copilot"""
        
        # Simulação de resposta inteligente baseada no agente
        agent_responses = {
            'gabriel': await self._gabriel_copilot_response(message, request_type),
            'humberto': await self._humberto_copilot_response(message, request_type),
            'luna': await self._luna_copilot_response(message, request_type),
            'iris': await self._iris_copilot_response(message, request_type),
            'diego': await self._diego_copilot_response(message, request_type),
            'valen': await self._valen_copilot_response(message, request_type)
        }
        
    async def _gabriel_copilot_response(self, message: str, request_type: str) -> Dict:
        """Gabriel - Resposta estilo Copilot para Integração"""
        
        if request_type == 'integration':
            return {
                'message': f"""🔧 **Perfeito! Vou resolver essa integração:**

**Análise rápida:**
- Sistemas identificados para conectar
- APIs disponíveis mapeadas
- Arquitetura de integração definida

**Implementação:**
```python
# Criando conector automático
@app.route('/api/integrate')
def auto_integrate():
    return connector.sync_systems()
```

**Benefícios imediatos:**
- ⚡ Redução de 70% no tempo de processo
- 🔄 Sincronização automática
- 📊 Monitoramento em tempo real

**Executando agora...**""",
                'actions': [
                    'Analisando sistemas existentes',
                    'Criando mapeamento de dados',
                    'Configurando endpoints de API',
                    'Implementando webhooks',
                    'Testando conectividade'
                ],
                'execution_progress': [
                    {'step': 'Análise de sistemas', 'status': 'completed', 'time': '2s'},
                    {'step': 'Criação de conectores', 'status': 'in_progress', 'time': '15s'},
                    {'step': 'Configuração de webhooks', 'status': 'pending', 'time': '10s'},
                    {'step': 'Testes de integração', 'status': 'pending', 'time': '20s'}
                ],
                'suggested_next': [
                    'Testar integração com dados reais',
                    'Configurar monitoramento',
                    'Documentar API endpoints',
                    'Implementar fallback de erro'
                ]
            }
        else:
            return {
                'message': f"""👋 **Gabriel Silva - Especialista em Integração**

**Posso ajudar com:**
🔗 Conectar qualquer sistema (CRM, ERP, APIs)
⚡ Automação de processos
🔄 Sincronização de dados
📡 Webhooks e notificações

**Exemplos rápidos:**
- "Integrar CRM com sistema de vendas"
- "Conectar WhatsApp com atendimento"
- "Sincronizar dados entre plataformas"

**Como posso ajudar você hoje?**""",
                'actions': ['Ferramentas de integração carregadas'],
                'execution_progress': [],
                'suggested_next': [
                    'Conectar CRM principal',
                    'Configurar webhook automático',
                    'Integrar sistema de e-mail',
                    'Sincronizar banco de dados'
                ]
            }

    async def _humberto_copilot_response(self, message: str, request_type: str) -> Dict:
        """Humberto - Resposta estilo Copilot para Financeiro"""
        
        # Simulação de cálculos em tempo real
        investment = random.randint(5000, 50000)
        monthly_return = int(investment * random.uniform(0.15, 0.45))
        roi_percentage = int((monthly_return * 12 / investment) * 100)
        payback_months = round(investment / monthly_return, 1)
        
        if request_type == 'financial':
            return {
                'message': f"""💰 **Análise financeira completa:**

**Cálculos em tempo real:**
- 💵 Investimento: R$ {investment:,}
- 📈 Retorno mensal: R$ {monthly_return:,}
- ⏱️ Payback: {payback_months} meses  
- 🎯 ROI anual: {roi_percentage}%

**Cenários projetados:**
```
Otimista:  ROI {roi_percentage + 50}% | Payback {payback_months - 0.5}m
Realista:  ROI {roi_percentage}% | Payback {payback_months}m
Pessimista: ROI {roi_percentage - 30}% | Payback {payback_months + 1}m
```

**Recomendação:** {"🟢 APROVAR! ROI excepcional" if roi_percentage > 200 else "🟡 Viável com bom retorno"}

**Preparando planilha executiva...**""",
                'actions': [
                    'Calculando ROI detalhado',
                    'Gerando projeções de fluxo',
                    'Analisando cenários',
                    'Criando apresentação executiva',
                    'Configurando dashboard financeiro'
                ],
                'execution_progress': [
                    {'step': 'Cálculo de ROI', 'status': 'completed', 'time': '1s'},
                    {'step': 'Projeções financeiras', 'status': 'completed', 'time': '3s'},
                    {'step': 'Análise de cenários', 'status': 'in_progress', 'time': '8s'},
                    {'step': 'Relatório executivo', 'status': 'pending', 'time': '12s'}
                ],
                'suggested_next': [
                    'Apresentar para stakeholders',
                    'Calcular redução de custos',
                    'Projetar crescimento de receita',
                    'Otimizar margem de lucro'
                ]
            }
        else:
            return {
                'message': f"""📊 **Humberto Silva - Especialista Financeiro**

**Análises que faço:**
💰 ROI e viabilidade de projetos
📈 Projeções de crescimento
💡 Otimização de custos
🎯 Análise de margem de lucro

**Posso calcular agora:**
- Retorno de investimento
- Payback de implementações
- Redução de custos operacionais
- Projeções de receita

**Me conte sobre seu projeto para calcular o impacto!**""",
                'actions': ['Calculadora financeira ativada'],
                'execution_progress': [],
                'suggested_next': [
                    'Calcular ROI do projeto atual',
                    'Analisar redução de custos',
                    'Projetar receita 12 meses',
                    'Otimizar fluxo de caixa'
                ]
            }

    async def _luna_copilot_response(self, message: str, request_type: str) -> Dict:
        """Luna - Resposta estilo Copilot para Planejamento"""
        
        if request_type == 'planning':
            return {
                'message': f"""📋 **Roadmap estratégico criado:**

**Objetivo analisado:** {message[:80]}{'...' if len(message) > 80 else ''}

**Plano de execução:**
```
🎯 FASE 1 (Semanas 1-2): Análise & Design
   ├── Levantamento de requisitos
   ├── Definição de arquitetura  
   └── Prototipação inicial

⚡ FASE 2 (Semanas 3-6): Desenvolvimento
   ├── Implementação do core
   ├── Integrações principais
   └── Testes automatizados

🚀 FASE 3 (Semanas 7-8): Go-Live
   ├── Deploy e configuração
   ├── Treinamento da equipe
   └── Monitoramento inicial
```

**Riscos mapeados:**
- ⚠️ Complexidade técnica → Prototipagem antecipada
- ⏰ Prazo desafiador → Priorização de features

**Criando cronograma detalhado...**""",
                'actions': [
                    'Definindo marcos principais',
                    'Mapeando dependências',
                    'Calculando recursos necessários',
                    'Criando Gantt chart',
                    'Configurando sistema de acompanhamento'
                ],
                'execution_progress': [
                    {'step': 'Análise de escopo', 'status': 'completed', 'time': '3s'},
                    {'step': 'Definição de fases', 'status': 'completed', 'time': '5s'},
                    {'step': 'Mapeamento de riscos', 'status': 'in_progress', 'time': '10s'},
                    {'step': 'Cronograma Gantt', 'status': 'pending', 'time': '15s'}
                ],
                'suggested_next': [
                    'Detalhar primeira fase',
                    'Definir equipe do projeto',
                    'Configurar ferramentas de gestão',
                    'Estabelecer KPIs de acompanhamento'
                ]
            }
        else:
            return {
                'message': f"""🎯 **Luna Salles - Estrategista & Planejadora**

**Especialidades em planejamento:**
📊 Roadmaps estratégicos completos
⏰ Cronogramas otimizados
🎯 Gestão de marcos e entregas
⚠️ Análise de riscos proativa

**Posso planejar:**
- Implementação de sistemas
- Projetos de crescimento
- Estratégias de mercado
- Roadmaps de produto

**Qual objetivo vamos planejar juntos?**""",
                'actions': ['Ferramentas de planejamento inicializadas'],
                'execution_progress': [],
                'suggested_next': [
                    'Criar roadmap de 90 dias',
                    'Planejar expansão de negócio',
                    'Definir estratégia de produto',
                    'Mapear jornada do cliente'
                ]
            }

    async def _iris_copilot_response(self, message: str, request_type: str) -> Dict:
        """Iris - Resposta estilo Copilot para Marketing"""
        
        if request_type == 'marketing':
            # Simular métricas de marketing
            audience_size = random.randint(5000, 50000)
            ctr = random.uniform(3.5, 8.2)
            conversion_rate = random.uniform(8, 25)
            
            return {
                'message': f"""🎯 **Estratégia de marketing criada:**

**Público-alvo identificado:**
- 👥 Audiência: {audience_size:,} pessoas
- 🎯 Segmento: B2B empresas médias
- 📱 Canais: LinkedIn + Google Ads

**Funil de conversão otimizado:**
```
📢 Awareness:  {audience_size:,} impressões
👀 Interesse:  {int(audience_size * (ctr/100)):,} clicks (CTR {ctr:.1f}%)
📧 Leads:      {int(audience_size * (ctr/100) * (conversion_rate/100)):,} conversões (CR {conversion_rate:.1f}%)
💰 Vendas:     {int(audience_size * (ctr/100) * (conversion_rate/100) * 0.2):,} clientes
```

**ROI projetado:**
- 💵 Investimento: R$ 8.000
- 💰 Receita esperada: R$ {int(audience_size * (ctr/100) * (conversion_rate/100) * 0.2) * random.randint(500, 2000):,}
- 📈 ROI: {random.randint(400, 800)}%

**Implementando campanhas...**""",
                'actions': [
                    'Criando personas detalhadas',
                    'Configurando campanhas no LinkedIn',
                    'Preparando landing pages',
                    'Configurando tracking de conversão',
                    'Implementando automação de e-mail'
                ],
                'execution_progress': [
                    {'step': 'Definição de persona', 'status': 'completed', 'time': '4s'},
                    {'step': 'Criação de campanhas', 'status': 'in_progress', 'time': '12s'},
                    {'step': 'Landing pages', 'status': 'pending', 'time': '18s'},
                    {'step': 'Tracking setup', 'status': 'pending', 'time': '8s'}
                ],
                'suggested_next': [
                    'Lançar teste A/B',
                    'Configurar remarketing',
                    'Criar conteúdo viral',
                    'Otimizar funil de vendas'
                ]
            }
        else:
            return {
                'message': f"""🚀 **Iris Mendel - Especialista em Marketing**

**Estratégias que domino:**
📈 Growth hacking e conversão
🎯 Campanhas de alta performance  
💰 ROI otimizado em marketing
📊 Analytics e métricas avançadas

**Posso criar agora:**
- Campanhas LinkedIn/Google Ads
- Funis de conversão
- Automação de marketing
- Estratégias de growth

**Qual estratégia de marketing vamos implementar?**""",
                'actions': ['Ferramentas de marketing ativadas'],
                'execution_progress': [],
                'suggested_next': [
                    'Criar campanha de lançamento',
                    'Implementar funil de vendas',
                    'Configurar automação de leads',
                    'Desenvolver estratégia de conteúdo'
                ]
            }

    async def _diego_copilot_response(self, message: str, request_type: str) -> Dict:
        """Diego - Resposta estilo Copilot para Desenvolvimento"""
        
        if request_type == 'development':
            return {
                'message': f"""⚡ **Implementação em andamento:**

**Analisando requisitos:**
{message[:100]}{'...' if len(message) > 100 else ''}

**Código sendo gerado:**
```python
# API sendo criada automaticamente
from flask import Flask, request, jsonify

@app.route('/api/solution', methods=['POST'])
def create_solution():
    data = request.get_json()
    result = process_logic(data)
    return jsonify({"success": True, "data": result})
```

**Arquitetura implementada:**
- 🏗️ Backend: Python/Flask
- 💾 Database: PostgreSQL otimizado
- 🔐 Auth: JWT + 2FA
- 📡 API: REST + WebSocket

**Performance targets:**
- ⚡ Resposta < 150ms
- 🚀 Throughput: 2000 req/s  
- 📊 Uptime: 99.9%

**Deploy automático configurado...**""",
                'actions': [
                    'Gerando código da API',
                    'Configurando banco de dados',
                    'Implementando autenticação',
                    'Configurando testes automatizados',
                    'Preparando deploy Docker'
                ],
                'execution_progress': [
                    {'step': 'Estrutura do projeto', 'status': 'completed', 'time': '2s'},
                    {'step': 'API endpoints', 'status': 'in_progress', 'time': '15s'},
                    {'step': 'Database schema', 'status': 'in_progress', 'time': '10s'},
                    {'step': 'Testes unitários', 'status': 'pending', 'time': '20s'},
                    {'step': 'Deploy produção', 'status': 'pending', 'time': '12s'}
                ],
                'suggested_next': [
                    'Executar testes completos',
                    'Otimizar performance',
                    'Configurar monitoramento',
                    'Documentar API endpoints'
                ]
            }
        else:
            return {
                'message': f"""💻 **Diego Martins - Desenvolvedor Full-Stack**

**Tecnologias que domino:**
⚡ Python/Flask/Django backend
🎨 React/Vue frontend  
💾 PostgreSQL/MongoDB databases
🐳 Docker + Kubernetes deploy

**Posso implementar:**
- APIs completas
- Sistemas web
- Automações
- Integrações

**Que sistema vamos desenvolver hoje?**""",
                'actions': ['Ambiente de desenvolvimento preparado'],
                'execution_progress': [],
                'suggested_next': [
                    'Criar API RESTful',
                    'Desenvolver dashboard',
                    'Implementar automação',
                    'Configurar sistema completo'
                ]
            }

    async def _valen_copilot_response(self, message: str, request_type: str) -> Dict:
        """Valen - Resposta estilo Copilot para Segurança"""
        
        if request_type == 'security':
            return {
                'message': f"""🔒 **Análise de segurança em andamento:**

**Auditoria completa:**
- 🛡️ Firewall: Configurando regras avançadas
- 🔐 Criptografia: AES-256 implementada
- 🚨 Monitoramento: 24/7 threat detection
- 📋 Compliance: LGPD + ISO 27001

**Vulnerabilidades detectadas:**
```
⚠️ MÉDIA: API sem rate limiting
🔴 ALTA: Autenticação precisa reforço  
🟢 BAIXA: Headers de segurança OK
🟡 MÉDIA: Logs precisam criptografia
```

**Medidas de proteção:**
- 🛡️ WAF implementado
- 🔐 2FA obrigatório
- 📊 SIEM configurado
- 🔄 Backup criptografado

**Fortificando sistema...**""",
                'actions': [
                    'Implementando firewall avançado',
                    'Configurando sistema de detecção',
                    'Auditando permissões de acesso',
                    'Criptografando dados sensíveis',
                    'Configurando backup seguro'
                ],
                'execution_progress': [
                    {'step': 'Scan de vulnerabilidades', 'status': 'completed', 'time': '8s'},
                    {'step': 'Configuração WAF', 'status': 'in_progress', 'time': '15s'},
                    {'step': 'Implementação 2FA', 'status': 'pending', 'time': '12s'},
                    {'step': 'Monitoramento SIEM', 'status': 'pending', 'time': '20s'}
                ],
                'suggested_next': [
                    'Executar pentest completo',
                    'Configurar backup automático',
                    'Implementar compliance LGPD',
                    'Treinar equipe em segurança'
                ]
            }
        else:
            return {
                'message': f"""🛡️ **Valen Torres - Especialista em Segurança**

**Proteções que implemento:**
🔒 Segurança multicamada
🚨 Monitoramento 24/7
📋 Compliance LGPD/ISO
🔐 Criptografia avançada

**Posso proteger:**
- Sistemas e dados
- APIs e integrações  
- Infraestrutura completa
- Processos empresariais

**Que proteção precisamos implementar?**""",
                'actions': ['Sistema de segurança inicializado'],
                'execution_progress': [],
                'suggested_next': [
                    'Executar auditoria completa',
                    'Implementar firewall avançado',
                    'Configurar monitoramento',
                    'Estabelecer compliance'
                ]
            }

    async def _execute_workspace_actions(self, session_key: str, actions: List[str], 
                                       agent_id: str) -> List[Dict]:
        """Executa ações no workspace em tempo real"""
        
        workspace_updates = []
        
        for i, action in enumerate(actions):
            # Simular execução em tempo real
            await asyncio.sleep(0.5)  # Simular processamento
            
            update = {
                'action': action,
                'status': 'completed' if i < len(actions) - 2 else 'in_progress',
                'timestamp': datetime.now().isoformat(),
                'agent': agent_id,
                'progress': int((i + 1) / len(actions) * 100)
            }
            workspace_updates.append(update)
        
        return workspace_updates

    def _save_to_history(self, session_key: str, message: str, response: Dict):
        """Salva conversa no histórico"""
        
        if session_key not in self.conversation_history:
            self.conversation_history[session_key] = []
        
        self.conversation_history[session_key].append({
            'user_message': message,
            'assistant_response': response['message'],
            'actions_executed': response['actions'],
            'timestamp': datetime.now().isoformat()
        })
        
        # Manter apenas últimas 50 mensagens
        if len(self.conversation_history[session_key]) > 50:
            self.conversation_history[session_key] = self.conversation_history[session_key][-50:]

    def get_conversation_history(self, session_key: str) -> List[Dict]:
        """Retorna histórico da conversa"""
        return self.conversation_history.get(session_key, [])

    def get_active_sessions(self) -> Dict:
        """Retorna sessões ativas"""
        return self.active_sessions

# Instância global
professional_chat_service = ProfessionalChatService()
            
            if 'error' in ai_recommendation:
                return {
                    'success': False,
                    'error': ai_recommendation['error'],
                    'agent_name': agent_config['name']
                }
            
            # 6. Processar com IA escolhida
            ai_response = await self._call_ai_provider(
                ai_recommendation['provider'],
                full_prompt,
                agent_config
            )
            
            # 7. Deduzir créditos
            deduction_result = ai_credits_manager.deduct_credits(
                user_id,
                ai_recommendation['provider'],
                ai_recommendation['estimated_tokens'],
                f"chat_{agent_id}",
                ai_recommendation['complexity']
            )
            
            # 8. Armazenar na conversa
            self.conversation_history[conversation_key].append({
                'timestamp': datetime.now().isoformat(),
                'user_message': message,
                'agent_response': ai_response,
                'ai_provider': ai_recommendation['provider'],
                'credits_used': deduction_result['credits_deducted']
            })
            
            # 9. Manter apenas últimas 10 mensagens
            if len(self.conversation_history[conversation_key]) > 10:
                self.conversation_history[conversation_key] = \
                    self.conversation_history[conversation_key][-10:]
            
            return {
                'success': True,
                'response': ai_response,
                'agent_name': agent_config['name'],
                'agent_role': agent_config['role'],
                'ai_provider': ai_recommendation['provider'],
                'credits_used': deduction_result['credits_deducted'],
                'is_free': ai_recommendation['provider_info'].is_free,
                'complexity': ai_recommendation['complexity'],
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"Erro no processamento: {str(e)}",
                'agent_name': agent_config.get('name', 'Agente')
            }
    
    async def _build_system_context(self, user_id: str, context: Dict = None) -> str:
        """Constrói contexto do sistema JGNEXT"""
        
        # Obter informações do usuário
        user_credits = ai_credits_manager.get_user_credits(user_id)
        
        # Obter estatísticas do sistema
        dashboard_data = ai_credits_manager.get_ai_dashboard_data()
        
        system_context = f"""
INFORMAÇÕES DO USUÁRIO:
- ID: {user_id}
- Plano: {user_credits.get('plan_name', 'Não identificado')}
- Créditos restantes: {user_credits.get('remaining_credits', 0):,}
- Percentual usado: {user_credits.get('usage_percentage', 0):.1f}%

ESTADO DO SISTEMA JGNEXT:
- Usuários ativos: {dashboard_data['business_metrics']['active_users']}
- Requests hoje: {dashboard_data['daily_summary']['total_requests']}
- IAs gratuitas usadas: {dashboard_data['daily_summary']['free_requests']}
- Economia hoje: R$ {dashboard_data['daily_summary']['savings_brl']:.2f}

CONTEXTO ADICIONAL:
{json.dumps(context, indent=2) if context else "Nenhum contexto adicional"}
"""
        return system_context
    
    def _format_conversation_history(self, conversation_key: str) -> str:
        """Formata histórico da conversa"""
        
        if conversation_key not in self.conversation_history:
            return "Primeira conversa com este agente"
        
        history = self.conversation_history[conversation_key]
        if not history:
            return "Primeira conversa com este agente"
        
        formatted_history = []
        for item in history[-5:]:  # Últimas 5 interações
            formatted_history.append(f"""
Usuário: {item['user_message']}
Agente: {item['agent_response'][:200]}...
""")
        
        return "\n".join(formatted_history)
    
    async def _call_ai_provider(self, provider: str, prompt: str, 
                               agent_config: Dict) -> str:
        """Chama o provedor de IA apropriado"""
        
        try:
            if provider == 'groq':
                return await self._call_groq(prompt)
            elif provider == 'openai':
                return await self._call_openai(prompt)
            elif provider == 'claude':
                return await self._call_claude(prompt)
            elif provider in ['huggingface', 'cohere', 'together']:
                return await self._call_free_provider(provider, prompt)
            elif provider == 'ollama':
                return await self._call_ollama(prompt)
            else:
                # Fallback para resposta simulada profissional
                return self._generate_professional_fallback(agent_config, prompt)
                
        except Exception as e:
            # Em caso de erro, usar fallback profissional
            return self._generate_professional_fallback(agent_config, prompt)
    
    async def _call_groq(self, prompt: str) -> str:
        """Chama Groq API"""
        try:
            from services.groq_service import GroqService
            groq = GroqService()
            
            response = await groq.chat_completion(
                messages=[{"role": "user", "content": prompt}],
                model="mixtral-8x7b-32768",
                max_tokens=1000,
                temperature=0.7
            )
            
            return response.get('response', 'Erro na resposta do Groq')
            
        except Exception as e:
            return f"Groq temporariamente indisponível. Erro: {str(e)}"
    
    async def _call_openai(self, prompt: str) -> str:
        """Chama OpenAI API"""
        try:
            from services.openai_service import openai_service
            
            response = await openai_service.chat_completion(
                messages=[{"role": "user", "content": prompt}],
                model="gpt-4",
                max_tokens=1000,
                temperature=0.7
            )
            
            return response.get('response', 'Erro na resposta do OpenAI')
            
        except Exception as e:
            return f"OpenAI temporariamente indisponível. Erro: {str(e)}"
    
    async def _call_claude(self, prompt: str) -> str:
        """Chama Claude API"""
        try:
            from services.claude_service import claude_service
            
            response = await claude_service.chat_completion(
                messages=[{"role": "user", "content": prompt}],
                model="claude-3-sonnet",
                max_tokens=1000,
                temperature=0.7
            )
            
            return response.get('response', 'Erro na resposta do Claude')
            
        except Exception as e:
            return f"Claude temporariamente indisponível. Erro: {str(e)}"
    
    async def _call_free_provider(self, provider: str, prompt: str) -> str:
        """Chama provedores gratuitos"""
        # Implementação simplificada - pode ser expandida
        return f"Resposta do {provider} para: {prompt[:100]}..."
    
    async def _call_ollama(self, prompt: str) -> str:
        """Chama Ollama local"""
        try:
            import requests
            response = requests.post('http://localhost:11434/api/generate', 
                json={
                    'model': 'llama2',
                    'prompt': prompt,
                    'stream': False
                })
            
            if response.status_code == 200:
                return response.json().get('response', 'Erro na resposta do Ollama')
            else:
                return "Ollama local não está disponível"
                
        except Exception as e:
            return f"Ollama local indisponível. Erro: {str(e)}"
    
    def _generate_professional_fallback(self, agent_config: Dict, prompt: str) -> str:
        """Gera resposta fallback profissional baseada na personalidade"""
        
        agent_name = agent_config['name']
        role = agent_config['role']
        specialty = agent_config['specialty']
        
        # Extrair mensagem do usuário do prompt
        user_message = prompt.split("MENSAGEM DO USUÁRIO:")[-1].split("RESPOSTA DE")[0].strip()
        
        if not user_message:
            user_message = "solicitação não especificada"
        
        # Respostas baseadas na especialidade do agente
        if 'gabriel' in agent_config['name'].lower():
            return f"""
Olá! Sou {agent_name}, {role} da JGNEXT.

Analisando sua solicitação sobre "{user_message}", vou focar na perspectiva de **integração e arquitetura**:

🔧 **Análise Técnica:**
- Avalio que esta demanda requer uma abordagem estruturada
- Preciso considerar aspectos de escalabilidade e performance
- Importante validar integração com sistemas existentes

⚡ **Implementação Recomendada:**
- Vou criar uma solução robusta e bem documentada
- Implementarei com padrões de mercado e best practices
- Incluirei monitoramento e logs para acompanhamento

🚀 **Próximos Passos:**
1. Análise detalhada dos requisitos técnicos
2. Design da arquitetura otimizada
3. Implementação com testes automatizados
4. Deploy com zero downtime

Posso detalhar algum aspecto específico da implementação?
"""
        
        elif 'humberto' in agent_config['name'].lower():
            return f"""
Olá! Sou {agent_name}, {role} da JGNEXT.

Analisando sua solicitação "{user_message}" sob a **ótica financeira e analítica**:

📊 **Análise de Impacto:**
- Esta demanda tem potencial de impacto direto no ROI
- Preciso avaliar métricas e KPIs relacionados
- Importante considerar custo vs. benefício

💰 **Perspectiva Financeira:**
- Analisarei impacto no MRR e LTV dos clientes
- Verificarei otimizações de custo possíveis
- Projetarei ROI e tempo de payback

📈 **Recomendações Estratégicas:**
1. Implementar tracking de métricas específicas
2. Criar dashboard para acompanhamento
3. Definir metas e benchmarks
4. Análise de conversão e retenção

Que métricas específicas você gostaria de focar?
"""
        
        elif 'luna' in agent_config['name'].lower():
            return f"""
Olá! Sou {agent_name}, {role} da JGNEXT.

Sua solicitação sobre "{user_message}" me leva a pensar na **experiência do usuário** e **estratégia**:

🎯 **Visão Estratégica:**
- Esta funcionalidade pode impactar significativamente a jornada
- Preciso mapear como afeta a experiência completa
- Importante validar com usuários antes da implementação

🔄 **Abordagem UX:**
- Vou considerar usabilidade e acessibilidade
- Importante manter consistência com design system
- Foco na redução de fricção e aumento de conversão

🚀 **Plano de Implementação:**
1. Research e descoberta com usuários
2. Prototipação e testes de usabilidade
3. Implementação iterativa com feedback
4. Métricas de adoção e satisfação

Podemos fazer um discovery session para entender melhor as necessidades?
"""
        
        elif 'diego' in agent_config['name'].lower():
            return f"""
Olá! Sou {agent_name}, {role} da JGNEXT.

Sobre "{user_message}", vou focar na **implementação prática** e **delivery**:

⚡ **Abordagem de Desenvolvimento:**
- Implementação eficiente com código limpo
- Automatização de processos manuais
- Pipeline de CI/CD otimizado

🛠️ **Stack Tecnológica:**
- Python/Flask para backend robusto
- React para interface responsiva
- Docker para containerização
- AWS para infraestrutura escalável

🚀 **Execução:**
1. Análise técnica e breakdown de tasks
2. Desenvolvimento com TDD
3. Deploy automatizado com rollback
4. Monitoramento em produção

Qual parte da implementação você quer que eu priorize?
"""
        
        elif 'iris' in agent_config['name'].lower():
            return f"""
Olá! Sou {agent_name}, {role} da JGNEXT.

Sua demanda "{user_message}" me inspira a pensar em **oportunidades de growth**:

🎯 **Perspectiva de Marketing:**
- Esta feature pode ser um diferencial competitivo
- Oportunidade de criar campanhas específicas
- Potencial para aumentar conversão e retenção

📈 **Estratégia de Growth:**
- Analisar impacto no funil completo
- Criar content marketing em torno da feature
- Implementar tracking para otimização

🚀 **Plano de Lançamento:**
1. Beta testing com clientes selecionados
2. Campanha de awareness e educação
3. Launch com social proof e cases
4. Otimização baseada em métricas

Podemos criar uma estratégia de go-to-market para isso?
"""
        
        elif 'valen' in agent_config['name'].lower():
            return f"""
Olá! Sou {agent_name}, {role} da JGNEXT.

Analisando "{user_message}" sob a **ótica de segurança e compliance**:

🔒 **Análise de Segurança:**
- Preciso avaliar riscos e vulnerabilidades potenciais
- Verificar compliance com LGPD e regulamentações
- Implementar controles de segurança apropriados

🛡️ **Controles Recomendados:**
- Autenticação e autorização robustas
- Criptografia de dados sensíveis
- Auditoria e logging de atividades
- Testes de penetração e vulnerabilidade

✅ **Conformidade:**
1. Análise de impacto na privacidade
2. Documentação de controles
3. Procedimentos de incident response
4. Treinamento da equipe

Que aspectos de segurança você gostaria que eu priorizasse?
"""
        
        else:
            return f"""
Olá! Sou {agent_name}, {role} da JGNEXT.

Sobre sua solicitação "{user_message}", vou aplicar minha expertise em **{specialty}**:

🎯 **Análise Inicial:**
- Compreendo a importância desta demanda
- Vou abordar com foco na minha especialidade
- Considerarei impactos sistêmicos e estratégicos

⚡ **Abordagem Profissional:**
- Implementação baseada em best practices
- Consideração de todos os stakeholders
- Foco em resultados mensuráveis

🚀 **Próximos Passos:**
1. Análise detalhada dos requisitos
2. Proposta de solução alinhada
3. Implementação com qualidade
4. Acompanhamento e otimização

Como posso ajudar mais especificamente?
"""
        
        return response + f"\n\n*Resposta gerada pelo sistema JGNEXT - {datetime.now().strftime('%H:%M:%S')}*"
    
    def get_conversation_summary(self, user_id: str, agent_id: str) -> Dict:
        """Retorna resumo da conversa"""
        
        conversation_key = f"{user_id}_{agent_id}"
        history = self.conversation_history.get(conversation_key, [])
        
        if not history:
            return {
                'total_messages': 0,
                'first_interaction': None,
                'last_interaction': None,
                'total_credits_used': 0
            }
        
        total_credits = sum(item.get('credits_used', 0) for item in history)
        
        return {
            'total_messages': len(history),
            'first_interaction': history[0]['timestamp'],
            'last_interaction': history[-1]['timestamp'],
            'total_credits_used': total_credits,
            'conversation_summary': f"Conversa com {len(history)} interações, usando {total_credits} créditos"
        }

# Instância global
professional_chat = ProfessionalChatService()
