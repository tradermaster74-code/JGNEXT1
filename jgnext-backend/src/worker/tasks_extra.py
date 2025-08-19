"""
Extra scheduled Celery tasks: data aggregation and cache warming.
"""
from celery import Task
from datetime import datetime
import time
from .celery_app import celery_app, logger
from src.core.metrics import (
    task_started_counter,
    task_completed_counter,
    task_duration_histogram
)

@celery_app.task(base=Task, name='src.worker.tasks.aggregate_daily_metrics', bind=True)
def aggregate_daily_metrics(self):
    """
    Aggregate daily metrics for reporting and analytics.
    Scheduled to run daily.
    """
    task_started_counter.labels(task_type='aggregate_metrics').inc()
    start_time = time.time()
    try:
        # Simulate aggregation
        logger.info('Aggregating daily metrics...')
        time.sleep(2)  # Simulate work
        result = {'date': datetime.utcnow().isoformat(), 'aggregated': True}
        task_completed_counter.labels(task_type='aggregate_metrics', status='success').inc()
        task_duration_histogram.labels(task_type='aggregate_metrics').observe(time.time() - start_time)
        return result
    except Exception as exc:
        task_completed_counter.labels(task_type='aggregate_metrics', status='error').inc()
        task_duration_histogram.labels(task_type='aggregate_metrics').observe(time.time() - start_time)
        logger.error('Aggregation failed', exc_info=True)
        raise self.retry(exc=exc, countdown=300)

@celery_app.task(base=Task, name='src.worker.tasks.cache_warming', bind=True)
def cache_warming(self):
    """
    Warm up application cache for faster startup.
    Scheduled to run every morning.
    """
    task_started_counter.labels(task_type='cache_warming').inc()
    start_time = time.time()
    try:
        logger.info('Warming up cache...')
        time.sleep(1)  # Simulate cache warmup
        result = {'cache_warmed': True, 'timestamp': datetime.utcnow().isoformat()}
        task_completed_counter.labels(task_type='cache_warming', status='success').inc()
        task_duration_histogram.labels(task_type='cache_warming').observe(time.time() - start_time)
        return result
    except Exception as exc:
        task_completed_counter.labels(task_type='cache_warming', status='error').inc()
        task_duration_histogram.labels(task_type='cache_warming').observe(time.time() - start_time)
        logger.error('Cache warming failed', exc_info=True)
        raise self.retry(exc=exc, countdown=120)
