# Kế hoạch code — kiểm nghiệm thủ công, GC và SPC

Nguồn: `nhap/sanxuat.txt` từ mục «nhập thủ công khác gì với GC và SPC».

Ba chức năng không chấm cùng một việc. Nhập thủ công quyết định một lô hoặc một mẻ Đạt / Không đạt. Import GC đưa nhiều số từ máy vào cùng bảng kết quả. SPC chỉ xem chuỗi số đã lưu có lệch hay không, không giải phóng lô.

---

## Hiện trạng trước đợt này

| Việc | Code hiện tại |
|------|----------------|
| Để trống chỉ tiêu | `POST /lab/tests` vẫn lưu, trạng thái `pending`. |
| Gõ cả C14 và hàm lượng % | Vẫn lưu, chỉ chấm C14. |
| Số âm | Vẫn lưu. C14 âm thành Không đạt vì ngoài 13,02–14,39. |
| Hàm lượng % trên phiếu lab | `evaluate_ccp2(None, %)` — lớn hơn 99 nhưng thiếu nhiệt độ đỉnh thì ra `pending`, không phải Đạt. |
| File GC | Sai một dòng thì hủy cả tệp, không lưu dòng đúng. |
| Ngoài ngưỡng nhưng là số không âm | Đã lưu thành Không đạt. Giữ nguyên. |
| SPC | Đã vẽ trung bình ± 3σ, không đổi trạng thái lô. |

---

## Quy tắc sau khi làm

1. Phiếu thủ công phải có đúng một chỉ tiêu.
   - Lô dầu quế (`NVL`): bắt buộc C14, không được gửi hàm lượng %.
   - Lô `TP` / `BTP`, hoặc chỉ chọn mẻ: bắt buộc hàm lượng %, không được gửi C14.
   - Để trống chỉ tiêu cần nhập, hoặc gửi cả hai số: 400, không tạo dòng.
   - Số âm: 400, không tạo dòng.
   - C14 ngoài 13,02–14,39, hoặc hàm lượng từ 99 trở xuống: vẫn lưu, trạng thái Không đạt.
2. Hàm lượng trên phiếu kiểm nghiệm không dùng nhiệt độ đỉnh. Lớn hơn 99 là Đạt. Điểm kiểm soát 2 trên mẻ sản xuất vẫn cần cả nhiệt độ 107–110°C và hàm lượng lớn hơn 99.
3. File GC: lỗi cả tệp (thiếu cột, sai mã hóa, quá 1 MB) thì không lưu dòng nào. Dòng sai (không có lô, sai chỉ tiêu, đơn vị khác `%`, không phải số, số âm, case lạ) được báo riêng; dòng đúng vẫn lưu và chấm cùng ngưỡng với nhập thủ công.
4. Cùng một file (cùng mã băm) nhập lần hai thì không tạo thêm dòng. Dòng đã có cùng lô, chỉ tiêu, giá trị và thời điểm thì bỏ qua khi file đã được sửa rồi nhập lại.
5. Không thêm trạng thái «Đã tái xử lý» ở kiểm nghiệm.

---

## Việc cần sửa

### 1. Chấm hàm lượng trên phiếu lab

File: `backend/app/services/ccp.py`.

- Thêm `evaluate_lab_tca`: trống thì chờ; từ 99 trở xuống thì không đạt; lớn hơn 99 thì đạt.
- Không đổi `evaluate_ccp2`.

### 2. API nhập thủ công

File: `backend/app/routers/lab.py`.

- Từ chối thiếu chỉ tiêu đúng loại mẫu, gửi cả hai số, hoặc số âm.
- C14 vẫn `evaluate_ccp1`. Hàm lượng dùng `evaluate_lab_tca`.
- Có C14 thì cập nhật điểm kiểm soát 1 của lô, như hiện tại.

### 3. API import GC

File: `backend/app/services/gc_import.py`, `backend/app/schemas.py`, `backend/app/routers/lab.py`.

- Tách dòng đúng và dòng sai. Chỉ khi không còn dòng đúng nào thì 422 và `imported = 0`.
- `GcImportResultOut` thêm `errors`.
- Dòng tCA dùng `evaluate_lab_tca`.
- Số âm là lỗi dòng, không lưu thành Không đạt.

### 4. Màn Kiểm nghiệm

File: `frontend/src/pages/Lab.tsx`, `frontend/src/api.ts`.

- Nút Lưu không gửi khi thiếu chỉ tiêu, có cả hai số, hoặc số âm. Dòng chữ nói rõ vì sao.
- Số ngoài ngưỡng vẫn gửi được.
- Import một phần: báo số dòng đã lưu và liệt kê dòng bị bỏ. Cả tệp sai thì giữ câu không có dòng nào được lưu.

### 5. Kiểm thử

- Thủ công: trống, cả hai số, số âm → 400. C14 ngoài khoảng → 201 Không đạt. Hàm lượng 99,5 trên lô TP → 201 Đạt. Hàm lượng 99 → 201 Không đạt.
- GC: một dòng đúng và một dòng sai → 200, lưu đúng một dòng, `errors` không rỗng. Cả tệp không có dòng đúng → 422, không có kết quả mới.
- File mẫu 120 dòng và file GC đủ 10 điểm vẫn nhập một lần rồi lần sau là trùng.

### 6. Câu trả lời trong app

File: `backend/app/services/report_kb.py`.

- Một đoạn ngắn: dầu quế nhập C14; thành phẩm hoặc mẻ nhập hàm lượng %; không gửi cả hai; file GC lưu dòng đúng và báo dòng sai; SPC không giải phóng lô.

---

## Checklist

- [x] `evaluate_lab_tca`: lớn hơn 99 là Đạt; `evaluate_ccp2` giữ nguyên
- [x] API thủ công từ chối trống, cả hai số, và số âm; ngoài ngưỡng vẫn lưu Không đạt
- [x] API GC lưu dòng đúng, trả `errors` cho dòng sai; cả tệp rỗng kết quả thì 422
- [x] Màn Kiểm nghiệm chặn phiếu sai trước khi gửi, và báo import một phần
- [x] Test thủ công và test GC lẫn dòng đúng/sai
- [x] `report_kb.py` nói đúng ba chức năng

## Không làm trong đợt này

- Không thêm trạng thái «Đã tái xử lý». Chưng cất lại vẫn là mẻ sản xuất mới, đầu vào lô `BTP-THO` đã giải phóng.
- Không để SPC đổi Đạt / Không đạt của lô.
- Không đổi ngưỡng C14 hay ngưỡng hàm lượng.
- Không đổi điểm kiểm soát 2 của mẻ sản xuất: vẫn cần nhiệt độ đỉnh và hàm lượng.
