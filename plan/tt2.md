# Thuật toán 2 — Chỉ đi những bậc cho phép

File: `backend/app/services/quality_release.py`, hàm `transition_batch`. Nút bấm đi vào `change_batch_status` trong `backend/app/routers/quality.py`.

Ý tưởng: ghép bậc đang đứng với bậc muốn tới thành một cặp. Cặp không có trong danh sách thì dừng. Có trong danh sách thì còn phải đúng người.

## Danh sách cặp

```text
cách ly        → lấy mẫu
lấy mẫu        → đang kiểm
đang kiểm      → chờ ký, hoặc từ chối, hoặc kiểm lại
kiểm lại       → đang kiểm
chờ ký         → giải phóng, hoặc từ chối
```

Không có cặp cách ly → giải phóng. Nhảy cóc thì lỗi 400.

## Hàm làm đúng thứ tự này

```python
def transition_batch(lo, bac_muon_toi, user, ly_do, ghi_chu):
    cap = (lo.quality_status, bac_muon_toi)
    if cap không nằm trong danh sách:
        lỗi "Không thể chuyển"

    if cap là bậc của Lab và user không phải lab, admin:
        lỗi 403
    if cap là bậc ký và user không phải attp, admin:
        lỗi 403
    if cap là bậc ký mà thiếu lý do hoặc thiếu ghi chú:
        lỗi 400
    if bac_muon_toi == "chờ ký" và lo.ccp1_status != "pass":
        lỗi 400

    lo.quality_status = bac_muon_toi
    thêm một dòng lịch sử: bậc cũ, bậc mới, ai, lúc nào
    if vào chờ ký:
        tạo phiếu phê duyệt, chưa có người ký
    if giải phóng hoặc từ chối:
        điền người ký và giờ ký
```

Lịch sử chỉ thêm dòng mới, không sửa dòng cũ.

Nếu đích là từ chối, router gọi thêm mở CAPA sau khi hàm này chạy xong, cùng một lần ghi.

## PDF

`can_download_release_certificate`: lô đã giải phóng và phiếu ký đã có người ký cùng giờ ký. `release_certificate_pdf` trong `pdf_export.py` dựng file lúc bấm tải, không lưu PDF trong bảng.

Thủ kho gọi thẳng API cũng bị 403, vì luật nằm trong hàm này chứ không chỉ giấu nút.

----------------------------------------------------------------------------------------------------------
Thuật toán 2 — Kiểm soát chuyển trạng thái lô

File: quality_release.py, hàm transition_batch.

1. Kiểm tra trạng thái: So sánh trạng thái hiện tại với trạng thái muốn chuyển. Chỉ cho phép chuyển theo các bước đã quy định, không được nhảy cóc.
2. Kiểm tra quyền: Lab được thực hiện các bước kiểm nghiệm, ATTP được thực hiện ký duyệt, Admin có quyền theo quy định.
3. Kiểm tra điều kiện: Bắt buộc có lý do, ghi chú khi ký duyệt và CCP1 phải đạt trước khi chuyển sang chờ ký.
4. Cập nhật trạng thái: Nếu hợp lệ, cập nhật trạng thái lô và ghi lịch sử người thực hiện, thời gian, trạng thái cũ và mới.
5. Tạo phiếu duyệt: Khi chuyển sang chờ ký, tạo phiếu phê duyệt. Khi giải phóng hoặc từ chối, ghi nhận người ký và thời gian.
6. Xử lý từ chối: Nếu lô bị từ chối, hệ thống tự động mở CAPA để theo dõi khắc phục.

Xuất PDF: Chỉ cho tải giấy chứng nhận khi lô đã giải phóng và có đầy đủ thông tin ký duyệt.

Nguyên tắc: Đúng trình tự, đúng quyền, đủ điều kiện mới được chuyển trạng thái. Lịch sử chỉ thêm mới, không chỉnh sửa lịch sử cũ.