# Kế hoạch code: việc giữa các bộ phận hiện ngay

Hiện chưa có kênh đẩy. `NotificationBell` gọi `GET /api/v1/dashboard/alerts` mỗi 60 giây và khi quay lại tab. Màn chất lượng, sản xuất, tồn kho, CAPA chỉ tải lúc mở trang. Dữ liệu đã nằm trong database ngay sau khi ghi, nhưng người bên kia không thấy cho đến khi họ bấm hoặc đợi chuông.

Mục tiêu: sau khi một vai trò ghi xong một việc bàn giao, vai trò nhận được chuông trong vài giây và màn đang mở tự tải lại. Không thêm bảng. Không dùng Redis ở bước này.

## Việc nào phải tới tay ai

| Ai vừa làm | Ai cần thấy | Màn cần tải lại |
|---|---|---|
| Thủ kho nhập lô | Lab | `/quality` |
| Lab gửi chờ ký, hoặc kết quả không đạt | An toàn thực phẩm, quản lý nhà máy | `/quality`, `/capa` |
| An toàn thực phẩm giải phóng hoặc từ chối | Lab, quản lý nhà máy, kỹ thuật, thủ kho | `/quality`, `/production`, `/inventory` |
| Quản lý nhà máy duyệt mẻ và giữ chỗ | Kỹ thuật | `/production` |
| Kỹ thuật ghi CCP2 không đạt hoặc hoàn thành mẻ | Lab, an toàn thực phẩm | `/quality`, `/haccp`, `/production` |
| Thủ kho lập yêu cầu mua | Quản lý nhà máy | `/purchase` |
| Người dùng xin cấp lại mật khẩu | Quản trị | `/users` |

Chuông giữ danh sách hiện có trong `backend/app/services/alerts.py`: hết hàng, tồn thấp, hết hạn, không đạt, chờ giải phóng, CCP2, CAPA quá hạn, yêu cầu mua, cấp lại mật khẩu. Realtime chỉ làm danh sách đó tới sớm hơn, và kéo theo màn hình.

## Cách làm

Một tiến trình uvicorn. Bộ nhớ giữ các kết nối đang mở. Sau khi một API ghi database và commit, gọi một hàm báo «có việc mới» kèm loại việc. Mỗi trình duyệt đang đăng nhập giữ một luồng SSE `GET /api/v1/dashboard/stream`. Máy chủ chỉ đẩy cho vai trò được xem loại việc đó. Trình duyệt nhận tin thì gọi lại `getAlerts()`, và nếu đang đứng ở màn liên quan thì tải lại dữ liệu màn đó.

Không đẩy nguyên danh sách cảnh báo trong luồng. Luồng chỉ mang một tín hiệu ngắn: loại việc và đường dẫn. Danh sách vẫn do `build_alert_feed` lọc theo vai trò, để không gửi nhầm dữ liệu cho người không có quyền.

SQLite và PostgreSQL dùng chung cách này. Khóa hai lệnh giữ chỗ không đổi. Nếu sau này chạy nhiều worker, bộ nhớ trong một tiến trình không đủ, lúc đó mới tính Redis. Demo bảo vệ chạy một tiến trình.

## Checklist

### 1. Tín hiệu trên máy chủ

- [x] Thêm `backend/app/services/live.py`: hàng đợi theo từng kết nối, hàm `subscribe(role)`, `unsubscribe`, `publish(kind, href)`.
- [x] `publish` chỉ gửi tới vai trò được xem đường dẫn đó. Quản trị nhận mọi đường, trừ khi đường chỉ dành cho quản trị.
- [x] Mỗi tín hiệu là JSON một dòng: `kind`, `href`, `at`. Không kèm số tồn, mã lô, lý do mật khẩu.
- [x] Kết nối đóng thì xóa hàng đợi. Không để hàng đợi tăng mãi: mỗi kết nối giữ tối đa 20 tin, tin cũ bị bỏ.
- [x] Gọi `announce` sau `commit`. Nhánh lỗi rollback không báo.

### 2. Luồng SSE

- [x] `GET /api/v1/dashboard/stream` trong `backend/app/routers/stock.py`, cùng chỗ với `/alerts`.
- [x] Xác thực JWT như các API khác. Header Bearer, hoặc query `access_token` chỉ trên đường dẫn này.
- [x] Content-Type `text/event-stream`. Gửi comment keepalive khoảng 15 giây để proxy không cắt kết nối.
- [x] Đóng generator khi client ngắt. Không giữ task mồ côi.
- [x] Giao diện dev gọi cùng origin `/api/v1`, không nới origin.

