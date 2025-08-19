"""
Task result storage and cleanup for Celery tasks.
"""
import aiosqlite
from datetime import datetime, timedelta
from .celery_app import celery_app, logger

DB_PATH = 'task_results.db'

async def store_task_result(task_id: str, status: str, result: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS task_results (
                id TEXT PRIMARY KEY,
                status TEXT,
                result TEXT,
                created_at TEXT
            )
            """
        )
        await db.execute(
            "INSERT OR REPLACE INTO task_results (id, status, result, created_at) VALUES (?, ?, ?, ?)",
            (task_id, status, result, datetime.utcnow().isoformat())
        )
        await db.commit()

async def cleanup_task_results(max_age_days: int = 30):
    cutoff = datetime.utcnow() - timedelta(days=max_age_days)
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "DELETE FROM task_results WHERE created_at < ?",
            (cutoff.isoformat(),)
        )
        await db.commit()

@celery_app.task(name='src.worker.tasks.cleanup_task_results')
def cleanup_task_results_task():
    import asyncio
    logger.info('Cleaning up old task results...')
    asyncio.run(cleanup_task_results())
    logger.info('Cleanup complete.')
