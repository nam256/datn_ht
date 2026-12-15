# 15 slide bảo vệ

Nguồn: `baocao/word.md`. Mỗi slide có chữ đưa lên màn hình và đoạn nói. Không kể hết menu. Đi từ vấn đề nhà máy, sang nghiệp vụ, công nghệ, rồi database.

Đề tài trên bìa: Xây dựng hệ thống quản lý kho và giám sát điểm kiểm soát giới hạn.  
Tên đầy đủ trong luận văn: hệ thống quản lý chất lượng số, tích hợp Hold-Release, CAPA, FEFO và mô phỏng thu hồi lô, cho t-Cinnamic Aldehyde tại Oxeyns Long An.  
Lê Đức Nam · 1050080064 · ThS. Vũ Khánh Tường Vân · Trường Đại học Tài nguyên và Môi trường TP.HCM.

---

## Slide 1 — Đề tài và bài toán

**Trên slide**

- Oxeyns Long An sản xuất t-Cinnamic Aldehyde từ tinh dầu quế.
- Nhà máy theo FSSC 22000, HACCP, Kosher. Hồ sơ vẫn nằm nhiều chỗ.
- Kho ghi Excel và phiếu giấy. Kỹ thuật ghi giấy. Lab giữ file riêng. An toàn thực phẩm phải ghép hồ sơ.
- Câu cần trả lời trên một mã lô: còn bao nhiêu, và có được đem đi dùng không.

**Nói**

Em làm tại Oxeyns Long An, xưởng khoảng 250 m², khoảng sáu người trực tiếp ở kho, sản xuất, Lab và an toàn thực phẩm. Sản phẩm là t-Cinnamic Aldehyde, viết tắt t-CA, chế từ tinh dầu quế. Nhà máy đã có sổ tay, quy trình và biểu mẫu, nhưng chứng từ không nằm cùng một chỗ. Vì vậy trước kỳ thẩm tra phải đi gom phiếu. Đề tài không viết một phần mềm kho chung. Đề tài buộc kho, mẻ và kết quả đo về cùng một lô.

---

## Slide 2 — Hiện trạng đang chạy

**Trên slide**

- Tồn trên Excel, cập nhật sau phiếu giấy, thường theo tuần hoặc theo tháng. Sổ và kệ dễ lệch.
- Phiếu nhập, lệnh sản xuất, biên bản vận hành viết hoặc in rồi cất. Giấy không cho biết ai đã sửa đè.
- C14, hàm lượng t-CA và file sắc ký nằm ở máy Lab. Kho không thấy trạng thái “đang chờ Lab” hay “đang chờ ký”.
- Mỗi 14 ngày, an toàn thực phẩm ghép phiếu kho, biên bản nồi, kết quả Lab và phiếu xử lý nếu có điểm không đạt.

**Nói**

Excel không biết lô nào đang cách ly, lô nào đã được ký, lô nào đang bị hứa cho một mẻ. Một mẻ chưng cất khoảng 32 đến 37 giờ, phiếu nằm ở xưởng, kết quả Lab nằm máy khác. Truy một lô cho khách hàng cũng là cách gom hồ sơ đó. Đó là hiện trạng, chưa phải lỗi của một màn hình.

---

## Slide 3 — Hai lớp vấn đề

**Trên slide**

- Lớp ghi chép: tồn không tức thời, xuất chưa dính mẻ, Lab nằm riêng, không có nhật ký ai sửa.
- Kỳ thực tập đã đưa lớp này lên web: nhập theo lô, tồn, lệnh sản xuất, luật CCP, truy xuất hai chiều, PDF và CSV.
- Lớp quyết định chất lượng, là phần luận văn: người kho vẫn có thể tự ghi đạt. Chưa có người ký riêng. Phiếu sai lệch chưa có vòng đời. Chọn lô vẫn theo người, chưa giữ chỗ. Xem được cây lô nhưng chưa ước lượng vùng thu hồi.
- Ngoài phạm vi: kế toán, nhân sự, ứng dụng điện thoại, đọc số thẳng từ máy sắc ký, đưa lên internet vận hành thật.

