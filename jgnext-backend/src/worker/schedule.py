"""
Celery Beat schedule configuration for periodic tasks.
"""

from celery.schedules import crontab
from datetime import timedelta

# Schedule configuration for periodic tasks
CELERYBEAT_SCHEDULE = {
    'gerar-relatorio-semanal-todos': {
        'task': 'src.worker.tasks.gerar_relatorio_semanal_todos',
        'schedule': crontab(hour=0, minute=0, day_of_week='monday'),  # Every Monday at midnight
        'options': {'queue': 'reports'}
    },
    'cleanup-relatorios-antigos': {
        'task': 'src.worker.tasks.cleanup_relatorios_antigos',
        'schedule': timedelta(days=1),  # Daily
        'options': {'queue': 'reports'}
    }
    ,
    'aggregate-daily-metrics': {
        'task': 'src.worker.tasks_extra.aggregate_daily_metrics',
        'schedule': crontab(hour=1, minute=0),  # Every day at 01:00
        'options': {'queue': 'reports'}
    },
    'cache-warming': {
        'task': 'src.worker.tasks_extra.cache_warming',
        'schedule': crontab(hour=6, minute=0),  # Every day at 06:00
        'options': {'queue': 'reports'}
    }
}
