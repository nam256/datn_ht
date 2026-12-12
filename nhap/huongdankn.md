# Hướng dẫn kiểm nghiệm — nhập thủ công và import GC

Đăng nhập `lab` / `lab123`. Vào menu **Kiểm nghiệm**.

Có hai cách đưa số vào. Cả hai cùng vào bảng **Kết quả kiểm nghiệm**. Biểu đồ SPC chỉ xem chuỗi số đã có, không chấm Đạt hay Không đạt.

Ngưỡng:

- Dầu quế (NVL-QUE): chỉ nhập **C14**. Đạt khi từ 13,02 đến 14,39.
- TP-TCA, BTP-THO, hoặc một mẻ sản xuất: chỉ nhập **hàm lượng %**. Đạt khi lớn hơn 99. Đúng 99 là Không đạt.
- Số ngoài ngưỡng vẫn lưu và ghi Không đạt.
- Để trống chỉ tiêu, gõ cả hai số, hoặc số âm: không lưu.
- Ô **Dữ liệu sắc ký khí** chỉ là ghi chú. Có viết hay để trống cũng không đổi kết quả.

Lô sẵn trên máy demo: `NVL-001` (dầu quế), `TP-001` (thành phẩm), `BTP-001` (thành phẩm thô), mẻ `SX-001`. Lưu C14 trên `NVL-001` sẽ cập nhật điểm kiểm soát 1 của lô đó. Muốn thử mà không đụng lô thật, dùng lô mẫu `NVL-GC-001` sau khi đã import file mẫu một lần.

Mỗi lần demo xong, xóa số ở ô không dùng rồi chọn lại lô. Ô C14 đôi khi đang sẵn số 13,5 — xóa nếu trường hợp đó không được có C14.

Số trên biểu đồ SPC làm tròn 3 chữ số, đúng ô Trung bình / UCL / LCL trên màn hình.

---

## Cách 1 — Nhập thủ công

Tab **Nhập thủ công**. Chọn đúng một đối tượng: một lô hoặc một mẻ. Điền đúng một ô số. Bấm **Lưu kết quả**. Dòng mới nằm trên cùng bảng Kết quả kiểm nghiệm.

### Dầu quế — lô NVL-001

Chọn lô `NVL-001 · NVL-QUE`.

Kết quả: dòng gợi ý «Đang chọn NVL-QUE: nhập C14, ví dụ 13,5. Để trống hàm lượng %.»

1. C14 `13,5`, hàm lượng để trống, bấm Lưu.
   Kết quả: thêm một dòng **Chỉ số C14**, số 13,5, trạng thái **Đạt**. Điểm kiểm soát 1 của lô NVL-001 thành Đạt.

2. C14 `15`, hàm lượng để trống, bấm Lưu.
   Kết quả: thêm một dòng **Chỉ số C14**, số 15, trạng thái **Không đạt**. 15 nằm trên 14,39 nên vẫn lưu, không bị chặn. Điểm kiểm soát 1 của lô chuyển thành Không đạt.

3. C14 `13`, hàm lượng để trống, bấm Lưu.
   Kết quả: thêm một dòng **Chỉ số C14**, số 13, trạng thái **Không đạt**. 13 nằm dưới 13,02.

4. C14 `14,39`, hàm lượng để trống, bấm Lưu.
   Kết quả: thêm một dòng **Chỉ số C14**, số 14,39, trạng thái **Đạt**. Đây là mé trên của khoảng.

5. C14 `14,40`, hàm lượng để trống, bấm Lưu.
   Kết quả: thêm một dòng **Chỉ số C14**, số 14,4, trạng thái **Không đạt**. Vừa vượt mé trên.

6. C14 `-1`, hàm lượng để trống.
   Kết quả: nút **Lưu kết quả** bị khóa. Dòng gợi ý «C14 không được âm.» Không có dòng mới trong bảng.

7. Xóa cả hai ô số.
   Kết quả: nút Lưu khóa. Dòng gợi ý «Lô dầu quế phải nhập C14. Để trống hàm lượng %.» Không có dòng mới.

