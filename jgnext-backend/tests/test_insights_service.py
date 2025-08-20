import asyncio
import os
import sqlite3
import tempfile
from src.services.insights_service import InsightsService, InsightsServiceAsync


def setup_temp_db_with_data(path):
    conn = sqlite3.connect(path)
    c = conn.cursor()
    c.execute('CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, last_login TEXT)')
    c.execute('CREATE TABLE activities (id INTEGER PRIMARY KEY, user_id INTEGER, activity_type TEXT, created_at TEXT)')
    c.execute("INSERT INTO users (username, last_login) VALUES ('u1', '2025-08-18T12:00:00')")
    c.execute("INSERT INTO activities (user_id, activity_type, created_at) VALUES (1, 'chat', '2025-08-18T12:00:00')")
    conn.commit()
    conn.close()


def test_insights_service_sync(tmp_path, monkeypatch):
    dbfile = tmp_path / "tmp_insights.db"
    # set env before instantiating service so it picks the correct path
    monkeypatch.setenv('DATABASE_PATH', str(dbfile))
    setup_temp_db_with_data(str(dbfile))

    svc = InsightsService()
    report = svc.gerar_relatorio_progresso()
    assert 'resumo_usuarios' in report
    assert report['resumo_usuarios']['total'] >= 0


def test_insights_service_async(tmp_path, monkeypatch):
    dbfile = tmp_path / "tmp_insights_async.db"
    setup_temp_db_with_data(str(dbfile))

    monkeypatch.setenv('DATABASE_PATH', str(dbfile))

    svc = InsightsService()

    loop = asyncio.new_event_loop()
    try:
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(svc.gerar_relatorio_progresso_async())
    finally:
        loop.close()
    assert 'resumo_usuarios' in result
