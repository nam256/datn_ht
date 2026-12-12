import csv
import hashlib
import io
import json
import math
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy.orm import Session

from app.models import CCPStatus, GcImport, LabTest, Material, StockBatch, Warehouse
from app.services.capa import create_capa_for_failure
from app.services.ccp import evaluate_ccp1, evaluate_lab_tca

MAX_FILE_SIZE = 1024 * 1024
MAX_ROWS = 1000
REQUIRED_COLUMNS = {"batch_no", "analyte", "value", "unit"}
OPTIONAL_COLUMNS = {"tested_at", "case"}
ALLOWED_ANALYTES = {"C14", "tCA"}
ALLOWED_CASES = {"1", "2", "3", "4", "5"}
SAMPLE_BATCH_NO = "NVL-GC-001"


class GcImportValidationError(ValueError):
    def __init__(self, errors: list[str]):
        super().__init__("Tệp không hợp lệ")
        self.errors = errors


@dataclass(frozen=True)
class ParsedGcRow:
    line: int
    batch: StockBatch
    analyte: str
    value: float
    tested_at: datetime | None
    case: str | None = None
    san_pham: str | None = None


@dataclass(frozen=True)
class GcImportResult:
    imported: int
    duplicate: bool
    sha256: str
    row_count: int
    errors: list[str]


def import_gc_csv(
    db: Session,
    *,
    content: bytes,
    filename: str,
    imported_by_id: int,
) -> GcImportResult:
    if len(content) > MAX_FILE_SIZE:
        raise GcImportValidationError(["Tệp vượt quá giới hạn 1 MB."])
    if not content:
        raise GcImportValidationError(["Tệp CSV không có dữ liệu."])

    digest = hashlib.sha256(content).hexdigest()
    existing = db.query(GcImport).filter(GcImport.sha256 == digest).first()
    if existing:
        return GcImportResult(
            imported=0,
            duplicate=True,
            sha256=digest,
            row_count=existing.row_count,
            errors=[],
        )

    rows, row_errors = _parse_and_validate(db, content, filename)
    fresh = [row for row in rows if not _already_imported(db, row)]
    if not fresh:
        if row_errors:
            raise GcImportValidationError(row_errors)
        return GcImportResult(
            imported=0,
            duplicate=True,
            sha256=digest,
            row_count=0,
            errors=[],
        )
    tests: list[tuple[LabTest, ParsedGcRow]] = []
    for row in fresh:
        if row.analyte == "C14":
            status = CCPStatus(evaluate_ccp1(row.value))
            test = LabTest(
                batch_id=row.batch.id,
                test_type="C14",
                gc_data=_gc_data(row),
                c14=row.value,
                result_status=status,
                created_by_id=imported_by_id,
                created_at=row.tested_at,
            )
            row.batch.ccp1_c14 = row.value
            row.batch.ccp1_status = status
        else:
            status = CCPStatus(evaluate_lab_tca(row.value))
            test = LabTest(
                order_id=row.batch.source_order_id,
                batch_id=row.batch.id,
                test_type="tCA",
                gc_data=_gc_data(row),
                t_ca_percent=row.value,
                result_status=status,
                created_by_id=imported_by_id,
                created_at=row.tested_at,
            )
        db.add(test)
        tests.append((test, row))

    db.flush()
    for test, _ in tests:
        if test.result_status == CCPStatus.fail:
            create_capa_for_failure(
                db,
                "lab_test",
                test.id,
                created_by_id=imported_by_id,
            )

    db.add(
        GcImport(
            filename=(filename or "gc.csv")[-255:],
            sha256=digest,
            row_count=len(fresh),
            imported_by_id=imported_by_id,
        )
    )
    db.flush()
    return GcImportResult(
        imported=len(fresh),
        duplicate=False,
        sha256=digest,
        row_count=len(fresh),
        errors=row_errors,
    )


def _gc_payload(gc_data: str | None) -> dict:
    if not gc_data:
        return {}
    try:
        payload = json.loads(gc_data)
    except json.JSONDecodeError:
        return {}
    return payload if isinstance(payload, dict) else {}


def case_from_gc_data(gc_data: str | None) -> str | None:
    case = _gc_payload(gc_data).get("case")
    if case is None or case == "":
        return None
    return str(case)


