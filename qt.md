# Nói liền — thuật toán gì, nằm ở đâu

Năm thuật toán. Không có học máy, không có IoT. Model là các bảng trong `backend/app/models.py`.

**1. So ngưỡng CCP** — `backend/app/services/ccp.py`

Người nhập số. Hàm trả đạt, không đạt, hoặc chưa đủ số. Không có ô gõ chữ “đạt”.

- C14 từ 13,02 đến 14,39 thì đạt. Ngoài khoảng thì không đạt. Hàm `evaluate_ccp1`.
- Chưng cất phải đủ hai việc: nhiệt độ đỉnh 107 đến 110, và hàm lượng trên 99%. Thiếu một số thì chưa kết luận. Hàm `evaluate_ccp2`.
- Ai ghi số: Lab gọi từ `backend/app/routers/lab.py`. Kỹ thuật ghi nồi gọi từ `backend/app/routers/production.py`.

**2. Giữ rồi mới ký (Hold-Release)** — `backend/app/services/quality_release.py`, hàm `transition_batch`

Lô đi từng bậc: cách ly → lấy mẫu → đang kiểm → chờ ký → giải phóng hoặc từ chối. Nhảy cóc thì máy trả lỗi. Lab chỉ được đẩy bậc kiểm. An toàn thực phẩm mới được ký, và phải ghi lý do. Chưa đạt C14 thì không cho vào chờ ký.

Cửa nhận nút bấm: `change_batch_status` trong `backend/app/routers/quality.py`.

**3. Phiếu khắc phục phải đi hết (CAPA)** — `backend/app/services/capa.py`, hàm `transition_capa`

Mở → điều tra → làm → xác minh → đóng. Thiếu nguyên nhân hoặc thiếu xác minh thì không đóng được. Một lỗi chỉ một phiếu đang mở. Hàm tạo phiếu là `create_capa_for_failure`. Không đạt ở Lab, không đạt ở nồi, hoặc bị từ chối ký thì phiếu tự mở.

**4. Hết hạn trước thì lấy trước (FEFO)** — `backend/app/services/fefo.py`, hàm `suggest_fefo`

Chỉ lấy lô đã được ký, còn hạn, còn hàng chưa hứa cho mẻ khác. Lô nào hết hạn sớm lấy trước. Xin 35 kg thì lấy hết lô sớm, thiếu bao nhiêu lấy lô kế. Không đủ thì hủy cả lệnh, không giữ một nửa. Hàm này chỉ tính. Ghi “đã hứa” là `approve_order` trong `backend/app/routers/production.py`. Tồn chỉ giảm khi bắt đầu mẻ, hàm `start_order` cùng file.

**5. Thử thu hồi, không đụng kho** — `backend/app/services/recall.py`, hàm `simulate_recall`

Hỏi: lô này đã chảy vào mẻ nào, mẻ đó ra lô nào. Đi tiếp các tầng sau. Không trừ tồn, không đổi trạng thái. Nút trên web lưu kết quả ở `create_recall_simulation` trong `backend/app/routers/reports.py`.

Ba cái phụ, nói nếu thầy hỏi:

- **SPC** (`backend/app/services/spc.py`): trung bình các điểm cũ, cộng trừ 3 lần độ lệch. Điểm mới không được tự nới giới hạn của nó. Dưới 10 điểm thì chưa vẽ. Không thay CCP.
- **Nhập file** (`backend/app/services/gc_import.py`): đọc CSV, băm file để không nhập trùng, rồi gọi đúng hàm CCP ở mục 1.
- **Chat** (`backend/app/services/assistant_intent.py` rồi `assistant.py`): nhìn từ khóa, gọi hàm đọc kho. Không bịa số. Không phải ChatGPT. Ô chat trên màn hình chỉ là `frontend/src/components/AssistantWidget.tsx`.

Một câu luồng: nhập quế thì lô bị cách ly → Lab nhập C14 → ATTP ký → quản lý duyệt mẻ, máy giữ lô hết hạn sớm → chạy mẻ mới trừ tồn → ghi nhiệt độ và hàm lượng → lô thành phẩm lại chờ ký. Đạt ở nồi vẫn chưa được dùng.

Phần dài hơn nằm bên dưới. Mai chỉ cần năm mục trên.

---

# Câu hỏi mai — nói được chi tiết

Đề tài: hệ thống quản lý chất lượng số cho t-Cinnamic Aldehyde tại Oxeyns Long An. Tích hợp Hold-Release, CAPA, FEFO và mô phỏng thu hồi lô.

Thầy yêu cầu 10 phút cả slide và demo, camera thấy tay. Không demo đăng nhập, đăng xuất, thêm sửa xóa thông thường. Nói thẳng giải thuật và luồng dữ liệu. File thì demo nhập CSV sắc ký và xuất PDF / CSV cho nhanh. Có demo chat.

Đề tài này không có mô hình học máy và không có IoT. Nếu thầy hỏi model hoặc IoT thì nói đúng như mục cuối, đừng gán thêm.

## Nhịp 10 phút

| Phút | Làm gì |
|------|--------|
| 0:00–0:40 | Một câu bài toán: cùng một mã lô phải trả lời được còn bao nhiêu và có được dùng không. |
| 0:40–2:30 | Bốn giải thuật trên slide: ngưỡng CCP, máy trạng thái Hold-Release, vòng CAPA, chọn lô FEFO. Nhắc thu hồi là duyệt cây chỉ đọc. |
| 2:30–4:00 | Luồng một lô: nhập → cách ly → Lab ghi số → chờ ký → ATTP giải phóng hoặc từ chối. Không đạt thì mở CAPA. |
| 4:00–8:30 | Demo: lô không đạt tự mở CAPA; duyệt mẻ thấy giữ lô hết hạn sớm; truy xuất rồi mô phỏng thu hồi; nhập CSV; tải PDF; một câu chat. |
| 8:30–10:00 | Chat một câu tồn hoặc thu hồi. Dừng, xin hỏi. |

Đăng nhập sẵn các vai `lab`, `attp`, `ql_nm` trên các tab. Không quay màn hình gõ mật khẩu.

## Bản đồ code

Luật nằm ở `backend/app`. Router nhận request, kiểm tra vai trò, gọi service, rồi `commit` hoặc `rollback`. Service không tự commit. Giao diện `frontend/src` chỉ gửi số, không tính đạt hay không đạt.

