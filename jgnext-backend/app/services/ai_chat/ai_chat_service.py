"""
AI Chat Service
Migrated from jgnext_ai_chat_completo.py
"""
import requests
import json
import logging
from typing import List, Dict, Any, Optional
import openai
from anthropic import Anthropic

from app.services.agent.agent_selector import JGNEXTAgentSelector, AgentSpecialty
from app.services.ai_chat.ai_router import JGNEXTAIRouter, TaskComplexity
from app.services.tools.tool_executor import JGNEXTToolExecutor

# Configuração de logging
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
        except FileNotFoundError:
            logger.error("Arquivo de chaves não encontrado. Usando valores padrão (vazios)")
            return {
                'openai': '',
                'anthropic': '',
                'groq': '',
                'cohere': '',
                'huggingface': '',
                'together': ''
            }
        except json.JSONDecodeError:
            logger.error("Erro ao decodificar o arquivo de chaves. Usando valores padrão (vazios)")
            return {
                'openai': '',
                'anthropic': '',
                'groq': '',
                'cohere': '',
                'huggingface': '',
                'together': ''
            }
    
    def create_conversation(self, user_id: str):
        """Cria uma nova conversa para o usuário"""
        if user_id not in self.conversation_memory:
            self.conversation_memory[user_id] = {
                'messages': [],
                'current_agent': AgentSpecialty.GENERAL,
                'current_complexity': TaskComplexity.SIMPLE,
                'last_response': '',
                'tools_used': []
            }
            return True
        return False
    
    def add_message(self, user_id: str, message: str, is_user: bool = True):
        """Adiciona uma mensagem ao histórico da conversa"""
        if user_id not in self.conversation_memory:
            self.create_conversation(user_id)
            
        self.conversation_memory[user_id]['messages'].append({
            'role': 'user' if is_user else 'assistant',
            'content': message
        })
        
        # Limitar tamanho do histórico para evitar tokens excessivos
        if len(self.conversation_memory[user_id]['messages']) > 20:
            # Mantém apenas as últimas 20 mensagens
            self.conversation_memory[user_id]['messages'] = self.conversation_memory[user_id]['messages'][-20:]
    
    def get_conversation_history(self, user_id: str) -> List[Dict[str, Any]]:
        """Retorna o histórico da conversa"""
        if user_id not in self.conversation_memory:
            self.create_conversation(user_id)
            
        return self.conversation_memory[user_id]['messages']
        
    def process_message(self, user_id: str, message: str) -> Dict[str, Any]:
        """
        Processa uma mensagem do usuário e retorna a resposta
        Implementa o fluxo completo:
        1. Detecta a especialidade necessária
        2. Avalia a complexidade da tarefa
        3. Seleciona o modelo apropriado
        4. Processa a resposta com o agente especialista
        5. Executa ferramentas se necessário
        """
        # Implementar o fluxo completo aqui
        # Esta função deve ser completada com base no arquivo original jgnext_ai_chat_completo.py
        
        # Exemplo simplificado:
        if user_id not in self.conversation_memory:
            self.create_conversation(user_id)
            
        # Adiciona a mensagem do usuário ao histórico
        self.add_message(user_id, message, is_user=True)
        
        # Detecta a especialidade necessária
        specialty = self.agent_selector.detect_specialty(message)
        
        # Avalia a complexidade da tarefa
        complexity = self.router.assess_task_complexity(message)
        
        # Atualiza o estado da conversa
        self.conversation_memory[user_id]['current_agent'] = specialty
        self.conversation_memory[user_id]['current_complexity'] = complexity
        
        # Gera a resposta
        response = self.generate_response(user_id, message, specialty, complexity)
        
        # Adiciona a resposta ao histórico
        self.add_message(user_id, response, is_user=False)
        
        # Atualiza a última resposta
        self.conversation_memory[user_id]['last_response'] = response
        
        # Retorna o resultado
        return {
            'response': response,
            'agent': self.agent_selector.get_agent_name(specialty),
            'specialty': specialty.value,
            'complexity': complexity.value
        }
        
    def generate_response(self, user_id: str, message: str, 
                         specialty: AgentSpecialty, 
                         complexity: TaskComplexity) -> str:
        """
        Gera uma resposta com base na especialidade e complexidade
        """
        # Implementar a geração de resposta com base no código original
        # Esta função deve ser completada para incluir a lógica do arquivo jgnext_ai_chat_completo.py
        
        # Placeholder simplificado:
        agent_info = self.agent_selector.get_agent_info(specialty)
        agent_name = agent_info["name"]
        
        # Aqui viria a chamada real à API de IA selecionada com base na complexidade
        
        return f"{agent_name}: Desculpe, esta é uma implementação simplificada. A implementação completa deve ser migrada do arquivo original."
