"""add status to orders

Revision ID: e61dab1034ac
Revises: ca24fa332613
Create Date: 2026-12-07 21:57:26.612805

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e61dab1034ac'
down_revision: Union[str, Sequence[str], None] = 'ca24fa332613'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("orders", sa.Column("status", sa.String(length=20), nullable=False, server_default="pending"))


def downgrade() -> None:
    op.drop_column("orders", "status")