| Việc | File | Hàm | Tác dụng |
|------|------|-----|----------|
| Ngưỡng CCP | `backend/app/services/ccp.py` | `evaluate_ccp1`, `evaluate_ccp2`, `evaluate_lab_tca` | Nhận số đo, trả `pending` / `pass` / `fail`. Không ghi database. |
| Nhập kết quả Lab | `backend/app/routers/lab.py` | `create_test` | Cấm nhập sai chỉ tiêu, gọi luật CCP, ghi `lab_tests`, cập nhật lô, mở CAPA nếu fail. |
| Nhập file GC | `backend/app/routers/lab.py` → `backend/app/services/gc_import.py` | `gc_import` → `import_gc_csv` | Đọc CSV/Excel, chống file trùng, ghi kết quả Lab và CAPA. |
| SPC | `backend/app/routers/lab.py` → `backend/app/services/spc.py` | `get_spc` → `calculate_spc` | Lấy dãy `lab_tests`, tính mean và giới hạn ±3 sigma. Không ghi lô. |
| Đổi trạng thái lô | `backend/app/routers/quality.py` → `backend/app/services/quality_release.py` | `change_batch_status` → `transition_batch` | Máy trạng thái Hold-Release, phân quyền, ghi lịch sử và chữ ký. |
| Tải PDF | `backend/app/routers/quality.py` → `backend/app/services/pdf_export.py` | `batch_release_certificate` → `release_certificate_pdf` | Dựng PDF lúc tải từ lô đã ký. Không lưu file trong bảng. |
| Mở và đi CAPA | `backend/app/services/capa.py` | `create_capa_for_failure`, `transition_capa` | Một nguồn một phiếu đang mở. Đủ bước mới đóng. Hướng xử lý sửa lô hoặc tạo mẻ. |
| Chọn lô FEFO | `backend/app/services/fefo.py` | `suggest_fefo` | Lọc, sắp hết hạn sớm, chia số lượng. Chưa ghi giữ chỗ. |
| Duyệt / chạy / xong mẻ | `backend/app/routers/production.py` | `approve_order`, `start_order`, `add_operation`, `complete_order`, `cancel_order` | Ghi giữ chỗ, trừ tồn, ghi CCP2, tạo lô ra. |
| Nhập kho | `backend/app/routers/stock.py` | `stock_receipt` | Tạo lô cách ly, CCP1 còn chờ, phiếu nhập. |
| Thu hồi | `backend/app/services/recall.py` → `backend/app/routers/reports.py` | `simulate_recall` → `create_recall_simulation` | Duyệt cây chỉ đọc, rồi lưu kết quả diễn tập. |
| Truy xuất | `backend/app/routers/reports.py` | `trace_batch` | Đi xuôi và đi ngược theo usage và lô ra của mẻ. |
| Chat | `backend/app/routers/assistant.py` → `backend/app/services/assistant_intent.py` và `assistant.py` | `ask_assistant` → `classify_intent`, `answer_question` | Local: từ khóa chọn tool chỉ đọc. Không ghi kho. |
| Khai báo bảng | `backend/app/models.py` | các class `StockBatch`, `LabTest`, … | Map một class một bảng. Đây là “model” của đề tài, không phải model học máy. |
| Báo trình duyệt tải lại | `backend/app/services/live.py` | `announce`, `roles_for` | Tín hiệu trong một process. Không phải IoT. |
| Ô chat trên web | `frontend/src/components/AssistantWidget.tsx` | widget gửi câu hỏi | Chỉ hiện câu. Luật trả lời nằm ở backend. |

Cấu hình chat demo: `backend/.env`, dòng `AI_PROVIDER=local`. Mặc định trong code nếu thiếu biến là `none`, xem `backend/app/config.py`.

---

## 1. Đề tài làm gì, khác phần mềm kho chỗ nào?

**Code của bốn lỗ luận văn:** người ký tách khỏi người đo là `transition_batch` trong `backend/app/services/quality_release.py`. Phiếu phải đi hết bước là `transition_capa` trong `backend/app/services/capa.py`. Giữ chỗ theo hạn là `suggest_fefo` trong `backend/app/services/fefo.py` và `approve_order` trong `backend/app/routers/production.py`. Thu hồi không sửa tồn là `simulate_recall` trong `backend/app/services/recall.py`.

Kho biết số lượng. Đề tài buộc số lượng đó dính với quyết định chất lượng trên cùng mã lô.

Thủ kho tạo lô thì lô vào cách ly. Thủ kho không có ô gõ “đạt”. Chỉ Lab nhập số đo. Chỉ An toàn thực phẩm giải phóng hoặc từ chối. Lô chưa giải phóng thì không giữ chỗ cho mẻ và không xuất sản xuất.

Bốn lỗ luận văn đóng: tách người đo và người ký; phiếu khắc phục phải đi hết bước; giữ chỗ theo hạn dùng, không giữ dở; thử thu hồi mà không sửa tồn.

Ngoài phạm vi: kế toán, nhân sự, ứng dụng điện thoại, đọc số thẳng từ máy sắc ký, đưa lên internet vận hành thật. Chưa thay sổ giấy nhà máy. Chưa có nghiệm thu doanh nghiệp đã ký.

## 2. CCP1 và CCP2 tính thế nào?

**Code:** `backend/app/services/ccp.py`. Ba hàm thuần, không mở database.

- `evaluate_ccp1(c14)` — so C14 với 13,02–14,39.
- `evaluate_ccp2(t_top, t_ca_percent)` — cần đủ nhiệt độ đỉnh và hàm lượng mới được `pass`.
- `evaluate_lab_tca(t_ca_percent)` — chỉ xét hàm lượng trên phiếu Lab, không xét nhiệt độ.

Ai gọi: `create_test` và `import_gc_csv` gọi hai hàm đầu và hàm Lab. `add_operation` trong `backend/app/routers/production.py` gọi `evaluate_ccp2`.

Ngưỡng lấy từ quy trình HACCP nhà máy, không phải số đặt cho đẹp.

CCP1, lúc nhận tinh dầu quế, chỉ số C14:

- Chưa có số: `pending`.
- Từ 13,02 đến 14,39 thì `pass`, hai đầu khoảng đều tính đạt.
- Ngoài khoảng: `fail`.

CCP2, lúc chưng cất, cần đủ hai điều kiện:

- Nhiệt độ đỉnh từ 107 đến 110 °C.
- Hàm lượng t-Cinnamic Aldehyde lớn hơn 99%. Nhỏ hơn hoặc bằng 99% là không đạt.

Nếu mới có một trong hai số thì CCP2 vẫn `pending`, chưa kết luận đạt. Thiếu một điều kiện khi đã có số thì `fail`. Người chỉ nhập số. Máy so ngưỡng. Không có chỗ gõ chữ đạt.

Hàm lượng trên phiếu Lab (`evaluate_lab_tca`) chỉ xét phần trăm, không xét nhiệt độ. Không đạt thì không đưa lô sang chờ giải phóng.

## 3. Hold-Release đi những trạng thái nào, ai được bấm?

**Code:** `backend/app/services/quality_release.py`, hàm `transition_batch`. Cửa API là `change_batch_status` trong `backend/app/routers/quality.py`, đường `POST /batches/{id}/transition`. PDF là `batch_release_certificate` cùng file router, gọi `release_certificate_pdf` trong `backend/app/services/pdf_export.py`.

`transition_batch` làm bốn việc: từ chối cặp trạng thái không có trong `ALLOWED_TRANSITIONS`, kiểm tra role, cấm chờ ký nếu CCP1 chưa `pass`, rồi ghi lô, lịch sử và phiếu ký.

Chuỗi hợp lệ, cấm nhảy bậc:

`quarantine` → `sampling` → `under_test` → `awaiting_release` → `released` hoặc `rejected`.

Từ `under_test` còn được sang `rejected` hoặc `retest`. Từ `retest` chỉ quay lại `under_test`.

Lab (hoặc quản trị) làm các bước kiểm. An toàn thực phẩm (hoặc quản trị) mới được `awaiting_release` → `released` hoặc `rejected`. Lúc ký phải có lý do và xác nhận, không được để trống.

Gửi chờ ký chỉ khi CCP1 đã `pass`. Mỗi lần đổi bậc ghi một dòng lịch sử: trạng thái cũ, trạng thái mới, lý do, người, thời điểm. Lịch sử chỉ thêm, không sửa bậc cũ.

Khi vào chờ giải phóng thì tạo phiếu phê duyệt. Khi giải phóng hoặc từ chối thì ghi người ký, quyết định và thời điểm ký.

Chứng nhận PDF không cất sẵn trong database. Lúc bấm tải, ReportLab dựng từ lô đã giải phóng và phiếu đã có chữ ký. Chưa ký thì không tải được.

## 4. CAPA mở khi nào, vì sao không đóng khống?

**Code:** `backend/app/services/capa.py`.

- `create_capa_for_failure` — tạo phiếu `open` hoặc trả phiếu đang mở của cùng nguồn. Được gọi từ `create_test` (`lab.py`), `import_gc_csv` (`gc_import.py`), `add_operation` (`production.py`), `change_batch_status` khi từ chối (`quality.py`).
- `transition_capa` — chỉ cho đi một bậc kế. Sang chờ hành động thì `_apply_disposition` sửa lô hoặc tạo mẻ chưng lại ngay, không đợi lúc đóng.

Một nguồn không đạt chỉ một phiếu đang mở. Gửi lại cùng nguồn thì trả phiếu cũ, không tạo bản thứ hai. Hạn xử lý mặc định 14 ngày.

Ba nguồn hợp lệ:

- Kết quả Lab `fail`.
- Bản ghi vận hành CCP2 `fail`.
- Lô bị An toàn thực phẩm từ chối.

