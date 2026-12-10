"""Dữ liệu mẫu giám sát SPC: 5 trường hợp × C14 và t-CA, mỗi trường hợp 12 điểm."""

from __future__ import annotations

import io
from dataclasses import dataclass
from datetime import datetime, timedelta

SAMPLE_BATCH_NO = "NVL-GC-001"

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
    headers = ["batch_no", "analyte", "value", "unit", "tested_at", "case"]
    data.append(headers)
    for cell in data[1]:
        cell.font = header_font
    for row in sample_rows():
        data.append([row.batch_no, row.analyte, row.value, row.unit, row.tested_at, int(row.case)])
    for column, width in zip("ABCDEF", (16, 12, 12, 10, 22, 10), strict=True):
        data.column_dimensions[column].width = width

    guide = workbook.create_sheet("HuongDan")
    guide.append(["Trường hợp", "Dữ liệu mẫu", "Ý nghĩa"])
    for cell in guide[1]:
        cell.font = header_font
    for note in CASE_NOTES:
        guide.append(list(note))
    guide.append([])
    notes = [
        "Mỗi trường hợp có 12 điểm Chỉ số C14 và 12 điểm hàm lượng t-Cinnamic Aldehyde.",
        "Sheet DuLieu dùng để import. Cột: batch_no, analyte, value, unit, tested_at, case.",
        "Lô mẫu là NVL-GC-001. Nếu chưa có, hệ thống tạo lô tồn 0 khi import.",
        "Đường trung tâm (CL) là giá trị trung bình. UCL = trung bình + 3σ. LCL = trung bình − 3σ.",
        "Sai số là mức chênh lệch giữa giá trị đo được và giá trị trung bình của các mẫu.",
        "Vượt giới hạn kiểm soát SPC không đồng nghĩa ngay với việc sản phẩm không đạt tiêu chuẩn chất lượng.",
    ]
    for note in notes:
        guide.append([note])
    guide.column_dimensions["A"].width = 22
    guide.column_dimensions["B"].width = 36
    guide.column_dimensions["C"].width = 32

    buffer = io.BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()
