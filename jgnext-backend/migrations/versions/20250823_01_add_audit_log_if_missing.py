"""add audit_log if missing (post-20250822_02)

Revision ID: 20250823_01
Revises: 20250822_02
Create Date: 2025-08-23
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '20250823_01'
down_revision = '20250822_02'
branch_labels = None
depends_on = None

def _has_table(name: str) -> bool:
    bind = op.get_bind()
    insp = sa.inspect(bind)
    return insp.has_table(name)


def _has_index(table: str, index_name: str) -> bool:
    bind = op.get_bind()
    insp = sa.inspect(bind)
    try:
        idxs = [i.get('name') for i in insp.get_indexes(table)]
    except Exception:
        return False
    return index_name in (idxs or [])


def upgrade():
    # Create audit_log if it's missing in existing databases
    if not _has_table('audit_log'):
        op.create_table(
            'audit_log',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('user_id', sa.Integer(), nullable=True),
            sa.Column('rota', sa.String(length=255), nullable=False),
            sa.Column('acao', sa.String(length=100), nullable=False),
            sa.Column('data', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=True),
            sa.Column('ip', sa.String(length=64), nullable=True),
            sa.Column('resultado', sa.String(length=64), nullable=False, server_default='ok'),
            sa.Column('detalhe', sa.Text(), nullable=True),
            sa.PrimaryKeyConstraint('id')
        )
    # indexes similar to model indices
    if not _has_index('audit_log', 'ix_audit_log_id'):
        try:
            op.create_index('ix_audit_log_id', 'audit_log', ['id'], unique=False)
        except Exception:
            pass
    if not _has_index('audit_log', 'ix_audit_log_user_id'):
        try:
            op.create_index('ix_audit_log_user_id', 'audit_log', ['user_id'], unique=False)
        except Exception:
            pass
    if not _has_index('audit_log', 'ix_audit_log_rota'):
        try:
            op.create_index('ix_audit_log_rota', 'audit_log', ['rota'], unique=False)
        except Exception:
            pass
    if not _has_index('audit_log', 'ix_audit_log_acao'):
        try:
            op.create_index('ix_audit_log_acao', 'audit_log', ['acao'], unique=False)
        except Exception:
            pass
    if not _has_index('audit_log', 'ix_audit_log_data'):
        try:
            op.create_index('ix_audit_log_data', 'audit_log', ['data'], unique=False)
        except Exception:
            pass


def downgrade():
    bind = op.get_bind()
    insp = sa.inspect(bind)
    if insp.has_table('audit_log'):
        for idx in ['ix_audit_log_data','ix_audit_log_acao','ix_audit_log_rota','ix_audit_log_user_id','ix_audit_log_id']:
            try:
                op.drop_index(idx, table_name='audit_log')
            except Exception:
                pass
        op.drop_table('audit_log')
