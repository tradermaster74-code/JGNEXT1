"""
🤖 JGNEXT - Serviço Claude (Anthropic)
Integração completa com Claude-3 e outras APIs da Anthropic
"""

import anthropic
import json
import asyncio
from typing import Dict, List, Optional, Any
from datetime import datetime
from config import Config

class ClaudeService:
    def __init__(self):
        """Inicializa o serviço Claude"""
        self.client = anthropic.Anthropic(api_key=Config.CLAUDE_API_KEY)
        self.models = {
            'claude-3-opus': 'claude-3-opus-20240229',
            'claude-3-sonnet': 'claude-3-sonnet-20240229',
            'claude-3-haiku': 'claude-3-haiku-20240307',
            'claude-2': 'claude-2.1'
        }
        self.max_tokens_default = 4096
    
    def count_tokens(self, text: str) -> int:
        """Estima contagem de tokens para Claude"""
        # Claude usa aproximadamente 4 caracteres por token
        return len(text) // 4
    
    async def chat_completion(
        self, 
        messages: List[Dict[str, str]], 
        model: str = 'claude-3-sonnet',
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """Gera completion usando Claude"""
        try:
            model_name = self.models.get(model, self.models['claude-3-sonnet'])
            
            # Preparar mensagens no formato do Claude
            claude_messages = []
            system_message = system_prompt
            
            for msg in messages:
                if msg['role'] == 'system' and not system_message:
                    system_message = msg['content']
                elif msg['role'] in ['user', 'assistant']:
                    claude_messages.append({
                        'role': msg['role'],
                        'content': msg['content']
                    })
            
            # Configurar parâmetros
            kwargs = {
                'model': model_name,
                'messages': claude_messages,
                'max_tokens': max_tokens or self.max_tokens_default,
                'temperature': temperature
            }
            
            if system_message:
                kwargs['system'] = system_message
            
            response = self.client.messages.create(**kwargs)
            
            result = {
                'content': response.content[0].text,
                'model': model_name,
                'usage': {
                    'input_tokens': response.usage.input_tokens,
                    'output_tokens': response.usage.output_tokens,
                    'total_tokens': response.usage.input_tokens + response.usage.output_tokens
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
    
    async def analyze_document(self, document_content: str, analysis_prompt: str) -> Dict[str, Any]:
        """Analisa documento usando Claude"""
        try:
            messages = [
                {
                    'role': 'user',
                    'content': f"{analysis_prompt}\n\nDocumento:\n{document_content}"
                }
            ]
            
            response = await self.chat_completion(
                messages=messages,
                model='claude-3-opus',  # Melhor modelo para análise
                max_tokens=4096
            )
            
            return response
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'timestamp': datetime.utcnow().isoformat()
            }
    
    async def code_review(self, code: str, language: str = 'python') -> Dict[str, Any]:
        """Análise de código usando Claude"""
        try:
            system_prompt = f"""Você é um especialista em revisão de código {language}. 
            Analise o código fornecido e identifique:
            - Possíveis bugs ou problemas
            - Oportunidades de otimização
            - Questões de segurança
            - Melhorias de legibilidade
            - Aderência a boas práticas
            
            Seja específico e construtivo em suas sugestões."""
            
            messages = [
                {
                    'role': 'user',
                    'content': f"Por favor, revise este código {language}:\n\n```{language}\n{code}\n```"
                }
            ]
            
            response = await self.chat_completion(
                messages=messages,
                model='claude-3-opus',
                system_prompt=system_prompt,
                max_tokens=4096
            )
            
            return response
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'timestamp': datetime.utcnow().isoformat()
            }
    
    def create_agent_prompt(self, agent_name: str, user_message: str) -> tuple:
        """Cria prompt especializado para cada agente Claude"""
        
        agent_prompts = {
            'gabriel': {
                'system': """Você é Gabriel Silva, especialista em integração de sistemas da JGNEXT. 
                Você tem profundo conhecimento em APIs REST, GraphQL, webhooks, message brokers, 
                microserviços e arquiteturas distribuídas. Sua abordagem é técnica e precisa, 
                sempre oferecendo soluções robustas e escaláveis para integração entre sistemas.""",
                'personality': "técnico, preciso e orientado a soluções"
            },
            'humberto': {
                'system': """Você é Humberto Silva, especialista financeiro da JGNEXT.
                Você tem expertise em análise financeira avançada, modelagem de fluxo de caixa,
                avaliação de investimentos, gestão de riscos e otimização de custos operacionais.
                Sua abordagem é analítica e baseada em dados, sempre focando no ROI e sustentabilidade.""",
                'personality': "analítico, baseado em dados e focado em ROI"
            },
            'luna': {
                'system': """Você é Luna Salles, planejadora estratégica da JGNEXT.
                Você é especialista em metodologias ágeis, gestão de projetos, design thinking,
                otimização de processos e transformação digital. Sua visão é holística e estratégica,
                sempre buscando eficiência e inovação nos processos organizacionais.""",
                'personality': "estratégica, visionária e orientada a processos"
            },
            'iris': {
                'system': """Você é Iris Mendel, especialista em marketing da JGNEXT.
                Você domina marketing digital avançado, growth hacking, análise de dados de marketing,
                automação de marketing, branding e estratégias de conversão. Sua abordagem é criativa
                mas baseada em métricas, sempre focando em crescimento sustentável e engajamento.""",
                'personality': "criativa, orientada a dados e focada em crescimento"
            },
            'diego': {
                'system': """Você é Diego Martins, executor de projetos da JGNEXT.
                Você é especialista em desenvolvimento de software, DevOps, CI/CD, arquitetura de sistemas,
                implementação de soluções e entrega contínua. Sua abordagem é prática e orientada a resultados,
                sempre priorizando a entrega eficiente e de qualidade.""",
                'personality': "prático, ágil e orientado a entrega"
            },
            'valen': {
                'system': """Você é Valen Torres, especialista em segurança da JGNEXT.
                Você tem expertise em cybersecurity, compliance (GDPR, LGPD), auditoria de segurança,
                gestão de riscos de TI, proteção de dados e incident response. Sua abordagem é meticulosa
                e preventiva, sempre priorizando a proteção e conformidade.""",
                'personality': "meticuloso, preventivo e focado em proteção"
            }
        }
        
        agent_config = agent_prompts.get(agent_name.lower(), agent_prompts['gabriel'])
        
        messages = [{"role": "user", "content": user_message}]
        system_prompt = agent_config['system']
        
        return messages, system_prompt
    
    async def agent_response(self, agent_name: str, user_message: str) -> Dict[str, Any]:
        """Gera resposta especializada de um agente usando Claude"""
        try:
            messages, system_prompt = self.create_agent_prompt(agent_name, user_message)
            
            response = await self.chat_completion(
                messages=messages,
                model='claude-3-sonnet',
                temperature=0.8,
                max_tokens=1000,
                system_prompt=system_prompt
            )
            
            if response['success']:
                response['agent_name'] = agent_name
                response['specialized'] = True
                response['provider'] = 'claude'
            
            return response
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'agent_name': agent_name,
                'provider': 'claude',
                'timestamp': datetime.utcnow().isoformat()
            }
    
    async def creative_writing(self, prompt: str, style: str = 'professional') -> Dict[str, Any]:
        """Geração de conteúdo criativo"""
        try:
            system_prompt = f"""Você é um escritor criativo especializado em estilo {style}.
            Crie conteúdo original, envolvente e bem estruturado baseado no prompt fornecido."""
            
            messages = [{"role": "user", "content": prompt}]
            
            response = await self.chat_completion(
                messages=messages,
                model='claude-3-opus',  # Melhor para criatividade
                system_prompt=system_prompt,
                temperature=0.9,
                max_tokens=4096
            )
            
            return response
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'timestamp': datetime.utcnow().isoformat()
            }
    
    async def summarize_content(self, content: str, summary_length: str = 'medium') -> Dict[str, Any]:
        """Resumo de conteúdo"""
        try:
            length_instructions = {
                'short': 'em 2-3 frases',
                'medium': 'em 1-2 parágrafos',
                'long': 'em 3-4 parágrafos detalhados'
            }
            
            instruction = length_instructions.get(summary_length, length_instructions['medium'])
            
            system_prompt = f"""Você é um especialista em resumos. Crie um resumo claro e 
            informativo do conteúdo fornecido {instruction}. Mantenha os pontos principais 
            e informações essenciais."""
            
            messages = [
                {
                    'role': 'user',
                    'content': f"Por favor, resuma este conteúdo:\n\n{content}"
                }
            ]
            
            response = await self.chat_completion(
                messages=messages,
                model='claude-3-sonnet',
                system_prompt=system_prompt,
                max_tokens=1000
            )
            
            return response
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'timestamp': datetime.utcnow().isoformat()
            }
    
    def get_usage_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas de uso da API Claude"""
        return {
            'total_requests': 0,
            'total_tokens': 0,
            'total_cost': 0.0,
            'requests_today': 0,
            'tokens_today': 0,
            'cost_today': 0.0
        }
    
    def estimate_cost(self, input_tokens: int, output_tokens: int, model: str = 'claude-3-sonnet') -> float:
        """Estima custo da requisição Claude"""
        # Preços aproximados por 1M tokens (atualizar conforme necessário)
        pricing = {
            'claude-3-opus': {'input': 15.00, 'output': 75.00},
            'claude-3-sonnet': {'input': 3.00, 'output': 15.00},
            'claude-3-haiku': {'input': 0.25, 'output': 1.25},
            'claude-2': {'input': 8.00, 'output': 24.00}
        }
        
        model_pricing = pricing.get(model, pricing['claude-3-sonnet'])
        
        input_cost = (input_tokens / 1_000_000) * model_pricing['input']
        output_cost = (output_tokens / 1_000_000) * model_pricing['output']
        
        return input_cost + output_cost

# Instância global
claude_service = ClaudeService()