**Nói**

Nếu hội đồng hỏi làm mới gì so với thực tập, em không kể lại màn nhập kho. Em kể bốn lỗ còn lại: tách người đo và người ký, phiếu khắc phục phải đi hết, giữ chỗ theo hạn dùng, và thử thu hồi mà không sửa tồn. Nhập sắc ký hàng loạt, trợ lý tra cứu, hồ sơ tài khoản và ảnh vật tư là phần đã cài thêm trên cùng hệ thống.

---

## Slide 4 — Quy trình đề xuất, một lô

**Trên slide**

- Nhập tinh dầu quế: tạo lô, trạng thái cách ly, CCP1 còn chờ. Thủ kho không ghi kết luận chất lượng.
- Lab lấy mẫu, nhập C14. Chỉ gửi chờ ký khi C14 đạt. Không đạt thì không đi hướng giải phóng.
- An toàn thực phẩm giải phóng hoặc từ chối. Từ chối thì mở phiếu xử lý. Giải phóng thì có chứng nhận PDF.
- Quản lý nhà máy duyệt mẻ thì hệ thống giữ lô hết hạn sớm. Kỹ thuật ghi số nồi. Mẻ xong, thành phẩm lại chờ ký. Không tự được dùng.

**Nói**

Các bước vật lý của nhà máy giữ nguyên: nhận quế, chưng cất chân không, chiết rót, bơm nitơ, đóng phuy. Phần mềm đổi cách ghi và đổi ai được quyết định. Pha trộn chi tiết và vận chuyển sau đóng gói không phải trọng tâm. Ca demo đi đúng một lô quế đến một lô thành phẩm.

---

## Slide 5 — Hai điểm kiểm soát

**Trên slide**

- CCP1, khi nhận tinh dầu quế: C14 từ 13,02 đến 14,39 dpm/gC. Ngoài khoảng thì không đưa vào chưng cất.
- CCP2, khi chưng cất: nhiệt độ đỉnh từ 107 đến 110 °C, và hàm lượng t-Cinnamic Aldehyde trên 99%. Thiếu một điều kiện thì mẻ không đạt.
- Người chỉ nhập số đo. Máy so với ngưỡng. Không có ô để gõ chữ đạt.
- Đo đạt ở nồi vẫn chưa được dùng. Thành phẩm dừng ở chờ giải phóng.

**Nói**

CCP là điểm mà việc giám sát ngưỡng quyết định lô đi tiếp hay bị giữ. Ngưỡng lấy từ quy trình HACCP của nhà máy, không phải số em đặt. Nhiệt vận hành ca thật khoảng 108 đến 115 °C, áp suất chân không khoảng −0,99 đến −0,10 MPa. Phần mềm giữ hai điều kiện CCP2, không thay cả biên bản vận hành giấy nếu nhà máy vẫn bắt buộc lưu bản in.

---

## Slide 6 — Hold-Release

**Trên slide**

- Chuỗi trạng thái: cách ly, đang lấy mẫu, đang kiểm, chờ giải phóng, rồi đã giải phóng, từ chối, hoặc kiểm lại.
- Lab chuyển trạng thái và gửi duyệt. An toàn thực phẩm, hoặc quản trị khi cần ngoại lệ, mới giải phóng hoặc từ chối.
- Mỗi lần đổi bậc lưu trạng thái cũ, trạng thái mới, lý do, người làm, thời điểm. Lịch sử chỉ thêm, không sửa bậc cũ.
- Xuất kho và bắt đầu mẻ kiểm tra lại: đã giải phóng, còn hạn, đúng CCP, còn lượng dùng được.
- Chứng nhận PDF dựng lúc tải, từ lô và phiếu đã ký. Không lưu file sẵn trong database.

**Nói**

