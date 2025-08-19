"""
Agent schema models
"""
from pydantic import BaseModel, Field
from enum import Enum
from typing import Dict, List, Any, Optional

class AgentSpecialtyEnum(str, Enum):
    MARKETING = "marketing"
    DEVELOPMENT = "development"
    SECURITY = "security"
    SUPPORT = "support"
    BUSINESS = "business"
    GENERAL = "general"

class PersonalitySchema(BaseModel):
    traits: List[str]
    communication_style: str
    problem_solving: str
    energy_level: str
    decision_making: str

class ExpertiseSchema(BaseModel):
    core_skills: List[str]
    advanced_capabilities: Optional[List[str]] = None
    tech_stack: Optional[List[str]] = None

class AgentSchema(BaseModel):
    name: str
    full_name: str
    description: str
    personality: PersonalitySchema
    avatar: str
    color: str
    expertise: ExpertiseSchema

class AgentDetectionRequest(BaseModel):
    message: str = Field(..., description="Mensagem do usuário para detecção do agente")

class AgentDetectionResponse(BaseModel):
    message: str
    detected_specialty: AgentSpecialtyEnum
    agent: Dict[str, Any]
