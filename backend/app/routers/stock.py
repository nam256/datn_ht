import asyncio
import json
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.security import get_current_user, get_stream_user, require_roles
from app.database import get_db
from app.models import (
    CCPStatus,
    CapaStatus,
    CorrectiveAction,
    Disposition,
    Material,
    MaterialReservation,
    MaterialType,
    MovementType,
    OperationRecord,
    OrderStatus,
    ProductionOrder,
    PurchaseRequest,
    PurchaseRequestStatus,
    QualityStatus,
    ReservationStatus,
    StockBatch,
    StockMovement,
    Supplier,
    User,
    UserRole,
    Warehouse,
)
from app.schemas import (
    AlertFeed,
    DashboardCharts,
    DashboardSummary,
    DashboardWatchItem,
    FefoAllocationOut,
    InventoryItem,
    PurchaseRequestCreate,
    PurchaseRequestOut,
    StockBatchOut,
    StockIssueCreate,
    StockMovementOut,
    StockReceiptCreate,
    SupplierCreate,
    SupplierOut,
)
from app.services.alerts import build_alert_feed
from app.services.live import announce, subscribe, unsubscribe
from app.services.audit import log_action, next_ref, short_ref
from app.services.fefo import active_reserved_subquery, suggest_fefo
from app.services.gc_sample import SAMPLE_BATCH_NO
from app.services.inventory_report import monthly_stock_flow, stock_status_mix, summarize_inventory

router = APIRouter(prefix="/stock", tags=["stock"])
suppliers_router = APIRouter(prefix="/suppliers", tags=["suppliers"])
dashboard_router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@suppliers_router.get("", response_model=list[SupplierOut])
def list_suppliers(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(Supplier).filter(Supplier.is_active.is_(True)).all()


@suppliers_router.post("", response_model=SupplierOut, status_code=201)
def create_supplier(
    data: SupplierCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(UserRole.admin, UserRole.thu_kho)),
):
    if db.query(Supplier).filter(Supplier.code == data.code).first():
        raise HTTPException(status_code=400, detail="Mã NCC đã tồn tại")
    item = Supplier(**data.model_dump())
    db.add(item)
    log_action(db, user, "CREATE", "supplier", detail=data.code)
    db.commit()
    db.refresh(item)
    return item


@router.post("/receipts", response_model=StockBatchOut, status_code=201)
def stock_receipt(
    data: StockReceiptCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(UserRole.admin, UserRole.thu_kho)),
):
    purchase = None
    if data.purchase_request_id:
        purchase = db.query(PurchaseRequest).filter(PurchaseRequest.id == data.purchase_request_id).first()
        if not purchase:
            raise HTTPException(status_code=404, detail="Không tìm thấy phiếu mua")
        if purchase.status != PurchaseRequestStatus.approved:
            raise HTTPException(status_code=400, detail="Chỉ phiếu đã duyệt mới được nhập kho.")
        material = db.query(Material).filter(Material.id == purchase.material_id).first()
        quantity = float(purchase.requested_qty)
    else:
        material = db.query(Material).filter(Material.id == data.material_id).first()
        quantity = float(data.quantity)
    if not material:
        raise HTTPException(status_code=404, detail="Không tìm thấy vật tư")
    if purchase is not None and material.type != MaterialType.NVL:
        raise HTTPException(status_code=400, detail="Phiếu mua chỉ nhập nguyên liệu.")
    warehouse = db.query(Warehouse).filter(Warehouse.id == data.warehouse_id).first()
    if not warehouse:
        raise HTTPException(status_code=404, detail="Không tìm thấy kho")

    kind = material.type.value if hasattr(material.type, "value") else str(material.type)
    prefix = kind if kind in {"NVL", "BTP", "TP"} else "NVL"
    batch_no = (data.batch_no or "").strip() or next_ref(prefix, db, StockBatch, "batch_no")
    if db.query(StockBatch).filter(StockBatch.batch_no == batch_no).first():
        raise HTTPException(status_code=400, detail="Mã lô đã tồn tại")

    batch = StockBatch(
        batch_no=batch_no,
        material_id=material.id,
        supplier_id=data.supplier_id,
        warehouse_id=data.warehouse_id,
        quantity=quantity,
        ccp1_c14=None,
        ccp1_status=CCPStatus.pending,
        quality_status=QualityStatus.quarantine,
        mfg_date=data.mfg_date,
        expiry_date=data.expiry_date,
        receipt_note=data.notes,
    )
    db.add(batch)
    db.flush()

    ref = next_ref("PN", db, StockMovement)
    movement = StockMovement(
        movement_type=MovementType.IN,
        batch_id=batch.id,
        quantity=quantity,
        reference_no=ref,
        notes=data.notes,
        created_by_id=user.id,
    )
    db.add(movement)
    log_action(
        db,
        user,
        "RECEIPT",
        "stock_batch",
        batch_no,
        f"Nhập {quantity:g} kg — CCP1: {batch.ccp1_status.value}",
    )
    if purchase is not None:
        purchase.status = PurchaseRequestStatus.received
        purchase.batch_id = batch.id
    db.commit()
    db.refresh(batch)
    announce("receipt", "/quality")
    return StockBatchOut.model_validate(batch).model_copy(update={"material_code": material.code})


