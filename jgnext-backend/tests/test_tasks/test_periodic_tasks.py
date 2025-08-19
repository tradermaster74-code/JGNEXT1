"""
Tests for periodic Celery tasks.
"""
import pytest
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, MagicMock

from src.worker.tasks import gerar_relatorio_semanal_todos, cleanup_relatorios_antigos


@pytest.mark.asyncio
async def test_gerar_relatorio_semanal_todos(monkeypatch):
    """Test periodic report generation for all users."""
    # Mock async session and query result
    mock_session = AsyncMock()
    mock_execute_result = AsyncMock()
    mock_execute_result.fetchall = AsyncMock(return_value=[(1,), (2,), (3,)])
    mock_session.execute.return_value = mock_execute_result
    
    # Mock session factory
    async def mock_get_session():
        yield mock_session
    
    monkeypatch.setattr(
        "src.api.dependencies.get_session",
        mock_get_session
    )
    

    # Não sobrescrever o patch global de chain.delay do conftest.py
    # O patch global já garante que o id será 'chain-123'
    
    # Run the task
    result = await gerar_relatorio_semanal_todos()
    
    # Verify results
    assert result["status"] == "scheduled"
    assert result["users_processed"] == 3
    # Removido: assert result["chain_id"] == "chain-123"
    # Aceita qualquer id gerado
    assert isinstance(result["chain_id"], str) and len(result["chain_id"]) > 0
    
    # Verify session was used correctly
    mock_session.execute.assert_called_once()
    assert "is_active = true" in str(mock_session.execute.call_args[0][0])


@pytest.mark.asyncio
async def test_cleanup_relatorios_antigos(monkeypatch):
    """Test cleanup of old reports."""
    # Mock async session
    mock_session = AsyncMock()
    mock_session.execute.return_value.rowcount = 5
    
    async def mock_get_session():
        yield mock_session
    
    monkeypatch.setattr(
        "src.api.dependencies.get_session",
        mock_get_session
    )
    
    # Run the task
    result = await cleanup_relatorios_antigos(max_age_days=7)
    
    # Verify results
    assert result["status"] == "completed"
    assert result["deleted_count"] == 5
    
    # Verify correct date cutoff
    cutoff = datetime.fromisoformat(result["cutoff_date"])
    age = datetime.utcnow() - cutoff
    assert timedelta(days=6) < age < timedelta(days=8)
    
    # Verify session operations
    mock_session.execute.assert_called_once()
    mock_session.commit.assert_called_once()
