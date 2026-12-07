from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from uuid import uuid4

from app.core.clock import TAIPEI, Clock
from app.core.enums import (
    EmployeeRole,
    ErrorCode,
    GoodsReceiptStatus,
    ReceiptApprovalStatus,
    ReceiptApprovalType,
    TransactionType,
)
from app.core.errors import DomainError, FieldError
from app.core.uow import UnitOfWork
from app.db.models import GoodsReceipt, GoodsReceiptItem, ReceiptApproval
from app.modules.goods_receipt.repository import GoodsReceiptRepository
from app.modules.inventory.ledger import StockLedger, StockOp


@dataclass(frozen=True)
class ReceiptItemInput:
    ingredient_id: int
    quantity: Decimal | None = None
    unit_price: Decimal | None = None
    expiry_date: date | None = None
    location_id: int | None = None
    note: str | None = None
    id: int | None = None


class GoodsReceiptService:
    def __init__(
        self, repository: GoodsReceiptRepository, ledger: StockLedger, uow: UnitOfWork, clock: Clock
    ) -> None:
        self._repository = repository
        self._ledger = ledger
        self._uow = uow
        self._clock = clock

    def get(self, receipt_id: int) -> GoodsReceipt:
        receipt = self._repository.get(receipt_id)
        if receipt is None:
            raise DomainError(ErrorCode.NOT_FOUND, "找不到進貨單")
        return receipt

    def options(self, kind: str, search: str, page: int, page_size: int, include_inactive=False):
        return self._repository.options(kind, search.strip(), page, page_size, include_inactive)

    def list(self, **filters):
        if (
            filters["date_from"]
            and filters["date_to"]
            and filters["date_from"] > filters["date_to"]
        ):
            raise DomainError(ErrorCode.VALIDATION_ERROR, "起日不可晚於迄日")
        filters["receipt_number"] = filters["receipt_number"].strip()
        return self._repository.list(**filters)

    def reverse(self, receipt_id: int, *, operator_id: int, reason: str) -> GoodsReceipt:
        reason = reason.strip()
        if not reason or len(reason) > 500:
            raise DomainError(ErrorCode.VALIDATION_ERROR, "請填寫500字以內的沖銷原因")
        with self._uow.transaction():
            self._operator(operator_id, admin=True)
            receipt = self._lock(receipt_id)
            self._not_pending(receipt)
            if receipt.status is GoodsReceiptStatus.REVERSED:
                return self.get(receipt_id)
            self._reverse(receipt, operator_id, reason)
            self._repository.flush()
            return self.get(receipt_id)

    def create(
        self,
        *,
        supplier_id: int,
        receipt_date: date,
        items: list[ReceiptItemInput],
        operator_id: int,
    ) -> GoodsReceipt:
        with self._uow.transaction():
            operator = self._operator(operator_id)
            now = self._clock.now()
            self._validate(supplier_id, receipt_date, items, now.astimezone(TAIPEI).date())
            self._validate_ids(items, set())
            receipt = GoodsReceipt(
                supplier_id=supplier_id,
                receipt_date=receipt_date,
                status=GoodsReceiptStatus.DRAFT,
                created_by_id=operator_id,
                created_at=now,
                confirmed_at=None,
                requires_approval=operator.role is EmployeeRole.STAFF,
                items=[],
                approvals=[],
            )
            receipt.items = [self._item(value) for value in items]
            self._repository.add(receipt)
            return self.get(receipt.id)

    def update(
        self,
        receipt_id: int,
        *,
        supplier_id: int,
        receipt_date: date,
        items: list[ReceiptItemInput],
        operator_id: int,
    ) -> GoodsReceipt:
        with self._uow.transaction():
            operator = self._operator(operator_id)
            receipt = self._lock(receipt_id)
            self._draft(receipt)
            self._not_pending(receipt)
            if operator.role is EmployeeRole.STAFF:
                receipt.requires_approval = True
            existing = {item.id: item for item in receipt.items}
            self._validate_ids(items, set(existing))
            self._validate(supplier_id, receipt_date, items, self._clock.today())
            receipt.supplier_id = supplier_id
            receipt.receipt_date = receipt_date
            retained = {value.id for value in items if value.id is not None}
            for item in list(receipt.items):
                if item.id not in retained:
                    receipt.items.remove(item)
                    self._repository.delete_item(item)
            for value in items:
                if value.id is None:
                    receipt.items.append(self._item(value))
                else:
                    self._assign(existing[value.id], value)
            self._repository.flush()
            return self.get(receipt.id)

    def delete(self, receipt_id: int, *, operator_id: int) -> None:
        with self._uow.transaction():
            self._operator(operator_id)
            receipt = self._lock(receipt_id)
            self._draft(receipt)
            self._not_pending(receipt)
            if receipt.approvals:
                raise DomainError(ErrorCode.STATE_CONFLICT, "有審核歷史的進貨單不可刪除")
            self._repository.delete(receipt)

    def confirm(self, receipt_id: int, *, operator_id: int) -> GoodsReceipt:
        with self._uow.transaction():
            self._operator(operator_id, admin=True)
            receipt = self._lock(receipt_id)
            self._not_pending(receipt)
            if receipt.status is GoodsReceiptStatus.CONFIRMED:
                return self.get(receipt_id)
            self._draft(receipt)
            if receipt.requires_approval or receipt.created_by_id != operator_id:
                raise DomainError(ErrorCode.FORBIDDEN, "此草稿須送交管理者審核")
            self._confirm(receipt, operator_id)
            self._repository.flush()
            return self.get(receipt.id)

    def submit(self, receipt_id: int, *, operator_id: int) -> GoodsReceipt:
        with self._uow.transaction():
            self._operator(operator_id)
            receipt = self._lock(receipt_id)
            self._draft(receipt)
            self._not_pending(receipt)
            self._validate_confirmation(receipt)
            self._request(receipt, ReceiptApprovalType.RECEIPT, operator_id, None)
            return self.get(receipt.id)

    def request_reversal(self, receipt_id: int, *, operator_id: int, reason: str) -> GoodsReceipt:
        reason = self._reason(reason)
        with self._uow.transaction():
            self._operator(operator_id)
            receipt = self._lock(receipt_id)
            self._not_pending(receipt)
            self._reversal_originals(receipt)
            self._request(receipt, ReceiptApprovalType.REVERSAL, operator_id, reason)
            return self.get(receipt.id)

    def review(
        self,
        receipt_id: int,
        approval_id: int,
        *,
        operator_id: int,
        approve: bool,
        reason: str | None = None,
    ) -> GoodsReceipt:
        reason = self._reason(reason) if not approve else (reason.strip() if reason else None)
        if reason and len(reason) > 500:
            raise DomainError(ErrorCode.VALIDATION_ERROR, "原因不可超過500字")
        with self._uow.transaction():
            self._operator(operator_id, admin=True)
            receipt = self._lock(receipt_id)
            approval = self._repository.lock_approval(receipt_id, approval_id)
            if approval is None:
                raise DomainError(ErrorCode.NOT_FOUND, "找不到審核申請")
            if approval.status is not ReceiptApprovalStatus.PENDING:
                raise DomainError(ErrorCode.STATE_CONFLICT, "此申請已處理，請重新載入單據")
            if approve:
                if approval.type is ReceiptApprovalType.RECEIPT:
                    self._draft(receipt)
                    self._confirm(receipt, operator_id)
                else:
                    self._reverse(receipt, operator_id, approval.request_reason)
            approval.status = (
                ReceiptApprovalStatus.APPROVED if approve else ReceiptApprovalStatus.REJECTED
            )
            approval.reviewed_by_id = operator_id
            approval.reviewed_at = self._clock.now()
            approval.review_reason = reason
            self._repository.flush()
            return self.get(receipt.id)

    def _request(self, receipt, kind, operator_id, reason):
        snapshot = {
            "supplier_id": receipt.supplier_id,
            "receipt_date": receipt.receipt_date.isoformat(),
            "items": [
                {
                    field: (str(value) if isinstance(value, (Decimal, date)) else value)
                    for field in (
                        "id",
                        "ingredient_id",
                        "quantity",
                        "unit_price",
                        "expiry_date",
                        "location_id",
                        "note",
                    )
                    for value in [getattr(item, field)]
                }
                for item in receipt.items
            ],
        }
        receipt.approvals.append(
            ReceiptApproval(
                type=kind,
                status=ReceiptApprovalStatus.PENDING,
                requested_by_id=operator_id,
                requested_at=self._clock.now(),
                request_reason=reason,
                snapshot=snapshot,
            )
        )
        self._repository.flush()

    def _operator(self, operator_id, *, admin=False):
        operator = self._repository.employee(operator_id)
        if (
            operator is None
            or not operator.is_active
            or (admin and operator.role is not EmployeeRole.ADMIN)
        ):
            raise DomainError(
                ErrorCode.FORBIDDEN, "僅有效管理者可執行此操作" if admin else "操作人員無效"
            )
        return operator

    @staticmethod
    def _reason(reason):
        reason = (reason or "").strip()
        if not reason or len(reason) > 500:
            raise DomainError(ErrorCode.VALIDATION_ERROR, "請填寫500字以內的原因")
        return reason

    @staticmethod
    def _not_pending(receipt):
        if any(item.status is ReceiptApprovalStatus.PENDING for item in receipt.approvals):
            raise DomainError(ErrorCode.STATE_CONFLICT, "此單據已有待審申請，請等待管理者審核")

    def _validate_confirmation(self, receipt):
        items = [
            ReceiptItemInput(
                ingredient_id=item.ingredient_id,
                quantity=item.quantity,
                unit_price=item.unit_price,
                expiry_date=item.expiry_date,
                location_id=item.location_id,
                note=item.note,
                id=item.id,
            )
            for item in receipt.items
        ]
        self._validate(
            receipt.supplier_id,
            receipt.receipt_date,
            items,
            self._clock.today(),
            confirming=True,
        )

    def _confirm(self, receipt, operator_id):
        self._validate_confirmation(receipt)
        now = self._clock.now()
        op = StockOp(uuid4(), operator_id, now)
        for item in receipt.items:
            item.receipt = receipt
            self._ledger.receive(item, op)
        receipt.status = GoodsReceiptStatus.CONFIRMED
        receipt.confirmed_at = now

    def _reversal_originals(self, receipt):
        if receipt.status is not GoodsReceiptStatus.CONFIRMED:
            raise DomainError(ErrorCode.STATE_CONFLICT, "只有已確認進貨可以沖銷")
        item_ids = {item.id for item in receipt.items}
        candidates = self._repository.batches(list(item_ids))
        batches = self._ledger.lock_batches(sorted(batch.id for batch in candidates))
        invalid = (
            not item_ids
            or len(batches) != len(item_ids)
            or {batch.source_item_id for batch in batches} != item_ids
        )
        transactions = self._repository.transactions([batch.id for batch in batches])
        originals = []
        for batch in batches:
            history = [tx for tx in transactions if tx.batch_id == batch.id]
            if len(history) != 1 or history[0].type is not TransactionType.RECEIPT:
                invalid = True
            else:
                original = history[0]
                if (
                    original.quantity_delta != batch.initial_quantity
                    or batch.remaining_quantity != batch.initial_quantity
                ):
                    invalid = True
                originals.append(original)
        if invalid:
            raise DomainError(
                ErrorCode.RULE_VIOLATION, "進貨批次不完整或已有後續異動，請以盤點調整處理"
            )
        return originals

    def _reverse(self, receipt, operator_id, reason):
        originals = self._reversal_originals(receipt)
        op = StockOp(uuid4(), operator_id, self._clock.now(), reason)
        for original in originals:
            self._ledger.reverse(original, op)
        receipt.status = GoodsReceiptStatus.REVERSED

    def _lock(self, receipt_id: int) -> GoodsReceipt:
        receipt = self._repository.lock(receipt_id)
        if receipt is None:
            raise DomainError(ErrorCode.NOT_FOUND, "找不到進貨單")
        return receipt

    @staticmethod
    def _draft(receipt: GoodsReceipt) -> None:
        if receipt.status is not GoodsReceiptStatus.DRAFT:
            raise DomainError(ErrorCode.STATE_CONFLICT, "只有草稿可以編輯、刪除或確認")

    @staticmethod
    def _validate_ids(items: list[ReceiptItemInput], existing: set[int]) -> None:
        seen = set()
        errors = []
        for index, item in enumerate(items):
            if item.id is not None:
                if item.id not in existing or item.id in seen:
                    errors.append(FieldError(f"items.{index}.id", "明細不屬於此單或重複"))
                seen.add(item.id)
        if errors:
            raise DomainError(ErrorCode.VALIDATION_ERROR, "輸入資料有誤", fields=errors)

    def _validate(
        self,
        supplier_id: int,
        receipt_date: date,
        items: list[ReceiptItemInput],
        today: date,
        *,
        confirming=False,
    ) -> None:
        errors = []
        supplier = self._repository.supplier(supplier_id)
        if supplier is None or not supplier.is_active:
            errors.append(FieldError("supplier_id", "請選擇啟用的供應商"))
        if receipt_date > today:
            errors.append(FieldError("receipt_date", "進貨日期不可晚於今天"))
        if not items:
            errors.append(FieldError("items", "至少需要一筆食材明細"))
        for index, item in enumerate(items):
            prefix = f"items.{index}."
            ingredient = self._repository.ingredient(item.ingredient_id)
            if ingredient is None or not ingredient.is_active:
                errors.append(FieldError(prefix + "ingredient_id", "請選擇啟用的食材"))
            if item.location_id is not None:
                location = self._repository.location(item.location_id)
                if location is None or not location.is_active:
                    errors.append(FieldError(prefix + "location_id", "請選擇啟用的位置"))
            for field, value, scale, maximum, positive in (
                ("quantity", item.quantity, 3, Decimal("999999999.999"), True),
                ("unit_price", item.unit_price, 2, Decimal("9999999999.99"), False),
            ):
                if value is not None and (
                    not value.is_finite()
                    or value < 0
                    or (positive and value == 0)
                    or value > maximum
                    or value.as_tuple().exponent < -scale
                ):
                    errors.append(FieldError(prefix + field, "數值或小數精度不正確"))
            if confirming:
                for field in ("quantity", "expiry_date", "location_id"):
                    if getattr(item, field) is None:
                        errors.append(FieldError(prefix + field, "確認入庫時必填"))
                if item.expiry_date is not None and item.expiry_date < max(receipt_date, today):
                    errors.append(FieldError(prefix + "expiry_date", "到期日不可早於進貨日或今天"))
        if errors:
            raise DomainError(ErrorCode.VALIDATION_ERROR, "輸入資料有誤", fields=errors)

    @staticmethod
    def _assign(item: GoodsReceiptItem, value: ReceiptItemInput) -> None:
        for field in (
            "ingredient_id",
            "quantity",
            "unit_price",
            "expiry_date",
            "location_id",
            "note",
        ):
            setattr(item, field, getattr(value, field))

    @classmethod
    def _item(cls, value: ReceiptItemInput) -> GoodsReceiptItem:
        item = GoodsReceiptItem()
        cls._assign(item, value)
        return item
