import os
import json
import importlib
from unittest import mock


def test_notify_admin_channels_sends_webhook_and_email(monkeypatch):
    # Ensure env variables are set for both channels
    monkeypatch.setenv('SLACK_WEBHOOK_URL', 'https://hooks.slack.test/abc')
    monkeypatch.setenv('EMAIL_SMTP_HOST', 'smtp.test')
    monkeypatch.setenv('EMAIL_SMTP_PORT', '587')
    monkeypatch.setenv('EMAIL_USER', 'bot@test')
    monkeypatch.setenv('EMAIL_PASS', 'secret')
    monkeypatch.setenv('EMAIL_FROM', 'bot@test')
    monkeypatch.setenv('EMAIL_TO', 'admin@test')

    mod = importlib.import_module('src.services.monitoring')

    sent = {'slack': False, 'email': False}

    def fake_post_slack(message, meta, severity):
        assert isinstance(message, str)
        assert isinstance(meta, dict)
        assert severity in ('info', 'warning', 'critical')
        sent['slack'] = True

    def fake_send_email(subject, body):
        assert subject.startswith('[JGNEXT]')
        assert isinstance(body, str) and len(body) > 0
        sent['email'] = True

    with mock.patch.object(mod, '_post_slack_webhook', side_effect=fake_post_slack), \
         mock.patch.object(mod, '_send_email', side_effect=fake_send_email):
        # Run coroutine notify_admin_channels
        import asyncio
        asyncio.run(mod.notify_admin_channels('api_errors', 'Erro teste', {'detail': 'x'}, severity='warning'))

    assert sent['slack'] is True
    assert sent['email'] is True


def test_publish_agent_alert_emits_and_notifies(monkeypatch):
    monkeypatch.setenv('SLACK_WEBHOOK_URL', 'https://hooks.slack.test/abc')
    # minimal email env so code path exists but we'll stub send functions
    monkeypatch.setenv('EMAIL_SMTP_HOST', 'smtp.test')
    monkeypatch.setenv('EMAIL_TO', 'admin@test')

    mod = importlib.import_module('src.services.monitoring')

    # Stub emit_audit_event to capture
    emitted = {}

    async def fake_emit(ev):
        emitted['ev'] = ev
    # Stub notify_admin_channels to avoid network
    async def fake_notify(kind, message, meta, severity='info'):
        emitted['notified'] = True

    with mock.patch.object(mod, 'emit_audit_event', side_effect=fake_emit), \
         mock.patch.object(mod, 'notify_admin_channels', side_effect=fake_notify):
        import asyncio
        asyncio.run(mod.publish_agent_alert('low_balance', 'Saldo baixo teste', {'client': 'A'}, severity='critical'))

    assert emitted.get('ev', {}).get('event') == 'agent_alert'
    assert emitted.get('notified') is True


def test_check_workers_memory_broker_windows_no_autoheal(monkeypatch):
    mod = importlib.import_module('src.services.monitoring')

    # Simular Windows e broker memory://
    monkeypatch.setenv('OS', 'Windows_NT')
    monkeypatch.setattr(mod.os, 'name', 'nt', raising=False)
    # Forçar _is_memory_broker() -> True
    monkeypatch.setattr(mod, '_is_memory_broker', lambda: True)

    res = mod.check_workers()
    assert res == {"healthy": False, "replies": [], "autoheal": False}
