from datetime import date, timedelta

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import (
    BatchStatusHistory,
    CCPStatus,
    CapaStatus,
    CorrectiveAction,
    Disposition,
    LabTest,
    Material,
    MaterialReservation,
    OperationRecord,
    OrderStatus,
    OrderType,
    ProductionOrder,
    QualityStatus,
    ReservationStatus,
    StockBatch,
    User,
    UserRole,
)
from app.core.timezone import utc_now
from app.services.audit import log_action, next_ref, short_ref
from app.services.quality_release import sign_release_approval


ALLOWED_TRANSITIONS = {
    CapaStatus.open: CapaStatus.investigating,
    CapaStatus.investigating: CapaStatus.action_pending,
    CapaStatus.action_pending: CapaStatus.verification,
    CapaStatus.verification: CapaStatus.closed,
}


def _status_value(status: CapaStatus | str) -> CapaStatus:
    return status if isinstance(status, CapaStatus) else CapaStatus(status)


def lab_source_label(source: LabTest) -> str:
    if source.batch is not None and source.batch.batch_no == "NVL-GC-001":
        place = "Lô mẫu"
    elif source.batch is not None:
        place = short_ref(source.batch.batch_no)
    elif source.order is not None:
        place = f"Mẻ {short_ref(source.order.order_no)}"
    else:
        place = "Kiểm nghiệm"
    if source.c14 is not None:
        return f"{place} · chỉ số C14 {float(source.c14):g}"
    if source.t_ca_percent is not None:
        return f"{place} · hàm lượng {float(source.t_ca_percent):g}%"
    return place


def describe_capa_source(db: Session, source_type: str | None, source_id: int | None) -> str:
    kind = source_type or ""
    if kind == "lab_test" and source_id:
        source = db.query(LabTest).filter(LabTest.id == source_id).first()
        if source:
            return lab_source_label(source)
        return "Kiểm nghiệm"
    if kind == "operation_record" and source_id:
        source = db.query(OperationRecord).filter(OperationRecord.id == source_id).first()
        if source is not None and source.order is not None:
            return f"Mẻ {short_ref(source.order.order_no)}"
        return "Mẻ sản xuất"
    if kind in {"stock_batch", "quality_rejection"} and source_id:
        batch = db.query(StockBatch).filter(StockBatch.id == source_id).first()
        if batch:
            return short_ref(batch.batch_no)
        return "Lô"
    if kind in {"inventory", "system"}:
        return "Tồn kho"
    return "Khác"


def _source_details(
    db: Session,
    source_type: str,
    source_id: int,
) -> tuple[str, str, int | None]:
    if source_type == "lab_test":
        source = db.query(LabTest).filter(LabTest.id == source_id).first()
        if not source:
            raise HTTPException(status_code=404, detail="Không tìm thấy kết quả kiểm nghiệm")
        if source.result_status != CCPStatus.fail:
            raise HTTPException(status_code=400, detail="Chỉ kết quả kiểm nghiệm không đạt mới tạo CAPA")
        label = lab_source_label(source)
        return (
            f"Khắc phục {label}",
            f"{label} không đạt",
            source.created_by_id,
        )
    if source_type == "operation_record":
        source = db.query(OperationRecord).filter(OperationRecord.id == source_id).first()
        if not source:
            raise HTTPException(status_code=404, detail="Không tìm thấy bản ghi vận hành")
        if source.ccp2_status != CCPStatus.fail:
            raise HTTPException(status_code=400, detail="Chỉ bản ghi CCP2 không đạt mới tạo CAPA")
        order_no = short_ref(source.order.order_no) if source.order is not None else f"mẻ {source.order_id}"
        return (
            f"Khắc phục mẻ {order_no}",
            f"Mẻ {order_no} không đạt nhiệt độ hoặc hàm lượng",
            source.created_by_id,
        )
    if source_type == "stock_batch":
        source = db.query(StockBatch).filter(StockBatch.id == source_id).first()
        if not source:
            raise HTTPException(status_code=404, detail="Không tìm thấy lô")
        if source.quality_status != QualityStatus.rejected:
            raise HTTPException(status_code=400, detail="Chỉ lô bị ATTP từ chối mới tạo CAPA")
        return (
            f"Khắc phục lô {source.batch_no}",
            f"Lô {source.batch_no} bị ATTP từ chối giải phóng",
            None,
        )
    raise HTTPException(status_code=400, detail="Nguồn CAPA không hợp lệ")