Vòng đời không nhảy bước: `open` → `investigating` → `action_pending` → `verification` → `closed`.

Điều kiện từng bậc:

- Sang điều tra: phải có nguyên nhân.
- Sang chờ hành động: phải chọn hướng xử lý, rồi máy áp dụng hướng đó ngay.
- Sang xác minh: phải có nguyên nhân, việc đã làm, và nội dung xác minh. Chỉ An toàn thực phẩm.
- Đóng: phải đủ nguyên nhân, hành động, hướng xử lý, xác minh, người xác minh, thời điểm, và đã có mã kết quả (`result_ref`). Thiếu một mục thì máy trả lỗi, hồ sơ không thành đã xong.

Bốn hướng xử lý:

- Kiểm lại: lô về `retest`.
- Loại: lô về `rejected`, đồng thời nhả mọi giữ chỗ đang active của lô đó.
- Làm lại: tạo mẻ chưng cất lại (`redistill`) từ lô bán thành phẩm thô đã giải phóng, trạng thái mẻ là nháp.
- Chấp nhận sử dụng: chỉ An toàn thực phẩm, phải ghi lý do. Lô được giải phóng, bật cờ miễn CCP1 (`ccp1_waived`), ký chứng nhận. Số đo gốc giữ nguyên, không sửa thành đạt.

Lab hoặc kỹ thuật cập nhật hai bước đầu. An toàn thực phẩm xác minh và đóng.

## 5. FEFO chọn lô ra sao? Giữ chỗ thế nào?

**Code:** `backend/app/services/fefo.py`, hàm `suggest_fefo`. Hàm này chỉ trả danh sách chia. Ghi giữ chỗ là `approve_order` trong `backend/app/routers/production.py`. Trừ tồn là `start_order` và `_issue_for_production` cùng file. Hủy là `cancel_order` cùng file.

`suggest_fefo` lọc lô được dùng, sắp hết hạn sớm, chia tham lam. `approve_order` thấy không đủ thì rollback, không ghi nửa giữ chỗ.

FEFO ở đây là hết hạn trước thì xuất trước, không phải nhập trước xuất trước. Với hương liệu, hạn dùng nặng hơn ngày nhập.

Ba số trên một lô:

- Đang có: `quantity`.
- Đã hứa: tổng giữ chỗ đang `active`.
- Còn dùng được: đang có trừ đã hứa. Không âm.

Khi quản lý nhà máy duyệt mẻ nháp, máy gọi `suggest_fefo`:

1. Lọc đúng vật tư, đúng kho. Mẻ thường lấy `NVL-QUE`. Mẻ chưng cất lại lấy `BTP-THO`.
2. Lô phải đã giải phóng, CCP1 đạt hoặc đã được miễn, số lượng dương, chưa hết hạn. Hạn trống vẫn được xét nhưng xếp sau lô có hạn.
3. Sắp xếp: lô có hạn trước, hạn sớm trước, rồi ngày tạo, rồi id.
4. Trên PostgreSQL, khóa các dòng lô ứng viên bằng `FOR UPDATE` trước khi chia, để hai lệnh không cùng tính một ký.
5. Chia tham lam: mỗi lô lấy min(còn dùng được, phần còn thiếu) cho đến đủ số kế hoạch.
6. Không đủ thì `rollback` cả lệnh duyệt. Không giữ một nửa, không chuyển mẻ sang đã duyệt.
7. Đủ thì ghi từng dòng giữ chỗ `active` và chuyển mẻ sang `approved` trong cùng một commit.

SQLite dùng khi lập trình và test tuần tự. Khóa dòng song song chỉ kết luận trên PostgreSQL.

Bắt đầu mẻ: khóa các giữ chỗ active (PostgreSQL), kiểm tra lại đã giải phóng, CCP1, còn hạn, còn tồn, trừ tồn, sinh phiếu xuất `PX`, gắn `ProductionMaterialUsage`, giữ chỗ sang `consumed`, mẻ sang `running`.

Hủy lúc chưa chạy: giữ chỗ active chuyển `released`, không đụng tồn. Hủy sau khi đã xuất: cộng lại tồn và lập phiếu nhập đảo, không xóa phiếu xuất cũ.

## 6. Mô phỏng thu hồi duyệt gì, có đụng kho không?

**Code:** `backend/app/services/recall.py`, hàm `simulate_recall`. Chỉ đọc `production_material_usages` và `production_orders`. API lưu diễn tập là `create_recall_simulation` trong `backend/app/routers/reports.py`. CSV là `export_recall_simulation_csv` cùng file. Đi xuôi / đi ngược trên màn hình là `trace_batch` cùng file.

`simulate_recall` không có lệnh sửa tồn hay sửa trạng thái. Router mới thêm một dòng `recall_simulations`.

Đây là duyệt theo chiều rộng phía sau lô gốc, không phải lệnh thu hồi thật.

Đi từ lô gốc, depth 0. Mỗi vòng tìm `ProductionMaterialUsage` của các lô đang ở biên, gom theo mẻ chưa thăm, lấy lô thành phẩm đầu ra của mẻ đó, ghi mẻ bị ảnh hưởng và lô đầu ra với depth tăng 1. Lô và mẻ đã thăm thì không đi lại, tránh vòng lặp. Hết biên thì dừng.

Kết quả: mã lô gốc, danh sách lô, danh sách mẻ, thời gian chạy tính bằng mili giây. Không trừ tồn, không đổi trạng thái chất lượng, không đóng CAPA. Xuất CSV để diễn tập.

Đi xuôi: nguyên liệu vào mẻ nào, mẻ ra thành phẩm nào. Đi ngược: thành phẩm làm từ những lô nào. Mã QR chỉ mở hồ sơ lô để xem.

## 7. SPC là mô hình gì?

**Code:** `backend/app/services/spc.py`, hàm `calculate_spc`. API là `get_spc` trong `backend/app/routers/lab.py`, đường `GET /lab/spc`. Router lấy số từ `lab_tests` rồi đưa list vào hàm. Hàm trả kết quả, không ghi bảng.

Không phải mô hình học máy. Là biểu đồ kiểm soát Shewhart trên dãy số đo.

Dưới 10 điểm: trả `insufficient_data`, chưa có mean, độ lệch chuẩn, UCL, LCL.

Từ 10 điểm: đường cơ sở là mọi điểm trừ điểm mới nhất. Mean là trung bình cơ sở. Độ lệch chuẩn là độ lệch chuẩn tổng thể (`pstdev`) của cơ sở. UCL = mean + 3 sigma, LCL = mean − 3 sigma. Điểm mới không được làm giãn giới hạn của chính nó. Điểm nằm ngoài UCL hoặc LCL thì đánh dấu mất kiểm soát. Nếu sigma bằng 0, điểm nào không trùng mean thì mất kiểm soát.

SPC cảnh báo xu hướng. Nó không tự giải phóng lô và không thay CCP.

## 8. Nhập file sắc ký và xuất file đi đường nào?

**Code nhập:** `gc_import` trong `backend/app/routers/lab.py` kiểm tra đuôi file và kích thước, rồi gọi `import_gc_csv` trong `backend/app/services/gc_import.py`. Hàm service băm file, đọc dòng, gọi `evaluate_ccp1` hoặc `evaluate_lab_tca`, ghi `lab_tests` và `gc_imports`, fail thì `create_capa_for_failure`.

**Code xuất:** chứng nhận là `batch_release_certificate` (`quality.py`) và `release_certificate_pdf` (`pdf_export.py`). CSV thu hồi là `export_recall_simulation_csv` (`reports.py`).

Nhập CSV GC, không nối máy sắc ký.

- Tệp tối đa 1 MB, tối đa 1000 dòng.
- Cột bắt buộc: `batch_no`, `analyte`, `value`, `unit`. Chất cho phép: `C14` hoặc `tCA`.
- Băm SHA-256 cả file. Trùng mã băm với lần nhập cũ thì không ghi lại.
- Dòng C14 ghi vào lô, gọi đúng luật CCP1, cập nhật `ccp1_c14` và `ccp1_status`.
- Dòng tCA ghi hàm lượng và gọi luật hàm lượng Lab.
- Dòng không đạt thì gọi tạo CAPA theo kết quả Lab. Cùng nguồn đang mở thì không nhân đôi phiếu.
- Lưu một bản ghi `GcImport`: tên file, mã băm, số dòng, người nhập.