Hold-Release là giữ lô cho đến khi đủ kết quả và đủ người có quyền. Thực tập để thủ kho nhập C14 và hệ thống có thể đánh đạt ngay. Luận văn cấm đường đó cả trên nút lẫn trên API. Thành phẩm CCP2 đạt cũng không có bước ngầm nào tự giải phóng.

---

## Slide 7 — Phiếu sai lệch

**Trên slide**

- Tự mở khi Lab không đạt, khi vận hành không đạt CCP2, hoặc khi lô bị từ chối.
- Cùng một nguồn chỉ một phiếu đang mở.
- Vòng đời: mở, đang điều tra, chờ hành động, chờ xác minh, đóng. Không nhảy bước.
- Phải có nguyên nhân, việc đã làm, hướng xử lý, rồi mới xác minh và đóng.
- Hướng xử lý: kiểm lại, làm lại, loại, hoặc chấp nhận có lý do. Chấp nhận và đóng chỉ thuộc an toàn thực phẩm hoặc quản trị.
- Phiếu quá hạn hiện trên màn xử lý và trên bảng tổng quan.

**Nói**

Giấy trước đây cô lập lô bằng thỏa thuận và bằng tờ rời. Phiếu điện tử không cho đóng hình thức. Thiếu một mục thì máy chủ trả lỗi và không đổi hồ sơ thành đã xong.

---

## Slide 8 — Tồn, hạn dùng, giữ chỗ

**Trên slide**

- Ba số trên mỗi lô: đang có, đã hứa, còn dùng được. Còn dùng được bằng đang có trừ phần đang giữ.
- Chọn lô hết hạn sớm, không chọn lô nhập trước. Lô phải đúng hàng, đúng kho, đã giải phóng, CCP đạt, chưa hết hạn, còn lượng.
- Duyệt mẻ thì giữ chỗ trong một lần ghi. Không đủ hàng thì hủy cả lệnh, không giữ một nửa.
- Bắt đầu mẻ thì phiếu giữ chuyển sang đã dùng và sinh phiếu xuất. Hủy trước khi chạy thì nhả giữ. Hủy sau khi đã xuất thì lập phiếu nhập đảo, không xóa phiếu xuất cũ.
- Hai lệnh cùng giữ một lượng: khóa dòng trên PostgreSQL. SQLite dùng để lập trình và kiểm thử tuần tự, không dùng để kết luận chạy song song.

**Nói**

FEFO là hết hạn trước thì xuất trước. Với hương liệu, hạn dùng nặng hơn ngày nhập. Giữ chỗ để hai mẻ không cùng tính một ký. Ba số này là cách đóng lỗi tồn Excel lệch kệ.

---

## Slide 9 — Truy xuất và thử thu hồi

**Trên slide**

- Đi xuôi: lô nguyên liệu vào mẻ nào, mẻ đó ra lô thành phẩm nào.
- Đi ngược: thành phẩm làm từ những lô nguyên liệu nào.
- Hộ chiếu lô gom vật tư, nhà cung cấp, ngày, hạn dùng, trạng thái chất lượng, kết quả CCP, lệnh sản xuất, và chứng nhận nếu đã ký.
- Mã QR chỉ mở đúng hồ sơ lô đó. Mở ra là xem, không ghi kho.
- Mô phỏng thu hồi đi nhiều tầng phía sau, ghi người chạy, lý do, thời gian, xuất CSV. Không trừ tồn, không đổi trạng thái, không đóng phiếu xử lý.

**Nói**

Cây truy xuất đã có từ thực tập. Luận văn thêm một trang hồ sơ và một lần hỏi “lô này dính những thành phẩm nào” mà không đụng dữ liệu vận hành. Đó là diễn tập, chưa phải lệnh thu hồi thật ngoài nhà máy.

---

## Slide 10 — Sáu vai trò

**Trên slide**

