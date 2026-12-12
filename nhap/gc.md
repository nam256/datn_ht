# Import GC và biểu đồ SPC

Màn **Phòng kiểm nghiệm → Import GC & SPC** nhận file CSV hoặc Excel do máy sắc ký khí (GC) xuất ra, ghi thành nhiều kết quả kiểm nghiệm, rồi vẽ biểu đồ kiểm soát SPC.

File Excel mẫu 5 trường hợp **không phải** năm lô hàng đang nằm trong kho, và **không sản xuất ra thành phẩm**. Nhà máy trong đề tài chỉ có một dòng: tinh dầu quế (`NVL-QUE`) chưng cất thành t-Cinnamic Aldehyde. File mẫu bám đúng dòng đó, nhưng chỉ để có số liệu vẽ biểu đồ.

## Hai việc khác nhau

| Việc | Làm ở đâu | Kết quả |
|---|---|---|
| Nhập kho rồi kiểm nghiệm một lô thật | Thủ kho nhập lô → Lab nhập C14 (thủ công hoặc file) → ATTP giải phóng | Lô được phép xuất cho sản xuất |
| Import file mẫu 5 trường hợp | Lab tải `gc-giam-sat-mau.xlsx` rồi import | Có điểm trên biểu đồ SPC. Không ra thành phẩm, không tăng tồn |

Chu kỳ sản xuất thật vẫn là: nhập quế → đo C14 (CCP1) → ATTP ký → giữ chỗ → chưng cất → đo nhiệt độ đỉnh và % t-CA (CCP2) → ATTP ký lô thành phẩm. Import GC không thay bước chưng cất.

## Vì sao file mẫu chỉ có tinh dầu quế

Cả 120 dòng trong file (5 trường hợp × 12 điểm × 2 chỉ tiêu) đều ghi `batch_no = NVL-GC-001`.

Lô này là lô giả cho biểu đồ:

- Vật tư là `NVL-QUE` (tinh dầu quế), kho `KHO-NVL`.
- Nếu chưa có lô, hệ thống tự tạo khi import.
- Số lượng tồn = **0**. Phiếu ghi: “Lô mẫu giám sát SPC — không phát sinh tồn kho”.
- Không có mẻ sản xuất, không có lô thành phẩm, không giữ chỗ, không xuất kho.

Một lô giả là đủ vì biểu đồ SPC cần **nhiều lần đo cùng một chỉ tiêu theo thời gian**, không cần nhiều mã hàng. Năm “trường hợp” là năm kiểu biến động của cùng lô đó, không phải năm sản phẩm.

## Hai chỉ tiêu trên cùng file

File có cả `C14` và `tCA` vì biểu đồ cho chọn một trong hai chỉ tiêu. Cả hai đều là số đo của nhà máy, nhưng đứng ở hai chỗ khác nhau trên dây chuyền:

- **C14** là chỉ số của **nguyên liệu** tinh dầu quế. Đây là CCP1. Đạt khi nằm trong khoảng 13,02 đến 14,39.
- **tCA** là hàm lượng t-Cinnamic Aldehyde của **thành phẩm** sau chưng cất. Đây là một vế của CCP2. CCP2 đạt khi nhiệt độ đỉnh từ 107 đến 110 °C **và** hàm lượng t-CA lớn hơn 99%.

Trên file mẫu, hai chỉ tiêu được gắn cùng `NVL-GC-001` chỉ để demo hai biểu đồ mà không cần chạy một mẻ thật. Gắn t-CA vào lô nguyên liệu mẫu **không có nghĩa** quế trong kho đã thành t-CA, và cũng **không tạo** lô thành phẩm.

Khi import file của lô thật:

- Dòng `C14` ghi kết quả vào lô có `batch_no` đó và cập nhật CCP1 của lô (lấy **dòng C14 cuối cùng** trong file làm giá trị hiện tại của lô).
- Dòng `tCA` chỉ thêm một kết quả kiểm nghiệm gắn với lô (và với mẻ, nếu lô đó sinh ra từ một mẻ). File GC không có nhiệt độ đỉnh, nên riêng dòng t-CA **không đủ** để kết luận CCP2 đạt. CCP2 đạt vẫn phải ghi trên mẻ sản xuất, đủ cả nhiệt độ đỉnh và % t-CA.

## Năm trường hợp dùng để làm gì

Cột `case` chỉ để lọc biểu đồ. Không phải mã kho, không phải mã thành phẩm.

| Trường hợp | Kiểu số | Ý nghĩa trên biểu đồ |
|---|---|---|
| 1 | Giá trị ổn định | Nằm trong giới hạn kiểm soát |
| 2 | Dao động nhẹ | Biến động bình thường |
| 3 | Gần giới hạn | Cần theo dõi |
| 4 | Điểm cuối vượt trên | Cảnh báo bất thường |
| 5 | Điểm cuối thấp hơn dưới | Cảnh báo bất thường |

Mỗi trường hợp có 12 điểm C14 và 12 điểm t-CA. Biểu đồ cần ít nhất 10 điểm mới tính được giới hạn.

Các số trong file mẫu đều nằm trong ngưỡng chất lượng (C14 trong 13,02–14,39; t-CA lớn hơn 99). Điểm “vượt” ở trường hợp 4 và 5 là vượt **giới hạn kiểm soát SPC** (trung bình ± 3σ), không phải vượt ngưỡng CCP. Vượt SPC nghĩa là quá trình đo đang lệch so với chính nó, cần xem nguyên nhân. Hàng vẫn có thể đạt tiêu chuẩn chất lượng.

## Khi bấm Import thì hệ thống làm gì

