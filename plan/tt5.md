# Thuật toán 5 — Đi tìm lô phía sau, không sửa kho

File tính: `backend/app/services/recall.py`, hàm `simulate_recall`. Hàm chỉ đọc.

Nút lưu diễn tập: `create_recall_simulation` trong `backend/app/routers/reports.py`.

## Cạnh của cây không phải cột “lô con”

Lúc chạy mẻ, hệ thống đã ghi:

- `production_material_usages`: lô này đã đổ vào mẻ nào.
- `production_orders.output_batch_id`: mẻ đó ra lô nào.

Chưa chạy mẻ thì chưa có usage, thu hồi không thấy tầng sau.

## Duyệt theo tầng

```python
def simulate_recall(lo_goc):
    danh_sach = [lo_goc ở tầng 0]
    bien = [lo_goc]
    da_tham_lo = {lo_goc}
    da_tham_me = rỗng
    tang = 0

    while bien còn lô:
        usages = các lần đổ hàng của các lô trong bien
        bỏ những mẻ đã thăm
        if không còn mẻ mới:
            dừng
        for mỗi mẻ:
            lo_ra = lô thành phẩm của mẻ
            if lo_ra đã thăm:
                bỏ qua
            ghi mẻ và lo_ra vào kết quả, tầng = tang + 1
            đưa lo_ra vào biên vòng sau
        bien = biên vòng sau
        tang = tang + 1

    return danh sách lô, danh sách mẻ, thời gian hàm chạy
```

Đánh dấu đã thăm để không đi vòng. Trong hàm không có lệnh sửa số lượng hay trạng thái lô.

Thời gian trả về là mili giây hàm chạy trên máy, không phải thời gian nhà máy đi thu hàng.

## Nút web ghi thêm một dòng

`create_recall_simulation` gọi hàm trên, rồi lưu bảng `recall_simulations`: lô gốc, lý do, người bấm, JSON kết quả. CSV đọc JSON đó, không chạy lại cây.

Chat gọi cùng `simulate_recall` nhưng không lưu bảng diễn tập.

Đi ngược trên màn truy xuất là hàm `trace_batch` cùng file `reports.py`: từ lô thành phẩm tìm mẻ có `output_batch_id` là lô đó, rồi liệt kê usage đầu vào.
-----------------------------------------------------------------------------------------------------------------
Thuật toán 5 — Mô phỏng truy xuất và thu hồi lô

File: backend/app/services/recall.py, hàm simulate_recall.

1. Nhận lô gốc: Xác định lô cần mô phỏng thu hồi.
2. Tìm mẻ liên quan: Truy vấn các lần sử dụng nguyên liệu của lô đó trong sản xuất.
3. Truy xuất theo tầng: Từ lô nguyên liệu, tìm mẻ đã sử dụng nó, sau đó tìm lô thành phẩm được tạo ra từ mẻ đó.
4. Lặp lại: Tiếp tục tìm các tầng sản xuất tiếp theo cho đến khi không còn dữ liệu liên quan.
5. Chống lặp: Đánh dấu các lô và mẻ đã truy cập để tránh truy xuất vòng lặp hoặc trùng dữ liệu.
6. Trả kết quả: Xuất danh sách lô, danh sách mẻ và thời gian thực hiện mô phỏng.

Lưu kết quả: Khi người dùng diễn tập trên giao diện web, hệ thống lưu kết quả vào bảng recall_simulations. Nếu Chatbox gọi thì chỉ trả kết quả, không lưu bản diễn tập.

Truy xuất ngược: Từ lô thành phẩm, tìm mẻ sản xuất và các lô nguyên liệu đã sử dụng.

Nguyên tắc: Chỉ đọc dữ liệu, không thay đổi tồn kho hoặc trạng thái lô.