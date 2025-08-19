import aiosqlite
from datetime import datetime
from typing import Dict, Any
from src.core.cache import cache_with_ttl
import os
import logging
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


class InsightsService:
    def __init__(self):
        self.db_path = os.getenv('DATABASE_PATH', 'ai_credits.db')

    def _get_db_connection(self):
        """Cria conexão com o banco de dados (sincrona)"""
        import sqlite3

        return sqlite3.connect(self.db_path)

    @cache_with_ttl(ttl=300)  # Cache por 5 minutos (sync wrapper)
    def gerar_relatorio_progresso(self) -> Dict[str, Any]:
        """Compatibilidade: chama a versão síncrona (usa sqlite3)
        Prefer using the async version `gerar_relatorio_progresso_async` in async contexts.
        """
        try:
            conn = self._get_db_connection()
            cursor = conn.cursor()

            cursor.execute('SELECT COUNT(*) FROM users')
            total_usuarios = cursor.fetchone()[0]

            cursor.execute('''
                SELECT username, last_login 
                FROM users 
                WHERE last_login IS NOT NULL 
                ORDER BY last_login DESC 
                LIMIT 1
            ''')
            ultimo_login = cursor.fetchone()

            cursor.execute('''
                SELECT 
                    COUNT(*) as total_atividades,
                    COUNT(DISTINCT user_id) as usuarios_ativos,
                    MAX(created_at) as ultima_atividade
                FROM activities
            ''')
            atividades_row = cursor.fetchone()

            cursor.execute('''
                SELECT 
                    activity_type,
                    COUNT(*) as quantidade
                FROM activities
                GROUP BY activity_type
                ORDER BY quantidade DESC
            ''')
            tipos_atividade = {row[0]: row[1] for row in cursor.fetchall()}

            conn.close()

            return {
                "resumo_usuarios": {
                    "total": total_usuarios,
                    "ultimo_login": {
                        "usuario": ultimo_login[0] if ultimo_login else None,
                        "data": ultimo_login[1] if ultimo_login else None,
                    }
                },
                "atividades": {
                    "total": atividades_row[0],
                    "usuarios_ativos": atividades_row[1],
                    "ultima_atividade": atividades_row[2],
                    "distribuicao_por_tipo": tipos_atividade,
                },
                "gerado_em": datetime.now().isoformat(),
                "periodo": "últimos 30 dias",
            }
        except Exception as e:
            print(f"Erro ao gerar relatório: {str(e)}")
            return {"erro": "Falha ao gerar relatório", "mensagem": str(e)}

    async def gerar_relatorio_progresso_async(self) -> Dict[str, Any]:
        """Async version using aiosqlite for non-blocking access.

        Returns the same shape as the sync method.
        """
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row

                async with db.execute('SELECT COUNT(*) as cnt FROM users') as c:
                    row = await c.fetchone()
                    total_usuarios = row['cnt'] if row else 0

                async with db.execute('''
                    SELECT username, last_login
                    FROM users
                    WHERE last_login IS NOT NULL
                    ORDER BY last_login DESC
                    LIMIT 1
                ''') as c:
                    ultimo = await c.fetchone()

                async with db.execute('''
                    SELECT 
                        COUNT(*) as total_atividades,
                        COUNT(DISTINCT user_id) as usuarios_ativos,
                        MAX(created_at) as ultima_atividade
                    FROM activities
                ''') as c:
                    atividades_row = await c.fetchone()

                async with db.execute('''
                    SELECT activity_type, COUNT(*) as quantidade
                    FROM activities
                    GROUP BY activity_type
                    ORDER BY quantidade DESC
                ''') as c:
                    rows = await c.fetchall()
                    tipos_atividade = {r['activity_type']: r['quantidade'] for r in rows}

            return {
                "resumo_usuarios": {
                    "total": total_usuarios,
                    "ultimo_login": {
                        "usuario": ultimo['username'] if ultimo else None,
                        "data": ultimo['last_login'] if ultimo else None,
                    }
                },
                "atividades": {
                    "total": atividades_row[0] if atividades_row else 0,
                    "usuarios_ativos": atividades_row[1] if atividades_row else 0,
                    "ultima_atividade": atividades_row[2] if atividades_row else None,
                    "distribuicao_por_tipo": tipos_atividade,
                },
                "gerado_em": datetime.now().isoformat(),
                "periodo": "últimos 30 dias",
            }
        except Exception as e:
            print(f"Erro async ao gerar relatório: {str(e)}")
            return {"erro": "Falha ao gerar relatório (async)", "mensagem": str(e)}


class InsightsServiceAsync:
    """Service that runs the same reports using an AsyncSession (SQLAlchemy).

    Use this when you have an `AsyncSession` available (recommended for FastAPI apps
    that already configure an async DB engine).
    """
    def __init__(self, session: AsyncSession, logger: logging.Logger = None):
        self.session = session
        self.logger = logger or logging.getLogger("jgnext.insights.async")

    async def gerar_relatorio_progresso(self) -> Dict[str, Any]:
        try:
            self.logger.info("Starting gerar_relatorio_progresso (async)")
            # total users
            q_total = text("SELECT COUNT(*) AS cnt FROM users")
            r = await self.session.execute(q_total)
            total_row = r.first()
            total = int(total_row[0]) if total_row else 0
            self.logger.debug("total_users_fetched", extra={"total": total})

            # last login
            q_last = text("SELECT username, last_login FROM users WHERE last_login IS NOT NULL ORDER BY last_login DESC LIMIT 1")
            r = await self.session.execute(q_last)
            last = r.first()

            # activities aggregate
            q_act = text("SELECT COUNT(*) as total_atividades, COUNT(DISTINCT user_id) as usuarios_ativos, MAX(created_at) as ultima_atividade FROM activities")
            r = await self.session.execute(q_act)
            act_row = r.first()

            # distribution
            q_dist = text("SELECT activity_type, COUNT(*) as quantidade FROM activities GROUP BY activity_type ORDER BY quantidade DESC")
            r = await self.session.execute(q_dist)
            rows = r.fetchall()
            tipos = {row[0]: row[1] for row in rows}
            self.logger.debug("distribution_fetched", extra={"distribution": tipos})

            out = {
                "resumo_usuarios": {
                    "total": total,
                    "ultimo_login": {
                        "usuario": last[0] if last else None,
                        "data": last[1] if last else None,
                    }
                },
                "atividades": {
                    "total": act_row[0] if act_row else 0,
                    "usuarios_ativos": act_row[1] if act_row else 0,
                    "ultima_atividade": act_row[2] if act_row else None,
                    "distribuicao_por_tipo": tipos,
                },
                "gerado_em": datetime.now().isoformat(),
                "periodo": "últimos 30 dias",
            }
            self.logger.info("gerar_relatorio_progresso (async) complete", extra={"summary": {"total": total}})
            return out
        except Exception as e:
            self.logger.exception("Erro ao gerar relatório async via AsyncSession")
            return {"erro": "Falha ao gerar relatório (async-sql)", "mensagem": str(e)}

# Exemplo de uso
"""
from src.services.insights_service import InsightsService

@app.route('/api/insights/progresso')
@jwt_required
def get_progress_report():
    service = InsightsService()
    return jsonify(service.gerar_relatorio_progresso())
"""
