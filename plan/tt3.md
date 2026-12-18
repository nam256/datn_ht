# Thuật toán 3 — Phiếu đi một chiều

File: `backend/app/services/capa.py`.

Hai hàm. `create_capa_for_failure` mở phiếu. `transition_capa` đẩy phiếu đi một bậc.

## Mở phiếu, không nhân đôi

Gọi từ bốn chỗ khi có fail: Lab lưu kết quả (`lab.py`), nhập file (`gc_import.py`), ghi nồi (`production.py`), An toàn thực phẩm từ chối lô (`quality.py`).

```python
def create_capa_for_failure(nguon, id_nguon):
    cu = tìm phiếu cùng nguồn, cùng id, trạng thái khác "closed"
    if cu:
        return cu                 # gửi lại không tạo phiếu thứ hai
    tạo phiếu status = "open"
    hạn = hôm nay + 14 ngày
```

## Đi bậc

Chỉ một bước kế:

```text
open → investigating → action_pending → verification → closed
```

```python
def transition_capa(phieu, bac_moi, user):
    if bậc kế của phieu.status không phải bac_moi:
        lỗi 400

    if sang "investigating" mà chưa có nguyên nhân:
        lỗi
    if sang "action_pending":
        phải đã chọn cách xử lý
        áp dụng cách xử lý ngay lúc này     # chưa đợi đóng
    if sang "verification":
        phải có nguyên nhân, việc đã làm, câu xác minh
        chỉ An toàn thực phẩm
    if sang "closed":
        phải có mã kết quả và đủ các mục trên
        ghi người đóng, giờ đóng

    phieu.status = bac_moi
```

Lab hoặc kỹ thuật làm hai bậc đầu. An toàn thực phẩm xác minh và đóng.

## Bốn cách xử lý sửa dữ liệu thật

Hàm `_apply_disposition`:

- Kiểm lại: lô về trạng thái kiểm lại.
- Loại: lô về từ chối, nhả mọi giữ chỗ đang active của lô đó.
- Làm lại: tạo mẻ chưng cất lại, trạng thái nháp.
- Chấp nhận sử dụng: chỉ An toàn thực phẩm. Bật `ccp1_waived`, lô sang đã ký, ghi chữ ký. Số C14 gốc không đổi.

Mỗi cách ghi `result_ref` (mã lô hoặc số mẻ). Đóng phiếu mà chưa có mã này thì lỗi.