8. C14 để trống, hàm lượng `99,5`.
   Kết quả: nút Lưu khóa. Cùng câu «Lô dầu quế phải nhập C14. Để trống hàm lượng %.» Không có dòng mới.

9. C14 `13,5` và hàm lượng `99,5` cùng lúc.
   Kết quả: nút Lưu khóa. Dòng gợi ý «Chỉ nhập một chỉ tiêu. Dầu quế nhập C14. Thành phẩm, thành phẩm thô hoặc mẻ nhập hàm lượng %.» Không có dòng mới.

10. C14 `13,5`, hàm lượng trống, ô Dữ liệu sắc ký khí gõ `pic chính 13,5`, bấm Lưu.
    Kết quả: thêm một dòng **Chỉ số C14** 13,5, trạng thái **Đạt**. Chữ trong ô ghi chú không làm đổi Đạt thành Không đạt.

### Thành phẩm — lô TP-001

Chọn `TP-001 · TP-TCA`. Xóa sạch ô C14.

Kết quả: dòng gợi ý «Đang chọn TP-TCA: nhập hàm lượng %, ví dụ 99,5. Để trống C14.»

1. Hàm lượng `99,5`, C14 trống, bấm Lưu.
   Kết quả: thêm một dòng **Hàm lượng t-CA**, số 99,5, trạng thái **Đạt**.

2. Hàm lượng `99`, C14 trống, bấm Lưu.
   Kết quả: thêm một dòng **Hàm lượng t-CA**, số 99, trạng thái **Không đạt**. Đúng 99 không được tính là lớn hơn 99.

3. Hàm lượng `98,7`, C14 trống, bấm Lưu.
   Kết quả: thêm một dòng **Hàm lượng t-CA**, số 98,7, trạng thái **Không đạt**.

4. Hàm lượng `-1`, C14 trống.
   Kết quả: nút Lưu khóa. Dòng gợi ý «Hàm lượng % không được âm.» Không có dòng mới.

5. Xóa cả hai ô số.
   Kết quả: nút Lưu khóa. Dòng gợi ý «Thành phẩm, thành phẩm thô hoặc mẻ phải nhập hàm lượng %. Để trống C14.» Không có dòng mới.

6. Chỉ gõ C14 `13,5`, hàm lượng trống.
   Kết quả: nút Lưu khóa. Dòng gợi ý «Thành phẩm, thành phẩm thô hoặc mẻ không nhập C14.» Không có dòng mới.

7. C14 `13,5` và hàm lượng `99,5` cùng lúc.
   Kết quả: nút Lưu khóa. Dòng gợi ý «Chỉ nhập một chỉ tiêu…» Không có dòng mới.

### Thành phẩm thô — lô BTP-001

Chọn `BTP-001 · BTP-THO`. Xóa sạch ô C14.

Kết quả: dòng gợi ý «Đang chọn BTP-THO: nhập hàm lượng %, ví dụ 99,5. Để trống C14.»

1. Hàm lượng `99,5`, bấm Lưu.
   Kết quả: dòng **Hàm lượng t-CA** 99,5, **Đạt**.

2. Hàm lượng `99`, bấm Lưu.
   Kết quả: dòng **Hàm lượng t-CA** 99, **Không đạt**.

3. Hàm lượng `98,7`, bấm Lưu.
   Kết quả: dòng **Hàm lượng t-CA** 98,7, **Không đạt**.

4. Hàm lượng `-1`.
   Kết quả: nút Lưu khóa. «Hàm lượng % không được âm.» Không có dòng mới.

5. Để trống cả hai ô.
   Kết quả: nút Lưu khóa. «Thành phẩm, thành phẩm thô hoặc mẻ phải nhập hàm lượng %. Để trống C14.» Không có dòng mới.

6. Chỉ gõ C14 `13,5`.
   Kết quả: nút Lưu khóa. «Thành phẩm, thành phẩm thô hoặc mẻ không nhập C14.» Không có dòng mới.

7. Gõ cả C14 `13,5` và hàm lượng `99,5`.
   Kết quả: nút Lưu khóa. «Chỉ nhập một chỉ tiêu…» Không có dòng mới.

### Chỉ chọn mẻ — SX-001

