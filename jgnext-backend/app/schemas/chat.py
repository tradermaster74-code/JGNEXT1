"""
Chat schema models
"""
from pydantic import BaseModel, Field
from typing import Dict, List, Any, Optional
from datetime import datetime
from app.schemas.agent import AgentSpecialtyEnum

class MessageSchema(BaseModel):
    role: str = Field(..., description="Papel do remetente: 'user' ou 'assistant'")
    content: str = Field(..., description="Conteúdo da mensagem")
    timestamp: Optional[datetime] = Field(default_factory=datetime.now)

class ChatRequestSchema(BaseModel):
    user_id: str = Field(..., description="Identificador do usuário")
    content: str = Field(..., description="Conteúdo da mensagem")
    context: Optional[Dict[str, Any]] = Field(default=None, description="Contexto adicional")

class ChatResponseSchema(BaseModel):
    response: str
    agent: str
    specialty: AgentSpecialtyEnum
    complexity: str
    timestamp: Optional[datetime] = Field(default_factory=datetime.now)

class ConversationHistorySchema(BaseModel):
    user_id: str
    history: List[MessageSchema]
