# Thuật toán 4 — Lấy lô hết hạn sớm, không giữ nửa

Chia số là `suggest_fefo` trong `backend/app/services/fefo.py`. Hàm này chỉ trả danh sách, chưa ghi bảng.

Ghi “đã hứa” là `approve_order` trong `backend/app/routers/production.py`. Trừ hàng là `start_order` cùng file.

## Còn dùng được

```text
còn dùng = quantity − tổng giữ chỗ đang active của lô đó
```

Duyệt mẻ không làm `quantity` giảm. `quantity` chỉ giảm khi chạy mẻ.

## Cách chia

```python
def suggest_fefo(vat_tu, kho, so_can):
    if so_can <= 0:
        return []

    lo = những lô đúng vật tư, đúng kho, đã giải phóng,
         CCP1 đạt hoặc được miễn, quantity > 0,
         chưa hết hạn hoặc chưa ghi hạn,
         còn dùng > 0

    sắp: lô có hạn đứng trước lô không hạn,
         hạn sớm trước, rồi ngày tạo, rồi id

    thieu = so_can
    ket_qua = []
    for lô in lo:
        lay = min(còn dùng của lô, thieu)
        if lay > 0:
            ket_qua.append(lô, lay)
            thieu = thieu - lay
        if thieu gần bằng 0:
            break
    return ket_qua
```

Ví dụ xin 35 kg. Lô A còn dùng 30, hạn 01/02. Lô B còn dùng 50, hạn 01/03. Lô C đã hết hạn thì bị loại từ vòng lọc. Kết quả: lấy 30 của A và 5 của B.

Trên PostgreSQL, trước khi chia, hàm khóa các dòng lô bằng `FOR UPDATE` để hai mẻ không cùng tính một ký. SQLite không có đoạn khóa này.

## Duyệt mẻ

```python
def approve_order(me):
    # mẻ thường xin NVL-QUE, mẻ chưng lại xin BTP-THO
    chia = suggest_fefo(...)
    if tổng đã chia < số kế hoạch:
        rollback
        lỗi "Không đủ tồn khả dụng"    # không giữ một nửa
    ghi mỗi phần chia thành một giữ chỗ active
    me.status = "approved"
```

## Chạy mẻ mới trừ tồn

`start_order` lấy các giữ chỗ active. Với từng lô, `_issue_for_production` kiểm tra lại: còn đủ hàng, vẫn đã ký, CCP1 vẫn đạt hoặc được miễn, chưa hết hạn. Rồi trừ `quantity`, tạo phiếu xuất, ghi lô đã đổ vào mẻ, đổi giữ chỗ sang đã dùng.

Hủy lúc chưa xuất: chỉ bỏ giữ chỗ, tồn không đổi. Hủy sau khi đã xuất: cộng tồn lại và lập phiếu nhập đảo, phiếu xuất cũ vẫn còn.
