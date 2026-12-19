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
---------------------------------------------------------------------------------------------------------------
Thuật toán 3 — Quản lý phiếu khắc phục (CAPA)

File: backend/app/services/capa.py.

1. Tạo phiếu: Khi phát hiện lỗi từ Lab, nhập file, sản xuất hoặc từ chối lô, hệ thống tự động tạo phiếu CAPA. Nếu đã có phiếu cùng nguồn và chưa đóng thì sử dụng phiếu cũ, không tạo trùng.

2. Chuyển trạng thái: Phiếu chỉ được chuyển lần lượt qua 4 bước:

- open: Mở phiếu.
- investigating: Điều tra nguyên nhân.
- action_pending: Chọn và thực hiện biện pháp xử lý.
- verification: Kiểm tra xác minh.
- closed: Đóng phiếu.

3. Kiểm tra điều kiện: Mỗi bước phải đáp ứng thông tin bắt buộc như nguyên nhân, cách xử lý và nội dung xác minh. Không được bỏ qua bước.

4. Phân quyền: Lab hoặc kỹ thuật xử lý các bước đầu; An toàn thực phẩm thực hiện xác minh và đóng phiếu.

5. Áp dụng biện pháp: Có 4 cách xử lý: kiểm lại lô, loại lô, làm lại mẻ hoặc chấp nhận sử dụng theo quyền An toàn thực phẩm.

6. Hoàn tất: Ghi mã kết quả xử lý (result_ref), người đóng và thời gian đóng phiếu.

Nguyên tắc: Không tạo phiếu trùng, không chuyển trạng thái tùy ý, phải thực hiện biện pháp xử lý và xác minh trước khi đóng CAPA.