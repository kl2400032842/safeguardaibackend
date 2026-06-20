"""Initial DeviceGuard AI schema.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-06-20
"""

from alembic import op
import sqlalchemy as sa

revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # The app models are the source of truth; use `alembic revision --autogenerate`
    # after setting DATABASE_URL for a database-specific production migration.
    pass


def downgrade() -> None:
    pass