@router.post("/issues", response_model=StockMovementOut, status_code=201)
def stock_issue(
    data: StockIssueCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(UserRole.admin, UserRole.thu_kho, UserRole.ky_thuat)),
):
    batch = db.query(StockBatch).filter(StockBatch.id == data.batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Không tìm thấy lô")
    active_reserved = (
        db.query(MaterialReservation)
        .filter(
            MaterialReservation.batch_id == batch.id,
            MaterialReservation.status == ReservationStatus.active,
        )
        .all()
    )
    available = float(batch.quantity) - sum(float(item.quantity) for item in active_reserved)
    if available < data.quantity:
        raise HTTPException(status_code=400, detail="Tồn khả dụng của lô không đủ")
    if batch.quality_status != QualityStatus.released:
        raise HTTPException(status_code=400, detail="Lô chưa được ATTP giải phóng — không được xuất")
    if batch.ccp1_status != CCPStatus.pass_ and not batch.ccp1_waived:
        raise HTTPException(status_code=400, detail="Lô chưa đạt CCP1 — không được xuất")
    if batch.expiry_date and batch.expiry_date < date.today():
        raise HTTPException(status_code=400, detail="Lô đã hết hạn — không được xuất")

    batch.quantity = float(batch.quantity) - data.quantity
    ref = next_ref("PX", db, StockMovement)
    movement = StockMovement(
        movement_type=MovementType.OUT,
        batch_id=batch.id,
        quantity=data.quantity,
        reference_no=ref,
        production_order_id=data.production_order_id,
        notes=data.notes,
        created_by_id=user.id,
    )
    db.add(movement)
    log_action(
        db,
        user,
        "ISSUE",
        "stock_batch",
        batch.batch_no,
        f"Xuất {float(data.quantity)} kg — phiếu {ref}",
    )
    db.commit()
    db.refresh(movement)
    return StockMovementOut(
        id=movement.id,
        movement_type=movement.movement_type,
        batch_id=movement.batch_id,
        quantity=float(movement.quantity),
        reference_no=movement.reference_no,
        notes=movement.notes,
        production_order_id=movement.production_order_id,
        created_at=movement.created_at.isoformat(),
    )


@router.get("/movements", response_model=list[StockMovementOut])
def list_movements(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    rows = db.query(StockMovement).order_by(StockMovement.created_at.desc()).limit(100).all()
    return [
        StockMovementOut(
            id=m.id,
            movement_type=m.movement_type,
            batch_id=m.batch_id,
            quantity=float(m.quantity),
            reference_no=m.reference_no,
            notes=m.notes,
            production_order_id=m.production_order_id,
            created_at=m.created_at.isoformat(),
        )
        for m in rows
    ]


def _purchase_out(db: Session, req: PurchaseRequest, material: Material | None = None) -> PurchaseRequestOut:
    if material is None:
        material = db.query(Material).filter(Material.id == req.material_id).first()
    batch_no = None
    if req.batch_id:
        batch = db.query(StockBatch).filter(StockBatch.id == req.batch_id).first()
        batch_no = batch.batch_no if batch else None
    return PurchaseRequestOut(
        id=req.id,
        material_id=req.material_id,
        material_code=material.code if material else "",
        material_name=material.name if material else "",
        requested_qty=float(req.requested_qty),
        reason=req.reason,
        status=req.status,
        batch_id=req.batch_id,
        batch_no=batch_no,
        created_at=req.created_at.isoformat(),
    )


@router.get("/purchase-requests", response_model=list[PurchaseRequestOut])
def list_purchase_requests(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    rows = db.query(PurchaseRequest).order_by(PurchaseRequest.created_at.desc()).limit(100).all()
    return [_purchase_out(db, row) for row in rows]


@router.post("/purchase-requests", response_model=PurchaseRequestOut, status_code=201)
def create_purchase_request(
    data: PurchaseRequestCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(UserRole.admin, UserRole.thu_kho, UserRole.ql_nm)),
):
    material = db.query(Material).filter(Material.id == data.material_id).first()
    if not material:
        raise HTTPException(status_code=404, detail="Không tìm thấy vật tư")
    req = PurchaseRequest(
        material_id=data.material_id,
        requested_qty=data.requested_qty,
        reason=data.reason,
        status=PurchaseRequestStatus.pending,
        created_by_id=user.id,
    )
    db.add(req)
    db.flush()
    log_action(
        db,
        user,
        "PURCHASE_REQ",
        "purchase_request",
        str(req.id),
        f"{material.code} — yêu cầu {float(data.requested_qty)} kg",
    )
    db.commit()
    db.refresh(req)
    announce("purchase", "/purchase")
    return _purchase_out(db, req, material)


@router.post("/purchase-requests/{request_id}/approve", response_model=PurchaseRequestOut)
def approve_purchase_request(
    request_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(UserRole.admin, UserRole.ql_nm)),
):
    req = db.query(PurchaseRequest).filter(PurchaseRequest.id == request_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Không tìm thấy phiếu mua")
    if req.status != PurchaseRequestStatus.pending:
        raise HTTPException(status_code=400, detail="Chỉ phiếu đang chờ mới được duyệt.")
    req.status = PurchaseRequestStatus.approved
    log_action(db, user, "PURCHASE_APPROVE", "purchase_request", str(req.id), "Duyệt phiếu mua")
    db.commit()
    db.refresh(req)
    return _purchase_out(db, req)


@router.post("/purchase-requests/{request_id}/cancel", response_model=PurchaseRequestOut)
def cancel_purchase_request(
    request_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    req = db.query(PurchaseRequest).filter(PurchaseRequest.id == request_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Không tìm thấy phiếu mua")
    allowed = user.role in (UserRole.admin, UserRole.ql_nm) or user.id == req.created_by_id
    if not allowed:
        raise HTTPException(status_code=403, detail="Không được hủy phiếu này.")
    if req.status not in (PurchaseRequestStatus.pending, PurchaseRequestStatus.approved):
        raise HTTPException(status_code=400, detail="Phiếu đã nhập kho hoặc đã hủy.")
    req.status = PurchaseRequestStatus.cancelled
    log_action(db, user, "PURCHASE_CANCEL", "purchase_request", str(req.id), "Hủy phiếu mua")
    db.commit()
    db.refresh(req)
    return _purchase_out(db, req)


@router.get("/inventory", response_model=list[InventoryItem])
def inventory(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return [
        InventoryItem(
            material_id=row.material_id,
            material_code=row.material_code,
            material_name=row.material_name,
            material_type=row.material_type,
            unit=row.unit,
            total_quantity=row.on_hand,
            reserved_quantity=row.reserved,
            available_quantity=row.available,
            nearest_expiry=row.nearest_expiry,
            min_stock=row.min_stock,
            low_stock=row.low_stock,
            image_url=row.image_url,
        )
        for row in summarize_inventory(db)
    ]


@router.get("/batches", response_model=list[StockBatchOut])
def list_batches(
    fifo: bool = Query(False, description="FIFO: lô cũ trước"),
    material_id: int | None = None,
    include_zero: bool = Query(False, description="Kèm lô tồn 0, dùng khi kiểm nghiệm"),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    reserved = active_reserved_subquery()
    q = (
        db.query(StockBatch, reserved.label("reserved_qty"), Material.code, Material.name)
        .outerjoin(Material, Material.id == StockBatch.material_id)
        .filter(StockBatch.batch_no != SAMPLE_BATCH_NO)
    )
    if not include_zero:
        q = q.filter(StockBatch.quantity > 0)
    if material_id:
        q = q.filter(StockBatch.material_id == material_id)
    q = q.order_by(StockBatch.created_at.asc() if fifo else StockBatch.created_at.desc())
    return [
        StockBatchOut(
            id=batch.id,
            batch_no=batch.batch_no,
            material_id=batch.material_id,
            quantity=float(batch.quantity),
            ccp1_c14=float(batch.ccp1_c14) if batch.ccp1_c14 is not None else None,
            ccp1_status=batch.ccp1_status,
            quality_status=batch.quality_status,
            mfg_date=batch.mfg_date,
            expiry_date=batch.expiry_date,
            source_order_id=batch.source_order_id,
            reserved_qty=float(reserved_qty or 0),
            available_qty=max(float(batch.quantity) - float(reserved_qty or 0), 0),
            material_code=material_code or "",
            material_name=material_name or "",
        )
        for batch, reserved_qty, material_code, material_name in q.limit(200).all()
    ]


@router.get("/fefo-suggest", response_model=list[FefoAllocationOut])
def fefo_suggest(
    material_id: int,
    qty: float = Query(gt=0),
    warehouse_id: int = 1,
    db: Session = Depends(get_db),
    _: User = Depends(
        require_roles(UserRole.admin, UserRole.thu_kho, UserRole.ky_thuat, UserRole.ql_nm)
    ),
):
    if not db.query(Material).filter(Material.id == material_id).first():
        raise HTTPException(status_code=404, detail="Không tìm thấy vật tư")
    return suggest_fefo(db, material_id, warehouse_id, qty)


def _ccp2_gap(record: OperationRecord) -> tuple[str, str]:
    temp = float(record.t_top) if record.t_top is not None else None
    percent = float(record.t_ca_percent) if record.t_ca_percent is not None else None
    if record.ccp2_status == CCPStatus.fail:
        parts: list[str] = []
        if temp is None:
            parts.append("thiếu nhiệt độ đỉnh")
        elif not (107 <= temp <= 110):
            parts.append(f"nhiệt độ đỉnh {temp:g}°C ngoài 107–110")
        if percent is None:
            parts.append("thiếu hàm lượng")
        elif percent <= 99:
            parts.append(f"hàm lượng {percent:g}% không trên 99")
        detail = ", ".join(parts) if parts else "ngoài khoảng cho phép"
        return "fail", f"Không đạt: {detail}."
    missing = []
    if temp is None:
        missing.append("nhiệt độ đỉnh")
    if percent is None:
        missing.append("hàm lượng")
    if missing:
        return "pending", "Chưa đủ: thiếu " + " và ".join(missing) + "."
    return "pending", "Chưa đủ điểm kiểm soát 2."


def _ccp_watch(db: Session) -> list[DashboardWatchItem]:
    items: list[DashboardWatchItem] = []
    oil_rows = (
        db.query(StockBatch, Material)
        .join(Material, Material.id == StockBatch.material_id)
        .filter(
            Material.type == MaterialType.NVL,
            StockBatch.batch_no != SAMPLE_BATCH_NO,
            StockBatch.quantity > 0,
            StockBatch.quality_status != QualityStatus.rejected,
            StockBatch.ccp1_waived.is_(False),
            StockBatch.ccp1_status.in_([CCPStatus.fail, CCPStatus.pending]),
        )
        .order_by(StockBatch.created_at.desc())
        .all()
    )
    for batch, material in oil_rows:
        if batch.ccp1_status == CCPStatus.fail:
            value = f"{float(batch.ccp1_c14):g}" if batch.ccp1_c14 is not None else "—"
            items.append(
                DashboardWatchItem(
                    point="CCP1",
                    ref=short_ref(batch.batch_no),
                    subject=material.name,
                    status="fail",
                    note=f"Không đạt: chỉ số C14 {value} nằm ngoài 13,02–14,39.",
                )
            )
        else:
            items.append(
                DashboardWatchItem(
                    point="CCP1",
                    ref=short_ref(batch.batch_no),
                    subject=material.name,
                    status="pending",
                    note="Chưa đủ: chưa có chỉ số C14.",
                )
            )

    reworked_orders = {
        row[0]
        for row in (
            db.query(OperationRecord.order_id)
            .join(
                CorrectiveAction,
                (CorrectiveAction.source_type == "operation_record")
                & (CorrectiveAction.source_id == OperationRecord.id),
            )
            .filter(
                CorrectiveAction.disposition == Disposition.rework,
                CorrectiveAction.result_ref.isnot(None),
            )
            .all()
        )
    }
    open_orders = [OrderStatus.running, OrderStatus.done]
    ops = (
        db.query(OperationRecord, ProductionOrder)
        .join(ProductionOrder, ProductionOrder.id == OperationRecord.order_id)
        .filter(
            ProductionOrder.status.in_(open_orders),
            OperationRecord.ccp2_status.in_([CCPStatus.fail, CCPStatus.pending]),
        )
        .order_by(OperationRecord.created_at.desc())
        .all()
    )
    orders_with_gap = set()
    for record, order in ops:
        if order.id in reworked_orders:
            continue
        orders_with_gap.add(order.id)
        status, note = _ccp2_gap(record)
        items.append(
            DashboardWatchItem(
                point="CCP2",
                ref=short_ref(order.order_no),
                subject="Mẻ sản xuất",
                status=status,
                note=note,
            )
        )

    orders = (
        db.query(ProductionOrder)
        .filter(ProductionOrder.status.in_(open_orders))
        .order_by(ProductionOrder.created_at.desc())
        .all()
    )
    for order in orders:
        if order.id in orders_with_gap or order.id in reworked_orders:
            continue
        records = db.query(OperationRecord).filter(OperationRecord.order_id == order.id).all()
        if any(row.ccp2_status == CCPStatus.pass_ for row in records):
            continue
        items.append(
            DashboardWatchItem(
                point="CCP2",
                ref=short_ref(order.order_no),
                subject="Mẻ sản xuất",
                status="pending",
                note="Chưa đủ: chưa ghi nhiệt độ đỉnh và hàm lượng.",
            )
        )
    return items


@dashboard_router.get("/summary", response_model=DashboardSummary)
def dashboard_summary(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    materials_count = db.query(Material).filter(Material.is_active.is_(True)).count()
    batches = db.query(StockBatch).all()
    total = sum(float(b.quantity) for b in batches)
    low = 0
    for m in db.query(Material).filter(Material.is_active.is_(True)).all():
        mat_total = sum(float(b.quantity) for b in batches if b.material_id == m.id)
        if mat_total < float(m.min_stock):
            low += 1
    watch = _ccp_watch(db)
    pending = sum(1 for row in watch if row.point == "CCP1" and row.status == "pending")
    fail = sum(1 for row in watch if row.point == "CCP1" and row.status == "fail")
    running = db.query(ProductionOrder).filter(ProductionOrder.status == OrderStatus.running).count()
    done = db.query(ProductionOrder).filter(ProductionOrder.status == OrderStatus.done).count()
    ccp2_fail = sum(1 for row in watch if row.point == "CCP2" and row.status == "fail")
    ccp2_pending = sum(1 for row in watch if row.point == "CCP2" and row.status == "pending")
    overdue_capa_count = (
        db.query(CorrectiveAction)
        .filter(
            CorrectiveAction.status != CapaStatus.closed,
            CorrectiveAction.due_date < date.today(),
        )
        .count()
    )
    return DashboardSummary(
        material_count=materials_count,
        batch_count=len(batches),
        total_stock_kg=total,
        low_stock_items=low,
        ccp_pending=pending,
        ccp_fail=fail,
        orders_running=running,
        orders_done=done,
        ccp2_fail=ccp2_fail,
        ccp2_pending=ccp2_pending,
        overdue_capa_count=overdue_capa_count,
        watch=watch,
    )


@dashboard_router.get("/charts", response_model=DashboardCharts)
def dashboard_charts(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return DashboardCharts(stock_mix=stock_status_mix(db), months=monthly_stock_flow(db))


@dashboard_router.get("/alerts", response_model=AlertFeed)
def dashboard_alerts(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Cảnh báo hiện tại theo vai trò — không lưu lịch sử, tự hết khi xử lý xong."""
    return build_alert_feed(db, user)


@dashboard_router.get("/stream")
async def dashboard_stream(request: Request, user: User = Depends(get_stream_user)):
    """Tín hiệu ngắn cho chuông và màn đang mở. Không gửi số liệu nghiệp vụ."""
    connection_id, queue = subscribe(user.role)

    async def events():
        try:
            while True:
                if await request.is_disconnected():
                    break
                try:
                    payload = await asyncio.wait_for(queue.get(), timeout=15)
                except asyncio.TimeoutError:
                    yield ": keepalive\n\n"
                    continue
                yield f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"
        finally:
            unsubscribe(connection_id)

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "X-Accel-Buffering": "no"},
    )