Đưa ô lô về «Tùy chọn». Chọn mẻ `SX-001`. Xóa C14.

Kết quả: dòng gợi ý «Đang chọn mẻ sản xuất: nhập hàm lượng %, ví dụ 99,5. C14 là của dầu quế lúc nhập kho, không ghi lại ở mẻ.»

1. Hàm lượng `99,5`, bấm Lưu.
   Kết quả: dòng **Hàm lượng t-CA** 99,5, **Đạt**. Dòng này gắn mẻ SX-001, không gắn lô.

2. Hàm lượng `99`, bấm Lưu.
   Kết quả: dòng **Hàm lượng t-CA** 99, **Không đạt**.

3. Xóa hàm lượng, để trống cả hai ô.
   Kết quả: nút Lưu khóa. «Thành phẩm, thành phẩm thô hoặc mẻ phải nhập hàm lượng %. Để trống C14.» Không có dòng mới.

4. Chỉ gõ C14 `13,5`.
   Kết quả: nút Lưu khóa. «Thành phẩm, thành phẩm thô hoặc mẻ không nhập C14.» Không có dòng mới.

---

## Cách 2 — Import GC

Tab **Import GC & SPC**. File là CSV hoặc Excel, tối đa 1 MB và 1.000 dòng. Cột bắt buộc: `batch_no`, `analyte`, `value`, `unit`. Cột tùy chọn: `tested_at`, `case`. `analyte` chỉ là `C14` hoặc `tCA`. `unit` phải là `%`. `case` nếu có thì chỉ 1, 2, 3, 4 hoặc 5.

Dòng đúng được lưu và chấm cùng ngưỡng với nhập thủ công. Dòng sai được kể tên và không lưu. Nếu không còn dòng đúng nào, cả tệp không lưu dòng nào. Băng báo lỗi chỉ hiện 4 câu đầu; số dòng bỏ vẫn ghi đủ ở tiêu đề.

### Bước A — File mẫu năm trường hợp SPC

1. Bấm **Tải file Excel mẫu (5 trường hợp)**.
   Kết quả: máy tải `gc-giam-sat-mau.xlsx`. Trong file có 120 dòng, lô `NVL-GC-001`, 12 điểm C14 và 12 điểm t-CA cho mỗi trường hợp 1 đến 5.

2. Chọn file đó, bấm **Kiểm tra và import** lần đầu trên một cơ sở dữ liệu còn trống file này.
   Kết quả: băng xanh «Import GC thành công» — «Đã nhập 120 kết quả kiểm nghiệm.» Phần mềm tạo lô `NVL-GC-001`, tồn 0 kg, nếu lô chưa có. Bảng kết quả thêm 60 dòng Chỉ số C14 (đều **Đạt**, vì mọi số C14 của file mẫu nằm trong 13,02–14,39) và 60 dòng Hàm lượng t-CA.

3. Chọn lại đúng file đó, bấm import lần hai.
   Kết quả: băng «Tệp đã được nhập» — «Không tạo dữ liệu trùng. Tệp gốc có 120 dòng.» Bảng không thêm dòng.

Trên máy đang chạy, file mẫu đã được nhập từ trước. Làm lại bước 2 bây giờ sẽ ra đúng kết quả của bước 3, không ra 120 dòng mới.

Các dòng t-CA của lần nhập cũ vẫn có thể hiện **Chờ kiểm tra**. Đó là kết quả lúc phiếu lab còn chờ nhiệt độ. Dòng t-CA nhập từ bước B trở đi thì Đạt hoặc Không đạt theo ngưỡng 99.

### Bước B — Một file vừa có dòng đúng vừa có dòng sai

Tạo file `gc-demo-tron.csv` bằng Notepad, lưu UTF-8. Lô `NVL-GC-001` phải đã có (làm bước A trước).

