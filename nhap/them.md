# Kế hoạch: yêu cầu mua hàng và khắc phục phải xử lý xong

Hai chức năng hiện chỉ tạo phiếu rồi để đó. Hội đồng cần thấy phiếu đi tới một kết quả trong kho hoặc trên lô. Kế hoạch này gắn vào màn đã có: Nhập kho, Phê duyệt chất lượng, Sản xuất. Không thêm quy trình song song.

Ngưỡng giữ nguyên: C14 từ 13,02 đến 14,39; nhiệt độ đỉnh 107–110°C và hàm lượng trên 99 cùng lúc mới đạt điểm kiểm soát 2.

---

## 1. Yêu cầu mua hàng phải thành lô trong kho

Mục tiêu: tồn thấp thì có phiếu. Phiếu được duyệt. Hàng về thì nhập kho từ chính phiếu đó. Tồn tăng. Phiếu đóng.

Người làm:

- Thủ kho tạo phiếu khi tồn thấp: vật tư, số kg, lý do.
- Quản lý nhà máy duyệt hoặc hủy.
- Thủ kho, khi hàng về, bấm **Nhập kho theo phiếu**.

Việc phần mềm làm lúc nhập:

- Mở phiếu nhập đã điền sẵn vật tư và số kg của phiếu mua.
- Chỉ nhập nguyên liệu. Không nhập thành phẩm thô từ màn này.
- Tạo lô mới, tồn bằng số kg nhập, chất lượng **Chờ xử lý**, điểm kiểm soát 1 **Chưa có chỉ số C14**.
- Gắn số lô vào phiếu mua và chuyển phiếu sang **Đã nhập kho**.
- Một phiếu chỉ nhập một lần. Phiếu đã hủy hoặc đã nhập thì không nhập lại.

Sau đó lô đi đúng đường cũ: lấy mẫu, ghi chỉ số C14, an toàn thực phẩm giải phóng. Phiếu mua không thay bước kiểm nghiệm.

Trên màn Yêu cầu mua hàng, mỗi dòng còn mở có nút **Duyệt**, **Hủy**, hoặc **Nhập kho theo phiếu**. Danh sách không còn toàn trạng thái chờ mãi.

---

## 2. Khắc phục phải đổi lô hoặc tạo mẻ xử lý lại

Mục tiêu: bấm điều tra rồi ghi cách xử lý thì lô hoặc mẻ đổi thật. Đóng hồ sơ chỉ khi việc đó đã xảy ra và an toàn thực phẩm đã xác minh.

Bước trên hồ sơ:

1. **Bắt đầu điều tra** — bắt buộc ghi nguyên nhân. Chưa ghi thì không sang bước sau.
2. **Ghi cách xử lý** — chọn một cách bên dưới. Phần mềm làm việc tương ứng ngay lúc bấm, không chờ đến lúc đóng.
3. An toàn thực phẩm xác minh và đóng. Thiếu việc ở bước 2 thì không đóng được.

Bốn cách xử lý:

| Cách chọn | Áp dụng | Việc phần mềm làm ngay | Hồ sơ đóng khi |
| --- | --- | --- | --- |
| Kiểm nghiệm lại | Lô dầu quế không đạt chỉ số C14 | Đưa lô về **Kiểm nghiệm lại**. Lô không được xuất sản xuất. | Phòng kiểm nghiệm lưu một kết quả C14 mới, rồi an toàn thực phẩm xác minh |
| Loại bỏ | Lô không được dùng | Đưa lô sang **Từ chối**. Lô không giữ chỗ, không xuất. | An toàn thực phẩm xác minh việc loại |
| Chưng cất lại | Mẻ không đạt nhiệt độ hoặc hàm lượng | Tạo **mẻ mới** dùng thành phẩm thô của mẻ đó. Mẻ cũ giữ nguyên. Không thêm trạng thái «đã tái xử lý». | Mẻ mới đã được tạo và gắn vào hồ sơ, rồi an toàn thực phẩm xác minh |
| Chấp nhận sử dụng | An toàn thực phẩm chấp nhận dù số không đạt | Chỉ tài khoản an toàn thực phẩm. Giải phóng lô và lưu câu giải thích. Số C14 hoặc hàm lượng không bị sửa thành Đạt. | Đã giải phóng lô và có câu giải thích |