def source_line_from_gc_data(gc_data: str | None) -> int | None:
    line = _gc_payload(gc_data).get("line")
    if isinstance(line, bool):
        return None
    if isinstance(line, int):
        return line
    if isinstance(line, str) and line.isdigit():
        return int(line)
    return None


def product_from_gc_data(gc_data: str | None) -> str | None:
    product = _gc_payload(gc_data).get("san_pham")
    if isinstance(product, str) and product.strip():
        return product.strip()
    return None


def _parse_and_validate(
    db: Session, content: bytes, filename: str = ""
) -> tuple[list[ParsedGcRow], list[str]]:
    text = _content_to_text(content, filename)

    reader = csv.DictReader(io.StringIO(text, newline=""))
    headers = reader.fieldnames
    if not headers:
        raise GcImportValidationError(["Thiếu dòng tiêu đề CSV."])
    normalized_headers = [header.strip() for header in headers]
    header_set = set(normalized_headers)
    if len(header_set) != len(normalized_headers):
        raise GcImportValidationError(["Tiêu đề CSV có cột bị trùng."])
    missing = REQUIRED_COLUMNS - header_set
    if missing:
        raise GcImportValidationError([f"Thiếu cột bắt buộc: {', '.join(sorted(missing))}."])
    reader.fieldnames = normalized_headers

    raw_rows: list[tuple[int, dict[str, str | None]]] = []
    for item in reader:
        if item.get(None):
            raw_rows.append((_source_line(item, reader.line_num), item))
            continue
        if not any((value or "").strip() for key, value in item.items() if key != "_excel_row"):
            continue
        raw_rows.append((_source_line(item, reader.line_num), item))
        if len(raw_rows) > MAX_ROWS:
            raise GcImportValidationError(["Tệp vượt quá giới hạn 1.000 dòng dữ liệu."])

    if not raw_rows:
        raise GcImportValidationError(["Tệp CSV không có dòng dữ liệu."])

    batch_numbers = {
        (item.get("batch_no") or "").strip()
        for _, item in raw_rows
        if (item.get("batch_no") or "").strip()
    }
    if SAMPLE_BATCH_NO in batch_numbers:
        _ensure_sample_batch(db)
    batches = (
        db.query(StockBatch).filter(StockBatch.batch_no.in_(batch_numbers)).all()
        if batch_numbers
        else []
    )
    batches_by_no = {batch.batch_no: batch for batch in batches}

    errors: list[str] = []
    parsed: list[ParsedGcRow] = []
    for line, item in raw_rows:
        row_errors: list[str] = []
        batch_no = (item.get("batch_no") or "").strip()
        analyte = (item.get("analyte") or "").strip()
        unit = (item.get("unit") or "").strip()
        value_text = (item.get("value") or "").strip()
        tested_at_text = (item.get("tested_at") or "").strip()
        case_text = (item.get("case") or "").strip()
        san_pham = (item.get("san_pham") or "").strip() or None
        case = None
        if case_text:
            if case_text not in ALLOWED_CASES:
                row_errors.append("case chỉ nhận 1, 2, 3, 4 hoặc 5")
            else:
                case = case_text

        batch = batches_by_no.get(batch_no)
        if not batch_no:
            row_errors.append("batch_no không được để trống")
        elif batch is None:
            row_errors.append(f"không tìm thấy lô {batch_no}")
        if analyte not in ALLOWED_ANALYTES:
            row_errors.append("analyte chỉ nhận C14 hoặc tCA")
        if unit != "%":
            row_errors.append("unit phải là %")

        try:
            value = float(value_text)
            if not math.isfinite(value):
                raise ValueError
        except ValueError:
            value = 0.0
            row_errors.append("value phải là số hữu hạn")
        else:
            if value < 0:
                row_errors.append("value không được âm")

        tested_at = None
        if tested_at_text:
            try:
                tested_at = datetime.fromisoformat(tested_at_text.replace("Z", "+00:00"))
                if tested_at.tzinfo is not None:
                    tested_at = tested_at.replace(tzinfo=None)
            except ValueError:
                row_errors.append("tested_at phải theo định dạng ISO 8601")

        if row_errors:
            errors.append(f"Dòng {line}: {'; '.join(row_errors)}.")
        else:
            parsed.append(
                ParsedGcRow(
                    line=line,
                    batch=batch,
                    analyte=analyte,
                    value=value,
                    tested_at=tested_at,
                    case=case,
                    san_pham=san_pham,
                )
            )

    return parsed, errors


