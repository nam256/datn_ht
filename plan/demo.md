# Demo trong phần 10 phút

Cả slide và demo chỉ có 10 phút. Camera để thấy tay. Không demo đăng nhập, đăng xuất, thêm sửa xóa thường. Không tour menu.

Đăng nhập sẵn các tab: Lab, An toàn thực phẩm, quản lý nhà máy. Không quay màn hình gõ mật khẩu.

## Nói trước khi bấm, khoảng 3 phút

Đọc `plan/tt1.md` đến `plan/tt5.md`, mỗi thuật toán một câu:

1. So ngưỡng, người không gõ chữ đạt. File `ccp.py`.
2. Lô đi từng bậc, chỉ An toàn thực phẩm được ký. File `quality_release.py`.
3. Phiếu khắc phục không đóng khống. File `capa.py`.
4. Hết hạn sớm được giữ chỗ trước. Không đủ thì hủy cả lệnh. File `fefo.py`.
5. Thử thu hồi chỉ đọc cây lô. File `recall.py`.

Một câu luồng, lấy từ `plan/luongdata.md`: nhập thì cách ly, Lab nhập số, An toàn thực phẩm ký, duyệt mẻ mới giữ chỗ, chạy mẻ mới trừ tồn, thành phẩm lại chờ ký.

Nếu thầy hỏi model: các bảng trong `models.py`, không phải model học. File `plan/model.md`.

## Bấm gì, khoảng 6 phút

Chuẩn bị sẵn dữ liệu trước, để lúc demo không tạo lô từ đầu.

1. Mở một kết quả không đạt đã có phiếu CAPA. Nói: fail thì `create_capa_for_failure` mở phiếu, cùng nguồn không tạo phiếu thứ hai. Đừng đi hết vòng đóng phiếu.
2. Mở mẻ đã duyệt hoặc duyệt một mẻ nháp đã chuẩn bị. Chỉ vào lô hết hạn sớm được giữ. Nói giữ chỗ chưa trừ tồn.
3. Mở truy xuất một lô đã có thành phẩm. Bấm mô phỏng thu hồi. Xuất CSV một lần. Nói không trừ tồn.
4. Nhập một file CSV nhỏ. Nói file gọi lại `evaluate_ccp1`, mã băm chống trùng. Chi tiết `plan/cn2.md`.
5. Tải một PDF chứng nhận của lô đã ký. Nói file dựng lúc tải.
6. Chat một câu: “Tồn kho NVL-QUE còn bao nhiêu?”. Nói từ khóa rồi đọc database, không bịa số. Chi tiết `plan/cn3.md`.

Còn giờ thì dừng và mời hỏi. SPC chỉ mở nếu thầy hỏi biểu đồ. Không mở màn người dùng, không đổi mật khẩu.

## Việc tối nay

- Một lô đã ký, hạn sớm, và một lô hạn muộn hơn, cùng vật tư, để FEFO nhìn thấy.
- Một lô hoặc một kết quả không đạt đã có CAPA.
- Một chuỗi đã chạy xong: nguyên liệu vào mẻ, mẻ ra thành phẩm, để thu hồi có dòng kết quả.
- File CSV để trên desktop. Nhớ file y nguyên sẽ báo trùng.
- Thử câu chat một lần trước khi ngủ.