Chưng cất lại vẫn là một lệnh sản xuất mới, không gộp thành phẩm và thành phẩm thô trong một lần hoàn thành. Số kg thành phẩm thô là số ghi khi hoàn thành mẻ, không lấy kế hoạch trừ thực tế.

Hồ sơ ghi rõ đã làm gì: số lô bị từ chối, số lô được kiểm lại, số mẻ chưng cất lại, hoặc số lô được chấp nhận. Màn Khắc phục sai lệch hiện dòng đó, không chỉ đổi chữ trạng thái.

---

## 3. Cách demo trước hội đồng

Yêu cầu mua hàng:

1. Đăng nhập thủ kho. Tồn dầu quế đang thấp. Tạo phiếu 100 kg.
2. Đăng nhập quản lý nhà máy. Duyệt phiếu.
3. Đăng nhập thủ kho. Bấm **Nhập kho theo phiếu**. Tồn tăng đúng 100 kg. Phiếu thành **Đã nhập kho**. Lô mới ở **Chờ xử lý**.

Khắc phục:

1. Phòng kiểm nghiệm ghi chỉ số C14 ngoài 13,02–14,39. Hồ sơ khắc phục tự mở.
2. Bắt đầu điều tra, ghi nguyên nhân.
3. Chọn **Kiểm nghiệm lại**: lô chuyển sang kiểm lại và không xuất được. Hoặc chọn **Loại bỏ**: lô thành từ chối.
4. Với mẻ không đạt điểm kiểm soát 2, chọn **Chưng cất lại**: xuất hiện một mẻ mới, mẻ cũ không bị đổi tên trạng thái.

---

## 4. Việc sẽ sửa

- Phiếu mua: duyệt, hủy, nhập kho theo phiếu, gắn lô, trạng thái **Đã nhập kho**.
- Nhập kho nhận được phiếu mua và không cho nhập phiếu đã xong.
- Hồ sơ khắc phục: bắt buộc nguyên nhân trước khi rời bước điều tra.
- Ghi cách xử lý thì gọi đúng việc đã có: chuyển trạng thái lô, hoặc tạo mẻ chưng cất lại.
- Đóng hồ sơ bị chặn nếu việc đó chưa xảy ra.
- Bảng tổng quan vẫn liệt kê lô chưa đủ hoặc không đạt cho đến khi lô đạt, bị từ chối, hoặc mẻ xử lý lại đã được tạo.

---

## Checklist chuẩn bị code

Nguồn: mục 1 và 2 ở trên. Đã code. Test `backend/tests/test_purchase_capa_followthrough.py`: 5 ca, đều qua.

### Hiện trạng

| Việc | Code hiện tại |
|------|----------------|
| Tạo phiếu mua | `POST /stock/purchase-requests` trong `backend/app/routers/stock.py`. Trạng thái luôn `pending`. |
| Trạng thái phiếu | `PurchaseRequestStatus`: `pending`, `approved`, `ordered`, `cancelled`. Không có «đã nhập kho», không có cột gắn lô. |
| Màn mua | `frontend/src/pages/PurchaseRequests.tsx` chỉ có form tạo và bảng xem. Không có Duyệt, Hủy, Nhập kho. |
| Nhập kho | `POST /stock/receipts` tạo lô NVL, chất lượng chờ xử lý, CCP1 chưa có. Không đọc phiếu mua. |
| Hồ sơ khắc phục | `transition_capa` trong `backend/app/services/capa.py` chỉ đổi trạng thái và lưu chữ. `disposition` không đụng lô hay mẻ. |
| Đường trạng thái lô | `quality_release.py` chỉ cho từ chối hoặc kiểm lại khi lô đang `under_test` hoặc `awaiting_release`. Lô đang chờ xử lý hoặc đã giải phóng thì không nhảy thẳng. |
| Xuất kho | `stock.py` và `fefo.py` đòi lô đã giải phóng và CCP1 đạt. Chấp nhận sử dụng mà không nới chỗ này thì lô vẫn không xuất được. |
| Chưng cất lại | `production.py` đã có `order_type=redistill`, duyệt thì giữ `BTP-THO`. Hồ sơ khắc phục chưa gọi tạo mẻ. |

