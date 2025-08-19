"""add unique constraint on users.username

Revision ID: 0002_username_unique
Revises: 0001_initial
Create Date: 2025-08-18 00:05:00.000000
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "0002_username_unique"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create unique index on username
    op.create_index('ix_users_username', 'users', ['username'], unique=True)


def downgrade() -> None:
    # Drop unique index on username
    op.drop_index('ix_users_username', table_name='users')
