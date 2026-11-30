"""Receipt approval history and draft provenance.

Revision ID: 0003
Revises: 0002
"""

import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "goods_receipt",
        sa.Column(
            "requires_approval", sa.Boolean(), server_default=sa.text("false"), nullable=False
        ),
    )
    op.execute("""UPDATE goods_receipt SET requires_approval = true
        WHERE status = 'DRAFT' AND EXISTS (
            SELECT 1 FROM employee WHERE employee.id = goods_receipt.created_by_id
            AND employee.role = 'STAFF')""")
    op.create_table(
        "receipt_approval",
        sa.Column("receipt_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "type",
            sa.Enum(
                "RECEIPT",
                "REVERSAL",
                name="type",
                native_enum=False,
                create_constraint=True,
                length=32,
            ),
            nullable=False,
        ),
        sa.Column(
            "status",
            sa.Enum(
                "PENDING",
                "APPROVED",
                "REJECTED",
                name="status",
                native_enum=False,
                create_constraint=True,
                length=32,
            ),
            nullable=False,
        ),
        sa.Column("requested_by_id", sa.BigInteger(), nullable=False),
        sa.Column("requested_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("request_reason", sa.Text(), nullable=True),
        sa.Column("reviewed_by_id", sa.BigInteger(), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("review_reason", sa.Text(), nullable=True),
        sa.Column("snapshot", sa.JSON(), nullable=False),
        sa.Column("id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.ForeignKeyConstraint(["receipt_id"], ["goods_receipt.id"]),
        sa.ForeignKeyConstraint(["requested_by_id"], ["employee.id"]),
        sa.ForeignKeyConstraint(["reviewed_by_id"], ["employee.id"]),
        sa.CheckConstraint(
            "(status = 'PENDING' AND reviewed_by_id IS NULL AND reviewed_at IS NULL) OR "
            "(status <> 'PENDING' AND reviewed_by_id IS NOT NULL AND reviewed_at IS NOT NULL)",
            name="review_consistent",
        ),
        sa.CheckConstraint(
            "status <> 'REJECTED' OR "
            "(review_reason IS NOT NULL AND length(trim(review_reason)) > 0)",
            name="rejection_reason_required",
        ),
    )
    op.create_index("ix_receipt_approval_receipt_id", "receipt_approval", ["receipt_id"])
    op.create_index(
        "uq_receipt_approval_pending",
        "receipt_approval",
        ["receipt_id"],
        unique=True,
        postgresql_where=sa.text("status = 'PENDING'"),
    )


def downgrade() -> None:
    op.drop_table("receipt_approval")
    op.drop_column("goods_receipt", "requires_approval")
