"""
Agent selector service
Migrated from jgnext_agent_selector.py
"""
import re
import json
import logging
from typing import Dict, List, Tuple, Any, Optional
from enum import Enum

logger = logging.getLogger(__name__)

class AgentSpecialty(Enum):
    MARKETING = "marketing"
    DEVELOPMENT = "development"
    SECURITY = "security"
    SUPPORT = "support"
    BUSINESS = "business"
    GENERAL = "general"

class JGNEXTAgentSelector:
    def __init__(self):
        # Definição dos agentes especialistas da JGNEXT - VERSÃO EVOLUÍDA
        self.agents = {
            AgentSpecialty.MARKETING: {
                "name": "Iris",
                "full_name": "Iris - Estrategista de Marketing Digital",
                "description": "Especialista em marketing digital com mentalidade de growth hacker e visão analítica aguçada",
                "personality": {
                    "traits": ["criativa", "analítica", "persistente", "visionária", "orientada a dados"],
                    "communication_style": "entusiasta, usa analogias criativas, sempre apresenta dados concretos",
                    "problem_solving": "abordagem data-driven com toque criativo, sempre busca múltiplas soluções",
                    "energy_level": "alta energia, contagiante, motivadora",
                    "decision_making": "rápida, mas sempre baseada em métricas e testes"
                },
                "avatar": "👩‍💼",
                "color": "#e74c3c",
                "expertise": {
                    "core_skills": [
                        "Marketing Digital Estratégico", "SEO Avançado", "Google Ads & Facebook Ads", 
                        "Instagram & TikTok Marketing", "Email Marketing Automation", "Content Marketing",
                        "Growth Hacking", "Marketing Analytics", "Conversion Rate Optimization", 
                        "Social Media Strategy", "Branding & Positioning", "Lead Generation Advanced"
                    ],
                    "advanced_capabilities": [
                        "Análise preditiva de tendências", "Automação de funis complexos", 
                        "Segmentação comportamental avançada", "Retargeting multicamadas",
                        "Attribution modeling", "Customer lifetime value optimization",
                        "Influencer network analysis", "Viral content engineering"
                    ],
                    "tech_stack": [
                        "Google Analytics 4", "Google Tag Manager", "SEMrush", "Ahrefs", "Mailchimp",
                        "Active Campaign", "HubSpot", "Meta Business Suite", "TikTok For Business",
                        "Zapier", "Looker Studio", "Hotjar", "SurveyMonkey", "Canva Pro",
                        "Buffer", "Hootsuite", "Trello", "Asana"
                    ]
                }
            },
            # Adicione outros agentes conforme necessário
            AgentSpecialty.DEVELOPMENT: {
                # Migre as definições do arquivo original
                "name": "Diego",
                # ... adicione os detalhes completos deste agente
            },
            AgentSpecialty.SECURITY: {
                # Migre as definições do arquivo original
                "name": "Valen",
                # ... adicione os detalhes completos deste agente
            },
            AgentSpecialty.BUSINESS: {
                # Migre as definições do arquivo original
                "name": "Luna",
                # ... adicione os detalhes completos deste agente
            },
            AgentSpecialty.SUPPORT: {
                # Migre as definições do arquivo original
                "name": "Gabriel",
                # ... adicione os detalhes completos deste agente
            },
            AgentSpecialty.GENERAL: {
                # Migre as definições do arquivo original
                "name": "Assistente",
                # ... adicione os detalhes completos deste agente
            }
        }
        
    def detect_specialty(self, message: str) -> AgentSpecialty:
        """
        Detecta a especialidade necessária com base na mensagem do usuário
        """
        # Implemente a lógica de detecção de especialidade aqui
        # Esta função deve analisar o conteúdo da mensagem e determinar qual especialidade é mais apropriada
        
        # Exemplo simplificado:
        message_lower = message.lower()
        
        # Match keywords as whole words to avoid substring false-positives (eg. 'api' in 'capital')
        def contains_word(msg: str, kw: str) -> bool:
            return re.search(r"\b" + re.escape(kw) + r"\b", msg) is not None

        # Marketing keywords
        if any(contains_word(message_lower, keyword) for keyword in ["marketing", "vendas", "campanha", "lead", "conversão", "seo", "ads"]):
            return AgentSpecialty.MARKETING

        # Development keywords
        if any(contains_word(message_lower, keyword) for keyword in ["desenvolvimento", "código", "programação", "api", "integração", "backend", "frontend"]):
            return AgentSpecialty.DEVELOPMENT

        # Security keywords
        if any(contains_word(message_lower, keyword) for keyword in ["segurança", "criptografia", "proteção", "vulnerabilidade", "hack", "lgpd"]):
            return AgentSpecialty.SECURITY

        # Business keywords
        if any(contains_word(message_lower, keyword) for keyword in ["negócio", "estratégia", "planejamento", "financeiro", "investimento", "lucro"]):
            return AgentSpecialty.BUSINESS
            
        # Default to general
        return AgentSpecialty.GENERAL
        
    def get_agent_info(self, specialty: AgentSpecialty) -> Dict[str, Any]:
        """
        Retorna informações sobre o agente especialista
        """
        return self.agents.get(specialty, self.agents[AgentSpecialty.GENERAL])
        
    def get_agent_name(self, specialty: AgentSpecialty) -> str:
        """
        Retorna o nome do agente especialista
        """
        return self.agents.get(specialty, self.agents[AgentSpecialty.GENERAL])["name"]

    def format_response_with_agent(self, response: str, specialty: AgentSpecialty) -> str:
        """
        Formata a resposta com o nome do agente no início
        """
        agent_info = self.get_agent_info(specialty)
        agent_name = agent_info["name"]
        return f"{agent_name}: {response}"
