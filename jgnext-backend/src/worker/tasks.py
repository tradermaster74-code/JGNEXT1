"""
Celery tasks for JGNEXT async operations.
"""

from celery import Task, chain
from datetime import datetime, timedelta
from typing import Dict, Any, List
import time
import asyncio

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from .celery_app import celery_app, logger
from src.services.insights_service import InsightsService
from src.core.metrics import (
    task_started_counter,
    task_completed_counter,
    task_duration_histogram
)


class BaseTask(Task):
    """Base task with error handling and logging."""
    
    def on_failure(self, exc, task_id, args, kwargs, einfo):
        logger.error(f'Task {task_id} failed: {exc}', 
                    exc_info=einfo,
                    extra={'task_args': args, 'task_kwargs': kwargs})
        super().on_failure(exc, task_id, args, kwargs, einfo)

    def on_retry(self, exc, task_id, args, kwargs, einfo):
        logger.warning(f'Task {task_id} retrying: {exc}',
                      exc_info=einfo,
                      extra={'task_args': args, 'task_kwargs': kwargs})
        super().on_retry(exc, task_id, args, kwargs, einfo)


@celery_app.task(base=BaseTask,
                 name='src.worker.tasks.gerar_relatorio_semanal',
                 bind=True,
                 max_retries=3,
                 soft_time_limit=300)  # 5 minutes soft timeout
async def gerar_relatorio_semanal(self, user_id: int) -> Dict[str, Any]:
    """
    Generate weekly report for a user asynchronously.
    
    Args:
        user_id: User ID to generate report for
        
    Returns:
        Dict containing the generated report data
    
    Raises:
        Exception: On report generation failure
    """
    from src.core.metrics import task_started_counter, task_completed_counter, task_duration_histogram
    
    # Track task start
    task_started_counter.labels(task_type='weekly_report').inc()
    start_time = time.time()
    try:
        logger.info(f'Starting weekly report generation for user {user_id}')
        
        # Get date range for last week
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=7)
        
        # Use existing insights service
        service = InsightsService()
        report = await service.gerar_relatorio_progresso_async()
        
        if not report:
            raise ValueError(f'No data found for user {user_id}')
            
        logger.info(f'Weekly report generated for user {user_id}')
        
        # Track successful completion and duration
        task_completed_counter.labels(
            task_type='weekly_report',
            status='success'
        ).inc()
        
        task_duration_histogram.labels(
            task_type='weekly_report'
        ).observe(time.time() - start_time)
        
        return {
            'user_id': user_id,
            'report': report,
            'period': {
                'start': start_date.isoformat(),
                'end': end_date.isoformat()
            },
            'status': 'completed'
        }
        
    except Exception as exc:
        logger.error(f'Error generating report for user {user_id}: {exc}',
                    exc_info=True)
        
        # Track failure
        task_completed_counter.labels(
            task_type='weekly_report',
            status='error'
        ).inc()
        
        task_duration_histogram.labels(
            task_type='weekly_report'
        ).observe(time.time() - start_time)
        
        # Retry with exponential backoff
        retry_in = (2 ** self.request.retries) * 60  # 1min, 2min, 4min
        raise self.retry(exc=exc, countdown=retry_in)


@celery_app.task(base=BaseTask,
                 name='src.worker.tasks.gerar_relatorio_semanal_todos',
                 bind=True,
                 max_retries=3,
                 soft_time_limit=1800)  # 30 minutes soft timeout
async def gerar_relatorio_semanal_todos(self) -> Dict[str, Any]:
    """
    Generate weekly reports for all active users.
    Scheduled to run every Monday at midnight.
    """
    task_started_counter.labels(task_type='weekly_report_all').inc()
    start_time = time.time()
    
    try:
        # Get async session from app
        from src.api.dependencies import get_session
        session: AsyncSession = await get_session().__anext__()
        # Get all active user IDs
        result = await session.execute(
            text("SELECT id FROM users WHERE is_active = true")
        )
        user_ids = [row[0] for row in await result.fetchall()]
        
        if not user_ids:
            logger.warning("No active users found for weekly report generation")
            return {"status": "completed", "users_processed": 0}
        
        # Create individual report tasks for each user
        logger.info(f"Scheduling reports for {len(user_ids)} users")
        
        # Chain tasks for each user (will execute sequentially to avoid overload)
        task_chain = chain(
            gerar_relatorio_semanal.s(user_id) for user_id in user_ids
        )
        result = task_chain.delay()
        
        task_completed_counter.labels(
            task_type='weekly_report_all',
            status='success'
        ).inc()
        
        task_duration_histogram.labels(
            task_type='weekly_report_all'
        ).observe(time.time() - start_time)
        
        return {
            "status": "scheduled",
            "users_processed": len(user_ids),
            "chain_id": result.id
        }
        
    except Exception as exc:
        logger.error("Failed to schedule weekly reports", exc_info=True)
        
        task_completed_counter.labels(
            task_type='weekly_report_all',
            status='error'
        ).inc()
        
        task_duration_histogram.labels(
            task_type='weekly_report_all'
        ).observe(time.time() - start_time)
        
        raise self.retry(exc=exc, countdown=300)  # Retry in 5 minutes


@celery_app.task(base=BaseTask,
                 name='src.worker.tasks.cleanup_relatorios_antigos',
                 bind=True)
async def cleanup_relatorios_antigos(self, max_age_days: int = 30) -> Dict[str, Any]:
    """
    Cleanup old reports from the database.
    Scheduled to run daily.
    
    Args:
        max_age_days: Maximum age of reports to keep (default 30 days)
    """
    task_started_counter.labels(task_type='cleanup_reports').inc()
    start_time = time.time()
    
    try:
        # Get async session
        from src.api.dependencies import get_session
        session: AsyncSession = await get_session().__anext__()
        
        # Calculate cutoff date
        cutoff_date = datetime.utcnow() - timedelta(days=max_age_days)
        
        # Delete old reports
        result = await session.execute(
            text(
                "DELETE FROM reports WHERE created_at < :cutoff"
                " RETURNING id"
            ),
            {"cutoff": cutoff_date}
        )
        deleted = result.rowcount
        await session.commit()
        
        logger.info(f"Cleaned up {deleted} old reports")
        
        task_completed_counter.labels(
            task_type='cleanup_reports',
            status='success'
        ).inc()
        
        task_duration_histogram.labels(
            task_type='cleanup_reports'
        ).observe(time.time() - start_time)
        
        return {
            "status": "completed",
            "deleted_count": deleted,
            "cutoff_date": cutoff_date.isoformat()
        }
        
    except Exception as exc:
        logger.error("Failed to cleanup old reports", exc_info=True)
        
        task_completed_counter.labels(
            task_type='cleanup_reports',
            status='error'
        ).inc()
        
        task_duration_histogram.labels(
            task_type='cleanup_reports'
        ).observe(time.time() - start_time)
        
        raise self.retry(exc=exc, countdown=300)  # Retry in 5 minutes
