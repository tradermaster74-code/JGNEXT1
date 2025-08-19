# JGNEXT AI ROUTER - SISTEMA INTELIGENTE DE ROTEAMENTO
# Associação automática entre 6 agentes por complexidade
# Prioriza sempre serviços gratuitos/baratos para tarefas básicas
# Data: 2025-08-16

import re
import json
import logging
from typing import Dict, List, Tuple, Any
from enum import Enum

logger = logging.getLogger(__name__)

class TaskComplexity(Enum):
    BASIC = "basic"           # Conversas simples, perguntas diretas
    INTERMEDIATE = "intermediate"  # Análises, códigos simples
    ADVANCED = "advanced"     # Conteúdo complexo, estratégias
    EXPERT = "expert"        # Análises profundas, código complexo
    PREMIUM = "premium"      # Tarefas que exigem máxima qualidade

class JGNEXTAIRouter:
    def __init__(self):
        # Configuração dos 6 agentes por complexidade e custo
        self.agents_config = {
            # NÍVEL BÁSICO - SEMPRE GRATUITO
            TaskComplexity.BASIC: {
                "primary": {
                    "provider": "groq",
                    "model": "llama3-8b-8192",
                    "cost": "GRÁTIS",
                    "daily_limit": 6000,
                    "speed": "RÁPIDO",
                    "quality": "BOA"
                },
                "fallback": [
                    {
                        "provider": "huggingface", 
                        "model": "microsoft/DialoGPT-large",
                        "cost": "GRÁTIS ILIMITADO",
                        "speed": "MÉDIO"
                    },
                    {
                        "provider": "cohere",
                        "model": "command",
                        "cost": "GRÁTIS (1000/mês)",
                        "speed": "MÉDIO"
                    }
                ]
            },
            
            # NÍVEL INTERMEDIÁRIO - PREFERENCIALMENTE GRATUITO
            TaskComplexity.INTERMEDIATE: {
                "primary": {
                    "provider": "groq",
                    "model": "llama3-70b-8192", 
                    "cost": "GRÁTIS",
                    "daily_limit": 6000,
                    "speed": "RÁPIDO",
                    "quality": "MUITO BOA"
                },
                "fallback": [
                    {
                        "provider": "cohere",
                        "model": "command-r",
                        "cost": "GRÁTIS (1000/mês)",
                        "speed": "MÉDIO"
                    },
                    {
                        "provider": "together",
                        "model": "meta-llama/Llama-2-7b-chat-hf",
                        "cost": "$25 CRÉDITOS",
                        "speed": "MÉDIO"
                    }
                ]
            },
            
            # NÍVEL AVANÇADO - MIX GRATUITO/PAGO
            TaskComplexity.ADVANCED: {
                "primary": {
                    "provider": "together",
                    "model": "meta-llama/Llama-2-70b-chat-hf",
                    "cost": "$25 CRÉDITOS",
                    "speed": "MÉDIO",
                    "quality": "EXCELENTE"
                },
                "fallback": [
                    {
                        "provider": "groq",
                        "model": "llama3-70b-8192",
                        "cost": "GRÁTIS",
                        "speed": "RÁPIDO"
                    },
                    {
                        "provider": "openai",
                        "model": "gpt-3.5-turbo",
                        "cost": "PAGO (BARATO)",
                        "speed": "RÁPIDO"
                    }
                ]
            },
            
            # NÍVEL EXPERT - QUALIDADE PREMIUM MAS CONTROLADA
            TaskComplexity.EXPERT: {
                "primary": {
                    "provider": "openai",
                    "model": "gpt-4",
                    "cost": "PAGO",
                    "speed": "MÉDIO",
                    "quality": "PREMIUM"
                },
                "fallback": [
                    {
                        "provider": "anthropic",
                        "model": "claude-3-sonnet-20240229",
                        "cost": "PAGO",
                        "speed": "MÉDIO"
                    },
                    {
                        "provider": "together",
                        "model": "meta-llama/Llama-2-70b-chat-hf",
                        "cost": "$25 CRÉDITOS",
                        "speed": "MÉDIO"
                    }
                ]
            },
            
            # NÍVEL PREMIUM - MÁXIMA QUALIDADE (USO RESTRITO)
            TaskComplexity.PREMIUM: {
                "primary": {
                    "provider": "anthropic",
                    "model": "claude-3-opus-20240229",
                    "cost": "PAGO (CARO)",
                    "speed": "LENTO",
                    "quality": "MÁXIMA"
                },
                "fallback": [
                    {
                        "provider": "openai",
                        "model": "gpt-4",
                        "cost": "PAGO",
                        "speed": "MÉDIO"
                    }
                ]
            }
        }
        
        # Padrões para detectar complexidade
        self.complexity_patterns = {
            TaskComplexity.BASIC: [
                r'\b(oi|olá|hello|hi)\b',
                r'\b(como vai|tudo bem|how are you)\b',
                r'\b(obrigad[oa]|thank you)\b',
                r'\b(sim|não|yes|no)\b',
                r'^.{1,50}$',  # Frases muito curtas
                r'\b(que horas|what time)\b',
                r'\b(clima|weather)\b'
            ],
            
            TaskComplexity.INTERMEDIATE: [
                r'\b(explique|explain|como fazer|how to)\b',
                r'\b(lista|list|passos|steps)\b',
                r'\b(diferença|difference|comparar|compare)\b',
                r'\b(código simples|simple code)\b',
                r'\b(tutorial|guide|guia)\b',
                r'\b(resumo|summary)\b',
                r'^.{51,200}$'  # Frases médias
            ],
            
            TaskComplexity.ADVANCED: [
                r'\b(estratégia|strategy|plano|plan)\b',
                r'\b(análise|analysis|analisar|analyze)\b',
                r'\b(desenvolvimento|development|criar|create)\b',
                r'\b(otimização|optimization|melhorar|improve)\b',
                r'\b(marketing|negócio|business)\b',
                r'\b(código complexo|complex code|algoritmo|algorithm)\b',
                r'\b(swot|canvas|framework)\b',
                r'^.{201,500}$'  # Frases longas
            ],
            
            TaskComplexity.EXPERT: [
                r'\b(arquitetura|architecture|sistema complexo|complex system)\b',
                r'\b(machine learning|deep learning|ai model)\b',
                r'\b(otimização avançada|advanced optimization)\b',
                r'\b(análise profunda|deep analysis|research)\b',
                r'\b(integração|integration|api design)\b',
                r'\b(segurança avançada|advanced security)\b',
                r'\b(escalabilidade|scalability|performance)\b',
                r'^.{501,1000}$'  # Textos muito longos
            ],
            
            TaskComplexity.PREMIUM: [
                r'\b(consultoria estratégica|strategic consulting)\b',
                r'\b(transformação digital|digital transformation)\b',
                r'\b(inovação disruptiva|disruptive innovation)\b',
                r'\b(análise preditiva|predictive analysis)\b',
                r'\b(inteligência de mercado|market intelligence)\b',
                r'\b(due diligence|auditoria completa)\b',
                r'^.{1000,}$'  # Textos extensos
            ]
        }
        
        # Contadores de uso para economia
        self.usage_stats = {
            "groq_requests": 0,
            "cohere_requests": 0,
            "huggingface_requests": 0,
            "together_requests": 0,
            "openai_requests": 0,
            "anthropic_requests": 0,
            "total_free_requests": 0,
            "total_paid_requests": 0,
            "money_saved": 0.0
        }
        
    def detect_complexity(self, message: str) -> TaskComplexity:
        """
        Detecta a complexidade da tarefa baseada no conteúdo da mensagem
        """
        message_lower = message.lower()
        
        # Verificar padrões em ordem de complexidade (premium primeiro)
        for complexity in [TaskComplexity.PREMIUM, TaskComplexity.EXPERT, 
                          TaskComplexity.ADVANCED, TaskComplexity.INTERMEDIATE, 
                          TaskComplexity.BASIC]:
            
            patterns = self.complexity_patterns[complexity]
            for pattern in patterns:
                if re.search(pattern, message_lower, re.IGNORECASE):
                    logger.info(f"Complexidade detectada: {complexity.value}")
                    return complexity
        
        # Default para básico se nenhum padrão for encontrado
        return TaskComplexity.BASIC
    
    def get_optimal_agent(self, message: str, force_free: bool = True) -> Dict[str, Any]:
        """
        Retorna o agente ótimo baseado na complexidade
        force_free: sempre priorizar gratuitos quando possível
        """
        complexity = self.detect_complexity(message)
        config = self.agents_config[complexity]
        
        # Se força gratuito e o primary não é gratuito, buscar fallback gratuito
        if force_free and "GRÁTIS" not in config["primary"]["cost"]:
            for fallback in config["fallback"]:
                if "GRÁTIS" in fallback["cost"]:
                    logger.info(f"Forçando uso gratuito: {fallback['provider']}")
                    return {
                        "provider": fallback["provider"],
                        "model": fallback["model"],
                        "complexity": complexity.value,
                        "cost": fallback["cost"],
                        "reason": "Prioridade gratuito"
                    }
        
        # Usar primary
        primary = config["primary"]
        return {
            "provider": primary["provider"],
            "model": primary["model"],
            "complexity": complexity.value,
            "cost": primary["cost"],
            "speed": primary.get("speed", "MÉDIO"),
            "quality": primary.get("quality", "BOA"),
            "reason": "Escolha otimizada por complexidade"
        }
    
    def get_fallback_agent(self, failed_provider: str, message: str) -> Dict[str, Any]:
        """
        Retorna agente alternativo quando um falha
        """
        complexity = self.detect_complexity(message)
        config = self.agents_config[complexity]
        
        # Buscar primeiro fallback que não seja o que falhou
        for fallback in config["fallback"]:
            if fallback["provider"] != failed_provider:
                logger.info(f"Usando fallback: {fallback['provider']}")
                return {
                    "provider": fallback["provider"],
                    "model": fallback["model"],
                    "complexity": complexity.value,
                    "cost": fallback["cost"],
                    "reason": f"Fallback - {failed_provider} falhou"
                }
        
        # Se todos os fallbacks falharam, usar groq (mais confiável)
        return {
            "provider": "groq",
            "model": "llama3-8b-8192",
            "complexity": complexity.value,
            "cost": "GRÁTIS",
            "reason": "Fallback final - emergência"
        }
    
    def calculate_savings(self, provider: str, model: str) -> float:
        """
        Calcula economia em relação ao OpenAI GPT-4
        """
        # Preços estimados por 1000 tokens (base OpenAI GPT-4)
        cost_comparison = {
            "groq": 0.00,      # Gratuito
            "cohere": 0.00,    # Gratuito até limite
            "huggingface": 0.00, # Gratuito
            "together": 0.002,   # $25 créditos = muito barato
            "openai": 0.03,      # GPT-4 preço real
            "anthropic": 0.025   # Claude preço real
        }
        
        base_cost = 0.03  # GPT-4 como base
        actual_cost = cost_comparison.get(provider, 0.03)
        saving = base_cost - actual_cost
        
        self.usage_stats["money_saved"] += saving
        
        return saving
    
    def update_usage_stats(self, provider: str):
        """
        Atualiza estatísticas de uso
        """
        self.usage_stats[f"{provider}_requests"] += 1
        
        if provider in ["groq", "cohere", "huggingface"]:
            self.usage_stats["total_free_requests"] += 1
        else:
            self.usage_stats["total_paid_requests"] += 1
    
    def get_usage_report(self) -> Dict[str, Any]:
        """
        Gera relatório de uso e economia
        """
        total_requests = (self.usage_stats["total_free_requests"] + 
                         self.usage_stats["total_paid_requests"])
        
        free_percentage = (self.usage_stats["total_free_requests"] / 
                          max(total_requests, 1)) * 100
        
        return {
            "total_requests": total_requests,
            "free_requests": self.usage_stats["total_free_requests"],
            "paid_requests": self.usage_stats["total_paid_requests"],
            "free_percentage": round(free_percentage, 1),
            "money_saved_session": round(self.usage_stats["money_saved"], 2),
            "projected_annual_savings": round(self.usage_stats["money_saved"] * 365, 2),
            "providers_usage": {
                "groq": self.usage_stats["groq_requests"],
                "cohere": self.usage_stats["cohere_requests"],
                "huggingface": self.usage_stats["huggingface_requests"],
                "together": self.usage_stats["together_requests"],
                "openai": self.usage_stats["openai_requests"],
                "anthropic": self.usage_stats["anthropic_requests"]
            }
        }
    
    def smart_route(self, message: str, force_free: bool = True, 
                   failed_providers: List[str] = None) -> Dict[str, Any]:
        """
        Roteamento inteligente principal
        """
        if failed_providers is None:
            failed_providers = []
        
        # Se já tentou vários providers, usar fallback
        if len(failed_providers) > 2:
            return self.get_fallback_agent(failed_providers[-1], message)
        
        # Obter agente ótimo
        agent = self.get_optimal_agent(message, force_free)
        
        # Se já falhou, buscar alternativa
        if agent["provider"] in failed_providers:
            return self.get_fallback_agent(agent["provider"], message)
        
        # Atualizar stats
        self.update_usage_stats(agent["provider"])
        self.calculate_savings(agent["provider"], agent["model"])
        
        return agent

