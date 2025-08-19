# JGNEXT AI CHAT BACKEND - IMPLEMENTAÇÃO COMPLETA COM ROTEAMENTO INTELIGENTE
# Sistema de chat conversacional com seleção automática de IA por complexidade
# Integração com seleção automática de agentes especialistas
# Integração completa com sistema de ferramentas especializadas por agente
# Prioriza sempre serviços gratuitos/baratos para tarefas básicas
# Data: 2025-08-16

import requests
import json
import logging
from typing import List, Dict, Any
import openai
from anthropic import Anthropic
from jgnext_ai_router import JGNEXTAIRouter, TaskComplexity
from jgnext_agent_selector import JGNEXTAgentSelector, AgentSpecialty
from jgnext_tool_executor import JGNEXTToolExecutor

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class JGNEXTAIChat:
    def __init__(self):
        self.api_keys = self.load_api_keys()
        self.conversation_memory = {}
        self.router = JGNEXTAIRouter()  # Sistema inteligente de roteamento
        self.agent_selector = JGNEXTAgentSelector()  # Sistema de seleção de agentes especialistas
        self.tool_executor = JGNEXTToolExecutor()  # Sistema de execução de ferramentas por agente
        
        # Estatísticas de uso de ferramentas
        self.tool_usage_stats = {
            'total_executions': 0,
            'successful_executions': 0,
            'failed_executions': 0,
            'tools_by_agent': {}
        }
        
    def load_api_keys(self):
        """Carrega as chaves do cofre"""
        try:
            with open('cofre_chaves_ia.json', 'r', encoding='utf-8') as f:
                data = json.load(f)
                return {
                    'openai': data['chaves_ia']['openai_gpt4']['chave'],
                    'anthropic': data['chaves_ia']['anthropic_claude']['chave'],
                    'groq': data['chaves_ia']['groq_llama3']['chave'],
                    'cohere': data['chaves_ia']['cohere']['chave'],
                    'huggingface': data['chaves_ia']['huggingface']['chave'],
                    'together': data['chaves_ia']['together_ai']['chave']
                }
        except Exception as e:
            logger.error(f"Erro ao carregar chaves: {e}")
            return {}

    def call_openai_gpt4(self, messages: List[Dict]) -> str:
        """Implementação real da API OpenAI GPT-4"""
        try:
            openai.api_key = self.api_keys['openai']
            
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=messages,
                temperature=0.7,
                max_tokens=2000
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Erro OpenAI: {e}")
            return f"Erro na API OpenAI: {str(e)}"

    def call_anthropic_claude(self, messages: List[Dict]) -> str:
        """Implementação real da API Anthropic Claude"""
        try:
            client = Anthropic(api_key=self.api_keys['anthropic'])
            
            # Converter formato OpenAI para Anthropic
            system_message = ""
            user_messages = []
            
            for msg in messages:
                if msg['role'] == 'system':
                    system_message = msg['content']
                else:
                    user_messages.append(msg)
            
            response = client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=2000,
                system=system_message,
                messages=user_messages
            )
            
            return response.content[0].text
            
        except Exception as e:
            logger.error(f"Erro Anthropic: {e}")
            return f"Erro na API Anthropic: {str(e)}"

    def call_groq_llama3(self, messages: List[Dict]) -> str:
        """Implementação real da API Groq Llama3 - GRATUITA (6000/dia)"""
        try:
            url = "https://api.groq.com/openai/v1/chat/completions"
            
            headers = {
                "Authorization": f"Bearer {self.api_keys['groq']}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": "llama3-8b-8192",
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 2000,
                "stream": False
            }
            
            response = requests.post(url, headers=headers, json=payload)
            response.raise_for_status()
            
            return response.json()['choices'][0]['message']['content']
            
        except Exception as e:
            logger.error(f"Erro Groq: {e}")
            return f"Erro na API Groq: {str(e)}"

    def call_cohere_command(self, messages: List[Dict]) -> str:
        """Implementação real da API Cohere - GRATUITA (1000/mês)"""
        try:
            url = "https://api.cohere.ai/v1/chat"
            
            headers = {
                "Authorization": f"Bearer {self.api_keys['cohere']}",
                "Content-Type": "application/json"
            }
            
            # Converter mensagens para formato Cohere
            conversation_history = []
            user_message = ""
            
            for msg in messages:
                if msg['role'] == 'user':
                    user_message = msg['content']
                elif msg['role'] == 'assistant':
                    conversation_history.append({
                        "role": "CHATBOT",
                        "message": msg['content']
                    })
                elif msg['role'] == 'system':
                    # Cohere usa preamble para instruções do sistema
                    pass
            
            payload = {
                "message": user_message,
                "model": "command",
                "temperature": 0.7,
                "chat_history": conversation_history,
                "max_tokens": 2000
            }
            
            response = requests.post(url, headers=headers, json=payload)
            response.raise_for_status()
            
            return response.json()['text']
            
        except Exception as e:
            logger.error(f"Erro Cohere: {e}")
            return f"Erro na API Cohere: {str(e)}"

    def call_huggingface_api(self, messages: List[Dict]) -> str:
        """Implementação real da API HuggingFace - GRATUITA ILIMITADA"""
        try:
            url = "https://api-inference.huggingface.co/models/microsoft/DialoGPT-large"
            
            headers = {
                "Authorization": f"Bearer {self.api_keys['huggingface']}",
                "Content-Type": "application/json"
            }
            
            # Pegar última mensagem do usuário
            user_message = ""
            for msg in reversed(messages):
                if msg['role'] == 'user':
                    user_message = msg['content']
                    break
            
            payload = {
                "inputs": user_message,
                "parameters": {
                    "max_length": 200,
                    "temperature": 0.7,
                    "do_sample": True
                }
            }
            
            response = requests.post(url, headers=headers, json=payload)
            response.raise_for_status()
            
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                return result[0].get('generated_text', 'Resposta não disponível')
            
            return "Resposta processada pela HuggingFace"
            
        except Exception as e:
            logger.error(f"Erro HuggingFace: {e}")
            return f"Erro na API HuggingFace: {str(e)}"

    def call_together_ai(self, messages: List[Dict]) -> str:
        """Implementação real da API Together AI - $25 CRÉDITOS GRÁTIS"""
        try:
            url = "https://api.together.xyz/v1/chat/completions"
            
            headers = {
                "Authorization": f"Bearer {self.api_keys['together']}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": "meta-llama/Llama-2-7b-chat-hf",
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 2000
            }
            
            response = requests.post(url, headers=headers, json=payload)
            response.raise_for_status()
            
            return response.json()['choices'][0]['message']['content']
            
        except Exception as e:
            logger.error(f"Erro Together AI: {e}")
    def analyze_message_for_tool_needs(self, message: str, agent_specialty: str) -> Dict[str, Any]:
        """Analisa se a mensagem requer execução de ferramentas específicas"""
        # Palavras-chave que indicam necessidade de ferramentas
        tool_triggers = {
            'MARKETING': ['email', 'enviar', 'campanha', 'newsletter', 'sms', 'whatsapp', 'social media', 'publicar', 'analisar concorrencia', 'seo', 'analytics', 'relatório', 'conteúdo', 'imagem', 'vídeo', 'pdf'],
            'DEVELOPMENT': ['código', 'desenvolver', 'programar', 'api', 'banco de dados', 'teste', 'deploy', 'monitorar', 'backup', 'integração', 'workflow', 'automação', 'segurança', 'performance'],
            'SECURITY': ['segurança', 'scan', 'vulnerabilidade', 'backup', 'lgpd', 'compliance', 'criptografia', 'firewall', 'monitoramento', 'auditoria', 'logs', 'incidente'],
            'SUPPORT': ['ticket', 'suporte', 'atendimento', 'email', 'chamado', 'problema', 'erro', 'ajuda', 'documentação', 'tutorial', 'faq', 'relatório', 'agenda'],
            'BUSINESS': ['relatório', 'análise', 'dashboard', 'kpi', 'métricas', 'crm', 'vendas', 'pipeline', 'faturamento', 'pagamento', 'documento', 'contrato', 'proposta', 'agenda'],
            'GENERAL': ['automatizar', 'integrar', 'processar', 'gerar', 'organizar', 'agendar', 'monitorar', 'analisar', 'criar', 'enviar']
        }
        
        message_lower = message.lower()
        needs_tools = False
        potential_tools = []
        
        # Verificar se mensagem contém triggers de ferramentas
        for keyword in tool_triggers.get(agent_specialty, []):
            if keyword in message_lower:
                needs_tools = True
                potential_tools.append(keyword)
        
        # Análise adicional baseada em padrões
        action_verbs = ['criar', 'gerar', 'enviar', 'processar', 'analisar', 'monitorar', 'automatizar', 'integrar', 'executar', 'configurar']
        for verb in action_verbs:
            if verb in message_lower:
                needs_tools = True
                break
        
        return {
            'needs_tools': needs_tools,
            'potential_tools': potential_tools,
            'confidence': len(potential_tools) / max(len(tool_triggers.get(agent_specialty, [])), 1)
        }

    def get_agent_available_tools(self, agent_specialty: str) -> List[Dict]:
        """Retorna ferramentas disponíveis para um agente específico"""
        from jgnext_agent_selector import AgentSpecialty
        
        # Mapeamento de strings para enum
        specialty_mapping = {
            'MARKETING': AgentSpecialty.MARKETING,
            'DEVELOPMENT': AgentSpecialty.DEVELOPMENT,
            'SECURITY': AgentSpecialty.SECURITY,
            'SUPPORT': AgentSpecialty.SUPPORT,
            'BUSINESS': AgentSpecialty.BUSINESS,
            'GENERAL': AgentSpecialty.GENERAL
        }
        
        if agent_specialty not in specialty_mapping:
            return []
            
        specialty_enum = specialty_mapping[agent_specialty]
        tools_info = self.tool_executor.get_available_tools_for_agent(specialty_enum)
        
        # Extrair lista simples de ferramentas
        all_tools = []
        for category_tools in tools_info['tools_by_category'].values():
            all_tools.extend(category_tools)
        
        return all_tools

    def execute_agent_tools(self, agent_specialty: str, user_message: str, tools_analysis: Dict) -> Dict[str, Any]:
        """Executa ferramentas relevantes para o agente baseado na análise da mensagem"""
        try:
            # Buscar ferramentas do agente
            available_tools = self.get_agent_available_tools(agent_specialty)
            
            if not available_tools:
                return {'success': False, 'message': 'Nenhuma ferramenta disponível para este agente'}
            
            # Selecionar ferramenta mais relevante baseada na análise
            selected_tool = None
            max_relevance = 0
            
            for tool in available_tools:
                relevance = 0
                tool_name_lower = tool['name'].lower()
                
                # Verificar correspondência com palavras-chave encontradas
                for keyword in tools_analysis.get('potential_tools', []):
                    if keyword in tool_name_lower or keyword in tool.get('description', '').lower():
                        relevance += 1
                
                if relevance > max_relevance:
                    max_relevance = relevance
                    selected_tool = tool
            
            # Se não encontrou ferramenta específica, usar a de maior prioridade
            if not selected_tool and available_tools:
                selected_tool = max(available_tools, key=lambda t: t.get('priority', 1))
            
            if selected_tool:
                # Executar ferramenta selecionada
                from jgnext_agent_selector import AgentSpecialty
                
                # Mapeamento de strings para enum
                specialty_mapping = {
                    'MARKETING': AgentSpecialty.MARKETING,
                    'DEVELOPMENT': AgentSpecialty.DEVELOPMENT,
                    'SECURITY': AgentSpecialty.SECURITY,
                    'SUPPORT': AgentSpecialty.SUPPORT,
                    'BUSINESS': AgentSpecialty.BUSINESS,
                    'GENERAL': AgentSpecialty.GENERAL
                }
                
                specialty_enum = specialty_mapping.get(agent_specialty, AgentSpecialty.GENERAL)
                
                result = self.tool_executor.execute_tool(
                    specialty_enum,
                    selected_tool['name'], 
                    {} # Parâmetros vazios para simulação
                )
                
                # Atualizar estatísticas
                self.tool_usage_stats['total_executions'] += 1
                if result.get('success'):
                    self.tool_usage_stats['successful_executions'] += 1
                else:
                    self.tool_usage_stats['failed_executions'] += 1
                
                # Estatísticas por agente
                if agent_specialty not in self.tool_usage_stats['tools_by_agent']:
                    self.tool_usage_stats['tools_by_agent'][agent_specialty] = {}
                
                tool_name = selected_tool['name']
                if tool_name not in self.tool_usage_stats['tools_by_agent'][agent_specialty]:
                    self.tool_usage_stats['tools_by_agent'][agent_specialty][tool_name] = 0
                self.tool_usage_stats['tools_by_agent'][agent_specialty][tool_name] += 1
                
                return {
                    'success': True,
                    'tool_used': selected_tool['name'],
                    'tool_result': result,
                    'execution_time': result.get('execution_time', 0)
                }
            
            return {'success': False, 'message': 'Nenhuma ferramenta relevante encontrada'}
            
        except Exception as e:
            logger.error(f"Erro ao executar ferramentas do agente: {e}")
            self.tool_usage_stats['failed_executions'] += 1
            return {'success': False, 'message': f'Erro na execução: {str(e)}'}
    def chat_with_ai(self, user_message: str, conversation_id: str = "default", 
                     provider: str = "auto", enable_tools: bool = True) -> str:
        """
        Função principal de chat com roteamento inteligente automático, seleção de agente especialista
        e execução automática de ferramentas especializadas
        """
        # Inicializar conversa se não existir
        if conversation_id not in self.conversation_memory:
            self.conversation_memory[conversation_id] = []
        
        # SELEÇÃO AUTOMÁTICA DO AGENTE ESPECIALISTA COM PERSONALIDADE EVOLUÍDA
        agent_selection = self.agent_selector.select_agent(user_message)
        selected_agent = agent_selection["selected_agent"]
        agent_specialty = selected_agent["specialty"]
        
        # ANÁLISE PARA USO DE FERRAMENTAS ESPECIALIZADAS
        tools_analysis = None
        tool_execution_result = None
        
        if enable_tools:
            tools_analysis = self.analyze_message_for_tool_needs(user_message, agent_specialty)
            
            if tools_analysis['needs_tools']:
                logger.info(f"🔧 Detectada necessidade de ferramentas para {selected_agent['name']}")
                tool_execution_result = self.execute_agent_tools(agent_specialty, user_message, tools_analysis)
        
        # Gera prompt personalizado baseado na personalidade do agente
        conversation_context = "\n".join([f"{msg['role']}: {msg['content']}" for msg in self.conversation_memory[conversation_id][-3:]])
        
        # Incluir informações de ferramentas no prompt se foram executadas
        tools_context = ""
        if tool_execution_result and tool_execution_result.get('success'):
            tools_context = f"\n\n[FERRAMENTA EXECUTADA: {tool_execution_result['tool_used']} - {tool_execution_result['tool_result'].get('message', 'Executada com sucesso')}]"
        
        personalized_prompt = self.agent_selector.generate_personalized_response_prompt(
            AgentSpecialty(selected_agent["specialty"]), 
            user_message, 
            conversation_context + tools_context
        )
        
        logger.info(f"🎭 Agente selecionado: {selected_agent['name']} com personalidade {', '.join(selected_agent['personality']['traits'])}")
        
        # Adicionar mensagem do usuário
        self.conversation_memory[conversation_id].append({
            "role": "user",
            "content": user_message
        })
        
        # Preparar mensagens para envio (limitando histórico) com contexto do agente personalizado
        messages = self.conversation_memory[conversation_id][-8:]  # Reduzido para dar espaço ao prompt personalizado
        
        # Adicionar prompt de sistema do agente especialista com personalidade
        system_message = {
            "role": "system",
            "content": personalized_prompt
        }
        messages = [system_message] + messages
        
        # ROTEAMENTO INTELIGENTE AUTOMÁTICO
        if provider == "auto":
            agent = self.router.smart_route(user_message, force_free=True)
            provider = agent["provider"]
            complexity = agent["complexity"]
            cost = agent["cost"]
            reason = agent["reason"]
            
            logger.info(f"🎯 Agente: {selected_agent['name']} | Roteamento: {provider} (complexidade: {complexity}, custo: {cost})")
        else:
            # Usar provider específico solicitado
            agent = {"provider": provider, "complexity": "manual", "cost": "manual", "reason": "Seleção manual"}
            complexity = "manual"
            cost = "manual"
            reason = "Seleção manual"
            logger.info(f"🎯 Agente: {selected_agent['name']} | Provider manual: {provider}")
        
        # Mapeamento de providers para funções
        providers_functions = {
            "groq": self.call_groq_llama3,
            "cohere": self.call_cohere_command,
            "together": self.call_together_ai,
            "huggingface": self.call_huggingface_api,
            "openai": self.call_openai_gpt4,
            "anthropic": self.call_anthropic_claude
        }
        
        # Sistema de fallback com tentativas múltiplas
        failed_providers = []
        max_attempts = 3
        
        for attempt in range(max_attempts):
            try:
                if provider in providers_functions:
                    response = providers_functions[provider](messages)
                    
                    if not response.startswith("Erro"):
                        # Sucesso! Criar resposta personalizada com base na personalidade do agente
                        
                        # Seleciona greeting dinâmico baseado nos padrões comportamentais
                        import random
                        greeting_options = selected_agent.get("behavioral_patterns", {}).get("greeting_styles", [selected_agent.get("greeting", "")])
                        if greeting_options and isinstance(greeting_options, list):
                            dynamic_greeting = random.choice(greeting_options)
                        else:
                            dynamic_greeting = selected_agent.get("greeting", "Olá!")
                        
                        # Header personalizado do agente com personalidade
                        personality_traits = selected_agent.get("personality", {}).get("traits", [])
                        personality_text = f" • {', '.join(personality_traits[:3])}" if personality_traits else ""
                        
                        # Informações de ferramentas utilizadas
                        tools_info = ""
                        if tool_execution_result and tool_execution_result.get('success'):
                            tools_info = f"\n🔧 **Ferramenta utilizada:** {tool_execution_result['tool_used']}\n⚡ **Tempo de execução:** {tool_execution_result['execution_time']:.2f}s\n\n"
                        
                        agent_header = f"{selected_agent['avatar']} **{selected_agent['full_name']}**{personality_text}\n{dynamic_greeting}\n\n{tools_info}---\n\n"
                        
                        # Adicionar informações técnicas se roteamento automático
                        if provider != "manual":
                            tech_info = f"*🤖 {provider.upper()} • {complexity.upper()} • {cost}*\n\n"
                            final_response = agent_header + tech_info + response
                        else:
                            final_response = agent_header + response
                        
                        # Triggera sistema de aprendizado do agente
                        interaction_result = {
                            "user_satisfaction": 0.8,  # Assumindo satisfação alta por padrão
                            "complexity_high": complexity in ["expert", "premium"],
                            "response_length": len(response),
                            "provider_used": provider
                        }
                        learning_result = self.agent_selector.trigger_agent_learning(
                            AgentSpecialty(selected_agent["specialty"]), 
                            interaction_result
                        )
                        
                        if learning_result.get("learning_triggered"):
                            logger.info(f"🧠 Aprendizado ativado para {selected_agent['name']}: {learning_result['adaptations_made']}")
                        
                        self.conversation_memory[conversation_id].append({
                            "role": "assistant", 
                            "content": final_response
                        })
                        
                        return final_response
                    else:
                        raise Exception(f"Provider {provider} retornou erro: {response}")
                        
            except Exception as e:
                logger.warning(f"Tentativa {attempt + 1} falhou com {provider}: {e}")
                failed_providers.append(provider)
                
                # Buscar próximo provider via roteador
                if provider == "auto":
                    agent = self.router.smart_route(user_message, force_free=True, failed_providers=failed_providers)
                    provider = agent["provider"]
                    complexity = agent["complexity"]
                    cost = agent["cost"]
                    reason = agent["reason"]
                else:
                    # Se provider manual falhou, usar roteamento automático
                    agent = self.router.smart_route(user_message, force_free=True)
                    provider = agent["provider"]
                    complexity = agent["complexity"]
                    cost = agent["cost"]
                    reason = "Fallback automático"
        
        return f"❌ Desculpe, todos os serviços de IA estão temporariamente indisponíveis. Tentamos: {', '.join(failed_providers)}"

    def get_agent_tools_info(self, agent_specialty: str = None) -> Dict[str, Any]:
        """Retorna informações sobre ferramentas disponíveis por agente"""
        if agent_specialty:
            tools = self.get_agent_available_tools(agent_specialty)
            return {
                'agent': agent_specialty,
                'total_tools': len(tools),
                'tools': [{'name': t['name'], 'category': t['category'], 'priority': t['priority']} for t in tools]
            }
        else:
            # Retornar informações de todos os agentes
            all_agents_info = {}
            for specialty in ['MARKETING', 'DEVELOPMENT', 'SECURITY', 'SUPPORT', 'BUSINESS', 'GENERAL']:
                tools = self.get_agent_available_tools(specialty)
                all_agents_info[specialty] = {
                    'total_tools': len(tools),
                    'categories': list(set([t['category'] for t in tools]))
                }
            return all_agents_info

    def get_tool_usage_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas de uso das ferramentas"""
        success_rate = 0
        if self.tool_usage_stats['total_executions'] > 0:
            success_rate = (self.tool_usage_stats['successful_executions'] / self.tool_usage_stats['total_executions']) * 100
        
        return {
            'total_executions': self.tool_usage_stats['total_executions'],
            'successful_executions': self.tool_usage_stats['successful_executions'],
            'failed_executions': self.tool_usage_stats['failed_executions'],
            'success_rate': f"{success_rate:.1f}%",
            'tools_by_agent': self.tool_usage_stats['tools_by_agent']
        }

    def get_conversation_history(self, conversation_id: str = "default") -> List[Dict]:
        """Retorna histórico da conversa"""
        return self.conversation_memory.get(conversation_id, [])

    def clear_conversation(self, conversation_id: str = "default") -> bool:
        """Limpa histórico da conversa"""
        if conversation_id in self.conversation_memory:
            del self.conversation_memory[conversation_id]
            return True
        return False
    
    def get_router_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas do roteador inteligente"""
        return self.router.get_usage_report()
    
    def get_complexity_analysis(self, message: str) -> Dict[str, Any]:
        """Analisa complexidade de uma mensagem"""
        complexity = self.router.detect_complexity(message)
        agent = self.router.get_optimal_agent(message, force_free=True)
        
        return {
            "message": message,
            "detected_complexity": complexity.value,
            "recommended_provider": agent["provider"],
            "cost": agent["cost"],
            "reason": agent["reason"]
        }

