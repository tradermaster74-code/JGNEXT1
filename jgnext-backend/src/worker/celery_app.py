from celery.result import AsyncResult

__all__ = ["celery_app", "logger", "AsyncResult"]
"""
Celery worker configuration for JGNEXT async tasks.
"""

from celery import Celery
from celery.utils.log import get_task_logger
from datetime import timedelta
import os

# Setup logging
logger = get_task_logger(__name__)

# Redis connection URL (from env or default to localhost)
REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')

# Create Celery instance
celery_app = Celery(
    'jgnext_worker',
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=['src.worker.tasks']
)

# Import schedule configuration
from .schedule import CELERYBEAT_SCHEDULE

# Configure Celery
celery_app.conf.update(
    # Task execution settings
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    
    # Task runtime limits
    task_track_started=True,
    task_time_limit=3600,  # 1 hour max runtime
    task_soft_time_limit=3000,  # Soft limit 50 min
    
    # Broker settings
    broker_connection_retry_on_startup=True,
    
    # Route all tasks to reports queue
    task_routes={
        'src.worker.tasks.*': {'queue': 'reports'}
    },
    
    # Beat schedule
    beat_schedule=CELERYBEAT_SCHEDULE
)

# Default retry policy
celery_app.conf.task_default_retry_policy = {
    'max_retries': 3,
    'interval_start': 0,
    'interval_step': 0.2,
    'interval_max': 0.2,
}