### Quy tắc khi code

1. Phiếu mua: `pending` → duyệt thành `approved` hoặc hủy thành `cancelled`. Chỉ phiếu `approved` mới được nhập kho.
2. Nhập theo phiếu tạo một lô NVL, số kg bằng số trên phiếu, chất lượng chờ xử lý, CCP1 chưa có. Gắn `batch_id` vào phiếu và chuyển `received` (nhãn **Đã nhập kho**). Phiếu `cancelled` hoặc `received` nhập lại thì 400.
3. Phiếu nhập tay vẫn dùng được. Phiếu nhập không hiện `BTP-THO`.
4. **Bắt đầu điều tra** thiếu nguyên nhân gốc thì 400.
5. **Ghi cách xử lý** làm việc ngay, rồi mới sang bước xác minh:
   - Kiểm nghiệm lại: lô sang `retest`, không xuất được.
   - Loại bỏ: lô sang `rejected`, gỡ giữ chỗ đang active.
   - Chưng cất lại: tạo mẻ `redistill` sản phẩm `TP-TCA`, gắn số mẻ vào hồ sơ. Mẻ cũ không thêm trạng thái mới.
   - Chấp nhận sử dụng: chỉ ATTP. Lô sang `released`, lưu câu giải thích. Không sửa `ccp1_status` hay hàm lượng thành Đạt. Xuất kho và giữ chỗ phải nhận lô này dù CCP1 vẫn fail.
6. Đóng hồ sơ khi thiếu việc ở bước 5 thì 400.
7. Không đổi ngưỡng C14 và CCP2. Không sinh cùng lúc lô TP và lô BTP. Không tính kg BTP bằng kế hoạch trừ thực tế.

### Việc cần sửa

1. Phiếu mua — `backend/app/models.py`, migration Alembic, `backend/app/schemas.py`, `backend/app/routers/stock.py`.
   - Thêm trạng thái `received`.
   - Thêm `batch_id` nullable trên `purchase_requests`.
   - `POST /stock/purchase-requests/{id}/approve` và `.../cancel`. Duyệt: quản lý nhà máy hoặc admin. Hủy: người tạo, quản lý nhà máy, hoặc admin.
   - `POST /stock/receipts` nhận `purchase_request_id`. Có id thì lấy vật tư và số kg từ phiếu, không tin số client gửi lệch.

2. Màn mua và nhập — `frontend/src/pages/PurchaseRequests.tsx`, `frontend/src/pages/StockIn.tsx`, `frontend/src/api.ts`, `frontend/src/labels.ts`.
   - Dòng `pending`: nút Duyệt, Hủy.
   - Dòng `approved`: nút Nhập kho theo phiếu, mở Nhập kho với phiếu đã chọn.
   - Nhãn `received`: **Đã nhập kho**, hiện số lô.

3. Hồ sơ khắc phục — `backend/app/models.py`, `backend/app/services/capa.py`, `backend/app/routers/quality.py`.
   - Thêm cột kết quả (`result_ref`) để lưu số lô hoặc số mẻ vừa xử lý.
   - Hàm riêng đổi lô sang `retest` hoặc `rejected` từ hồ sơ, không đi lần lượt các bước lấy mẫu.
   - Chưng cất lại gọi cùng luật tạo mẻ `redistill` đã có. Thiếu lô `BTP-THO` đã giải phóng thì 400, nói rõ thiếu gì.
   - Chấp nhận sử dụng: một đường ATTP đặt `released` kèm ghi chú, và nới xuất kho / FEFO cho đúng lô đó.

4. Màn khắc phục — `frontend/src/pages/Capa.tsx`.
   - Nút bắt đầu điều tra không gửi khi ô nguyên nhân trống.
   - Sau khi ghi cách xử lý, dòng hồ sơ hiện `result_ref`.
   - Nút đóng vẫn do ATTP bấm, và báo lỗi nếu bước xử lý chưa chạy.

