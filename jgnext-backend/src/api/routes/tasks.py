"""
Task management routes for JGNEXT FastAPI application.
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any

from src.api.dependencies import get_current_user
from src.worker.celery_app import celery_app
from src.worker.tasks import gerar_relatorio_semanal

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("/start_report", response_model=Dict[str, str])
async def start_report(user=Depends(get_current_user)) -> Dict[str, str]:
    """
    Start async report generation task.
    
    Returns:
        Dict with task_id
    """
    try:
        # Schedule the task
        task = gerar_relatorio_semanal.delay(user['user_id'])
        return {"task_id": task.id}
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to start report generation: {str(e)}"
        )


@router.get("/status/{task_id}", response_model=Dict[str, Any])
async def get_task_status(task_id: str) -> Dict[str, Any]:
    """
    Get status of an async task.
    
    Args:
        task_id: Celery task ID
        
    Returns:
        Dict with task status and result if available
    """
    task = celery_app.AsyncResult(task_id)
    
    response = {
        "task_id": task_id,
        "status": task.status
    }
    # Corrige para garantir que o campo result seja igual ao mock esperado
    if task.status == "FAILURE":
        response["error"] = task.result
    elif task.status == "SUCCESS":
        response["result"] = task.result
    return response