Xuất: chứng nhận giải phóng là PDF dựng lúc tải. Mô phỏng thu hồi và một số báo cáo xuất CSV. Demo chỉ cần một lần nhập CSV và một lần tải PDF hoặc CSV, không tour màn hình báo cáo.

## 9. Chat hoạt động thế nào? Có phải ChatGPT không?

**Code:** cửa `ask_assistant` trong `backend/app/routers/assistant.py`. Phân loại câu là `classify_intent` trong `backend/app/services/assistant_intent.py`. Chọn tool và ghép câu trả lời là `answer_question`, `_route_local_tools`, `run_tool` trong `backend/app/services/assistant.py`. Ô chat trên web là `frontend/src/components/AssistantWidget.tsx`, không chứa luật.

Bản demo đang `AI_PROVIDER=local` trong `backend/.env`. Không cần API key. Không phải mô hình sinh văn bản.

Luồng:

1. Chuẩn hóa câu: chữ thường, gộp khoảng trắng.
2. Phân intent bằng từ khóa: chào, cảm ơn, ngoài phạm vi, thu hồi, CAPA, hạn dùng, trạng thái lô, tồn kho, hướng dẫn báo cáo. Câu không khớp thì từ chối, không mặc định đọc tồn kho.
3. Intent nghiệp vụ thì chọn tool chỉ đọc rồi format câu trả lời từ số trong database.
4. Tool đang có: tồn (tổng, đã giữ, còn dùng được), trạng thái lô, lô sắp hết hạn, CAPA đang mở, mô phỏng thu hồi, hướng dẫn báo cáo, phiếu xuất gần đây, số liệu theo trang.
5. Tool chạy với user đang đăng nhập, nên vẫn chịu RBAC. Câu chào không đụng kho.
6. Server chỉ ghi nhật ký câu hỏi và tên tool. Đoạn hội thoại nằm trên trình duyệt.

Nếu đổi provider sang `openai` hoặc `ollama`, mô hình chỉ được chọn tool. Tool vẫn là hàm đọc database của hệ thống, temperature 0, tối đa 5 tool mỗi lượt. Mô hình không tự ghi kho. Mai demo local thì nói rõ: định tuyến từ khóa cộng tool chỉ đọc, chưa phải mô hình ngôn ngữ đang chạy.

Câu demo gọn: “Tồn kho NVL-QUE còn bao nhiêu?” hoặc “Mô phỏng thu hồi lô …” với một mã có sẵn trên màn hình.

## 10. “Model” trong đề tài là gì?

**Code:** `backend/app/models.py`. Mỗi class là một bảng. Không có file train, không có weight.

Là mô hình dữ liệu quan hệ, SQLAlchemy, một bộ bảng cho SQLite và PostgreSQL. Không có model train, không có weight, không có tập học.

Trung tâm là lô `StockBatch`: mã, vật tư, kho, số lượng, hạn dùng, trạng thái chất lượng, C14, trạng thái CCP1, cờ miễn CCP1.

Xung quanh lô:

- `BatchStatusHistory`, `QualityApproval`: ai đổi bậc, ai ký.
- `LabTest`: số đo, trạng thái đạt hay không, JSON dữ liệu GC.
- `CorrectiveAction`: nguồn, nguyên nhân, hướng xử lý, xác minh, người đóng.
- `ProductionOrder`, `MaterialReservation`, `ProductionMaterialUsage`, `StockMovement`: mẻ, giữ chỗ, đã dùng lô nào, phiếu nhập xuất.
- `GcImport`: chống nhập trùng file.
- `AssistantQueryLog`: câu hỏi và tool, không lưu câu trả lời đầy đủ làm nguồn sự thật.

Luồng dữ liệu một lô thành phẩm: lô quế cách ly → Lab ghi C14 → ATTP giải phóng → duyệt mẻ giữ chỗ FEFO → chạy mẻ trừ tồn và ghi usage → kỹ thuật ghi nhiệt độ đỉnh → Lab ghi hàm lượng → CCP2 → lô thành phẩm lại chờ ký. Thành phẩm đạt CCP2 vẫn không tự giải phóng.

## 11. IoT chỗ nào?

**Code gần nhất, nhưng không phải IoT:** `backend/app/services/live.py`, hàm `announce` và `roles_for`. Sau khi router commit, `announce` bảo đúng vai trò tải lại trang. Gói tin không kèm số lượng hay kết quả đo. Nhập sắc ký vẫn là `import_gc_csv`, người chọn file.

Không có IoT. Không có cảm biến, MQTT, PLC, hay đọc cổng máy sắc ký.

Phần gần nhất mà thầy có thể tưởng là IoT:

- File CSV do người xuất từ máy sắc ký rồi nhập vào web. Máy sắc ký đứng ngoài hệ thống.
- Tín hiệu realtime trong một process: sau khi ghi nghiệp vụ thì báo trình duyệt tải lại đúng trang theo vai trò. Gói tin không kèm số liệu kho. Không phải luồng cảm biến.

Nhiệt độ đỉnh và hàm lượng là người nhập. Phần mềm so ngưỡng và chặn bước sau.

## 12. Luồng dữ liệu — đọc theo thứ tự bấm nút

Cách học: mỗi bước nhớ **file → hàm → tác dụng → cột nào đổi**. Mọi luật nằm ở server. Giao diện chỉ gửi số. Sửa nút trên web mà không sửa hàm thì API vẫn từ chối.

Một request hợp lệ thì các dòng ghi trong **cùng một commit**. Sai luật thì `rollback`: không có lô mới, không có giữ chỗ dở, không có CAPA mồ côi.

### 12.1. Bảng nào nối với bảng nào

**Code:** `backend/app/models.py`. Tác dụng: khai báo cột và khóa ngoại. Không chứa công thức đạt hay không đạt.

Lô `stock_batches` là trung tâm. Khóa ngoại trỏ về nó, không copy số lượng sang bảng khác.

| Bảng | Một dòng nghĩa là gì | Nối bằng |
|------|----------------------|----------|
| `stock_batches` | Một mã lô, một số tồn, một trạng thái chất lượng | `material_id`, `warehouse_id` |
| `stock_movements` | Một phiếu nhập hoặc xuất. Tồn không nằm ở đây | `batch_id` |
| `batch_status_histories` | Một lần đổi bậc chất lượng, chỉ thêm | `batch_id`, `changed_by_id` |
| `quality_approvals` | Một lần gửi ký và, nếu đã ký, người ký | `batch_id` |
| `lab_tests` | Một lần nhập C14 hoặc hàm lượng | `batch_id` hoặc `order_id` |
| `operation_records` | Một lần ghi nhiệt độ đỉnh / hàm lượng trên mẻ | `order_id` |
| `corrective_actions` | Một phiếu CAPA đang mở cho một nguồn | `source_type` + `source_id` |
| `production_orders` | Một mẻ: nháp, đã duyệt, đang chạy, xong, hủy | `output_batch_id` khi xong |
| `material_reservations` | Phần lượng đã hứa của một lô cho một mẻ | `order_id`, `batch_id` |
| `production_material_usages` | Lô nào đã thực sự đổ vào mẻ, phiếu xuất nào | `order_id`, `batch_id`, `movement_id` |
| `gc_imports` | Một file sắc ký đã nhập, khóa bằng mã băm | không gắn từng dòng |
| `recall_simulations` | Một lần diễn tập: lý do, người, JSON kết quả | `batch_id` gốc |
| `audit_logs` | Nhật ký ai làm gì. Không dùng để tính tồn | `user_id` |

Tồn dùng được không phải một cột. Công thức mỗi lần hỏi:

`còn dùng được = stock_batches.quantity − tổng material_reservations.quantity của lô đó mà status = active`

