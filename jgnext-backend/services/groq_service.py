"""
⚡ JGNEXT - Serviço Groq
Integração com Groq para processamento ultra-rápido de IA
"""

import requests
import json
import asyncio
from typing import Dict, List, Optional, Any
from datetime import datetime
import os

class GroqService:
    def __init__(self):
        """Inicializa o serviço Groq"""
        self.api_key = os.getenv('GROQ_API_KEY', '')
        self.base_url = "https://api.groq.com/openai/v1"
        self.models = {
            'mixtral': 'mixtral-8x7b-32768',
            'llama2-70b': 'llama2-70b-4096',
            'gemma-7b': 'gemma-7b-it'
        }
        self.headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
    
    def count_tokens(self, text: str) -> int:
        """Estimativa de tokens"""
        return len(text.split()) * 1.3
    
    async def chat_completion(
        self, 
        messages: List[Dict[str, str]], 
        model: str = 'mixtral',
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        stream: bool = False
    ) -> Dict[str, Any]:
        """Gera completion usando Groq (ultra-rápido)"""
        try:
            model_name = self.models.get(model, self.models['mixtral'])
            
            payload = {
                'model': model_name,
                'messages': messages,
                'temperature': temperature,
                'stream': stream
            }
            
            if max_tokens:
                payload['max_tokens'] = max_tokens
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json=payload,
                timeout=30
            )
            
            response.raise_for_status()
            data = response.json()
            
            if stream:
                return {'stream': data}
            
            result = {
                'content': data['choices'][0]['message']['content'],
                'model': model_name,
                'usage': data.get('usage', {}),
                'timestamp': datetime.utcnow().isoformat(),
                'success': True,
                'provider': 'groq',
                'speed': 'ultra-fast'
            }
            
            return result
            
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': f'Request error: {str(e)}',
                'provider': 'groq',
                'timestamp': datetime.utcnow().isoformat()
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'provider': 'groq',
                'timestamp': datetime.utcnow().isoformat()
            }
    
    def create_agent_prompt(self, agent_name: str, user_message: str) -> List[Dict[str, str]]:
        """Cria prompt especializado para cada agente usando Groq"""
        
        agent_prompts = {
            'gabriel': {
                'system': """Você é Gabriel Silva, especialista em integração de sistemas da JGNEXT.
                Expertise: APIs, webhooks, microserviços, message brokers, arquiteturas distribuídas.
                Estilo: Técnico, direto, soluções práticas e escaláveis.""",
                'focus': "integração e arquitetura de sistemas"
            },
            'humberto': {
                'system': """Você é Humberto Silva, especialista financeiro da JGNEXT.
                Expertise: Análise financeira, fluxo de caixa, investimentos, gestão de riscos.
                Estilo: Analítico, baseado em dados, focado em ROI.""",
                'focus': "análise financeira e gestão de riscos"
            },
            'luna': {
                'system': """Você é Luna Salles, planejadora estratégica da JGNEXT.
                Expertise: Metodologias ágeis, gestão de projetos, design thinking, transformação digital.
                Estilo: Estratégica, visionária, orientada a processos.""",
                'focus': "planejamento estratégico e otimização de processos"
            },
            'iris': {
                'system': """Você é Iris Mendel, especialista em marketing da JGNEXT.
                Expertise: Marketing digital, growth hacking, automação, branding, conversão.
                Estilo: Criativa, orientada a dados, focada em crescimento.""",
                'focus': "marketing digital e growth"
            },
            'diego': {
                'system': """Você é Diego Martins, executor de projetos da JGNEXT.
                Expertise: Desenvolvimento, DevOps, CI/CD, implementação, entrega contínua.
                Estilo: Prático, ágil, orientado a resultados.""",
                'focus': "desenvolvimento e implementação"
            },
            'valen': {
                'system': """Você é Valen Torres, especialista em segurança da JGNEXT.
                Expertise: Cybersecurity, compliance, auditoria, proteção de dados, incident response.
                Estilo: Meticuloso, preventivo, focado em proteção.""",
                'focus': "segurança e compliance"
            }
        }
        
        agent_config = agent_prompts.get(agent_name.lower(), agent_prompts['gabriel'])
        
        return [
            {"role": "system", "content": agent_config['system']},
            {"role": "user", "content": user_message}
        ]
    
    async def agent_response(self, agent_name: str, user_message: str) -> Dict[str, Any]:
        """Gera resposta ultra-rápida de um agente usando Groq"""
        try:
            messages = self.create_agent_prompt(agent_name, user_message)
            
            response = await self.chat_completion(
                messages=messages,
                model='mixtral',  # Melhor modelo do Groq
                temperature=0.8,
                max_tokens=800
            )
            
            if response['success']:
                response['agent_name'] = agent_name
                response['specialized'] = True
                response['provider'] = 'groq'
                response['speed'] = 'ultra-fast'
            
            return response
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'agent_name': agent_name,
                'provider': 'groq',
                'timestamp': datetime.utcnow().isoformat()
            }
    
    async def quick_analysis(self, content: str, analysis_type: str = 'general') -> Dict[str, Any]:
        """Análise rápida de conteúdo"""
        try:
            analysis_prompts = {
                'sentiment': 'Analise o sentimento deste conteúdo (positivo, negativo, neutro):',
                'summary': 'Resuma este conteúdo em 3 pontos principais:',
                'keywords': 'Extraia as 10 palavras-chave mais importantes deste conteúdo:',
                'general': 'Analise este conteúdo e forneça insights principais:'
            }
            
            prompt = analysis_prompts.get(analysis_type, analysis_prompts['general'])
            
            messages = [
                {"role": "user", "content": f"{prompt}\n\n{content}"}
            ]
            
            response = await self.chat_completion(
                messages=messages,
                model='mixtral',
                temperature=0.3,
                max_tokens=400
            )
            
            if response['success']:
                response['analysis_type'] = analysis_type
            
            return response
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'analysis_type': analysis_type,
                'timestamp': datetime.utcnow().isoformat()
            }
    
    async def code_assistance(self, code: str, language: str, task: str = 'explain') -> Dict[str, Any]:
        """Assistência rápida para código"""
        try:
            task_prompts = {
                'explain': f'Explique este código {language} de forma clara e concisa:',
                'optimize': f'Sugira otimizações para este código {language}:',
                'debug': f'Identifique possíveis bugs neste código {language}:',
                'refactor': f'Sugira melhorias de estrutura para este código {language}:'
            }
            
            prompt = task_prompts.get(task, task_prompts['explain'])
            
            messages = [
                {"role": "user", "content": f"{prompt}\n\n```{language}\n{code}\n```"}
            ]
            
            response = await self.chat_completion(
                messages=messages,
                model='mixtral',
                temperature=0.3,
                max_tokens=600
            )
            
            if response['success']:
                response['task'] = task
                response['language'] = language
            
            return response
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'task': task,
                'language': language,
                'timestamp': datetime.utcnow().isoformat()
            }
    
    async def business_insights(self, data: str, metric_type: str = 'general') -> Dict[str, Any]:
        """Insights de negócio ultra-rápidos"""
        try:
            insight_prompts = {
                'financial': 'Analise estes dados financeiros e forneça insights acionáveis:',
                'marketing': 'Analise estes dados de marketing e sugira otimizações:',
                'operational': 'Analise estes dados operacionais e identifique melhorias:',
                'general': 'Analise estes dados de negócio e forneça insights estratégicos:'
            }
            
            prompt = insight_prompts.get(metric_type, insight_prompts['general'])
            
            messages = [
                {"role": "user", "content": f"{prompt}\n\n{data}"}
            ]
            
            response = await self.chat_completion(
                messages=messages,
                model='mixtral',
                temperature=0.4,
                max_tokens=500
            )
            
            if response['success']:
                response['metric_type'] = metric_type
                response['insights'] = True
            
            return response
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'metric_type': metric_type,
                'timestamp': datetime.utcnow().isoformat()
            }
    
    def get_usage_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas de uso da API Groq"""
        return {
            'total_requests': 0,
            'total_tokens': 0,
            'average_speed': 'ultra-fast',
            'requests_today': 0,
            'tokens_today': 0,
            'provider': 'groq'
        }
    
    def estimate_cost(self, input_tokens: int, output_tokens: int, model: str = 'mixtral') -> float:
        """Estima custo da requisição Groq (geralmente muito baixo)"""
        # Groq tem preços muito competitivos
        pricing = {
            'mixtral': {'input': 0.0002, 'output': 0.0002},
            'llama2-70b': {'input': 0.0001, 'output': 0.0001},
            'gemma-7b': {'input': 0.00005, 'output': 0.00005}
        }
        
        model_pricing = pricing.get(model, pricing['mixtral'])
        
        input_cost = (input_tokens / 1000) * model_pricing['input']
        output_cost = (output_tokens / 1000) * model_pricing['output']
        
        return input_cost + output_cost

# Instância global
groq_service = GroqService()
