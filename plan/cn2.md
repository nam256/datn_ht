# Nhập file sắc ký

Cửa: `gc_import` trong `backend/app/routers/lab.py`. Chỉ Lab hoặc admin. Chỉ nhận `.csv` hoặc `.xlsx`, tối đa 1 MB.

Việc đọc và ghi: `import_gc_csv` trong `backend/app/services/gc_import.py`.

Máy sắc ký không nối vào web. Người chọn file.

## Giải thuật

```python
def import_gc_csv(noi_dung_file):
    ma_bam = SHA-256 của cả file
    if bảng gc_imports đã có ma_bam:
        return trùng, không ghi thêm

    đọc tiêu đề
    if thiếu batch_no hoặc analyte hoặc value hoặc unit:
        lỗi cả file
    if quá 1000 dòng:
        lỗi cả file

    for từng dòng:
        chất chỉ được C14 hoặc tCA
        mã lô phải có thật
        if chất == "C14":
            ket_qua = evaluate_ccp1(value)      # cùng luật nhập tay
            ghi lab_tests
            ghi đè ccp1 trên lô
        if chất == "tCA":
            ket_qua = evaluate_lab_tca(value)   # không phải CCP2 của mẻ
            ghi lab_tests
        if ket_qua == "fail":
            create_capa_for_failure(...)        # cùng nguồn thì không tạo phiếu thứ hai

    ghi một dòng gc_imports: tên file, mã băm, số dòng, người nhập
```

Router chỉ commit khi không phải file trùng.

Dòng tCA không ghi `operation_records`. CCP2 chỉ chạy khi kỹ thuật gọi `add_operation` trên mẻ đang chạy.

## Xuất

PDF: `batch_release_certificate` trong `quality.py` gọi `release_certificate_pdf` trong `pdf_export.py`. Dựng lúc tải, từ lô đã ký. Không có cột lưu file.

CSV thu hồi: `export_recall_simulation_csv` trong `reports.py` đọc JSON đã lưu, không chạy lại thuật toán thu hồi.
