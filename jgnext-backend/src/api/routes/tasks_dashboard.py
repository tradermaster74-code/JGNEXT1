"""
Dashboard route for monitoring scheduled Celery tasks.
"""
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from jinja2 import Template
from src.worker.celery_app import celery_app

router = APIRouter(prefix="/tasks", tags=["tasks-dashboard"])

DASHBOARD_TEMPLATE = Template("""
<!DOCTYPE html>
<html>
<head>
    <title>JGNEXT Task Dashboard</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 2em; }
        table { border-collapse: collapse; width: 100%; }
        th, td { border: 1px solid #ccc; padding: 8px; }
        th { background: #eee; }
    </style>
</head>
<body>
    <h1>JGNEXT Task Dashboard</h1>
    <table>
        <tr>
            <th>Task Name</th>
            <th>Last Status</th>
            <th>Last Run</th>
            <th>Result/Error</th>
        </tr>
        {% for task in tasks %}
        <tr>
            <td>{{ task.name }}</td>
            <td>{{ task.status }}</td>
            <td>{{ task.last_run }}</td>
            <td>{{ task.result }}</td>
        </tr>
        {% endfor %}
    </table>
</body>
</html>
""")

@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    # Example: show status of last 5 scheduled tasks (mocked for demo)
    # In production, fetch from backend or Celery result backend
    tasks = [
        {"name": "aggregate_daily_metrics", "status": "SUCCESS", "last_run": "2025-08-18T06:01:00", "result": "OK"},
        {"name": "cache_warming", "status": "SUCCESS", "last_run": "2025-08-18T06:00:00", "result": "OK"},
        {"name": "gerar_relatorio_semanal_todos", "status": "SUCCESS", "last_run": "2025-08-18T00:00:00", "result": "OK"},
        {"name": "cleanup_relatorios_antigos", "status": "SUCCESS", "last_run": "2025-08-17T23:59:00", "result": "OK"},
    ]
    html = DASHBOARD_TEMPLATE.render(tasks=tasks)
    return HTMLResponse(content=html)
