"""Phiếu mua gắn lô đã nhập, hồ sơ khắc phục lưu kết quả, lô được chấp nhận dù CCP1 fail.

Revision ID: b7c8d9e0f1a2
Revises: a1b2c3d4e5f6
Create Date: 2026-12-12 23:20:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "b7c8d9e0f1a2"
down_revision: Union[str, Sequence[str], None] = "a1b2c3d4e5f6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _has_column(table: str, column: str) -> bool:
    bind = op.get_bind()
    if not sa.inspect(bind).has_table(table):
        return False
    cols = {c["name"] for c in sa.inspect(bind).get_columns(table)}
    return column in cols


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        with op.get_context().autocommit_block():
            op.execute(
                """
                DO $$
                BEGIN
                  IF EXISTS (SELECT 1 FROM pg_type WHERE typname = 'purchaserequeststatus') THEN
                    ALTER TYPE purchaserequeststatus ADD VALUE IF NOT EXISTS 'received';
                  END IF;
                END $$;
                """
            )
    if not _has_column("purchase_requests", "batch_id"):
        with op.batch_alter_table("purchase_requests") as batch_op:
            batch_op.add_column(sa.Column("batch_id", sa.Integer(), nullable=True))
            batch_op.create_foreign_key(
                "fk_purchase_requests_batch_id",
                "stock_batches",
                ["batch_id"],
                ["id"],
            )
    if not _has_column("corrective_actions", "result_ref"):
        with op.batch_alter_table("corrective_actions") as batch_op:
            batch_op.add_column(sa.Column("result_ref", sa.String(length=80), nullable=True))
    if not _has_column("stock_batches", "ccp1_waived"):
        with op.batch_alter_table("stock_batches") as batch_op:
            batch_op.add_column(sa.Column("ccp1_waived", sa.Boolean(), nullable=False, server_default=sa.false()))


def downgrade() -> None:
    if _has_column("stock_batches", "ccp1_waived"):
        with op.batch_alter_table("stock_batches") as batch_op:
            batch_op.drop_column("ccp1_waived")
    if _has_column("corrective_actions", "result_ref"):
        with op.batch_alter_table("corrective_actions") as batch_op:
            batch_op.drop_column("result_ref")
    if _has_column("purchase_requests", "batch_id"):
        with op.batch_alter_table("purchase_requests") as batch_op:
            batch_op.drop_constraint("fk_purchase_requests_batch_id", type_="foreignkey")
            batch_op.drop_column("batch_id")