```csv
batch_no,analyte,value,unit,tested_at,case
NVL-GC-001,C14,13.50,%,2026-12-12T20:00:00,1
KHONG-CO-LO,C14,13.50,%,2026-12-12T20:01:00,1
NVL-GC-001,C14,-1,%,2026-12-12T20:02:00,1
NVL-GC-001,tCA,99.5,%,2026-12-12T20:03:00,1
NVL-GC-001,tCA,99,%,2026-12-12T20:04:00,1
NVL-GC-001,C14,13.5,ppm,2026-12-12T20:05:00,1
NVL-GC-001,XYZ,13.5,%,2026-12-12T20:06:00,1
NVL-GC-001,C14,abc,%,2026-12-12T20:07:00,1
NVL-GC-001,C14,13.5,%,2026-12-12T20:08:00,9
```

1. Import file này lần đầu.
   Kết quả: băng vàng «Đã nhập 3 dòng, 6 dòng không lưu». Phần chữ hiện 4 câu đầu:
   - Dòng 3: không tìm thấy lô KHONG-CO-LO.
   - Dòng 4: value không được âm.
   - Dòng 7: unit phải là %.
   - Dòng 8: analyte chỉ nhận C14 hoặc tCA.
   Hai dòng còn lại vẫn bị bỏ, chỉ không hiện trong băng vì băng chỉ lấy 4 câu: dòng 9 «value phải là số hữu hạn», dòng 10 «case chỉ nhận 1, 2, 3, 4 hoặc 5».

2. Mở tab **Nhập thủ công**, xem ba dòng mới.
   Kết quả:
   - C14 13,5 → **Chỉ số C14**, **Đạt** (nằm trong 13,02–14,39).
   - tCA 99,5 → **Hàm lượng t-CA**, **Đạt** (lớn hơn 99).
   - tCA 99 → **Hàm lượng t-CA**, **Không đạt** (không lớn hơn 99).
   Sáu dòng kia không có mặt trong bảng.

3. Import lại đúng file `gc-demo-tron.csv`.
   Kết quả: «Tệp đã được nhập». Không thêm 3 dòng nữa.

### Bước C — Cả tệp không lưu được

1. Tạo `gc-demo-sai-het.csv` rồi import.

```csv
batch_no,analyte,value,unit
KHONG-CO-LO,C14,13.5,%
NVL-GC-001,C14,-2,%
```

   Kết quả: băng đỏ «Import thất bại — không có dòng nào được lưu». Chữ lỗi gồm «Tệp không hợp lệ.» rồi «Dòng 2: không tìm thấy lô KHONG-CO-LO.» và «Dòng 3: value không được âm.» Bảng kết quả không thêm dòng.

2. Tạo `gc-demo-thieu-cot.csv` rồi import.

```csv
batch_no,analyte,value
NVL-GC-001,C14,13.5
```

   Kết quả: băng đỏ «Import thất bại — không có dòng nào được lưu». Chữ lỗi «Tệp không hợp lệ. Thiếu cột bắt buộc: unit.» Bảng không thêm dòng.

### Bước D — Xem SPC, đủ năm trường hợp

Ở tab **Import GC & SPC**, khung **Biểu đồ kiểm soát SPC**. Chọn chỉ tiêu và trường hợp. File mẫu có 12 điểm mỗi ô, nên cả năm trường hợp đều vẽ được. Số dưới đây là của riêng file mẫu, khi lọc đúng một trường hợp.

Chỉ tiêu **C14**:

1. Trường hợp 1 — Giá trị ổn định.
   Kết quả: vẽ 12 điểm. Trung bình 13,500. UCL 13,522. LCL 13,478. Điểm mới nhất 13,5, nằm trong hai đường. Nhận xét «Kết quả nằm trong giới hạn kiểm soát» — «Quá trình đang ổn định.»

2. Trường hợp 2 — Dao động nhẹ.
   Kết quả: vẽ 12 điểm. Trung bình 13,494. UCL 13,662. LCL 13,326. Điểm mới nhất 13,52, nằm trong hai đường. Cùng nhận xét «Quá trình đang ổn định.» Hai đường rộng hơn trường hợp 1.

3. Trường hợp 3 — Gần giới hạn.
   Kết quả: vẽ 12 điểm. Trung bình 13,472. UCL 13,580. LCL 13,364. Điểm mới nhất 13,56, vẫn dưới UCL nên chưa vượt. Nhận xét có hai câu: «Có xu hướng biến động bất thường» — «Có 7 điểm liên tiếp tăng.» và «Có điểm gần giới hạn» — «2 điểm nằm sát giới hạn (từ 2σ trở lên) nhưng vẫn giữa UCL và LCL.»

