"""
🤖 SISTEMA DE IA HÍBRIDO - JGNEXT
================================

Configuração de múltiplas IAs para maximizar lucro:
- IAs gratuitas para tarefas simples
- IAs pagas para tarefas complexas
- Balanceamento automático de carga
"""

import requests
import json
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
import os

class JGNEXTAIManager:
    """Gerenciador de múltiplas IAs com otimização de custos"""
    
    def __init__(self):
        # IAs Gratuitas
        self.free_ais = {
            # Hugging Face (Gratuito com limitações)
            'huggingface': {
                'name': 'Hugging Face',
                'api_key': 'FREE',  # Sem chave necessária para modelos públicos
                'base_url': 'https://api-inference.huggingface.co/models',
                'cost': 0.0,
                'rate_limit': 1000,  # requests/day
                'models': {
                    'text-generation': 'microsoft/DialoGPT-medium',
                    'text-classification': 'cardiffnlp/twitter-roberta-base-sentiment-latest',
                    'translation': 'Helsinki-NLP/opus-mt-pt-en',
                    'summarization': 'facebook/bart-large-cnn',
                    'question-answering': 'deepset/roberta-base-squad2'
                },
                'suitable_for': ['análise de sentimento', 'tradução', 'resumos', 'Q&A simples'],
                'status': 'active'
            },
            
            # Google Colab (Gratuito)
            'colab': {
                'name': 'Google Colab',
                'api_key': 'FREE',
                'base_url': 'local',
                'cost': 0.0,
                'rate_limit': 999999,
                'models': {
                    'local-llm': 'Llama-2-7B-Chat',
                    'text-generation': 'GPT-J-6B',
                    'code-generation': 'CodeT5-base'
                },
                'suitable_for': ['processamento local', 'desenvolvimento', 'testes'],
                'status': 'active'
            },
            
            # Ollama (Local - Gratuito)
            'ollama': {
                'name': 'Ollama Local',
                'api_key': 'FREE',
                'base_url': 'http://localhost:11434',
                'cost': 0.0,
                'rate_limit': 999999,
                'models': {
                    'llama2': 'llama2:7b',
                    'codellama': 'codellama:7b',
                    'mistral': 'mistral:7b',
                    'phi': 'phi:latest'
                },
                'suitable_for': ['desenvolvimento local', 'prototipagem', 'tarefas offline'],
                'status': 'active'
            },
            
            # Groq (Muito rápido e barato)
            'groq': {
                'name': 'Groq',
                'api_key': 'FREE_TIER',  # Oferece tier gratuito generoso
                'base_url': 'https://api.groq.com/openai/v1',
                'cost': 0.0,  # Tier gratuito
                'rate_limit': 6000,  # requests/day no tier gratuito
                'models': {
                    'llama2-70b': 'llama2-70b-4096',
                    'mixtral': 'mixtral-8x7b-32768',
                    'gemma': 'gemma-7b-it'
                },
                'suitable_for': ['respostas rápidas', 'análise de texto', 'conversação'],
                'status': 'active'
            },
            
            # Together AI (Créditos gratuitos)
            'together': {
                'name': 'Together AI',
                'api_key': 'FREE_CREDITS',
                'base_url': 'https://api.together.xyz/inference',
                'cost': 0.0,  # $25 de créditos gratuitos
                'rate_limit': 1000,
                'models': {
                    'llama2-chat': 'togethercomputer/llama-2-7b-chat',
                    'mistral': 'mistralai/Mistral-7B-Instruct-v0.1',
                    'code-llama': 'togethercomputer/CodeLlama-7b-Instruct'
                },
                'suitable_for': ['desenvolvimento', 'análise de código', 'documentação'],
                'status': 'active'
            }
        }
        
        # IAs Pagas (para tarefas complexas)
        self.paid_ais = {
            'openai': {
                'name': 'OpenAI GPT-4',
                'cost_per_token': 0.00003,  # $0.03/1K tokens
                'suitable_for': ['tarefas complexas', 'análise avançada', 'código crítico'],
                'priority': 1
            },
            'claude': {
                'name': 'Anthropic Claude',
                'cost_per_token': 0.000015,  # $0.015/1K tokens
                'suitable_for': ['análise de documentos', 'raciocínio complexo', 'código'],
                'priority': 2
            }
        }
        
        # Métricas de uso
        self.usage_stats = {
            'total_requests': 0,
            'free_requests': 0,
            'paid_requests': 0,
            'cost_saved': 0.0,
            'total_cost': 0.0
        }
    
    def classify_task_complexity(self, task: str, context: str = "") -> str:
        """
        Classifica a complexidade da tarefa para escolher a IA apropriada
        
        Returns:
            'simple': Para IAs gratuitas
            'medium': Para IAs baratas 
            'complex': Para IAs pagas premium
        """
        
        task_lower = task.lower()
        context_lower = context.lower()
        
        # Tarefas simples (IA gratuita)
        simple_keywords = [
            'traduzir', 'tradução', 'translate',
            'sentimento', 'sentiment', 'análise de sentimento',
            'resumir', 'resumo', 'summarize', 'summary',
            'categorizar', 'classificar', 'classify',
            'resposta simples', 'pergunta básica',
            'correção ortográfica', 'spelling',
            'formatação', 'format',
            'lista', 'listar', 'list'
        ]
        
        # Tarefas complexas (IA paga)
        complex_keywords = [
            'código complexo', 'arquitetura', 'design pattern',
            'análise profunda', 'deep analysis',
            'estratégia', 'strategy', 'planejamento',
            'debugging avançado', 'otimização',
            'integração complexa', 'sistema completo',
            'documentação técnica avançada',
            'tomada de decisão', 'decision making',
            'análise financeira', 'business intelligence'
        ]
        
        # Verificar palavras-chave
        if any(keyword in task_lower or keyword in context_lower for keyword in simple_keywords):
            return 'simple'
        elif any(keyword in task_lower or keyword in context_lower for keyword in complex_keywords):
            return 'complex'
        
        # Verificar tamanho do contexto
        total_text = len(task + context)
        if total_text < 500:
            return 'simple'
        elif total_text > 2000:
            return 'complex'
        
        return 'medium'
    
    def get_best_ai_for_task(self, task: str, context: str = "") -> Dict[str, Any]:
        """Escolhe a melhor IA baseada na complexidade e disponibilidade"""
        
        complexity = self.classify_task_complexity(task, context)
        
        if complexity == 'simple':
            # Tentar IAs gratuitas primeiro
            for ai_name, ai_info in self.free_ais.items():
                if ai_info['status'] == 'active' and self._check_rate_limit(ai_name):
                    return {
                        'provider': ai_name,
                        'info': ai_info,
                        'type': 'free',
                        'estimated_cost': 0.0
                    }
        
        elif complexity == 'medium':
            # Usar IA mais barata disponível
            # Primeiro tentar Groq (rápido e barato)
            if self.free_ais['groq']['status'] == 'active':
                return {
                    'provider': 'groq',
                    'info': self.free_ais['groq'],
                    'type': 'free',
                    'estimated_cost': 0.0
                }
            
            # Depois Claude (mais barato que GPT-4)
            return {
                'provider': 'claude',
                'info': self.paid_ais['claude'],
                'type': 'paid',
                'estimated_cost': self._estimate_cost(task + context, 'claude')
            }
        
        else:  # complex
            # Usar OpenAI GPT-4 para tarefas complexas
            return {
                'provider': 'openai',
                'info': self.paid_ais['openai'],
                'type': 'paid',
                'estimated_cost': self._estimate_cost(task + context, 'openai')
            }
    
    def _check_rate_limit(self, ai_name: str) -> bool:
        """Verifica se ainda há quota disponível"""
        # Implementar lógica de rate limiting
        return True  # Simplificado por enquanto
    
    def _estimate_cost(self, text: str, provider: str) -> float:
        """Estima o custo baseado no tamanho do texto"""
        # Aproximadamente 4 caracteres = 1 token
        tokens = len(text) / 4
        
        if provider in self.paid_ais:
            cost_per_token = self.paid_ais[provider]['cost_per_token']
            return tokens * cost_per_token
        
        return 0.0
    
    def setup_free_ai_keys(self):
        """Configura chaves para IAs gratuitas"""
        
        free_credentials = {
            # Hugging Face - Criar conta gratuita em huggingface.co
            'huggingface_token': {
                'api_key': 'hf_free_token_here',  # Token gratuito
                'usage': 'Modelos de IA gratuitos via Hugging Face',
                'cost': 0.0,
                'limits': '1000 requests/day por modelo'
            },
            
            # Groq - Tier gratuito muito generoso
            'groq_api_key': {
                'api_key': 'gsk_free_key_here',  # Chave gratuita do Groq
                'usage': 'LLMs rápidos e gratuitos (Llama2, Mixtral)',
                'cost': 0.0,
                'limits': '6000 requests/day'
            },
            
            # Together AI - $25 créditos gratuitos
            'together_api_key': {
                'api_key': 'together_free_key_here',
                'usage': 'Modelos open source hospedados',
                'cost': 0.0,  # Até esgotar créditos gratuitos
                'limits': '$25 de créditos gratuitos'
            },
            
            # Cohere - Tier gratuito
            'cohere_api_key': {
                'api_key': 'cohere_free_key_here',
                'usage': 'Generate, Embed, Classify, Summarize',
                'cost': 0.0,
                'limits': '1000 calls/month gratuito'
            }
        }
        
        return free_credentials
    
    def create_cost_optimization_strategy(self):
        """Cria estratégia de otimização de custos"""
        
        strategy = {
            'rules': [
                {
                    'condition': 'task_complexity == simple',
                    'action': 'use_free_ai',
                    'providers': ['huggingface', 'groq', 'ollama'],
                    'fallback': 'claude'
                },
                {
                    'condition': 'task_complexity == medium',
                    'action': 'use_cheap_ai',
                    'providers': ['groq', 'together', 'claude'],
                    'fallback': 'openai'
                },
                {
                    'condition': 'task_complexity == complex',
                    'action': 'use_premium_ai',
                    'providers': ['openai', 'claude'],
                    'fallback': 'claude'
                }
            ],
            
            'cost_thresholds': {
                'daily_limit': 50.0,  # $50/dia máximo
                'per_request_limit': 2.0,  # $2 por request máximo
                'warning_threshold': 40.0  # Aviso em $40/dia
            },
            
            'optimization_techniques': [
                'batch_processing',  # Agrupar requests similares
                'caching',  # Cache de respostas comuns
                'smart_routing',  # Roteamento inteligente
                'fallback_chain',  # Cadeia de fallback
                'cost_monitoring'  # Monitoramento de custos
            ]
        }
        
        return strategy
    
    def generate_ai_setup_script(self):
        """Gera script para configurar todas as IAs"""
        
        script = '''
"""
🤖 CONFIGURAÇÃO DE IAs GRATUITAS - JGNEXT
========================================
Script para configurar múltiplas IAs e maximizar lucro
"""

# 1. HUGGING FACE (Gratuito)
# Cadastre-se em: https://huggingface.co/
# Vá em: Settings > Access Tokens > New token
HUGGINGFACE_TOKEN = "hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

# 2. GROQ (6000 requests/dia GRATUITOS!)
# Cadastre-se em: https://console.groq.com/
# Muito rápido para LLMs (Llama2, Mixtral)
GROQ_API_KEY = "gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

# 3. TOGETHER AI ($25 créditos gratuitos)
# Cadastre-se em: https://api.together.xyz/
# Modelos open source hospedados
TOGETHER_API_KEY = "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

# 4. COHERE (1000 calls/mês gratuitos)
# Cadastre-se em: https://dashboard.cohere.ai/
# Bom para classificação e embeddings
COHERE_API_KEY = "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

# 5. OLLAMA (100% Local e Gratuito)
# Instale: https://ollama.ai/
# Execute: ollama pull llama2
# Execute: ollama serve

# 6. PERPLEXITY (Tier gratuito)
# Cadastre-se em: https://www.perplexity.ai/
PERPLEXITY_API_KEY = "pplx-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

# ESTRATÉGIA DE USO:
# Tarefas simples -> Groq/Hugging Face (GRATUITO)
# Tarefas médias -> Together AI/Cohere (GRATUITO até limite)
# Tarefas complexas -> Claude/OpenAI (PAGO)
'''
        
        return script

