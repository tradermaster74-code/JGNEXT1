"""add chat tables

Revision ID: 20250822_01
Revises: 
Create Date: 2025-08-22
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '20250822_01'
down_revision = '20250822_00'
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
    # chat_session table
    if not _has_table('chat_session'):
        op.create_table(
            'chat_session',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('session_id', sa.String(length=64), nullable=False),
            sa.Column('agent_id', sa.String(length=120), nullable=False),
            sa.Column('lang', sa.String(length=10), nullable=False),
            sa.Column('tenant_key', sa.String(length=100), nullable=True),
            sa.Column('mode', sa.String(length=32), nullable=True),
            sa.Column('brand_json', sa.Text(), nullable=True),
            sa.Column('policy_json', sa.Text(), nullable=True),
            sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=True),
            sa.PrimaryKeyConstraint('id')
        )
    if not _has_index('chat_session', 'ix_chat_session_id'):
        op.create_index('ix_chat_session_id', 'chat_session', ['id'], unique=False)
    if not _has_index('chat_session', 'ix_chat_session_session_id'):
        op.create_index('ix_chat_session_session_id', 'chat_session', ['session_id'], unique=True)
    if not _has_index('chat_session', 'ix_chat_session_tenant'):
        op.create_index('ix_chat_session_tenant', 'chat_session', ['tenant_key'], unique=False)

    # chat_message table
    if not _has_table('chat_message'):
        op.create_table(
            'chat_message',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('session_id', sa.String(length=64), nullable=False),
            sa.Column('role', sa.String(length=20), nullable=False),
            sa.Column('content', sa.Text(), nullable=False),
            sa.Column('content_translated', sa.Text(), nullable=True),
            sa.Column('lang', sa.String(length=10), nullable=True),
            sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=True),
            sa.PrimaryKeyConstraint('id')
        )
    if not _has_index('chat_message', 'ix_chat_message_id'):
        op.create_index('ix_chat_message_id', 'chat_message', ['id'], unique=False)
    if not _has_index('chat_message', 'ix_chat_message_session_id'):
        op.create_index('ix_chat_message_session_id', 'chat_message', ['session_id'], unique=False)


def downgrade():
    bind = op.get_bind()
    insp = sa.inspect(bind)
    if insp.has_table('chat_message'):
        try:
            op.drop_index('ix_chat_message_session_id', table_name='chat_message')
        except Exception:
            pass
        try:
            op.drop_index('ix_chat_message_id', table_name='chat_message')
        except Exception:
            pass
        op.drop_table('chat_message')
    if insp.has_table('chat_session'):
        try:
            op.drop_index('ix_chat_session_tenant', table_name='chat_session')
        except Exception:
            pass
        try:
            op.drop_index('ix_chat_session_session_id', table_name='chat_session')
        except Exception:
            pass
        try:
            op.drop_index('ix_chat_session_id', table_name='chat_session')
        except Exception:
            pass
        op.drop_table('chat_session')
