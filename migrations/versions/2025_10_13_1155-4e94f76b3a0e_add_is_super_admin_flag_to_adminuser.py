"""add is_super_admin flag to AdminUser

Revision ID: 4e94f76b3a0e
Revises: 0c1406fbafcb
Create Date: 2025-10-13 11:55:07.620770

"""

from typing import Optional, Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "4e94f76b3a0e"
down_revision: Optional[str] = "0c1406fbafcb"
branch_labels: Optional[Sequence[str]] = None
depends_on: Optional[Sequence[str]] = None


def upgrade() -> None:
    op.add_column(
        "admin",
        sa.Column("is_super_admin",
                  sa.Boolean(),
                  server_default="false",
                  nullable=False),
        schema="users"
    )


def downgrade() -> None:
    op.drop_column("admin",
                   "is_super_admin",
                   schema="users")