# Instância global do gerenciador de IA
ai_manager = JGNEXTAIManager()

if __name__ == "__main__":
    print("🤖 JGNEXT AI Manager - Sistema de IA Híbrido")
    print("=" * 50)
    
    # Demonstrar classificação de tarefas
    tasks = [
        ("Traduzir este texto para inglês", "simple"),
        ("Criar um sistema de pagamento completo", "complex"),
        ("Resumir este artigo", "simple"),
        ("Analisar estratégia de negócios", "complex"),
        ("Corrigir erros de ortografia", "simple")
    ]
    
    print("\n📊 CLASSIFICAÇÃO DE TAREFAS:")
    for task, expected in tasks:
        complexity = ai_manager.classify_task_complexity(task)
        ai_choice = ai_manager.get_best_ai_for_task(task)
        
        print(f"\n📝 Tarefa: {task}")
        print(f"   🎯 Complexidade: {complexity}")
        print(f"   🤖 IA Escolhida: {ai_choice['provider']}")
        print(f"   💰 Custo Estimado: ${ai_choice['estimated_cost']:.4f}")
        print(f"   ✅ Match: {'✅' if complexity == expected else '❌'}")
    
    print("\n🆓 IAs GRATUITAS DISPONÍVEIS:")
    for name, info in ai_manager.free_ais.items():
        print(f"   🤖 {info['name']}")
        print(f"      💰 Custo: ${info['cost']}")
        print(f"      📊 Rate Limit: {info['rate_limit']}/dia")
        print(f"      🎯 Ideal para: {', '.join(info['suitable_for'])}")
        print()
    
    print("💡 PRÓXIMOS PASSOS:")
    print("   1. Cadastrar nas plataformas gratuitas")
    print("   2. Obter chaves de API gratuitas")
    print("   3. Configurar sistema de roteamento inteligente")
    print("   4. Implementar monitoramento de custos")
    print("   5. Testar integração com sistema JGNEXT")
    
    # Gerar script de configuração
    setup_script = ai_manager.generate_ai_setup_script()
    
    with open('setup_free_ais.py', 'w', encoding='utf-8') as f:
        f.write(setup_script)
    
    print("\n📄 Arquivo 'setup_free_ais.py' criado com instruções!")