def create_capa_for_failure(
    db: Session,
    source_type: str,
    source_id: int,
    *,
    created_by_id: int | None = None,
    reason: str | None = None,
) -> CorrectiveAction:
    existing = (
        db.query(CorrectiveAction)
        .filter(
            CorrectiveAction.source_type == source_type,
            CorrectiveAction.source_id == source_id,
            CorrectiveAction.status != CapaStatus.closed,
        )
        .order_by(CorrectiveAction.id.asc())
        .first()
    )
    if existing:
        return existing

    title, default_reason, source_user_id = _source_details(db, source_type, source_id)
    actor_id = created_by_id or source_user_id
    if actor_id is None:
        raise HTTPException(status_code=400, detail="CAPA cần người khởi tạo")

    capa = CorrectiveAction(
        entity_type=source_type,
        entity_id=source_id,
        title=title,
        source_type=source_type,
        source_id=source_id,
        reason=reason or default_reason,
        due_date=date.today() + timedelta(days=14),
        status=CapaStatus.open,
        created_by_id=actor_id,
    )
    db.add(capa)
    db.flush()
    return capa


def _capa_batch(db: Session, capa: CorrectiveAction) -> StockBatch | None:
    kind = capa.source_type or capa.entity_type
    source_id = capa.source_id or capa.entity_id
    if kind in {"stock_batch", "quality_rejection"} and source_id:
        return db.query(StockBatch).filter(StockBatch.id == source_id).first()
    if kind == "lab_test" and source_id:
        test = db.query(LabTest).filter(LabTest.id == source_id).first()
        if test is not None and test.batch_id:
            return db.query(StockBatch).filter(StockBatch.id == test.batch_id).first()
    if kind == "operation_record" and source_id:
        record = db.query(OperationRecord).filter(OperationRecord.id == source_id).first()
        if record is not None and record.order is not None and record.order.output_batch_id:
            return db.query(StockBatch).filter(StockBatch.id == record.order.output_batch_id).first()
    return None


def _source_order(db: Session, capa: CorrectiveAction) -> ProductionOrder | None:
    kind = capa.source_type or capa.entity_type
    source_id = capa.source_id or capa.entity_id
    if kind == "operation_record" and source_id:
        record = db.query(OperationRecord).filter(OperationRecord.id == source_id).first()
        if record is not None:
            return record.order
    return None


def _force_quality(db: Session, batch: StockBatch, target: QualityStatus, user: User, note: str) -> None:
    previous = batch.quality_status
    batch.quality_status = target
    db.add(
        BatchStatusHistory(
            batch_id=batch.id,
            from_status=previous,
            to_status=target,
            reason="CAPA",
            note=note,
            changed_by_id=user.id,
        )
    )


def _remember(capa: CorrectiveAction, ref: str, sentence: str) -> None:
    capa.result_ref = ref
    if not capa.action_taken:
        capa.action_taken = sentence


def _apply_retest_or_reject(db: Session, capa: CorrectiveAction, user: User, reject: bool) -> None:
    batch = _capa_batch(db, capa)
    if batch is None:
        raise HTTPException(status_code=400, detail="Không có lô để xử lý.")
    if reject:
        _force_quality(db, batch, QualityStatus.rejected, user, "Loại bỏ theo hồ sơ khắc phục")
        reservations = (
            db.query(MaterialReservation)
            .filter(
                MaterialReservation.batch_id == batch.id,
                MaterialReservation.status == ReservationStatus.active,
            )
            .all()
        )
        for row in reservations:
            row.status = ReservationStatus.released
        _remember(capa, batch.batch_no, f"Đã loại lô {short_ref(batch.batch_no)}.")
        return
    _force_quality(db, batch, QualityStatus.retest, user, "Kiểm nghiệm lại theo hồ sơ khắc phục")
    _remember(capa, batch.batch_no, f"Đưa lô {short_ref(batch.batch_no)} về kiểm nghiệm lại.")


