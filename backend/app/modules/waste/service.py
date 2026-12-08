"""報廢規則、鎖定、防重送與原子交易。"""

from decimal import Decimal

from app.core.clock import Clock
from app.core.enums import ErrorCode, GoodsReceiptStatus, TransactionType, WasteReason
from app.core.errors import DomainError, FieldError
from app.core.idempotency import duplicate_operation
from app.core.types import round_money
from app.core.uow import UnitOfWork
from app.db.models import WasteRecord
from app.modules.inventory.ledger import StockLedger, StockOp
from app.modules.waste.repository import WasteRepository

REASON_LABELS = {
    WasteReason.EXPIRED: "過期",
    WasteReason.SPOILED: "變質",
    WasteReason.DAMAGED: "損壞",
    WasteReason.OTHER: "其他",
}


class WasteService:
    def __init__(
        self, repository: WasteRepository, ledger: StockLedger, uow: UnitOfWork, clock: Clock
    ):
        self._repository, self._ledger = repository, ledger
        self._uow, self._clock = uow, clock

    def create(self, batch_id, quantity, reason, note, operator_id, key) -> WasteRecord:
        note = (note or "").strip() or None
        self._validate(quantity, reason, note)
        with self._uow.transaction():
            self._repository.serialize_operation(key)
            legacy = self._repository.request_by_key(key)
            if legacy:
                if (
                    legacy.batch_id,
                    legacy.quantity,
                    legacy.reason,
                    legacy.note,
                    legacy.operator_id,
                ) != (batch_id, quantity, reason, note, operator_id):
                    raise duplicate_operation()
                if legacy.status == "APPROVED" and legacy.record is not None:
                    return legacy.record
                raise DomainError(
                    ErrorCode.STATE_CONFLICT,
                    "這是舊版報廢申請，未扣庫存且不可處理；請重新確認後建立新報廢紀錄",
                )
            batches = self._ledger.lock_batches([batch_id])
            # 先嘗試鎖要求的批次，再查冪等操作；即使重送內容換成不存在的批次，
            # 仍須回 409 而不是把它誤報成 404。
            operations = self._ledger.find_operation(key, TransactionType.WASTE)
            if operations:
                if len(operations) != 1:
                    raise DomainError(ErrorCode.STATE_CONFLICT, "報廢操作帳本資料不一致")
                tx = operations[0]
                record = self._repository.by_transaction(tx.id)
                if (
                    record is None
                    or (
                        record.batch_id,
                        record.quantity,
                        record.reason,
                        record.note,
                        record.operator_id,
                    )
                    != (batch_id, quantity, reason, note, operator_id)
                ):
                    raise duplicate_operation()
                return record
            if not batches:
                raise DomainError(ErrorCode.NOT_FOUND, "找不到批次")
            self._require_source(batch_id)
            batch = batches[0]
            amount = (
                round_money(quantity * batch.unit_price)
                if batch.unit_price is not None
                else None
            )
            if amount is not None and amount >= Decimal("1000000000000"):
                raise DomainError(ErrorCode.RULE_VIOLATION, "報廢金額超過儲存上限")
            now = self._clock.now()
            label = REASON_LABELS[reason] + (f"：{note}" if note else "")
            tx = self._ledger.deduct(
                batch, quantity, TransactionType.WASTE, StockOp(key, operator_id, now, label)
            )
            return self._repository.add(
                WasteRecord(
                    batch_id=batch.id,
                    transaction_id=tx.id,
                    quantity=quantity,
                    reason=reason,
                    note=note,
                    loss_amount=amount,
                    operator_id=operator_id,
                    occurred_at=now,
                )
            )

    @staticmethod
    def _validate(quantity, reason, note):
        if (
            not quantity.is_finite()
            or quantity <= 0
            or quantity.as_tuple().exponent < -3
            or quantity >= Decimal("1000000000")
        ):
            raise DomainError(
                ErrorCode.RULE_VIOLATION,
                "報廢數量格式錯誤",
                fields=[FieldError("quantity", "須為正數，最多三位小數")],
            )
        if reason not in REASON_LABELS:
            raise DomainError(ErrorCode.RULE_VIOLATION, "請選擇報廢原因")
        if reason == WasteReason.OTHER and not note:
            raise DomainError(
                ErrorCode.RULE_VIOLATION,
                "其他原因須填說明",
                fields=[FieldError("note", "請補充說明")],
            )
        if note and len(note) > 2000:
            raise DomainError(ErrorCode.RULE_VIOLATION, "說明最多 2000 字")

    def _require_source(self, batch_id):
        if self._repository.source_status(batch_id) != GoodsReceiptStatus.CONFIRMED:
            raise DomainError(ErrorCode.STATE_CONFLICT, "批次來源已失效，無法報廢")

    def list_requests(self, page, page_size):
        return self._repository.list_requests(page, page_size)

    def list_records(self, page, page_size):
        return self._repository.list_records(page, page_size)

    def get(self, record_id):
        record = self._repository.get(record_id)
        if record is None:
            raise DomainError(ErrorCode.NOT_FOUND, "找不到報廢紀錄")
        return record

    def batches(self, search, page, page_size):
        return self._repository.batches(search, page, page_size)

    def batch(self, batch_id):
        batch = self._repository.batch(batch_id)
        if batch is None:
            raise DomainError(ErrorCode.NOT_FOUND, "找不到批次")
        return batch