5. Kiểm thử — `backend/tests/`.
   - Duyệt phiếu rồi nhập theo phiếu: tồn tăng, lô chờ xử lý, CCP1 chưa có, phiếu `received`.
   - Nhập lại phiếu đã nhập hoặc phiếu chưa duyệt: 400.
   - Điều tra không có nguyên nhân: 400.
   - Kiểm nghiệm lại đổi lô sang `retest`. Loại bỏ đổi sang `rejected`.
   - Chưng cất lại tạo một mẻ `redistill`, mẻ cũ không đổi trạng thái.
   - Chấp nhận sử dụng giải phóng lô, CCP1 vẫn fail, và lô đó xuất được.
   - Đóng hồ sơ khi chưa ghi cách xử lý: 400.

### Checklist

- [x] Migration: phiếu mua có `received` và `batch_id`; hồ sơ có `result_ref`
- [x] API duyệt và hủy phiếu mua, đúng vai
- [x] Nhập kho theo phiếu tạo lô NVL và đóng phiếu; nhập lại thì 400
- [x] Màn Yêu cầu mua hàng có Duyệt, Hủy, Nhập kho theo phiếu
- [x] Bắt đầu điều tra bắt buộc nguyên nhân
- [x] Kiểm nghiệm lại đưa lô sang `retest` và không xuất được
- [x] Loại bỏ đưa lô sang `rejected` và gỡ giữ chỗ
- [x] Chưng cất lại tạo mẻ mới, không thêm trạng thái «đã tái xử lý»
- [x] Chấp nhận sử dụng chỉ ATTP, giải phóng lô, không sửa số đo thành Đạt, lô xuất được
- [x] Đóng hồ sơ bị chặn khi chưa có kết quả xử lý
- [x] Test các ca trên
- [x] Bảng tổng quan bỏ dòng khi lô đã bị từ chối hoặc mẻ chưng cất lại đã được tạo

### Không làm trong đợt này

- Không thêm nhà cung cấp, đơn đặt hàng, hay nhập một phần của phiếu.
- Không cho nhập `BTP-THO` trên phiếu nhập.
- Không đổi ngưỡng C14, nhiệt độ đỉnh, hàm lượng.
- Không gộp thành phẩm và thành phẩm thô trong một lần hoàn thành.

---

## Làm thử trên màn hình

Mở `http://localhost:5173`. Mỗi ca xong thì đăng xuất rồi đăng nhập tài khoản kế tiếp.

| Vai | Tài khoản | Mật khẩu |
| --- | --- | --- |
| Thủ kho | `thu_kho` | `kho123` |
| Quản lý nhà máy | `ql_nm` | `ql123` |
| Phòng kiểm nghiệm | `lab` | `lab123` |
| An toàn thực phẩm | `attp` | `attp123` |
| Kỹ thuật | `ky_thuat` | `kt123` |

### Ca 1 — Phiếu mua thành lô

1. Đăng nhập `thu_kho`. Vào **Yêu cầu mua hàng**. Chọn tinh dầu quế, số lượng `100`, bấm **Tạo yêu cầu mua hàng**. Dòng mới ở trạng thái **Chờ xử lý**. Thủ kho không thấy nút Duyệt.
2. Đăng xuất. Đăng nhập `ql_nm`. Cùng trang, bấm **Duyệt** trên dòng vừa tạo. Trạng thái thành **Đã duyệt**.
3. Đăng xuất. Đăng nhập `thu_kho`. Dòng đã duyệt có chữ **Nhập kho theo phiếu**. Bấm vào. Trang nhập kho đã điền sẵn dầu quế và `100` kg, hai ô đó không sửa được.
4. Điền hạn dùng, bấm lưu phiếu nhập. Kết quả: có số lô mới, chất lượng **Chờ xử lý**, chưa có chỉ số C14. Quay lại **Yêu cầu mua hàng**: phiếu là **Đã nhập kho** và hiện số lô. Không còn chữ nhập kho theo phiếu. Vào **Tồn kho**: dầu quế tăng `100` kg.

### Ca 2 — Kiểm nghiệm lại