4. Trường hợp 4 — Vượt giới hạn trên.
   Kết quả: vẽ 12 điểm. Trung bình 13,500. UCL 13,522. LCL 13,478. Điểm mới nhất 14,15, chấm đỏ, nằm trên UCL. Nhận xét «Có điểm vượt giới hạn» — «Phát hiện 1 điểm ngoài giới hạn kiểm soát (1 điểm trên UCL, 0 điểm dưới LCL).» Dòng C14 14,15 trong bảng kết quả của file mẫu vẫn là **Đạt**, vì 14,15 còn trong khoảng chất lượng 13,02–14,39. Vượt SPC không đổi Đạt thành Không đạt.

5. Trường hợp 5 — Thấp hơn giới hạn dưới.
   Kết quả: vẽ 12 điểm. Trung bình 13,500. UCL 13,522. LCL 13,478. Điểm mới nhất 13,08, chấm đỏ, nằm dưới LCL. Nhận xét «Có điểm vượt giới hạn» — «Phát hiện 1 điểm ngoài giới hạn kiểm soát (0 điểm trên UCL, 1 điểm dưới LCL).» 13,08 vẫn trong 13,02–14,39 nên dòng kiểm nghiệm của file mẫu vẫn **Đạt**.

Chỉ tiêu **t-CA**, cùng năm trường hợp:

1. Trường hợp 1.
   Kết quả: trung bình 99,700. UCL 99,722. LCL 99,678. Điểm mới nhất 99,7, trong đường. «Quá trình đang ổn định.»

2. Trường hợp 2.
   Kết quả: trung bình 99,694. UCL 99,862. LCL 99,526. Điểm mới nhất 99,72, trong đường. «Quá trình đang ổn định.»

3. Trường hợp 3.
   Kết quả: trung bình 99,672. UCL 99,780. LCL 99,564. Điểm mới nhất 99,76, chưa vượt UCL. «Có 7 điểm liên tiếp tăng.» và «2 điểm nằm sát giới hạn».

4. Trường hợp 4.
   Kết quả: trung bình 99,700. UCL 99,722. LCL 99,678. Điểm mới nhất 99,98, chấm đỏ, trên UCL. «1 điểm trên UCL, 0 điểm dưới LCL.»

5. Trường hợp 5.
   Kết quả: trung bình 99,700. UCL 99,722. LCL 99,678. Điểm mới nhất 99,2, chấm đỏ, dưới LCL. «0 điểm trên UCL, 1 điểm dưới LCL.»

6. Chỉ tiêu C14, ô trường hợp để **Tất cả trường hợp**.
   Kết quả: gộp 60 điểm C14 của năm trường hợp. Vì trường hợp 4 và 5 cố tình lệch, biểu đồ có điểm ngoài đường và nhận xét «Có điểm vượt giới hạn». Các dòng C14 của file mẫu trong bảng kết quả không đổi trạng thái.

7. Chọn một chỉ tiêu chưa đủ 10 điểm (ví dụ sau khi xóa dữ liệu, hoặc một trường hợp không có trong file).
   Kết quả: không vẽ đường. Khung «Chưa đủ dữ liệu SPC» và ghi số điểm đang có, ví dụ «hiện có 0 điểm» hoặc «hiện có 9 điểm».

---

## Việc không làm trên màn này

- Không giải phóng lô ở Kiểm nghiệm. Kết quả Đạt rồi sang **Phê duyệt chất lượng**, tài khoản `attp` / `attp123`.
- Không dùng SPC để kết luận lô Không đạt. Trường hợp 4 và 5 ở trên là ví dụ: điểm ngoài đường SPC, nhưng C14 của file mẫu vẫn Đạt.
- Không có nút «Đã tái xử lý». Muốn cất lại thành phẩm thô thì tạo mẻ chưng cất lại bên **Sản xuất**, đầu vào là lô BTP-THO đã giải phóng.
