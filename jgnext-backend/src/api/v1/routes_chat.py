from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any

# Bridge to existing service (can be refactored later)
from app.services.ai_chat.ai_router import JGNEXTAIRouter, TaskComplexity
from app.services.agent.agent_selector import JGNEXTAgentSelector

router = APIRouter()

class ChatRequest(BaseModel):
    user_id: str
    message: str

@router.post("/message")
async def post_message(payload: ChatRequest) -> Dict[str, Any]:
    if not payload.message:
        raise HTTPException(status_code=400, detail="Mensagem vazia")

    # Minimal demo integration using existing router + selector
    selector = JGNEXTAgentSelector()
    specialty = selector.detect_specialty(payload.message)

    ai_router = JGNEXTAIRouter()
    complexity = ai_router.assess_task_complexity(payload.message)

    return {
        "user_id": payload.user_id,
        "specialty": specialty.value,
        "complexity": complexity.value,
        "echo": payload.message,
    }