1. Đăng nhập `lab`. Vào **Kiểm nghiệm**. Chọn lô dầu quế vừa nhập. Ô chỉ số C14 gõ `15`, để trống hàm lượng %. Bấm **Lưu**. Dòng kết quả **Không đạt**.
2. Vào **Khắc phục sai lệch**. Mở hồ sơ vừa hiện. Ô nguyên nhân để trống thì nút **Bắt đầu điều tra** không bấm được.
3. Gõ nguyên nhân, ví dụ `C14 cao`. Bấm **Bắt đầu điều tra**.
4. Cách xử lý chọn **Kiểm nghiệm lại**. Bấm **Ghi nhận hành động**. Cột **Đã xử lý** hiện số lô.
5. Vào **Phê duyệt chất lượng**. Lô đó là **Kiểm nghiệm lại**.
6. Đăng nhập `thu_kho`. Vào **Xuất kho**. Lô này không xuất được.

### Ca 3 — Loại bỏ

Làm lại ca 2 với một lô dầu quế khác, chỉ số C14 gõ `12`. Ở bước cách xử lý chọn **Loại bỏ** rồi **Ghi nhận hành động**.

Kết quả: **Phê duyệt chất lượng** ghi **Từ chối**. **Bảng tổng quan** không còn dòng điểm kiểm soát 1 của lô đó. Lô không xuất được.

### Ca 4 — Chấp nhận sử dụng

1. `lab` ghi C14 `15` cho một lô dầu quế nữa. Mở hồ sơ, ghi nguyên nhân, bấm **Bắt đầu điều tra**. Tài khoản lab không có cách **Chấp nhận sử dụng**.
2. Đăng nhập `attp`. Mở cùng hồ sơ. Cách xử lý chọn **Chấp nhận sử dụng**. Ô xác minh gõ `Chấp nhận có kiểm soát`. Bấm **Ghi nhận hành động**.
3. **Phê duyệt chất lượng**: lô **Đã giải phóng**. Cột điểm kiểm soát 1 vẫn **Không đạt**. Số 15 không bị sửa thành Đạt. Có nút **Tải chứng nhận** — bấm là ra file PDF, vì an toàn thực phẩm vừa ký khi chấp nhận sử dụng.
4. `thu_kho` vào **Xuất kho** thì xuất được lô này.

### Ca 5 — Chưng cất lại

Cần một lô thành phẩm thô đã giải phóng. Chưa có thì làm trước:

1. `ky_thuat` vào **Sản xuất**. Tạo mẻ thường, sản phẩm thành phẩm aldehyde. `ql_nm` duyệt mẻ (giữ chỗ dầu quế đã giải phóng).
2. `ky_thuat` bắt đầu mẻ. Ghi vận hành: nhiệt độ đỉnh `120`, hàm lượng `90`. Hoàn thành bằng **Giữ thành phẩm thô**. Mẻ thành xong, ra một lô `BTP-…`.
3. `attp` vào **Phê duyệt chất lượng**, giải phóng lô `BTP-…` đó.

Rồi xử lý hồ sơ:

1. `lab` hoặc `ky_thuat` mở hồ sơ của mẻ không đạt (hoặc hồ sơ C14 không đạt). Ghi nguyên nhân, **Bắt đầu điều tra**.
2. Cách xử lý chọn **Tái xử lý**. Bấm **Ghi nhận hành động**. Cột **Đã xử lý** hiện số mẻ mới.
3. Vào **Sản xuất**. Có một mẻ nháp loại chưng cất lại. Mẻ cũ vẫn **Hoàn thành**, không có trạng thái «đã tái xử lý».

Nếu chưa có lô thành phẩm thô đã giải phóng, bấm **Ghi nhận hành động** sẽ báo chưa chưng cất lại được. Không tạo mẻ mới.

### Ca 6 — Đóng hồ sơ khi chưa xử lý

`lab` mở một hồ sơ mới, ghi nguyên nhân, chỉ bấm **Bắt đầu điều tra**, chưa chọn cách xử lý. `attp` vào hồ sơ đó: chưa có nút đóng. Hồ sơ vẫn mở.