Giữ chỗ không trừ `quantity`. Chỉ lúc bắt đầu mẻ, phiếu xuất mới trừ `quantity`.

### 12.2. Nhập kho — lô sinh ra ở đâu

**Code:** `backend/app/routers/stock.py`, hàm `stock_receipt`, đường `POST /receipts`. Tác dụng: tạo lô mới ở cách ly và một phiếu nhập. Không gọi `ccp.py`.

Thủ kho gọi `stock_receipt`.

Ghi cùng lúc:

1. Một dòng `stock_batches`: mã lô, vật tư, kho, số lượng, ngày sản xuất, hạn dùng. `ccp1_c14` để trống. `ccp1_status = pending`. `quality_status = quarantine`. Không nhận trạng thái từ form.
2. Một phiếu `stock_movements` loại `IN`, số phiếu dạng `PN...`, cùng số lượng.
3. Một dòng `audit_logs` hành động `RECEIPT`.

Nếu nhập từ phiếu mua đã duyệt thì phiếu mua chuyển `received` và gắn `batch_id`. Chưa duyệt thì không cho nhập theo phiếu đó.

Từ đây lô có hàng trên kệ phần mềm nhưng **không được đưa vào mẻ**, vì FEFO chỉ lấy lô `released`.

### 12.3. CCP1 — số C14 đi vào đâu

**Code:** `backend/app/routers/lab.py`, hàm `create_test` và `_reject_manual_metrics`. Luật số là `evaluate_ccp1` trong `backend/app/services/ccp.py`. Mở phiếu là `create_capa_for_failure` trong `backend/app/services/capa.py`.

`_reject_manual_metrics` chặn trước khi tính:

- Không gửi cả C14 lẫn hàm lượng trong một phiếu.
- Lô nguyên liệu (`NVL`) bắt buộc C14, cấm hàm lượng.
- Thành phẩm, bán thành phẩm hoặc mẻ bắt buộc hàm lượng, cấm C14.
- Số âm hoặc không hữu hạn thì trả 400, không ghi.

Với C14, `create_test` gọi `evaluate_ccp1`. Hàm này không đụng database. Nó chỉ trả chuỗi:

- không có số → `pending`
- `13.02 <= c14 <= 14.39` → `pass`
- còn lại → `fail`

Rồi `create_test` ghi:

1. `lab_tests`: `test_type = C14`, cột `c14`, `result_status` bằng chuỗi vừa tính, `created_by_id` là user Lab.
2. Nếu có lô: đè `stock_batches.ccp1_c14` và `ccp1_status` bằng chính kết quả đó. Kết quả mới ghi đè kết quả cũ trên lô. Dòng `lab_tests` cũ vẫn còn.
3. Nếu `fail`: gọi `create_capa_for_failure(source_type="lab_test", source_id=id phiếu lab)`.
4. `audit_logs` hành động `LAB_TEST`.
5. Commit. Nếu fail thì báo màn chất lượng và màn CAPA tải lại.

`create_capa_for_failure` không insert nếu đã có phiếu cùng `source_type` + `source_id` mà trạng thái khác `closed`. Gửi lại cùng phiếu lab thì trả phiếu cũ. Phiếu mới có `status = open`, `due_date = hôm nay + 14 ngày`, `reason` kiểu “không đạt”.

Ví dụ nói miệng: C14 = 12 thì `fail`, lô vẫn `quarantine` hoặc bậc Lab đang đứng, **không** bị hàm này chuyển sang từ chối. Việc từ chối chất lượng là bước Hold-Release riêng. CAPA thì đã mở.

C14 = 13,50 thì `pass`. Lô vẫn chưa `released`. Muốn sang chờ ký, Lab phải gọi chuyển trạng thái, và hàm ký chỉ cho `awaiting_release` khi `ccp1_status` đã là `pass`.

### 12.4. Hold-Release — vì sao không nhảy cóc

**Code:** `change_batch_status` trong `backend/app/routers/quality.py` gọi `transition_batch` trong `backend/app/services/quality_release.py`. Tác dụng của service: quyết định cho đổi bậc hay trả 400/403, rồi ghi lịch sử và chữ ký. Từ chối thì router gọi thêm `create_capa_for_failure`.

Màn chất lượng không tự đổi trạng thái. Nó gửi trạng thái đích lên `change_batch_status`.

Input là trạng thái đích. Hàm đọc `quality_status` hiện tại trên lô, ghép thành cặp `(đang đứng, muốn tới)`.

Tập cặp được phép nằm trong `ALLOWED_TRANSITIONS`. Không có trong tập thì 400, câu “Không thể chuyển trạng thái từ A sang B”. Không có đường tắt `quarantine` → `released`.

Sau khi cặp hợp lệ, hàm nhìn **ai**:

- Cặp của Lab (`quarantine→sampling`, `sampling→under_test`, `under_test→awaiting_release`, `under_test→rejected`, `under_test→retest`, `retest→under_test`): role phải là `lab` hoặc `admin`. Thủ kho gọi API trực tiếp cũng 403.
- Cặp ký (`awaiting_release→released` hoặc `rejected`): role `attp` hoặc `admin`, và cả `reason` lẫn `note` không được trống.

Thêm một cổng trước khi vào chờ ký: đích là `awaiting_release` mà `ccp1_status` khác `pass` thì 400.

Khi qua hết cổng, trong cùng transaction:

1. Đổi `stock_batches.quality_status`.
2. Thêm `batch_status_histories`: `from_status`, `to_status`, lý do, ghi chú, `changed_by_id`. Không update dòng lịch sử cũ.
3. Nếu đích là `awaiting_release`: thêm `quality_approvals` với `submitted_by_id`, chưa có `approved_by_id`, chưa có `signed_at`.
4. Nếu đích là `released` hoặc `rejected`: tìm phiếu phê duyệt mới nhất của lô, ghi `approved_by_id`, `decision`, `signed_at`.
5. `audit_logs` hành động `QUALITY_TRANSITION`.
6. Nếu đích là `rejected`: cùng transaction gọi `create_capa_for_failure(source_type="stock_batch", source_id=id lô)`.

PDF: `can_download_release_certificate` trả đúng chỉ khi `quality_status = released` và có một `quality_approvals` với `decision = released`, đã có người ký và `signed_at`. File không có cột trong database. Hàm PDF đọc lô và phiếu ký lúc bấm tải.

### 12.5. CAPA — từng bậc ghi cột nào, rồi đụng lô thế nào

**Code:** `backend/app/services/capa.py`. `transition_capa` kiểm tra bậc và quyền. `_apply_disposition` mới sửa lô hoặc tạo mẻ. Bốn nhánh bên trong là `_apply_retest_or_reject`, `_apply_redistill`, `_apply_use_as_is`.

Trạng thái hiện tại chỉ có **một** trạng thái kế trong `ALLOWED_TRANSITIONS`. Muốn từ `open` nhảy `closed` thì 400.

Ai được bấm:

- `open` và `investigating`: `lab`, `ky_thuat`, hoặc `admin`. Ngoại lệ: hướng `use_as_is` thì chỉ `attp` hoặc `admin`.
- `action_pending` trở đi (xác minh, đóng): chỉ `attp` hoặc `admin`.

Cột ghi trước khi đổi trạng thái:

- Sang `investigating`: `root_cause` không được trống.
- Sang `action_pending`: phải có `disposition`. **Ngay trong bước này** gọi `_apply_disposition`, chưa chờ đến lúc đóng.
- Sang `verification`: phải có `root_cause`, `action_taken`, `verification_note`. Ghi `verified_by_id`, `verified_at`.
- Sang `closed`: phải có `result_ref` (do bước xử lý ghi) và đủ nguyên nhân, hành động, hướng, xác minh, người và giờ xác minh. Ghi `closed_by_id`, `closed_at`.

`_apply_disposition` sửa dữ liệu thật, không chỉ ghi chữ:

