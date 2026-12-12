"""Dữ liệu mẫu giám sát SPC: 5 trường hợp × C14 và t-CA, mỗi trường hợp 12 điểm."""

from __future__ import annotations

import io
from dataclasses import dataclass
from datetime import datetime, timedelta

SAMPLE_BATCH_NO = "NVL-GC-001"
SAMPLE_PRODUCT = "Tinh dầu quế (NVL-QUE)"

# Giá trị nằm trong ngưỡng chất lượng (C14 13,02–14,39; t-CA > 99) nhưng
# đủ tách để biểu đồ SPC phân biệt ổn định, gần giới hạn và vượt UCL/LCL.
CASE_VALUES: dict[str, dict[str, list[float]]] = {
    "1": {
        "C14": [13.50, 13.51, 13.49, 13.50, 13.50, 13.51, 13.49, 13.50, 13.50, 13.51, 13.49, 13.50],
        "tCA": [99.70, 99.71, 99.69, 99.70, 99.70, 99.71, 99.69, 99.70, 99.70, 99.71, 99.69, 99.70],
    },
    "2": {
        "C14": [13.42, 13.58, 13.44, 13.56, 13.46, 13.55, 13.43, 13.54, 13.47, 13.53, 13.45, 13.52],
        "tCA": [99.62, 99.78, 99.64, 99.76, 99.66, 99.75, 99.63, 99.74, 99.67, 99.73, 99.65, 99.72],
    },
    "3": {
        "C14": [13.40, 13.42, 13.44, 13.46, 13.48, 13.50, 13.52, 13.50, 13.48, 13.50, 13.49, 13.56],
        "tCA": [99.60, 99.62, 99.64, 99.66, 99.68, 99.70, 99.72, 99.70, 99.68, 99.70, 99.69, 99.76],
    },
    "4": {
        "C14": [13.50, 13.51, 13.49, 13.50, 13.50, 13.51, 13.49, 13.50, 13.50, 13.51, 13.49, 14.15],
        "tCA": [99.70, 99.71, 99.69, 99.70, 99.70, 99.71, 99.69, 99.70, 99.70, 99.71, 99.69, 99.98],
    },
    "5": {
        "C14": [13.50, 13.49, 13.51, 13.50, 13.50, 13.49, 13.51, 13.50, 13.50, 13.49, 13.51, 13.08],
        "tCA": [99.70, 99.69, 99.71, 99.70, 99.70, 99.69, 99.71, 99.70, 99.70, 99.69, 99.71, 99.20],
    },
}

CASE_NOTES = [
    ("1", "Giá trị ổn định", "Nằm trong giới hạn kiểm soát"),
    ("2", "Giá trị dao động nhẹ", "Biến động bình thường"),
    ("3", "Giá trị gần giới hạn", "Cần theo dõi"),
    ("4", "Giá trị vượt giới hạn trên", "Cảnh báo bất thường"),
    ("5", "Giá trị thấp hơn giới hạn dưới", "Cảnh báo bất thường"),
]


@dataclass(frozen=True)
class SampleRow:
    batch_no: str
    analyte: str
    value: float
    unit: str
    tested_at: str
    case: str


def sample_rows() -> list[SampleRow]:
    start = datetime(2026, 10, 1, 8, 0, 0)
    rows: list[SampleRow] = []
    index = 0
    for case_id, series in CASE_VALUES.items():
        for c14, t_ca in zip(series["C14"], series["tCA"], strict=True):
            tested_at = (start + timedelta(minutes=10 * index)).strftime("%Y-%m-%dT%H:%M:%S")
            index += 1
            rows.append(SampleRow(SAMPLE_BATCH_NO, "C14", c14, "%", tested_at, case_id))
            rows.append(SampleRow(SAMPLE_BATCH_NO, "tCA", t_ca, "%", tested_at, case_id))
    return rows


def build_sample_workbook() -> bytes:
    from openpyxl import Workbook
    from openpyxl.styles import Font

    workbook = Workbook()
    data = workbook.active
    data.title = "DuLieu"
    header_font = Font(bold=True)
    headers = ["batch_no", "san_pham", "analyte", "value", "unit", "tested_at", "case"]
    data.append(headers)
    for cell in data[1]:
        cell.font = header_font
    for row in sample_rows():
        data.append(
            [row.batch_no, SAMPLE_PRODUCT, row.analyte, row.value, row.unit, row.tested_at, int(row.case)]
        )
    for column, width in zip("ABCDEFG", (16, 28, 12, 12, 10, 22, 10), strict=True):
        data.column_dimensions[column].width = width

    guide = workbook.create_sheet("HuongDan")
    guide.append(["Cột", "Nghĩa khi mở file"])
    for cell in guide[1]:
        cell.font = header_font
    for note in [
        ("batch_no", "Số lô. Cả file mẫu là một lô: NVL-GC-001."),
        ("san_pham", "Sản phẩm của lô đó. File mẫu chỉ có tinh dầu quế, mã NVL-QUE. Không có thành phẩm TP-TCA."),
        ("analyte", "Chỉ tiêu. C14 là chỉ số dầu quế. tCA là hàm lượng thành phần chính, đơn vị %."),
        ("value", "Số đo."),
        ("unit", "Phải là %."),
        ("tested_at", "Thời điểm đo."),
        ("case", "Trường hợp vẽ biểu đồ: 1 ổn định, 2 dao động nhẹ, 3 gần giới hạn, 4 vượt trên, 5 dưới giới hạn."),
    ]:
        guide.append(list(note))
    guide.append([])
    guide.append(["Trường hợp", "Dữ liệu mẫu", "Ý nghĩa"])
    for note in CASE_NOTES:
        guide.append(list(note))
    guide.append([])
    notes = [
        "File này không phải danh sách nhiều sản phẩm. 120 dòng đều thuộc lô mẫu NVL-GC-001, sản phẩm tinh dầu quế.",
        "Mục đích là có đủ điểm để vẽ biểu đồ SPC. Import không tạo thành phẩm và không tăng tồn kho.",
        "Sheet DuLieu là sheet được import. Cột san_pham chỉ để đọc, phần mềm không dùng cột đó để chấm.",
        "Đường trung tâm là giá trị trung bình. Giới hạn trên = trung bình + 3 lần độ lệch chuẩn. Giới hạn dưới = trung bình − 3 lần độ lệch chuẩn.",
        "Điểm ngoài hai giới hạn là tín hiệu quá trình lệch, không tự biến dòng thành Không đạt.",
    ]
    for note in notes:
        guide.append([note])
    guide.column_dimensions["A"].width = 16
    guide.column_dimensions["B"].width = 88
    guide.column_dimensions["C"].width = 28

    buffer = io.BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()
