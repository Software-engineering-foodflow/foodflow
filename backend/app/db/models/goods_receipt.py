"""進貨單與進貨明細。草稿階段到期日、數量、位置可為空（A4）。"""

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    Text,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import GoodsReceiptStatus, ReceiptApprovalStatus, ReceiptApprovalType
from app.db.base import Base, IdMixin, enum_type
from app.db.models.master_data import Employee, Ingredient, StorageLocation, Supplier


class GoodsReceipt(IdMixin, Base):
    __tablename__ = "goods_receipt"

    supplier_id: Mapped[int] = mapped_column(ForeignKey("supplier.id"))
    receipt_date: Mapped[date] = mapped_column(Date)
    status: Mapped[GoodsReceiptStatus] = mapped_column(enum_type(GoodsReceiptStatus, "status"))
    created_by_id: Mapped[int] = mapped_column(ForeignKey("employee.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    confirmed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    requires_approval: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default=text("false")
    )

    supplier: Mapped[Supplier] = relationship(lazy="raise")
    created_by: Mapped[Employee] = relationship(lazy="raise")
    items: Mapped[list["GoodsReceiptItem"]] = relationship(
        back_populates="receipt", lazy="raise", order_by="GoodsReceiptItem.id"
    )
    approvals: Mapped[list["ReceiptApproval"]] = relationship(
        lazy="raise", order_by="ReceiptApproval.id", back_populates="receipt"
    )

    @property
    def receipt_number(self) -> str:
        return f"GR-{self.id:08d}"


class ReceiptApproval(IdMixin, Base):
    __tablename__ = "receipt_approval"
    __table_args__ = (
        Index(
            "uq_receipt_approval_pending",
            "receipt_id",
            unique=True,
            postgresql_where=text("status = 'PENDING'"),
        ),
        CheckConstraint(
            "(status = 'PENDING' AND reviewed_by_id IS NULL AND reviewed_at IS NULL) OR "
            "(status <> 'PENDING' AND reviewed_by_id IS NOT NULL AND reviewed_at IS NOT NULL)",
            name="review_consistent",
        ),
        CheckConstraint(
            "status <> 'REJECTED' OR "
            "(review_reason IS NOT NULL AND length(trim(review_reason)) > 0)",
            name="rejection_reason_required",
        ),
    )
    receipt_id: Mapped[int] = mapped_column(ForeignKey("goods_receipt.id"), index=True)
    type: Mapped[ReceiptApprovalType] = mapped_column(enum_type(ReceiptApprovalType, "type"))
    status: Mapped[ReceiptApprovalStatus] = mapped_column(
        enum_type(ReceiptApprovalStatus, "status")
    )
    requested_by_id: Mapped[int] = mapped_column(ForeignKey("employee.id"))
    requested_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    request_reason: Mapped[str | None] = mapped_column(Text)
    reviewed_by_id: Mapped[int | None] = mapped_column(ForeignKey("employee.id"))
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    review_reason: Mapped[str | None] = mapped_column(Text)
    snapshot: Mapped[dict] = mapped_column(JSON)
    receipt: Mapped[GoodsReceipt] = relationship(back_populates="approvals", lazy="raise")
    requested_by: Mapped[Employee] = relationship(foreign_keys=[requested_by_id], lazy="raise")
    reviewed_by: Mapped[Employee | None] = relationship(foreign_keys=[reviewed_by_id], lazy="raise")


class GoodsReceiptItem(IdMixin, Base):
    __tablename__ = "goods_receipt_item"
    __table_args__ = (
        CheckConstraint("quantity > 0", name="quantity_positive"),
        CheckConstraint("unit_price >= 0", name="unit_price_non_negative"),
    )

    receipt_id: Mapped[int] = mapped_column(ForeignKey("goods_receipt.id"), index=True)
    ingredient_id: Mapped[int] = mapped_column(ForeignKey("ingredient.id"))
    quantity: Mapped[Decimal | None] = mapped_column(Numeric(12, 3))
    unit_price: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    expiry_date: Mapped[date | None] = mapped_column(Date)
    location_id: Mapped[int | None] = mapped_column(ForeignKey("storage_location.id"))
    note: Mapped[str | None] = mapped_column(Text)

    receipt: Mapped[GoodsReceipt] = relationship(back_populates="items", lazy="raise")
    ingredient: Mapped[Ingredient] = relationship(lazy="raise")
    location: Mapped[StorageLocation | None] = relationship(lazy="raise")