# Exemplo de uso com roteamento inteligente
if __name__ == "__main__":
    chat = JGNEXTAIChat()
    
    print("🤖 JGNEXT AI Chat - Sistema Conversacional com Roteamento Inteligente!")
    print("🎯 O sistema escolhe automaticamente a melhor IA baseado na complexidade")
    print("� Prioriza sempre serviços gratuitos para tarefas básicas")
    print("📊 6 Providers: Groq, Cohere, HuggingFace, Together AI, OpenAI, Anthropic")
    print("-" * 80)
    
    # Exemplos de diferentes complexidades
    test_examples = [
        ("BÁSICO", "Oi, como vai?"),
        ("INTERMEDIÁRIO", "Explique como funciona machine learning em 5 passos"),
        ("AVANÇADO", "Crie uma estratégia completa de marketing digital para startup de fintech"),
        ("EXPERT", "Desenvolva arquitetura de microserviços escalável com observabilidade"),
        ("PREMIUM", "Consultoria estratégica completa para transformação digital")
    ]
    
    print("\n🧪 TESTE DE ROTEAMENTO AUTOMÁTICO:")
    for level, message in test_examples:
        analysis = chat.get_complexity_analysis(message)
        print(f"\n📝 {level}: {message[:60]}...")
        print(f"   🎯 Complexidade detectada: {analysis['detected_complexity'].upper()}")
        print(f"   🤖 IA recomendada: {analysis['recommended_provider'].upper()}")
        print(f"   💰 Custo: {analysis['cost']}")
        print(f"   📋 Razão: {analysis['reason']}")
    
    print("\n" + "=" * 80)
    print("\n💬 CHAT INTERATIVO")
    print("🎯 Comandos disponíveis:")
    print("   • 'sair' - Encerrar chat")
    print("   • 'limpar' - Limpar conversa")
    print("   • 'stats' - Estatísticas de IA")
    print("   • 'tools' - Ferramentas por agente")
    print("   • 'toolstats' - Estatísticas de ferramentas")
    print("   • 'notools' - Desabilitar ferramentas")
    print("   • 'withtools' - Habilitar ferramentas")
    
    enable_tools_global = True  # Controle global de ferramentas
    
    while True:
        user_input = input("\n👤 Você: ")
        
        if user_input.lower() in ['sair', 'quit', 'exit']:
            print("👋 Chat encerrado!")
            break
            
        if user_input.lower() == 'limpar':
            chat.clear_conversation()
            print("🧹 Conversa limpa!")
            continue
            
        if user_input.lower() == 'notools':
            enable_tools_global = False
            print("🔧 Ferramentas desabilitadas!")
            continue
            
        if user_input.lower() == 'withtools':
            enable_tools_global = True
            print("🔧 Ferramentas habilitadas!")
            continue
            
        if user_input.lower() == 'stats':
            stats = chat.get_router_stats()
            print(f"\n📊 ESTATÍSTICAS DE USO:")
            print(f"   Total de requests: {stats['total_requests']}")
            print(f"   Requests gratuitos: {stats['free_requests']} ({stats['free_percentage']}%)")
            print(f"   Economia da sessão: ${stats['money_saved_session']}")
            print(f"   Projeção anual: ${stats['projected_annual_savings']}")
            print(f"   Uso por provider: {stats['providers_usage']}")
            continue
            
        if user_input.lower() == 'tools':
            tools_info = chat.get_agent_tools_info()
            print(f"\n🔧 FERRAMENTAS POR AGENTE:")
            for agent, info in tools_info.items():
                print(f"   {agent}: {info['total_tools']} ferramentas • Categorias: {', '.join(info['categories'])}")
            continue
            
        if user_input.lower() == 'toolstats':
            tool_stats = chat.get_tool_usage_stats()
            print(f"\n📊 ESTATÍSTICAS DE FERRAMENTAS:")
            print(f"   Total de execuções: {tool_stats['total_executions']}")
            print(f"   Execuções bem-sucedidas: {tool_stats['successful_executions']}")
            print(f"   Taxa de sucesso: {tool_stats['success_rate']}")
            if tool_stats['tools_by_agent']:
                print(f"   Uso por agente: {tool_stats['tools_by_agent']}")
            continue
            
        # Chat com roteamento automático e ferramentas integradas
        response = chat.chat_with_ai(user_input, provider="auto", enable_tools=enable_tools_global)
        print(f"\n🤖 IA: {response}")
    
    # Mostrar estatísticas finais
    print("\n" + "=" * 80)
    print("📊 RELATÓRIO FINAL DE ECONOMIA:")
    final_stats = chat.get_router_stats()
    print(f"   ✅ Total de requests processados: {final_stats['total_requests']}")
    print(f"   💚 Requests gratuitos: {final_stats['free_requests']} ({final_stats['free_percentage']}%)")
    print(f"   💰 Dinheiro economizado: ${final_stats['money_saved_session']}")
    print(f"   📈 Projeção anual: ${final_stats['projected_annual_savings']}")