- Thủ kho: nhập, xuất, tồn, ảnh vật tư. Không chấm CCP1, không giải phóng lô.
- Lab: ghi số, gửi chờ ký, nhập file sắc ký. Không tự cho lô đi.
- An toàn thực phẩm: giải phóng hoặc từ chối, xác minh và đóng phiếu xử lý.
- Kỹ thuật: tạo và chạy mẻ, ghi nhiệt độ, áp suất, nhiệt đỉnh.
- Quản lý nhà máy: duyệt mẻ thì hệ thống mới giữ chỗ, xem bảng tổng quan.
- Quản trị: tạo và khóa tài khoản. Không có trang tự đăng ký.
- Ẩn menu chỉ là hỗ trợ. Gọi thẳng API khi không đủ quyền thì máy chủ từ chối.

**Nói**

Quyền theo vai trò, không theo từng người. Mật khẩu băm bằng bcrypt. Phiên là JWT. Trợ lý dùng đúng quyền của người đang đăng nhập, không có tài khoản đặc biệt để xem hết dữ liệu.

---

## Slide 11 — Công nghệ

**Trên slide**

- Trình duyệt: React 19, TypeScript, Vite. Tiếng Việt. Menu theo vai trò.
- Máy chủ: FastAPI. Dữ liệu vào ra kiểm bằng Pydantic. Luật nằm ở dịch vụ, không nằm ở nút bấm.
- Dữ liệu: SQLAlchemy 2, một mô hình bảng. Alembic nâng schema. SQLite khi lập trình và kiểm thử. PostgreSQL 16 khi demo và khi khóa hai lệnh giữ chỗ.
- Tệp: PDF bằng ReportLab, CSV UTF-8, QR chỉ là đường dẫn hồ sơ.
- Kiểm thử: pytest cho luật nghiệp vụ. Playwright cho đường đi trên giao diện.
- Docker Compose gom database, máy chủ và giao diện khi chạy cả cụm.

**Nói**

Ba tầng: trang web, API, database. Trình duyệt không ghi thẳng vào bảng. CCP, chuyển trạng thái, giữ chỗ và đóng phiếu đều ở máy chủ. Cùng một bộ luật, không viết hai nhánh cho SQLite và PostgreSQL. Khác nhau ở chuỗi kết nối và ở khóa dòng, khóa dòng chỉ chạy trên PostgreSQL.

---

## Slide 12 — Database: lô là trung tâm

**Trên slide**

- Một database tên oxeyns. 21 bảng nghiệp vụ, thêm bảng alembic_version để nhớ schema đã nâng tới đâu.
- Danh mục: tài khoản, vật tư, nhà cung cấp, kho.
- Kho: lô, phiếu nhập xuất, giữ chỗ, yêu cầu mua.
- Sản xuất: lệnh mẻ, nguyên liệu đã đổ vào mẻ, số đo vận hành, biên bản phối trộn.
- Chất lượng: kết quả kiểm, file sắc ký đã nhập, lịch sử trạng thái, phiếu ký, hồ sơ khắc phục.
- Việc khác: mô phỏng thu hồi, nhật ký thao tác, câu đã hỏi trợ lý, xin đặt lại mật khẩu.
- Ảnh và PDF không cất thành file trong database. Ảnh chỉ lưu đường dẫn. PDF dựng lúc tải.

**Nói**

Lô thuộc một vật tư và một kho, có thể thuộc nhà cung cấp hoặc thuộc mẻ đã tạo ra nó. Phiếu kho, lần giữ chỗ, kết quả đo, lịch sử trạng thái, phiếu ký và lần thử thu hồi đều trỏ về lô. Mẻ trỏ vật tư thành phẩm. Khi xong, mẻ trỏ lô đầu ra và lô đó trỏ ngược về mẻ.

---

## Slide 13 — Database: cột quyết định việc được dùng

**Trên slide**