def _already_imported(db: Session, row: ParsedGcRow) -> bool:
    if row.tested_at is None:
        return False
    column = LabTest.c14 if row.analyte == "C14" else LabTest.t_ca_percent
    found = (
        db.query(LabTest)
        .filter(
            LabTest.batch_id == row.batch.id,
            LabTest.test_type == row.analyte,
            LabTest.created_at == row.tested_at,
            column.isnot(None),
        )
        .all()
    )
    field = "c14" if row.analyte == "C14" else "t_ca_percent"
    return any(abs(float(getattr(item, field)) - row.value) < 0.0001 for item in found)


def _gc_data(row: ParsedGcRow) -> str:
    payload: dict[str, object] = {
        "source": "gc_import",
        "line": row.line,
        "analyte": row.analyte,
        "unit": "%",
    }
    if row.case:
        payload["case"] = row.case
    if row.san_pham:
        payload["san_pham"] = row.san_pham
    return json.dumps(payload, ensure_ascii=False)


def _source_line(item: dict[str, str | None], fallback: int) -> int:
    raw = (item.get("_excel_row") or "").strip()
    if raw.isdigit():
        return int(raw)
    return fallback


def _content_to_text(content: bytes, filename: str) -> str:
    if filename.lower().endswith(".xlsx"):
        return _xlsx_to_csv(content)
    try:
        return content.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise GcImportValidationError(["Tệp phải sử dụng mã hóa UTF-8."]) from exc


def _xlsx_to_csv(content: bytes) -> str:
    try:
        from openpyxl import load_workbook
    except ImportError as exc:
        raise GcImportValidationError(
            ["Máy chủ chưa cài openpyxl nên chưa đọc được tệp Excel."]
        ) from exc
    try:
        workbook = load_workbook(io.BytesIO(content), read_only=True, data_only=True)
    except Exception as exc:
        raise GcImportValidationError(["Không đọc được tệp Excel."]) from exc
    try:
        if not workbook.sheetnames:
            raise GcImportValidationError(["Tệp Excel không có sheet dữ liệu."])
        sheet = workbook["DuLieu"] if "DuLieu" in workbook.sheetnames else workbook[workbook.sheetnames[0]]
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        header_written = False
        for excel_row, row in enumerate(sheet.iter_rows(values_only=True), start=1):
            if row is None or all(cell is None or str(cell).strip() == "" for cell in row):
                continue
            cells = [_cell_to_text(cell) for cell in row]
            if not header_written:
                writer.writerow([*cells, "_excel_row"])
                header_written = True
            else:
                writer.writerow([*cells, str(excel_row)])
        return buffer.getvalue()
    finally:
        workbook.close()


def _cell_to_text(cell: object) -> str:
    if cell is None:
        return ""
    if isinstance(cell, datetime):
        return cell.replace(tzinfo=None).isoformat(timespec="seconds")
    if isinstance(cell, float):
        if not math.isfinite(cell):
            return str(cell)
        if cell.is_integer():
            return str(int(cell))
        return f"{cell:.6f}".rstrip("0").rstrip(".")
    if isinstance(cell, int):
        return str(cell)
    return str(cell).strip()


def _ensure_sample_batch(db: Session) -> None:
    if db.query(StockBatch).filter(StockBatch.batch_no == SAMPLE_BATCH_NO).first():
        return
    material = db.query(Material).filter(Material.code == "NVL-QUE").first()
    warehouse = db.query(Warehouse).filter(Warehouse.code == "KHO-NVL").first()
    if material is None or warehouse is None:
        return
    db.add(
        StockBatch(
            batch_no=SAMPLE_BATCH_NO,
            material_id=material.id,
            warehouse_id=warehouse.id,
            quantity=0,
            receipt_note="Lô mẫu giám sát SPC — không phát sinh tồn kho",
        )
    )
    db.flush()
