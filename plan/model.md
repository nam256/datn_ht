# Model là các bảng

File: `backend/app/models.py`. Mỗi class là một bảng. Không có file học, không có trọng số.

Lô `StockBatch` đứng giữa. Bảng khác chỉ giữ id của lô, không chép số lượng đi chỗ khác.

## Trên một lô, cột nào thuật toán đụng

```text
quantity          hàng đang có. Giảm khi chạy mẻ, không giảm khi mới duyệt
quality_status    bậc giữ-ký. Lô mới = quarantine
ccp1_c14          số C14 mới nhất
ccp1_status       pending / pass / fail. Lô mới = pending
ccp1_waived       true chỉ khi chấp nhận sử dụng. Số C14 không bị sửa
expiry_date       FEFO sắp theo cột này
source_order_id   lô thành phẩm sinh từ mẻ nào
```

Không có cột “còn dùng được”. Mỗi lần tính thì lấy `quantity` trừ các giữ chỗ đang active.

Không có cột CCP2 trên lô. CCP2 nằm ở `OperationRecord` của mẻ.

## Bảng xung quanh, mỗi bảng một việc

```text
LabTest                  một lần nhập số, kèm pass/fail
OperationRecord          một lần ghi nồi, kèm ccp2_status
BatchStatusHistory       một lần đổi bậc, chỉ thêm
QualityApproval          một lần gửi ký. Ký rồi thì có người ký và giờ ký
CorrectiveAction         một phiếu CAPA. Khóa chống trùng là source_type + source_id
ProductionOrder          một mẻ. Xong thì output_batch_id trỏ lô ra
MaterialReservation      kg đã hứa. active → consumed khi chạy, hoặc released khi hủy
ProductionMaterialUsage  lô đã đổ vào mẻ. Cạnh của cây thu hồi
StockMovement            một phiếu nhập hoặc xuất. Không dùng để chọn lô FEFO
GcImport                 một file đã nhập, khóa bằng sha256
RecallSimulation         một lần diễn tập, kết quả để dạng JSON
AssistantQueryLog        câu hỏi và tên hàm chat đã gọi
```

Thuật toán ở `ccp.py`, `quality_release.py`, `capa.py`, `fefo.py`, `recall.py` đọc và ghi đúng các bảng này.
