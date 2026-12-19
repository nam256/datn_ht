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
-------------------------------------------------------------------------------------------------------------
Thuật toán 7 — Nhập kết quả sắc ký từ file

File: backend/app/services/gc_import.py, hàm import_gc_csv.

1. Kiểm tra file: Chỉ cho phép Lab hoặc Admin nhập file .csv, .xlsx, dung lượng tối đa 1 MB.
2. Chống nhập trùng: Tính mã băm SHA-256 của file. Nếu file đã tồn tại thì không nhập lại.
3. Kiểm tra cấu trúc: File phải có đủ các cột mã lô, chất phân tích, giá trị và đơn vị; tối đa 1.000 dòng.
4. Kiểm tra dữ liệu: Chỉ chấp nhận hai chỉ tiêu C14 và tCA, đồng thời kiểm tra mã lô phải tồn tại.
5. Đánh giá kết quả:
   - C14: gọi evaluate_ccp1 để kiểm tra ngưỡng CCP1.
   - tCA: gọi evaluate_lab_tca để kiểm tra hàm lượng.
6. Lưu dữ liệu: Ghi kết quả vào lab_tests; riêng C14 cập nhật trạng thái CCP1 trên lô.
7. Mở CAPA: Nếu kết quả không đạt (fail), tự động tạo phiếu khắc phục, tránh tạo phiếu trùng.
8. Hoàn tất: Lưu thông tin file nhập vào bảng gc_imports. Chỉ commit khi toàn bộ file hợp lệ.

Nguyên tắc: Kiểm