- `retest`: lô nguồn về `quality_status = retest`, thêm lịch sử lý do `CAPA`. `result_ref` = mã lô.
- `reject`: lô về `rejected`. Mọi `material_reservations` của lô đang `active` chuyển `released` (nhả giữ chỗ, không trừ tồn thêm). `result_ref` = mã lô.
- `rework`: không sửa tồn. Tạo `production_orders` loại `redistill`, trạng thái `draft`, sản phẩm `TP-TCA`, sản lượng bằng tồn lô `BTP-THO` đã giải phóng. `result_ref` = số mẻ mới.
- `use_as_is`: chỉ ATTP, phải có câu xác minh. Đặt `ccp1_waived = true`. Đưa lô về `released`. Gọi `sign_release_approval` để có chữ ký. **Không sửa** `ccp1_c14`. `result_ref` = mã lô.

Hàm tìm lô từ nguồn: CAPA từ `lab_test` thì lấy `lab_tests.batch_id`; từ `operation_record` thì lấy `production_orders.output_batch_id`; từ `stock_batch` thì chính lô đó.

### 12.6. FEFO — ví dụ số, rồi mới tới khóa dòng

**Code:** `suggest_fefo` trong `backend/app/services/fefo.py` chỉ tính. `approve_order` trong `backend/app/routers/production.py` mới ghi `material_reservations` và đổi mẻ sang `approved`.

Ba lô `NVL-QUE`, cùng kho, đều `released`, CCP1 `pass`:

| Lô | Tồn `quantity` | Giữ chỗ active | Còn dùng được | Hạn |
|----|----------------|----------------|---------------|-----|
| A | 40 | 10 | 30 | 01/02 |
| B | 50 | 0 | 50 | 01/03 |
| C | 20 | 0 | 20 | đã qua hôm nay |

Mẻ xin 35 kg. `suggest_fefo` làm đúng thứ tự này:

1. Bỏ C vì `expiry_date < hôm nay`. Điều kiện là hạn trống **hoặc** hạn ≥ hôm nay.
2. Bỏ lô chưa `released`, CCP1 chưa `pass` và chưa `ccp1_waived`, hoặc `quantity <= 0`.
3. Sắp: lô có hạn xếp trước lô hạn trống; trong nhóm có hạn thì hạn sớm trước; hòa thì `created_at` rồi `id`.
4. A còn 30, lấy 30, còn thiếu 5. B còn 50, lấy 5. Dừng vì phần thiếu về 0.
5. Trả danh sách phân bổ, **chưa ghi bảng**.

`approve_order` mới ghi. Chỉ `ql_nm` hoặc `admin`, mẻ phải `draft`.

- Mẻ thường xin `NVL-QUE`. Mẻ `redistill` xin `BTP-THO`. Kho đang cố định `warehouse_id = 1`.
- Nếu tổng phân bổ + sai số `1e-9` vẫn nhỏ hơn `planned_qty`: `rollback`, 400 “Không đủ tồn khả dụng”. Mẻ vẫn `draft`. Không có dòng giữ chỗ.
- Đủ: mỗi phần phân bổ là một `material_reservations` (`status = active`, `quantity` = phần lấy). `quantity` của lô **không đổi**. Mẻ sang `approved`, ghi `approved_by_id`, `approved_at`.

Sau ví dụ, A vẫn tồn 40 nhưng đã hứa 10+30 = 40, còn dùng được 0. B tồn 50, đã hứa 5, còn 45. Mẻ khác xin 45 thì được. Xin 46 thì cả lệnh hủy.

PostgreSQL: trước khi chia, `suggest_fefo` `SELECT ... FOR UPDATE` các lô ứng viên. Giao dịch duyệt chưa commit thì lệnh thứ hai phải chờ khóa, rồi đọc giữ chỗ của lệnh một. SQLite không chạy đoạn khóa này. Đừng nói máy demo SQLite đã chứng minh hai lệnh song song.

### 12.7. Bắt đầu mẻ — lúc này tồn mới giảm

**Code:** `start_order` và `_issue_for_production` trong `backend/app/routers/production.py`. Tác dụng: kiểm tra lại lô, trừ `quantity`, ghi phiếu `PX` và `production_material_usages`. Hủy là `cancel_order` cùng file: chưa xuất thì chỉ nhả giữ chỗ, đã xuất thì phiếu nhập đảo `HT`.

`start_order` yêu cầu mẻ `approved` và còn giữ chỗ `active`.

Với từng giữ chỗ, `_issue_for_production` kiểm tra lại, không tin lần duyệt cũ:

- `quantity` của lô ≥ lượng giữ.
- `quality_status` vẫn `released`.
- `ccp1_status` là `pass` hoặc `ccp1_waived`.
- hạn trống hoặc chưa qua ngày.

Rồi mới:

1. `stock_batches.quantity` giảm đúng lượng giữ.
2. `stock_movements` loại `OUT`, số `PX...`, `production_order_id` = mẻ.
3. `production_material_usages`: mẻ, lô, lượng, `movement_id` trỏ phiếu xuất. **Đây là cạnh của cây truy xuất.**
4. Giữ chỗ sang `consumed`.
5. Mẻ sang `running`, `started_at`.

PostgreSQL khóa các dòng giữ chỗ `active` của mẻ bằng `FOR UPDATE` trước khi xuất.

Hủy:

- Còn `active`: chỉ đổi giữ chỗ thành `released`. Tồn không đổi vì chưa trừ.
- Đã `consumed`: cộng lại `quantity`, thêm phiếu `IN` số `HT...`, ghi chú đảo phiếu xuất cũ. Phiếu `PX` không xóa. Giữ chỗ thành `released`. Mẻ `cancelled`.

### 12.8. CCP2 và lô thành phẩm — đừng nói nhầm “đạt là được dùng”

**Code:** `add_operation` và `complete_order` trong `backend/app/routers/production.py`. Luật số là `evaluate_ccp2` trong `backend/app/services/ccp.py`. Fail thì `add_operation` gọi `create_capa_for_failure` nguồn `operation_record`. `complete_order` tạo lô ra, không gọi lại hàm CCP.

Kỹ thuật ghi trên mẻ đang `running`. `add_operation` gọi `evaluate_ccp2(t_top, t_ca_percent)`:

- cả hai trống → `pending`
- đã có nhiệt độ mà ngoài [107, 110] → `fail`
- đã có hàm lượng mà `<= 99` → `fail`
- có đủ cả hai và cả hai trong ngưỡng → `pass`
- mới có một số và số đó trong ngưỡng → vẫn `pending`

Ghi `operation_records` đủ các cột đo và `ccp2_status`. `fail` thì CAPA nguồn `operation_record`. Nhiệt độ nồi (`temperature`) và áp suất chỉ là số ghi, **không** vào hàm CCP2. CCP2 chỉ nhìn `t_top` và `t_ca_percent`.

Hoàn thành mẻ (`complete_order`), mẻ phải `running`:

- Sản lượng thực tế không được lớn hơn tổng đã giữ / đã xuất (sai số 0,0005 kg). Lô ra không nặng hơn đầu vào.
- Muốn `as_finished` (ra `TP-TCA`): phải có ít nhất một dòng CCP2 `pass` và **không** có dòng CCP2 `fail`. Thiếu thì 400, bắt giữ thành phẩm thô.
- Không đánh dấu thành phẩm thì ra `BTP-THO`, kể cả khi CCP2 chưa đạt. CAPA của lần đo fail đã mở từ bước ghi vận hành, không mở thêm ở bước này.

Lô ra được tạo với:

- `quantity` = sản lượng thực tế
- `source_order_id` = mẻ
- `expiry_date` = hạn sớm nhất trong các lô đã giữ cho mẻ. Không có hạn thì để trống
- `ccp1_status = pass` (lô ra không đo C14; gán pass để sau này FEFO của mẻ chưng lại còn lọc được)
- `quality_status = awaiting_release` — **chưa released**, dù CCP2 đạt
- một `batch_status_histories` từ trống sang chờ giải phóng, lý do `CCP2_PASS`
- một `quality_approvals` chưa ký (`submitted_by_id` là người hoàn thành mẻ)
- một phiếu nhập `PN` cộng tồn lô mới
- mẻ `done`, `output_batch_id` trỏ lô ra, `actual_qty`, `finished_at`