def _apply_redistill(db: Session, capa: CorrectiveAction, user: User) -> None:
    product = db.query(Material).filter(Material.code == "TP-TCA", Material.is_active.is_(True)).first()
    crude = db.query(Material).filter(Material.code == "BTP-THO", Material.is_active.is_(True)).first()
    if product is None or crude is None:
        raise HTTPException(status_code=400, detail="Chưa cấu hình TP-TCA hoặc BTP-THO")
    source_order = _source_order(db, capa)
    chosen: StockBatch | None = None
    if source_order is not None and source_order.output_batch_id:
        output = db.query(StockBatch).filter(StockBatch.id == source_order.output_batch_id).first()
        if output is not None and output.material_id == crude.id:
            if output.quality_status != QualityStatus.released:
                raise HTTPException(
                    status_code=400,
                    detail=f"Lô {output.batch_no} chưa được giải phóng, chưa chưng cất lại được.",
                )
            if float(output.quantity) <= 0:
                raise HTTPException(status_code=400, detail=f"Lô {output.batch_no} hết tồn.")
            chosen = output
    if chosen is None:
        chosen = (
            db.query(StockBatch)
            .filter(
                StockBatch.material_id == crude.id,
                StockBatch.quality_status == QualityStatus.released,
                StockBatch.quantity > 0,
            )
            .order_by(StockBatch.created_at.asc())
            .first()
        )
    if chosen is None:
        raise HTTPException(
            status_code=400,
            detail="Chưa có lô thành phẩm thô đã giải phóng để chưng cất lại.",
        )
    order_no = next_ref("SX", db, ProductionOrder, "order_no")
    order = ProductionOrder(
        order_no=order_no,
        product_material_id=product.id,
        planned_qty=float(chosen.quantity),
        order_type=OrderType.redistill,
        status=OrderStatus.draft,
        created_by_id=user.id,
    )
    db.add(order)
    db.flush()
    log_action(
        db,
        user,
        "CREATE",
        "production_order",
        order_no,
        f"Chưng cất lại từ lô {chosen.batch_no}",
    )
    _remember(capa, order.order_no, f"Đã tạo mẻ chưng cất lại {short_ref(order.order_no)}.")


def _apply_use_as_is(db: Session, capa: CorrectiveAction, user: User) -> None:
    if user.role not in (UserRole.attp, UserRole.admin):
        raise HTTPException(status_code=403, detail="Chỉ an toàn thực phẩm được chấp nhận sử dụng")
    if not (capa.verification_note and capa.verification_note.strip()):
        raise HTTPException(status_code=400, detail="Phải ghi lý do chấp nhận sử dụng.")
    batch = _capa_batch(db, capa)
    if batch is None:
        raise HTTPException(status_code=400, detail="Không có lô để chấp nhận sử dụng.")
    batch.ccp1_waived = True
    _force_quality(db, batch, QualityStatus.released, user, capa.verification_note.strip())
    sign_release_approval(db, batch, user, capa.created_by_id)
    _remember(capa, batch.batch_no, f"Chấp nhận sử dụng lô {short_ref(batch.batch_no)}. Số đo giữ nguyên.")


def _apply_disposition(db: Session, capa: CorrectiveAction, user: User) -> None:
    if capa.disposition == Disposition.retest:
        _apply_retest_or_reject(db, capa, user, reject=False)
    elif capa.disposition == Disposition.reject:
        _apply_retest_or_reject(db, capa, user, reject=True)
    elif capa.disposition == Disposition.rework:
        _apply_redistill(db, capa, user)
    elif capa.disposition == Disposition.use_as_is:
        _apply_use_as_is(db, capa, user)
    else:
        raise HTTPException(status_code=400, detail="Cách xử lý không hợp lệ.")


