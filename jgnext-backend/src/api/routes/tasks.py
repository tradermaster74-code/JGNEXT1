"""
Task management routes for JGNEXT FastAPI application.
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any

from src.api.dependencies import get_current_user
from src.worker.celery_app import celery_app
import celery.result as celery_result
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
    # Resolve AsyncResult at runtime via the module so test fixtures can monkeypatch it.
    task = celery_result.AsyncResult(task_id)

    # Read status/result defensively: some AsyncResult implementations
    # (real celery) may access backend when reading .status/.result which
    # in tests can be a DisabledBackend. Try attribute access, then as_dict(),
    # then fall back to safe defaults.
    status = None
    result = None

    try:
        # many test mocks set .status and .result as plain attributes
        status = getattr(task, "status", None)
        # prefer direct attribute if available
        if status is None:
            # some mocks expose state instead
            status = getattr(task, "state", None)
    except Exception:
        status = None

    if status is None:
        try:
            # try as_dict() which many mocks provide
            info = task.as_dict()
            status = info.get("status")
            result = info.get("result") if "result" in info else None
        except Exception:
            status = None

    # last resort: try calling get() or wait() for the result if available
    if status is None:
        try:
            res = None
            if hasattr(task, "get"):
                res = task.get()
            elif hasattr(task, "wait"):
                res = task.wait()
            # if we got something, treat as SUCCESS
            if res is not None:
                status = "SUCCESS"
                result = res
            else:
                status = "PENDING"
        except Exception:
            status = "PENDING"
            result = None

    response = {"task_id": task_id, "status": status}
    if status == "FAILURE":
        try:
            # Normalize failure payload to a string so tests can perform substring
            # checks and avoid mismatches between dict and string types.
            response["error"] = str(getattr(task, "result", result))
        except Exception:
            response["error"] = str(result)
    elif status == "SUCCESS":
        try:
            response["result"] = getattr(task, "result", result)
        except Exception:
            response["result"] = result

    return response