# Exemplo de uso e testes
if __name__ == "__main__":
    router = JGNEXTAIRouter()
    
    # Testes de roteamento
    test_messages = [
        "Olá, como vai?",  # BASIC -> Groq
        "Explique como funciona machine learning",  # INTERMEDIATE -> Groq
        "Crie uma estratégia completa de marketing digital para minha empresa",  # ADVANCED -> Together AI
        "Desenvolva uma arquitetura de microserviços escalável com análise de performance",  # EXPERT -> OpenAI
        "Consultoria estratégica completa para transformação digital da empresa"  # PREMIUM -> Anthropic
    ]
    
    print("🤖 JGNEXT AI Router - Teste de Roteamento Inteligente")
    print("=" * 60)
    
    for i, message in enumerate(test_messages, 1):
        agent = router.smart_route(message, force_free=True)
        print(f"\n{i}. Mensagem: {message[:50]}...")
        print(f"   🎯 Complexidade: {agent['complexity'].upper()}")
        print(f"   🤖 Provider: {agent['provider'].upper()}")
        print(f"   💰 Custo: {agent['cost']}")
        print(f"   ⚡ Velocidade: {agent.get('speed', 'N/A')}")
        print(f"   🏆 Qualidade: {agent.get('quality', 'N/A')}")
        print(f"   📝 Razão: {agent['reason']}")
    
    print("\n" + "=" * 60)
    print("📊 RELATÓRIO DE ECONOMIA:")
    report = router.get_usage_report()
    print(f"   Total de requests: {report['total_requests']}")
    print(f"   Requests gratuitos: {report['free_requests']} ({report['free_percentage']}%)")
    print(f"   Economia da sessão: ${report['money_saved_session']}")
    print(f"   Projeção anual: ${report['projected_annual_savings']}")