Attp vẫn phải `transition_batch` sang `released` thì lô thành phẩm mới xuất hoặc mới được mẻ sau giữ.

### 12.9. Thu hồi — duyệt cây nào, ghi bảng nào

**Code:** `simulate_recall` trong `backend/app/services/recall.py` chỉ đọc và trả object. `create_recall_simulation` trong `backend/app/routers/reports.py` ghi `recall_simulations` và `audit_logs`. Chat gọi lại `simulate_recall` từ `assistant.py` nhưng không gọi router này, nên không lưu diễn tập.

Cạnh đi xuống không phải khóa ngoại “lô con”. Cạnh là: `production_material_usages.batch_id` (lô vào) → cùng `order_id` → `production_orders.output_batch_id` (lô ra).

`simulate_recall` chỉ đọc:

1. Lô gốc, depth 0, cho vào tập đã thăm.
2. Lặp: lấy mọi usage có `batch_id` nằm trong biên hiện tại. Bỏ mẻ đã thăm.
3. Với mỗi mẻ còn lô ra chưa thăm: thêm mẻ vào danh sách bị ảnh hưởng (depth + 1), thêm lô ra vào danh sách lô (depth + 1), đưa lô ra vào biên kế.
4. Hết usage thì dừng. Có tập đã thăm nên không quay vòng.
5. `duration_ms` là thời gian hàm chạy, không phải thời gian nhà máy thu hồi.

API `create_recall_simulation` (chỉ `attp`, `ql_nm`, `admin`) ghi thêm `recall_simulations`: `batch_id`, `reason`, `initiated_by_id`, `duration_ms`, `result_json`. Cộng `audit_logs` hành động `simulate_recall`. Không có lệnh `UPDATE stock_batches` trong hàm này.

CSV xuất sau đó đọc `result_json` của lần đã lưu, không chạy lại cây.

Chat gọi cùng `simulate_recall` nhưng **không** tạo dòng `recall_simulations`. Chat chỉ đọc và trả chữ.

### 12.10. SPC — số lấy từ đâu, giới hạn tính trên tập nào

**Code:** `get_spc` trong `backend/app/routers/lab.py` đọc `lab_tests`. `calculate_spc` trong `backend/app/services/spc.py` chỉ tính trên list số. Tác dụng: trả mean, sigma, UCL, LCL. Không ghi lô, không mở CAPA.

`GET /lab/spc?analyte=C14` hoặc `tCA`. Lấy `lab_tests` có cột số tương ứng, mới nhất trước, rồi **đảo lại** thành cũ → mới. `limit` từ 10 đến 1000.

`calculate_spc`:

- Ít hơn 10 số: `insufficient_data`. Các điểm vẫn trả về, cờ mất kiểm soát = false. Mean, sigma, UCL, LCL để null.
- Từ 10 số: `baseline = mọi số trừ số cuối`. `mean = fmean(baseline)`. `std_dev = pstdev(baseline)` (chia n, không chia n−1). `UCL = mean + 3*std`, `LCL = mean − 3*std`.
- Mỗi điểm, kể cả điểm cuối, so với **cùng một** UCL/LCL của baseline. Điểm cuối không được nằm trong baseline nên nó không kéo giãn giới hạn của chính nó.
- Sigma = 0: điểm nào không xấp xỉ mean thì mất kiểm soát.

Kết quả không ghi bảng mới, không đổi lô, không mở CAPA. Mất kiểm soát SPC không bằng fail CCP.

### 12.11. File CSV — từ byte đến CAPA

**Code:** `gc_import` trong `backend/app/routers/lab.py` là cửa `POST /lab/gc-import`. Việc đọc và ghi là `import_gc_csv` trong `backend/app/services/gc_import.py`. Router chỉ commit và ghi audit khi service không báo file trùng.

Chỉ `lab` hoặc `admin`. Đuôi `.csv` hoặc `.xlsx`, đọc tối đa 1 MB + 1 byte để biết có vượt hay không.

`import_gc_csv`:

1. SHA-256 toàn bộ byte. Có `gc_imports.sha256` rồi thì trả `duplicate = true`, **không commit thêm**.
2. Đọc tiêu đề. Thiếu `batch_no`, `analyte`, `value`, `unit` thì 422, rollback. Quá 1000 dòng dữ liệu thì lỗi cả file.
3. `analyte` chỉ `C14` hoặc `tCA`. Mã lô phải có thật, trừ mã mẫu `NVL-GC-001` thì hệ thống tạo lô mẫu nếu chưa có.
4. Dòng C14: tạo `lab_tests`, đè `ccp1_c14` và `ccp1_status` trên lô, cùng luật `evaluate_ccp1`.
5. Dòng tCA: tạo `lab_tests` gắn `order_id` từ `source_order_id` của lô, luật `evaluate_lab_tca` (chỉ phần trăm, `<= 99` là fail). Không ghi `operation_records`, nên **không** tự thành CCP2 của mẻ.
6. Sau `flush`, mỗi dòng `fail` gọi `create_capa_for_failure` nguồn `lab_test`.
7. Thêm một `gc_imports`. Dòng lỗi lẻ được trả trong `errors` nhưng dòng sạch vẫn vào, nếu còn dòng sạch.
8. Router commit và ghi audit `GC_IMPORT` chỉ khi không phải file trùng.

Nhập tay trên form và nhập file dùng chung `evaluate_ccp1` / `evaluate_lab_tca` và chung hàm tạo CAPA. Khác nhau ở chỗ file có mã băm chống nộp lại nguyên file.

### 12.12. Chat — câu chữ thành câu SQL nào

**Code:** `ask_assistant` (`backend/app/routers/assistant.py`) gọi `answer_question` (`backend/app/services/assistant.py`). Local thì `classify_intent` (`assistant_intent.py`) rồi `_route_local_tools` và `run_tool`. Tool là các hàm `_get_inventory`, `_list_expiring_batches`, … ngay trong `assistant.py`. Nhật ký là bảng `AssistantQueryLog` trong `models.py`.

Demo `AI_PROVIDER=local`. `answer_question` không gọi mạng.

1. `classify_intent`: chào, cảm ơn, ngoài phạm vi, hoặc câu quá cụt thì trả câu có sẵn, `tools_called` rỗng, không mở bảng kho.
2. `_route_local_tools` nhìn từ khóa và mã. Mã lô nhận dạng dạng `NVL-...`, `TP-...`, `BTP` không nằm regex này — mã thành phẩm trong chat cần dạng `TP` + số, `NVL`, `BB`, `LO`, `BATCH`. Mã vật tư tồn kho lấy mẫu `NVL-...`.
3. “thu hồi” mà không có mã lô: trả lỗi thiếu mã, không gọi tool.
4. Có mã thì gọi `simulate_recall`. “tồn kho” thì `get_inventory`. “CAPA” thì `list_open_capa`. Hạn dùng thì `list_expiring_batches`.
5. `run_tool` chỉ chạy tên có trong `ALLOWED_TOOLS`. Tên lạ thì lỗi, không có nhánh “làm đại”.
6. Tool hạn dùng: role không thuộc admin, thủ kho, kỹ thuật, quản lý nhà máy thì `PermissionError` 403. Lab hỏi hạn dùng bị từ chối dù câu đúng từ khóa.
7. `_format_local_answer` ghép chữ từ dict tool trả về. Không có chỗ model bịa thêm con số.
8. Router ghi `assistant_query_logs`: `user_id`, nguyên câu, JSON tên tool. Không ghi câu trả lời. Commit nhật ký này không đụng lô.

Provider `openai` / `ollama` khác ở bước chọn tool: mô hình nhận system prompt “chỉ đọc, số phải từ công cụ” và schema tool, temperature 0. Kết quả tool vẫn do `run_tool` của server tính. Mô hình viết câu sau khi đã có JSON. Mai không bật provider đó thì nói đúng nhánh local.

### 12.13. Một lô đi hết — cột đổi theo từng bước