- `stock_batches.quantity` là số đang có. `quality_status` là bậc hiện tại. `ccp1_c14` và `ccp1_status` là điểm kiểm soát đầu vào. `expiry_date` để chọn hạn sớm.
- `stock_movements` là từng lần nhập hoặc xuất. Số trên lô đối được với sổ.
- `material_reservations` là phần đã hứa. Trạng thái đang giữ, đã dùng, hoặc đã nhả.
- `batch_status_histories` giữ các bậc đã đi qua. `quality_approvals` giữ ai gửi và ai ký.
- `production_material_usages` giữ lô nào đã đổ vào mẻ nào. Truy xuất đi trên bảng này.
- `corrective_actions` không khóa cứng một bảng nguồn, vì nguồn có thể là phiếu kiểm, lần ghi nồi, hoặc lô. Bảng lưu loại nguồn và mã dòng.
- `recall_simulations.result_json` là kết quả lần hỏi. `gc_imports.sha256` chặn nộp trùng cùng một file.
- Giữ chỗ hoặc ghi hết, hoặc không ghi gì. Nhập file sắc ký hoặc nhận cả file, hoặc không ghi dòng nào.

**Nói**

Đây là chỗ em trả lời nếu hội đồng hỏi dữ liệu nằm đâu. Tồn không nằm ở bảng vật tư. Vật tư chỉ là mã hàng. Tồn là cộng số lượng các lô, rồi trừ phần đang giữ khi tính lượng còn hứa được. Nhật ký thao tác không thay sổ kho và không thay lịch sử trạng thái.

---

## Slide 14 — Đã cài và đã kiểm

**Trên slide**

- Bảy phần đã có API và màn hình: Hold-Release, phiếu xử lý, giữ chỗ theo hạn, hộ chiếu và thử thu hồi, nhập CSV sắc ký cùng biểu đồ kiểm soát, trợ lý chỉ đọc, hồ sơ và tài khoản.
- Trợ lý không giải phóng lô, không đóng phiếu. Không có số liệu thì trả lời không tìm thấy.
- File sắc ký sai một dòng thì không ghi dòng nào. Nộp lại đúng nội dung thì bị chặn.
- pytest trên SQLite: 46 ca đạt, ghi ngày 18/07/2026. Ca cố ý gồm thủ kho gọi giải phóng, Lab tự đóng phiếu, duyệt vượt tồn, đóng phiếu bỏ bước, nộp file trùng.
- Chưa có: biên bản nghiệm thu ký tại xưởng, số phút đo được so với sổ giấy, đọc đúng file máy sắc ký đang dùng, chạy vận hành trên mạng nhà máy.

**Nói**

46 ca chứng minh luật đã được mã hóa. Đó chưa phải chữ ký của nhà máy và chưa phải phần trăm thời gian tiết kiệm. Ca thử trên máy là nhập quế, cách ly, Lab gửi, an toàn thực phẩm ký, duyệt mẻ có giữ chỗ, chưng cất, thành phẩm chờ duyệt, mở QR, chạy mô phỏng. Khóa hai lệnh cùng lúc phải xem trên đúng bản PostgreSQL của buổi demo.

---

## Slide 15 — Kết

**Trên slide**

- Đã có một chỗ ghi lô, mẻ, kết quả đo và quyết định chất lượng.
- Lô chưa ký thì không xuất và không vào nồi. Sai lệch phải đi hết phiếu. Hết hạn trước thì được giữ trước. Thử thu hồi không sửa tồn.
- Chưa thay hồ sơ giấy của kỳ chứng nhận. Chưa nối máy đo. Chưa triển khai vận hành thật.
- Em xin demo một lô, từ nhập quế đến thành phẩm, rồi xin trả lời câu hỏi.

**Nói**

Em xin cảm ơn hội đồng, cô Vũ Khánh Tường Vân và Oxeyns Long An. Nếu được hỏi hướng sau, em nói bốn việc: nhận đúng file máy sắc ký của Lab, dùng PostgreSQL kèm sao lưu khi vận hành, nghiệm thu với sáu vai trò trước khi tính đến điện thoại hay kế toán, và không để trợ lý tự ký lô hay tự đóng phiếu.
