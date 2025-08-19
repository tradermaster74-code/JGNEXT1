"""
🤖 JGNEXT - Serviço OpenAI
Integração completa com GPT-4, GPT-3.5 e outras APIs da OpenAI
"""

import openai
import json
import asyncio
from typing import Dict, List, Optional, Any
from datetime import datetime
import tiktoken
from config import Config

class OpenAIService:
    def __init__(self):
        """Inicializa o serviço OpenAI"""
        self.client = openai.OpenAI(api_key=Config.OPENAI_API_KEY)
        self.models = {
            'gpt-4': 'gpt-4-1106-preview',
            'gpt-3.5': 'gpt-3.5-turbo',
            'gpt-4-vision': 'gpt-4-vision-preview',
            'embeddings': 'text-embedding-ada-002'
        }
        self.tokenizers = {}
        self._initialize_tokenizers()
    
    def _initialize_tokenizers(self):
        """Inicializa tokenizers para contagem de tokens"""
        try:
            for model_key, model_name in self.models.items():
                if 'gpt' in model_key:
                    self.tokenizers[model_key] = tiktoken.encoding_for_model(model_name)
        except Exception as e:
            print(f"⚠️ Erro ao inicializar tokenizers: {e}")
    
    def count_tokens(self, text: str, model: str = 'gpt-4') -> int:
        """Conta tokens de um texto"""
        try:
            if model in self.tokenizers:
                return len(self.tokenizers[model].encode(text))
            return len(text.split()) * 1.3  # Estimativa
        except:
            return len(text.split()) * 1.3
    
    async def chat_completion(
        self, 
        messages: List[Dict[str, str]], 
        model: str = 'gpt-4',
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        stream: bool = False
    ) -> Dict[str, Any]:
        """Gera completion usando chat models"""
        try:
            model_name = self.models.get(model, self.models['gpt-4'])
            
            response = self.client.chat.completions.create(
                model=model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=stream
            )
            
            if stream:
                return {'stream': response}
            
            result = {
                'content': response.choices[0].message.content,
                'model': model_name,
                'usage': {
                    'prompt_tokens': response.usage.prompt_tokens,
                    'completion_tokens': response.usage.completion_tokens,
                    'total_tokens': response.usage.total_tokens
                },
                'timestamp': datetime.utcnow().isoformat(),
                'success': True
            }
            
            return result
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'timestamp': datetime.utcnow().isoformat()
            }
    
    async def generate_embeddings(self, texts: List[str]) -> Dict[str, Any]:
        """Gera embeddings para textos"""
        try:
            response = self.client.embeddings.create(
                model=self.models['embeddings'],
                input=texts
            )
            
            embeddings = [data.embedding for data in response.data]
            
            return {
                'embeddings': embeddings,
                'model': self.models['embeddings'],
                'usage': response.usage.total_tokens,
                'success': True,
                'timestamp': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'timestamp': datetime.utcnow().isoformat()
            }
    
    async def analyze_image(self, image_url: str, prompt: str) -> Dict[str, Any]:
        """Analisa imagem usando GPT-4 Vision"""
        try:
            response = self.client.chat.completions.create(
                model=self.models['gpt-4-vision'],
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": {"url": image_url}}
                        ]
                    }
                ],
                max_tokens=1000
            )
            
            return {
                'analysis': response.choices[0].message.content,
                'model': self.models['gpt-4-vision'],
                'usage': {
                    'prompt_tokens': response.usage.prompt_tokens,
                    'completion_tokens': response.usage.completion_tokens,
                    'total_tokens': response.usage.total_tokens
                },
                'success': True,
                'timestamp': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'timestamp': datetime.utcnow().isoformat()
            }
    
    async def function_call(
        self, 
        messages: List[Dict[str, str]], 
        functions: List[Dict[str, Any]],
        function_call: str = "auto"
    ) -> Dict[str, Any]:
        """Executa function calling"""
        try:
            response = self.client.chat.completions.create(
                model=self.models['gpt-4'],
                messages=messages,
                functions=functions,
                function_call=function_call
            )
            
            message = response.choices[0].message
            
            result = {
                'content': message.content,
                'function_call': None,
                'usage': {
                    'prompt_tokens': response.usage.prompt_tokens,
                    'completion_tokens': response.usage.completion_tokens,
                    'total_tokens': response.usage.total_tokens
                },
                'success': True,
                'timestamp': datetime.utcnow().isoformat()
            }
            
            if hasattr(message, 'function_call') and message.function_call:
                result['function_call'] = {
                    'name': message.function_call.name,
                    'arguments': json.loads(message.function_call.arguments)
                }
            
            return result
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'timestamp': datetime.utcnow().isoformat()
            }
    
    def create_agent_prompt(self, agent_name: str, user_message: str) -> List[Dict[str, str]]:
        """Cria prompt especializado para cada agente"""
        
        agent_prompts = {
            'gabriel': {
                'system': """Você é Gabriel Silva, especialista em integração de sistemas da JGNEXT. 
                Sua expertise inclui APIs, webhooks, automações e conectores entre plataformas.
                Seja técnico, preciso e ofereça soluções práticas de integração.""",
                'personality': "técnico, direto e solucionador"
            },
            'humberto': {
                'system': """Você é Humberto Silva, especialista financeiro da JGNEXT.
                Sua expertise inclui análise financeira, fluxo de caixa, investimentos e otimização de custos.
                Seja analítico, cauteloso e focado em resultados financeiros.""",
                'personality': "analítico, cauteloso e focado em ROI"
            },
            'luna': {
                'system': """Você é Luna Salles, planejadora estratégica da JGNEXT.
                Sua expertise inclui planejamento de projetos, gestão de cronogramas e otimização de processos.
                Seja organizada, visionária e focada em eficiência.""",
                'personality': "organizada, visionária e eficiente"
            },
            'iris': {
                'system': """Você é Iris Mendel, especialista em marketing da JGNEXT.
                Sua expertise inclui estratégias de marketing digital, branding e growth hacking.
                Seja criativa, persuasiva e focada em resultados de marketing.""",
                'personality': "criativa, persuasiva e orientada a resultados"
            },
            'diego': {
                'system': """Você é Diego Martins, executor de projetos da JGNEXT.
                Sua expertise inclui implementação, desenvolvimento e entrega de soluções.
                Seja prático, ágil e focado na execução eficiente.""",
                'personality': "prático, ágil e executor"
            },
            'valen': {
                'system': """Você é Valen Torres, especialista em segurança da JGNEXT.
                Sua expertise inclui cybersecurity, compliance e proteção de dados.
                Seja vigilante, minucioso e focado em proteção e segurança.""",
                'personality': "vigilante, minucioso e protetor"
            }
        }
        
        agent_config = agent_prompts.get(agent_name.lower(), agent_prompts['gabriel'])
        
        return [
            {"role": "system", "content": agent_config['system']},
            {"role": "user", "content": user_message}
        ]
    
    async def agent_response(self, agent_name: str, user_message: str) -> Dict[str, Any]:
        """Gera resposta especializada de um agente"""
        try:
            messages = self.create_agent_prompt(agent_name, user_message)
            
            response = await self.chat_completion(
                messages=messages,
                model='gpt-4',
                temperature=0.8,
                max_tokens=500
            )
            
            if response['success']:
                response['agent_name'] = agent_name
                response['specialized'] = True
            
            return response
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'agent_name': agent_name,
                'timestamp': datetime.utcnow().isoformat()
            }
    
    def get_usage_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas de uso da API"""
        # Esta é uma implementação básica
        # Em produção, você manteria essas estatísticas em banco de dados
        return {
            'total_requests': 0,
            'total_tokens': 0,
            'total_cost': 0.0,
            'requests_today': 0,
            'tokens_today': 0,
            'cost_today': 0.0
        }
    
    def estimate_cost(self, prompt_tokens: int, completion_tokens: int, model: str = 'gpt-4') -> float:
        """Estima custo da requisição"""
        # Preços aproximados por 1K tokens (atualizar conforme necessário)
        pricing = {
            'gpt-4': {'input': 0.03, 'output': 0.06},
            'gpt-3.5': {'input': 0.001, 'output': 0.002},
            'gpt-4-vision': {'input': 0.03, 'output': 0.06},
            'embeddings': {'input': 0.0001, 'output': 0.0001}
        }
        
        model_pricing = pricing.get(model, pricing['gpt-4'])
        
        input_cost = (prompt_tokens / 1000) * model_pricing['input']
        output_cost = (completion_tokens / 1000) * model_pricing['output']
        
        return input_cost + output_cost

# Instância global
openai_service = OpenAIService()