Nói theo bảng này nếu thầy hỏi “luồng dữ liệu của giải thuật”. Cột File là chỗ mở khi thầy bảo chỉ code.

| Bước | Ai | File và hàm | Cột đổi |
|------|----|-------------|---------|
| Nhập quế | Thủ kho | `stock.py` · `stock_receipt`. Không có hàm đạt/không | Lô mới: tồn = số nhập, `ccp1_status=pending`, `quality_status=quarantine`. Thêm phiếu `PN` |
| Nhập C14 | Lab | `ccp.py` · `evaluate_ccp1`, ghi bởi `lab.py` · `create_test` | `lab_tests.result_status`; lô.`ccp1_c14`, lô.`ccp1_status`. Fail thì `capa.py` thêm CAPA `open` |
| Đổi bậc kiểm | Lab | `quality_release.py` · `transition_batch` | lô.`quality_status`; thêm history. Vào chờ ký thì thêm approval chưa ký |
| Ký | ATTP | cùng `transition_batch`, cửa `quality.py` · `change_batch_status` | lô.`released` hoặc `rejected`; approval có người ký. Reject thì `capa.py` |
| Duyệt mẻ | Quản lý | `fefo.py` · `suggest_fefo`, ghi bởi `production.py` · `approve_order` | Thêm reservation `active`. Mẻ `approved`. Tồn không đổi |
| Chạy mẻ | Kỹ thuật | `production.py` · `start_order`, `_issue_for_production` | Tồn giảm. Phiếu `PX`. Usage. Reservation `consumed`. Mẻ `running` |
| Ghi nồi | Kỹ thuật | `ccp.py` · `evaluate_ccp2`, ghi bởi `production.py` · `add_operation` | `operation_records.ccp2_status`. Fail thì CAPA |
| Xong mẻ | Kỹ thuật | `production.py` · `complete_order` | Lô mới `awaiting_release`, `ccp1_status=pass`, hạn = hạn sớm nhất đầu vào. Phiếu `PN`. Mẻ `done` |
| Ký thành phẩm | ATTP | lại `transition_batch`. PDF: `pdf_export.py` · `release_certificate_pdf` | Lô TP `released` và có chữ ký thì mới tải PDF, mới bị mẻ sau chọn |
| Thu hồi | ATTP | `recall.py` · `simulate_recall`, lưu bởi `reports.py` · `create_recall_simulation` | Chỉ thêm `recall_simulations` và audit |

### 12.14. Câu thầy hỏi sâu — trả lời một hơi

**Luồng dữ liệu của FEFO bắt đầu từ bảng nào?** Từ `stock_batches` nối `material_reservations` đang active. Không đọc `stock_movements` để chọn lô. Phiếu xuất chỉ phát sinh ở `start_order`.

**Vì sao giữ chỗ và tồn là hai việc?** Giữ chỗ là lời hứa, nhiều mẻ có thể cùng nhìn một lô. Tồn chỉ giảm khi hàng ra khỏi kệ, tức khi chạy mẻ. Nếu trừ tồn ngay lúc duyệt thì hủy mẻ phải sửa lịch sử phiếu. Cách này hủy lúc chưa chạy chỉ đổi trạng thái giữ chỗ.

**Commit nằm ở đâu?** Ở router, sau khi service đã add object. Service dùng `flush` để có id (CAPA, phiếu lab) nhưng chưa chốt. Exception thì router `rollback`.

**Frontend có tính đạt không?** Không đưa vào câu trả lời là có. Ngưỡng nằm ở `ccp.py` trên server. Kể cả gửi POST thẳng vẫn qua `evaluate_ccp1` và `transition_batch`.

**CCP2 đạt ghi vào lô thành phẩm chưa?** Chưa ghi một cột `ccp2_status` trên `stock_batches`. Kết quả nằm ở `operation_records` của mẻ. Lô ra chỉ được tạo nếu người bấm hoàn thành và, với thành phẩm, cổng “có pass và không có fail” đã qua. Trạng thái lô ra vẫn là chờ giải phóng.

**Nhập CSV tCA có cập nhật CCP2 không?** Không. CSV tCA tạo `lab_tests` và dùng `evaluate_lab_tca`. CCP2 chỉ chạy trong `add_operation` trên mẻ đang chạy.

**Thu hồi dựa vào khóa nào?** `production_material_usages` nối lô vào với mẻ, `production_orders.output_batch_id` nối mẻ với lô ra. Không có bảng “cây lô” riêng. Chưa chạy mẻ thì chưa có usage, thu hồi không thấy đời sau.

**Chat và nút thu hồi khác gì?** Cùng hàm đọc cây. Nút thu hồi ghi `recall_simulations`. Chat không ghi kết quả, chỉ ghi `assistant_query_logs`.

**Model học ở đâu?** Không học. `StockBatch`, `LabTest`, `CorrectiveAction` là lớp SQLAlchemy map bảng. Trọng số không có. SPC tính lại mỗi lần gọi từ các dòng `lab_tests`.

## 13. Câu dễ bị bắt, trả lời ngắn

**Vì sao không cho thủ kho bấm đạt?** Vì người ghi kho và người kết luận chất lượng phải tách. Luật chặn cả nút lẫn API. Thủ kho không nằm trong nhóm được chuyển trạng thái kiểm hay ký.

**Hai mẻ cùng xin một lượng thì sao?** Trên PostgreSQL, duyệt mẻ khóa dòng lô trước khi chia. Phần đã hứa bị trừ khỏi lượng còn dùng được của lệnh sau. Không đủ thì cả lệnh sau bị hủy, không giữ dở.

**Thu hồi có làm mất hàng trên phần mềm không?** Không. Hàm chỉ đọc usage và lô đầu ra. Muốn thu thật thì đó là việc nhà máy ngoài hệ thống này.

**Chat có bịa số không?** Local thì câu trả lời ghép từ kết quả tool, số lấy từ câu truy vấn lúc hỏi. Không có bước sinh số tự do. Hết quyền thì tool trả lỗi, không đổ dữ liệu vai trò khác.

**Đạt CCP2 thì được bán chưa?** Chưa. Thành phẩm vẫn dừng ở chờ giải phóng cho đến khi An toàn thực phẩm ký.

**Vì sao PDF không lưu trong bảng?** Để chứng nhận luôn khớp lô và chữ ký hiện tại. Điều kiện tải là lô `released` và có phê duyệt đã ký.

**SPC dưới 10 điểm thì sao?** Chưa vẽ giới hạn. Tránh mean và sigma trên mẫu quá ngắn.

**Điểm mới có làm nới UCL không?** Không. Giới hạn tính trên các điểm đứng trước điểm đang xét.

**Chấp nhận sử dụng có sửa C14 thành đạt không?** Không. Bật `ccp1_waived` và giải phóng bằng quyết định của An toàn thực phẩm. Số đo thất bại vẫn còn trên lô.

**Hủy mẻ đã xuất có xóa phiếu xuất không?** Không. Cộng tồn lại bằng phiếu nhập đảo, phiếu xuất cũ còn để truy.

**SQLite demo có chứng minh khóa hai lệnh không?** Không. Khóa dòng là việc của PostgreSQL. SQLite để chạy máy và test lần lượt.

## Việc chuẩn bị tối nay

- Reset dữ liệu demo, để sẵn một lô đạt đã giải phóng và một lô hoặc một kết quả không đạt đã có CAPA.
- Để sẵn một mẻ nháp đủ hàng, hạn các lô khác nhau để FEFO nhìn thấy lô hết hạn sớm được chọn.
- Để sẵn một chuỗi nguyên liệu đã ra thành phẩm để bấm thu hồi có dòng kết quả.
- Để file CSV GC nhỏ trên desktop, một file mới và nhớ là file trùng mã băm sẽ báo trùng.
- Mở sẵn tab Lab, ATTP, quản lý nhà máy. Bật chat. Thử một câu tồn kho trước khi ngủ.
- Slide chỉ giữ ngưỡng, máy trạng thái, bốn hướng CAPA, ba số tồn, sơ đồ một lô. Bỏ slide giới thiệu menu và đăng nhập.