### 3. Gắn vào chỗ ghi dữ liệu

Chỉ các lệnh bàn giao, không gắn mọi GET.

- [x] Nhập kho: `stock.py` tạo phiếu nhập.
- [x] Lab lưu kết quả và chuyển trạng thái / gửi duyệt: `lab.py`, `quality.py` `transition`.
- [x] Ký giải phóng hoặc từ chối: `quality.py` `sign-release` và transition sang released/rejected.
- [x] Mở hoặc đổi CAPA: các POST trong `quality.py` liên quan `corrective-actions`.
- [x] Duyệt, bắt đầu, hoàn thành, hủy mẻ: `production.py`.
- [x] Ghi CCP2 không đạt: chỗ tạo `operation_records` khi `ccp2_status` là fail.
- [x] Tạo yêu cầu mua: `stock.py`.
- [x] Xin cấp lại mật khẩu: `auth.py` `password-requests`.

### 4. Chuông trên giao diện

- [x] `frontend/src/api.ts`: hàm mở stream, gắn token hiện có, đọc từng event.
- [x] `NotificationBell.tsx`: bỏ nhịp 60 giây khi luồng đang sống. Giữ một lần tải khi mở trang. Khi có tín hiệu thì `refresh()` ngay.
- [x] Mất kết nối thì nối lại sau vài giây, tối đa 8 lần. Khi đang mất mạng, tạm hỏi lại `/alerts` mỗi 60 giây.
- [x] Toast và tiếng chuông giữ nguyên, chỉ kêu khi có id cảnh báo mới so với lần tải trước.
- [x] Đăng xuất gỡ chuông, hàm dọn đóng stream.

### 5. Màn đang mở tự tải lại

- [x] Một sự kiện trình duyệt `oxeyns-live`, mang `href`.
- [x] `QualityRelease.tsx` tải lại khi `href` là `/quality` hoặc `/capa`.
- [x] `Production.tsx` tải lại khi `/production`.
- [x] `Inventory.tsx` tải lại khi `/inventory`.
- [x] Màn CAPA tải lại khi `/capa`.
- [x] Màn yêu cầu mua tải lại khi `/purchase`.
- [x] Màn giám sát HACCP tải lại khi `/haccp`.
- [x] Màn người dùng của quản trị tải lại khi `/users`.
- [x] Không tải lại khi con trỏ đang ở ô nhập, ô chữ, hoặc danh sách chọn. Chuông vẫn cập nhật.

### 6. Kiểm tra

- [ ] Hai trình duyệt: thủ kho nhập lô, Lab đang mở `/quality` thấy lô cách ly mà không bấm F5.
- [ ] Lab gửi chờ ký, tài khoản an toàn thực phẩm thấy chuông «Chờ giải phóng» và bảng chất lượng đổi cột.
- [x] Thủ kho không nhận tín hiệu `/quality`. Pytest `test_publish_skips_warehouse_on_quality_signal`.
- [ ] An toàn thực phẩm giải phóng, màn sản xuất của quản lý nhà máy thấy lô dùng được cho FEFO.
- [x] Đóng luồng thì số kết nối giảm. Pytest `test_stream_opens_and_closes`.
- [x] pytest `tests/test_live.py`: 4 ca đạt. Publish không gửi cho vai trò sai. Stream thiếu token trả 401. Hàng đợi đầy thì bỏ tin cũ.
- [ ] Ca tay trên `localhost:5173` với API cổng 8000, hai tài khoản, chưa bấm trong buổi này.

## Không làm trong đợt này

- Chat giữa hai người.
- Sửa tồn hay ký lô từ trong chuông.
- Đẩy realtime cho trợ lý.
- Redis, nhiều worker, điện thoại nền khi khóa màn hình.
- Rút `POLL_MS` xuống 2 giây rồi gọi là xong. Cách đó vẫn trễ và tải server vô ích.

## Thứ tự code

1. `live.py` và kiểm tra vai trò.
2. Endpoint SSE và một chỗ `publish` thử (nhập kho).
3. Chuông nghe stream.
4. Các chỗ `publish` còn lại.
5. Các màn tự tải lại.
6. Ca hai trình duyệt.