Chỉ tài khoản Lab hoặc quản trị được import. Một dòng sai thì **cả file không ghi**. Import lại đúng cùng nội dung file thì không nhân đôi (so hash SHA-256).

Với từng dòng hợp lệ, hệ thống:

1. Tìm lô theo `batch_no`. Không thấy thì báo lỗi, trừ `NVL-GC-001` thì tạo lô tồn 0 như trên.
2. `analyte` chỉ nhận `C14` hoặc `tCA`. `unit` phải là `%`. `value` phải là số. `case` nếu có thì chỉ 1 đến 5.
3. Ghi một dòng `lab_tests`. Dòng C14 còn ghi đè `ccp1_c14` và `ccp1_status` của lô.
4. Nếu kết quả là không đạt ngưỡng CCP thì mở CAPA. File mẫu không rơi vào nhánh này vì mọi số đều trong ngưỡng chất lượng.
5. Không đổi trạng thái giải phóng lô, không tăng tồn, không tạo mẻ, không tạo thành phẩm.

Sau đó tab SPC đọc các kết quả đã lưu, tính:

- Đường trung tâm (CL) = trung bình các điểm nền.
- Độ lệch chuẩn σ.
- UCL = trung bình + 3σ, LCL = trung bình − 3σ.
- Sai số của một điểm = giá trị đo − trung bình.

Điểm mới nhất được so với giới hạn tính từ các điểm đứng trước, để chính điểm đó không tự nới giới hạn của nó. Chọn “Trường hợp” trên màn hình chỉ lọc điểm có cùng `case` rồi tính lại biểu đồ.

## Cột trong file

| Cột | Bắt buộc | Ý nghĩa |
|---|---|---|
| `batch_no` | Có | Mã lô đã có trong kho, hoặc `NVL-GC-001` với file mẫu |
| `analyte` | Có | `C14` hoặc `tCA` |
| `value` | Có | Số đo |
| `unit` | Có | Luôn là `%` |
| `tested_at` | Không | Thời điểm đo, dạng `2026-10-01T08:00:00` |
| `case` | Không | 1 đến 5, để lọc biểu đồ mẫu |

Sheet import là `DuLieu`. Sheet `HuongDan` chỉ để đọc, không được ghi vào cơ sở dữ liệu.

## BTP-THO là gì, và vì sao danh mục vẫn có nó

`BTP-THO` không nằm trong file import GC. Import GC không tạo bán thành phẩm và không nhập kho mặt hàng này. Sau khi reset, danh mục vẫn có ba mã vì seed luôn tạo dữ liệu nền, mỗi mã tồn 0 kg:

| Mã | Loại | Vai trò trên dây chuyền |
|---|---|---|
| `NVL-QUE` | Nguyên liệu | Tinh dầu quế mua về. Đây là đầu vào duy nhất của mẻ sản xuất thường. |
| `TP-TCA` | Thành phẩm | t-Cinnamic Aldehyde sau khi mẻ hoàn thành và đủ điều kiện đóng phuy. |
| `BTP-THO` | Bán thành phẩm | Thành phẩm thô, hàng chưa phối trộn, dùng khi mẻ phải chưng cất lại. |

Nhà máy chỉ mua tinh dầu quế rồi chưng cất ra t-CA. Không có nguyên liệu thứ hai. `BTP-THO` không phải hàng mua thêm. Nó là tên của hàng nằm giữa chừng, khi mẻ chưng cất từ chính dầu quế chưa ra được thành phẩm đóng phuy.

Theo chương trình thẩm tra của nhà máy, sau chưng cất có hai nhánh:

1. **Mẻ thường.** Nhiệt độ đỉnh cột nằm trong 107–110 °C và hàm lượng t-CA đủ. Hàng đi tiếp chiết rót, bơm nitơ, phối trộn, đóng phuy. Mã thành phẩm của nhánh này là `TP-TCA`.
2. **Mẻ phải chưng cất lại.** Phần cất ra chưa đạt để đóng thành phẩm. Nhà máy giữ lại, gọi là bán thành phẩm, rồi đem chưng cất lần nữa. Khi hàm lượng t-CA lớn hơn 99%, hàng đó là thành phẩm thô: đã đạt hàm lượng nhưng chưa phối trộn và chưa đóng phuy thành phẩm. Mã `BTP-THO` là tên kho của hàng ở nhánh này.

Tồn tối thiểu 20 kg trên `BTP-THO` chỉ là ngưỡng cảnh báo của danh mục. Reset không nhập một kg nào. Muốn có tồn thật thì phải có phiếu nhập hoặc một mẻ sản xuất chọn đúng mã này làm đầu ra. Phiếu nhập kho dành cho dầu quế mua về (`NVL-QUE`). Không dùng phiếu nhập để “tạo” bán thành phẩm thay cho bước chưng cất.

Trên phần mềm, loại mẻ `redistill` là cờ cho nhánh chưng cất lại. Mẻ thường vẫn lấy `NVL-QUE` và ra `TP-TCA`. File GC mẫu không tham gia nhánh này: nó chỉ gắn số đo vào lô giả `NVL-GC-001` để vẽ biểu đồ.

## Tóm lại

Import GC là cách đưa nhiều kết quả đo vào sổ kiểm nghiệm và lên biểu đồ SPC. File 5 trường hợp là dữ liệu dạy biểu đồ cho tinh dầu quế, gắn một lô tồn 0. Nó không kiểm hàng đang có sẵn trong kho và không sinh thành phẩm. Thành phẩm chỉ xuất hiện khi chạy mẻ sản xuất từ lô quế đã được giải phóng. `BTP-THO` là mã kho của thành phẩm thô khi mẻ phải chưng cất lại, không phải nguyên liệu thứ hai và không phải dòng trong file GC.
