"""create initial schema: users, activities, insight_cache

Revision ID: 0001_initial
Revises: 
Create Date: 2025-08-18 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
import os

# revision identifiers, used by Alembic.
revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Ensure pgcrypto available for password hashing (crypt/gen_salt)
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto;")

    # Create users table
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("username", sa.String(length=150), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )

    # Unique index on email
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    # Create activities table
    op.create_table(
        "activities",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("type", sa.String(length=100), nullable=False),
        sa.Column("duration", sa.Integer(), nullable=True),  # duration in seconds
        sa.Column(
            "created_at",
            sa.TIMESTAMP(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )

    # Index on activity type for fast aggregation / filtering
    op.create_index("ix_activities_type", "activities", ["type"], unique=False)

    # Create insight_cache table
    op.create_table(
        "insight_cache",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("report_json", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column(
            "generated_at",
            sa.TIMESTAMP(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )

    # Insert a default admin user if it doesn't exist.
    # Reads admin credentials from environment to avoid hardcoding secrets in migrations.
    admin_username = os.getenv('ADMIN_USERNAME')
    admin_email = os.getenv('ADMIN_EMAIL')
    admin_password = os.getenv('ADMIN_PASSWORD')
    if admin_username and admin_email and admin_password:
        op.execute(
            f"""
            INSERT INTO users (username, email, password_hash, created_at)
            SELECT '{admin_username}', '{admin_email}', crypt('{admin_password}', gen_salt('bf')), now()
            WHERE NOT EXISTS (SELECT 1 FROM users WHERE email = '{admin_email}');
            """
        )
    else:
        # Fallback to a non-secret admin creation (only in dev/test). Still recommended to set env vars.
        op.execute(
            """
            INSERT INTO users (username, email, password_hash, created_at)
            SELECT 'admin', 'admin@example.com', crypt('admin', gen_salt('bf')), now()
            WHERE NOT EXISTS (SELECT 1 FROM users WHERE email = 'admin@example.com');
            """
        )


def downgrade() -> None:
    # Drop insight_cache table
    op.drop_table("insight_cache")

    # Drop index on activities.type and then table
    op.drop_index("ix_activities_type", table_name="activities")
    op.drop_table("activities")

    # Drop unique index on users.email and then users table
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")

    # Note: pgcrypto extension left in place intentionally. If you need to remove it uncomment:
    # op.execute("DROP EXTENSION IF EXISTS pgcrypto;")
