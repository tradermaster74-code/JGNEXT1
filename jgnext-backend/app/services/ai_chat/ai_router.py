"""
AI Router Service
Migrated from jgnext_ai_router.py
"""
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
            # Adicione as outras configurações de complexidade conforme o arquivo original
            TaskComplexity.INTERMEDIATE: {
                # Migre os dados do arquivo original
            },
            TaskComplexity.ADVANCED: {
                # Migre os dados do arquivo original
            },
            TaskComplexity.EXPERT: {
                # Migre os dados do arquivo original
            },
            TaskComplexity.PREMIUM: {
                # Migre os dados do arquivo original
            }
        }
        
        # Palavras-chave para identificação de complexidade
        self.complexity_keywords = {
            # Migre os dados do arquivo original
        }
        
        # Padrões para identificar necessidades específicas
        self.complexity_patterns = {
            # Migre os dados do arquivo original
        }
        
    def assess_task_complexity(self, message: str) -> TaskComplexity:
        """
        Avalia a complexidade da tarefa com base na mensagem do usuário
        """
        # Implementação simplificada - migre a lógica completa do arquivo original
        message_lower = message.lower()
        
        # Verificar padrões de complexidade PREMIUM
        if any(pattern in message_lower for pattern in self.complexity_patterns.get(TaskComplexity.PREMIUM, [])):
            return TaskComplexity.PREMIUM
            
        # Verificar padrões de complexidade EXPERT
        if any(pattern in message_lower for pattern in self.complexity_patterns.get(TaskComplexity.EXPERT, [])):
            return TaskComplexity.EXPERT
            
        # Verificar padrões de complexidade ADVANCED
        if any(pattern in message_lower for pattern in self.complexity_patterns.get(TaskComplexity.ADVANCED, [])):
            return TaskComplexity.ADVANCED
            
        # Verificar padrões de complexidade INTERMEDIATE
        if any(pattern in message_lower for pattern in self.complexity_patterns.get(TaskComplexity.INTERMEDIATE, [])):
            return TaskComplexity.INTERMEDIATE
            
        # Default é BASIC
        return TaskComplexity.BASIC
        
    def get_ai_config(self, complexity: TaskComplexity) -> Dict[str, Any]:
        """
        Retorna a configuração de IA com base na complexidade
        """
        return self.agents_config.get(complexity, self.agents_config[TaskComplexity.BASIC])
        
    def get_primary_model(self, complexity: TaskComplexity) -> Dict[str, Any]:
        """
        Retorna o modelo primário para a complexidade especificada
        """
        config = self.get_ai_config(complexity)
        return config["primary"]
        
    def get_fallback_models(self, complexity: TaskComplexity) -> List[Dict[str, Any]]:
        """
        Retorna a lista de modelos de fallback para a complexidade especificada
        """
        config = self.get_ai_config(complexity)
        return config.get("fallback", [])
