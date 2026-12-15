"""store the password shown on the demo login cards

Revision ID: c3d4e5f6a7b8
Revises: b7c8d9e0f1a2
Create Date: 2026-12-15 18:45:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c3d4e5f6a7b8"
down_revision: Union[str, Sequence[str], None] = "b7c8d9e0f1a2"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _has_column(table: str, column: str) -> bool:
    bind = op.get_bind()
    cols = {c["name"] for c in sa.inspect(bind).get_columns(table)}
    return column in cols


def upgrade() -> None:
    if not _has_column("users", "demo_password"):
        with op.batch_alter_table("users") as batch_op:
            batch_op.add_column(sa.Column("demo_password", sa.String(length=80), nullable=True))


def downgrade() -> None:
    if _has_column("users", "demo_password"):
        with op.batch_alter_table("users") as batch_op:
            batch_op.drop_column("demo_password")