def transition_capa(
    db: Session,
    capa: CorrectiveAction,
    to_status: CapaStatus,
    user: User,
    *,
    root_cause: str | None = None,
    action_taken: str | None = None,
    due_date: date | None = None,
    disposition: Disposition | None = None,
    verification_note: str | None = None,
) -> CorrectiveAction:
    current = _status_value(capa.status)
    if ALLOWED_TRANSITIONS.get(current) != to_status:
        raise HTTPException(
            status_code=400,
            detail=f"Không thể chuyển CAPA từ {current.value} sang {to_status.value}",
        )

    chosen = disposition if disposition is not None else capa.disposition
    if to_status == CapaStatus.action_pending and chosen == Disposition.use_as_is:
        if user.role not in (UserRole.attp, UserRole.admin):
            raise HTTPException(status_code=403, detail="Chỉ an toàn thực phẩm được chấp nhận sử dụng")
    elif current in (CapaStatus.open, CapaStatus.investigating):
        if user.role not in (UserRole.lab, UserRole.ky_thuat, UserRole.admin):
            raise HTTPException(status_code=403, detail="Chỉ Lab hoặc Kỹ thuật được cập nhật CAPA")
    else:
        if user.role not in (UserRole.attp, UserRole.admin):
            raise HTTPException(status_code=403, detail="Chỉ ATTP được xác minh và đóng CAPA")

    if root_cause is not None:
        capa.root_cause = root_cause.strip() or None
    if action_taken is not None:
        capa.action_taken = action_taken.strip() or None
    if due_date is not None:
        capa.due_date = due_date
    if disposition is not None:
        capa.disposition = disposition
    if verification_note is not None:
        capa.verification_note = verification_note.strip() or None

    now = utc_now().replace(tzinfo=None)
    if to_status == CapaStatus.investigating and not (capa.root_cause and capa.root_cause.strip()):
        raise HTTPException(status_code=400, detail="Phải ghi nguyên nhân trước khi bắt đầu điều tra.")
    if to_status == CapaStatus.action_pending:
        if capa.disposition is None:
            raise HTTPException(status_code=400, detail="Phải chọn cách xử lý.")
        _apply_disposition(db, capa, user)
    if to_status == CapaStatus.verification:
        if not capa.root_cause or not capa.action_taken:
            raise HTTPException(
                status_code=400,
                detail="Cần nguyên nhân gốc và hành động khắc phục trước khi xác minh",
            )
        if not capa.verification_note:
            raise HTTPException(status_code=400, detail="ATTP phải nhập nội dung xác minh")
        capa.verified_by_id = user.id
        capa.verified_at = now

    if to_status == CapaStatus.closed:
        if not capa.result_ref:
            raise HTTPException(status_code=400, detail="Chưa xử lý lô hoặc mẻ, chưa đóng hồ sơ được.")
        if not all(
            (
                capa.root_cause,
                capa.action_taken,
                capa.disposition,
                capa.verification_note,
                capa.verified_by_id,
                capa.verified_at,
            )
        ):
            raise HTTPException(
                status_code=400,
                detail="Không thể đóng CAPA khi thiếu nguyên nhân, hành động, disposition hoặc xác minh",
            )
        if capa.disposition == Disposition.use_as_is:
            if user.role != UserRole.attp or not capa.verification_note.strip():
                raise HTTPException(
                    status_code=400,
                    detail="use_as_is yêu cầu ATTP ghi rõ justification",
                )
        capa.closed_by_id = user.id
        capa.closed_at = now

    capa.status = to_status
    log_action(
        db,
        user,
        "CAPA_TRANSITION",
        "corrective_action",
        str(capa.id),
        f"{current.value} → {to_status.value}",
    )
    return capa
