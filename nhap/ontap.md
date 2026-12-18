# LỜI NÓI ĐẦY ĐỦ — Buổi bảo vệ từ đầu đến cuối

Sinh viên: **Lê Đức Nam** · MSSV **1050080064**  
GVHD: **ThS. Vũ Khánh Tường Vân**  
Đề tài: *Xây dựng hệ thống quản lý kho và giám sát điểm kiểm soát giới hạn*  
Ứng dụng: Công ty TNHH Oxeyns – Chi nhánh Long An · sản phẩm **t-Cinnamic Aldehyde**

**Cách dùng:** Đọc thẳng phần chữ thường bên dưới. Chữ trong ngoặc `(...)` là việc làm / chuyển slide — **không đọc**.  
Trọng tâm thầy hỏi: **tồn · nhập · xuất · báo cáo kho**.

---

# PHẦN 1 — CHÀO VÀ MỞ ĐẦU

Kính chào quý thầy cô trong hội đồng bảo vệ.

Em tên là Lê Đức Nam, mã số sinh viên một không năm không không tám không không sáu bốn. Em thực hiện đề tài dưới sự hướng dẫn của cô Vũ Khánh Tường Vân.

Em xin phép trình bày trong khoảng năm phút theo slide, sau đó demo ngắn phần kho trên máy: nhập, xem tồn, xuất và báo cáo. Phần còn lại em xin trả lời câu hỏi của quý thầy cô.

Em xin bắt đầu.

---

# PHẦN 2 — TRÌNH BÀY SLIDE (đọc liền, đổi slide đúng chỗ)

*(Slide 1)*

Đề tài của em có hai phần gắn với nhau. Phần thứ nhất là quản lý kho theo lô. Phần thứ hai là giám sát điểm kiểm soát giới hạn theo quy trình nhà máy tinh dầu Oxeyns. Trong buổi hôm nay em xin nhấn mạnh phần kho, vì đó là phần vận hành hằng ngày: còn bao nhiêu hàng, nhập xuất thế nào, và báo cáo ra sao.

*(Slide 2)*

Với phần kho, hệ thống giúp thủ kho và quản lý biết trong kho còn bao nhiêu, và còn bao nhiêu **được phép dùng**. Với phần giám sát, hệ thống trả lời lô đó đã được phép đưa vào sản xuất hay chưa. Trên thực tế nhà máy, hai việc này đang nằm rời trên phiếu giấy và Excel, nên khi cần đối chiếu phải ghép hồ sơ bằng tay. Phần mềm của em gắn chúng lại trên cùng một mã lô.

*(Slide 3)*

Về nghiệp vụ kho, em làm bốn việc chính. Một là **nhập kho**: tạo lô nguyên liệu và phiếu nhập. Hai là theo dõi **tồn ba số**: tồn vật lý là số đang nằm trong kho, số giữ chỗ là phần đã dành cho mẻ sản xuất, và tồn khả dụng là phần còn được xuất. Ba là **xuất kho**: trừ đúng lô, tạo phiếu xuất, có thể xuất tay hoặc xuất gắn mẻ. Bốn là khi tồn thấp thì lập yêu cầu mua hàng. Em muốn quý thầy cô nhớ giúp: hỏi “còn hàng không” thì nhìn tồn vật lý; hỏi “xuất được bao nhiêu” thì nhìn tồn khả dụng.

*(Slide 4)*

Khi chọn lô để xuất hoặc để giữ chỗ cho mẻ, hệ thống ưu tiên lô hết hạn sớm hơn. Đó là FEFO, First Expiry First Out, khác với FIFO chỉ theo thứ tự nhập. Nếu không đủ tồn khả dụng thì hệ thống không giữ một phần dở dang và cũng không cho xuất vượt. Như vậy tránh hai lệnh tranh nhau cùng một lượng hàng.

*(Slide 5)*

Phần giám sát em xin nói ngắn. Nhà máy có hai điểm kiểm soát. Điểm một trên nguyên liệu: chỉ số C14 của tinh dầu quế, khoảng mười ba phẩy không hai đến mười bốn phẩy ba chín. Điểm hai trên mẻ sản xuất: nhiệt độ đỉnh từ một trăm linh bảy đến một trăm mười độ C, và hàm lượng t-Cinnamic Aldehyde lớn hơn chín mươi chín phần trăm.

*(Slide 6)*

Người dùng chỉ nhập số đo, máy so với ngưỡng. Thủ kho không được tự đánh dấu đạt. Phòng kiểm nghiệm ghi kết quả; bộ phận An toàn thực phẩm mới được giải phóng hoặc từ chối lô. Điều này gắn trực tiếp vào kho: lô chưa giải phóng thì tồn vật lý có thể đã tăng, nhưng tồn khả dụng vẫn bằng không, và không được xuất.

*(Slide 7)*

Hai phần kho và chất lượng gặp nhau ở mã lô. Phiếu nhập, phiếu xuất, giữ chỗ, kết quả kiểm nghiệm và truy xuất đều trỏ về cùng một lô. Nhờ vậy báo cáo kho và sổ nhập xuất không phải ghép tay giữa nhiều file.

*(Slide 8)*

Hệ thống có sáu vai trò: quản trị, thủ kho, kỹ thuật, phòng kiểm nghiệm, an toàn thực phẩm, và quản lý nhà máy. Thủ kho nhập và xuất. Kỹ thuật có thể xuất theo mẻ. Quản lý duyệt giữ chỗ nguyên liệu. Quyền được kiểm trên máy chủ. Ẩn nút trên giao diện chỉ để dễ dùng; nếu gọi API trái phép vẫn bị từ chối.

*(Slide 9)*

Về công nghệ, giao diện dùng React và TypeScript. Máy chủ dùng FastAPI. Ánh xạ dữ liệu bằng SQLAlchemy. Đăng nhập bằng JWT. Em có bộ kiểm thử pytest cho các luật chính của kho và chất lượng.

*(Slide 10)*

Khi lập trình và chạy kiểm thử nhanh, em dùng SQLite. Khi demo và cần khóa dòng lúc hai lệnh cùng giữ hàng, em chuyển PostgreSQL. Cách đổi chỉ là sửa chuỗi kết nối trong file cấu hình, không viết lại model.

*(Slide 11)*

Về thiết kế dữ liệu, lô là thực thể trung tâm. Một bộ bảng dùng chung cho cả SQLite và PostgreSQL. Sổ nhập xuất nằm ở bảng phát sinh movement: nhập là PN, xuất là PX.

*(Slide 12)*

Một vòng kho điển hình như sau. Thủ kho nhập nguyên liệu, tồn vật lý tăng. Sau khi kiểm và An toàn thực phẩm giải phóng, lô mới vào tồn khả dụng. Khi duyệt mẻ thì tăng giữ chỗ và giảm khả dụng, vật lý chưa giảm. Khi xuất thật, hệ thống trừ vật lý, tạo phiếu PX. Cuối cùng số trên màn hình tồn và trên báo cáo đều lấy từ cùng sổ này.

*(Slide 13)*

Ngoài các màn nhập, tồn, xuất, em có phần báo cáo kho: xuất file tồn hiện tại, báo cáo tồn theo kỳ gồm tồn đầu, nhập, xuất, tồn cuối, sổ xuất theo khoảng ngày, và in PDF từng phiếu nhập hoặc phiếu xuất. Cùng công thức với màn hình, không tính tồn một kiểu riêng cho file in.

*(Slide 14)*

Em xin nói rõ giới hạn. Đây là bản thử phục vụ luận văn và kiểm chứng luật trên máy. Chưa nghiệm thu thay sổ giấy đang dùng khi nhà máy đánh giá chứng nhận. Em không dùng thời gian chạy test tự động để kết luận tiết kiệm bao nhiêu phút so với sổ giấy, vì muốn có số đó phải đo cùng người tại xưởng.

*(Slide 15)*

Tóm lại, em đã dựng được một bản chạy được lấy kho theo lô làm xương sống: nhập có phiếu, tồn có ba số rõ nghĩa, xuất có điều kiện và có phiếu, báo cáo đối chiếu được với màn hình; phần giám sát đóng vai trò cửa cho phép đưa lô vào khả dụng và được xuất. Em xin phép chuyển sang demo ngắn trên máy.

*(Slide 16)*

Em xin cảm ơn hội đồng, cảm ơn cô hướng dẫn Vũ Khánh Tường Vân, và cảm ơn phía Oxeyns đã tạo điều kiện khảo sát. Em xin bắt đầu demo.

---

# PHẦN 3 — DEMO TRÊN MÁY (nói đủ câu, vừa bấm vừa nói)

*(Trước giờ đã chạy: reset_db, backend cổng 8000, frontend cổng 5173.)*

Em xin demo vòng kho rút gọn: nhập hàng, xem ba số tồn, cho lô được phép dùng, xuất kho, rồi mở báo cáo.

**Bước 1 — Nhập**

Em đăng nhập tài khoản thủ kho. Em vào menu Nhập kho. Em chọn nguyên liệu, nhập số lượng và hạn dùng, rồi lưu phiếu.

Hệ thống vừa tạo một mã lô và một phiếu nhập. Trên cơ sở dữ liệu đây là phát sinh nhập. Em xin lưu ý: lúc này tồn vật lý đã tăng, nhưng lô đang cách ly nên tồn khả dụng vẫn bằng không. Thủ kho nhìn thấy có hàng trong kho, nhưng chưa được xuất.

*(Nếu demo FEFO: em nhập thêm lô thứ hai với hạn dùng xa hơn.)*

**Bước 2 — Tồn kho**

Em vào menu Tồn kho. Quý thầy cô nhìn giúp ba cột: tồn vật lý, giữ chỗ, và khả dụng. Có thể tìm theo mã hoặc tên vật tư, lọc nguyên liệu hay thành phẩm. Cảnh báo tồn thấp so với khả dụng và mức tối thiểu.

Nếu thầy hỏi còn bao nhiêu trong kho, em chỉ cột vật lý. Nếu hỏi xuất được bao nhiêu, em chỉ cột khả dụng.

**Bước 3 — Cho lô vào khả dụng (làm nhanh)**

Để xuất được, em đăng xuất, đăng nhập phòng kiểm nghiệm, nhập chỉ số C14 ví dụ mười ba phẩy năm mươi cho đạt, rồi gửi An toàn thực phẩm. Tiếp theo em đăng nhập An toàn thực phẩm và giải phóng lô.

Sau bước này, trên Tồn kho, khả dụng sẽ bằng vật lý nếu chưa ai giữ chỗ. Em làm bước này ngắn để chứng minh cửa chất lượng gắn vào số kho, rồi quay lại nghiệp vụ xuất.

**Bước 4 — Xuất kho**

Em đăng nhập lại thủ kho, vào Xuất kho, chọn lô đã giải phóng, nhập số kg không vượt khả dụng, rồi lưu.

Hệ thống tạo phiếu xuất, trừ đúng số trên lô. Nếu em thử xuất vượt khả dụng, hoặc chọn lô chưa giải phóng, hệ thống báo lỗi và không ghi phiếu. Đó là luật em cài trên máy chủ.

*(Tuỳ thời gian — giữ chỗ:)* Nếu quản lý nhà máy duyệt một mẻ, cột giữ chỗ tăng, khả dụng giảm, nhưng vật lý chưa giảm. Chỉ khi xuất thật mới trừ vật lý. Như vậy hai mẻ không tranh nhau cùng một số kg còn lại.

**Bước 5 — Báo cáo**

Em vào menu Báo cáo. Em xuất báo cáo tồn hiện tại dạng CSV hoặc PDF. Em có thể xem tồn theo kỳ: tồn đầu, nhập trong kỳ, xuất trong kỳ, tồn cuối. Em mở sổ xuất theo khoảng ngày và in PDF một phiếu xuất vừa tạo. Phiếu nhập cũng in được theo lô.

Em xin nhấn mạnh: số trên file và số trên màn hình Tồn kho cùng một công thức, cùng nguồn sổ nhập xuất.

**Kết demo**

Vậy em đã demo xong một vòng kho: có phiếu nhập, có ba số tồn rõ nghĩa, có phiếu xuất đúng điều kiện, và có báo cáo để đối chiếu. Em xin dừng demo tại đây. Em sẵn sàng trả lời câu hỏi của quý thầy cô.

---

# PHẦN 4 — KẾT THÚC PHẦN TRÌNH BÀY (nếu không demo liền / hoặc sau demo)

Em xin cảm ơn quý thầy cô đã lắng nghe. Em sẵn sàng trả lời các câu hỏi.

*(Đứng im, nhìn hội đồng, chờ được gọi tên hỏi.)*

---

# PHẦN 5 — LỜI TRẢ LỜI ĐẦY ĐỦ KHI HỘI ĐỒNG HỎI

*(Không đọc trước. Khi được hỏi, đọc / nói đúng mục tương ứng. Trả lời xong thì dừng, không nói thêm.)*

---

### Nếu hỏi: Em tóm lại hệ thống làm gì?

Dạ, hệ thống giúp nhà máy quản lý kho theo lô và gắn điều kiện được phép dùng vào từng lô. Phần em nhấn là nhập tạo phiếu và lô, tồn tách ba số, xuất có điều kiện và có phiếu, báo cáo in được để đối chiếu. Phần giám sát quyết định lô nào được vào khả dụng và được xuất.

---

### Nếu hỏi: Tồn tính thế nào? Còn bao nhiêu?

Dạ, em có ba số. Tồn vật lý là tổng số lượng đang ghi trên các lô trong kho. Số giữ chỗ là phần đã dành cho mẻ sản xuất nhưng chưa xuất khỏi kho. Tồn khả dụng bằng tồn vật lý trừ giữ chỗ, không âm. Khi quý thầy cô hỏi còn bao nhiêu trong kho, em thưa tồn vật lý. Khi hỏi xuất được bao nhiêu, em thưa tồn khả dụng. Hai số khác nhau khi đang giữ chỗ hoặc khi lô chưa được giải phóng.

---

### Nếu hỏi: Vừa nhập sao chưa xuất được?

Dạ, vì lô mới nhập ở trạng thái cách ly. Tồn vật lý đã tăng nhưng khả dụng vẫn bằng không. Phải qua kiểm nghiệm và An toàn thực phẩm giải phóng thì mới xuất. Em cố ý làm vậy để thủ kho không tự cho hàng chưa đạt vào sản xuất.

---

### Nếu hỏi: Nhập kho trong máy tạo những gì?

Dạ, tạo một bản ghi lô gồm mã lô, vật tư, kho, số lượng, hạn dùng, trạng thái cách ly. Đồng thời tạo một phát sinh nhập với mã phiếu PN, ghi ai nhập và số kg. Có nhật ký thao tác. Chỉ thủ kho hoặc quản trị được nhập.

---

### Nếu hỏi: Xuất kho điều kiện gì? Tạo gì?

Dạ, lô phải đã được An toàn thực phẩm giải phóng, phải đạt điểm kiểm soát một, chưa hết hạn, và số xuất không lớn hơn tồn khả dụng. Đủ điều kiện thì trừ số trên lô, tạo phát sinh xuất mã PX, có thể gắn mã mẻ nếu xuất cho sản xuất. Thiếu điều kiện thì máy chủ từ chối, không ghi phiếu.

---

### Nếu hỏi: FEFO là gì? Khác FIFO?

Dạ, FIFO xuất theo thứ tự nhập trước. FEFO ưu tiên lô hết hạn sớm hơn. Khi duyệt giữ chỗ hoặc gợi ý xuất, hệ thống xếp các lô đủ điều kiện theo hạn dùng tăng dần. Không đủ khả dụng thì không giữ dở một phần.

---

### Nếu hỏi: Giữ chỗ khác xuất thế nào?

Dạ, giữ chỗ chưa trừ tồn vật lý. Nó chỉ giảm khả dụng để mẻ khác không lấy trùng. Khi xuất thật mới trừ vật lý và sinh phiếu PX. Nhìn màn tồn: giữ chỗ tăng thì khả dụng giảm, cột vật lý chưa đổi.

---

### Nếu hỏi: Báo cáo kho em có gì? In ra sao?

Dạ, em có báo cáo tồn hiện tại xuất CSV hoặc PDF. Có báo cáo tồn theo kỳ gồm tồn đầu, nhập, xuất, tồn cuối. Có sổ xuất theo khoảng ngày. Có in PDF từng phiếu xuất và phiếu nhập theo lô. Số liệu lấy từ cùng bảng lô, giữ chỗ và sổ nhập xuất với màn hình kho, không tính một công thức riêng khi in.

---

### Nếu hỏi: Ai được nhập, xuất, xem báo cáo?

Dạ, nhập kho là thủ kho hoặc quản trị. Xuất kho là thủ kho, kỹ thuật hoặc quản trị. Xem báo cáo kho gồm thủ kho, quản lý nhà máy, an toàn thực phẩm và quản trị. Quyền kiểm trên máy chủ sau khi đăng nhập bằng JWT.

---

### Nếu hỏi: Phần chất lượng / CCP liên quan kho chỗ nào?

Dạ, phần đó là cửa trước khi hàng vào tồn khả dụng và trước khi xuất. Lab nhập số đo, máy so ngưỡng. An toàn thực phẩm giải phóng hoặc từ chối. Kho giữ đúng sổ kg; chất lượng giữ đúng lô nào được dùng. Hai phần gặp nhau ở mã lô.

---

### Nếu hỏi: Công nghệ em dùng gì? Code kho nằm đâu?

Dạ, giao diện React, máy chủ FastAPI, SQLAlchemy, JWT. Phần nhập xuất nằm router kho, hàm nhận hàng và xuất hàng. Phần cộng tồn và báo cáo nằm service báo cáo tồn. FEFO nằm service FEFO. Màn hình là trang Tồn kho, Nhập kho, Xuất kho và Báo cáo. Backend chạy uvicorn cổng tám nghìn, frontend cổng năm một bảy ba.

---

### Nếu hỏi: Đã triển khai nhà máy chưa? Tiết kiệm bao lâu?

Dạ chưa go-live. Đây là bản thử. Em chưa thay sổ giấy tại Oxeyns và chưa có biên bản đo thời gian cùng người xưởng, nên em không kết luận tỷ lệ tiết kiệm. Hướng tiếp theo nếu nhà máy muốn là dùng thử song song sổ đang có trên đúng dòng sản phẩm, rồi mới đo.

---

### Nếu hỏi: Trợ lý AI làm gì?

Dạ, trợ lý chỉ đọc theo đúng quyền người đăng nhập, ví dụ hỏi tồn còn bao nhiêu. Nó không nhập kho, không xuất kho, không giải phóng lô giúp thủ kho.

---

### Nếu hỏi: Hạn chế của đề tài?

Dạ, bản thử chưa nghiệm thu làm hồ sơ chính thức. Thu hồi nếu có cũng chỉ mô phỏng phạm vi, không sửa sổ kho. Kết nối máy sắc ký thật chưa làm. Em ghi rõ trong luận văn để không phóng đại mức độ.

---

### Nếu bị hỏi ngoài phạm vi (mobile, ERP, kế toán…)

Dạ nội dung đó ngoài phạm vi luận văn lần này. Em tập trung kho theo lô, nhập xuất tồn và báo cáo gắn điều kiện được phép dùng. Hướng mở rộng em để sau khi dùng thử song song với sổ giấy.

---

### Nếu demo lỗi / máy đơ

Dạ em xin phép reset dữ liệu demo và chạy lại vòng ngắn: nhập một lô, chỉ ba số tồn, xuất một phiếu và mở báo cáo. Em xin quý thầy cô chờ trong giây lát.

---

# PHẦN 6 — CÂU KẾT KHI HỘI ĐỒNG BÁO HẾT GIỜ / HẾT CÂU HỎI

Em xin cảm ơn quý thầy cô trong hội đồng. Em xin cảm ơn cô hướng dẫn đã đồng hành trong quá trình làm đề tài. Em xin nhận các góp ý để hoàn thiện thêm. Em xin phép kết thúc phần bảo vệ của mình.

---

# PHỤ LỤC NHANH — SỐ VÀ TÀI KHOẢN (không đọc trừ khi cần)

| Vai trò | Tài khoản | Mật khẩu |
|---------|-----------|----------|
| Thủ kho | thu_kho | kho123 |
| Lab | lab | lab123 |
| ATTP | attp | attp123 |
| Kỹ thuật | ky_thuat | kt123 |
| QL nhà máy | ql_nm | ql123 |
| Admin | admin | admin123 |

CCP1 đạt: **13.50** · không đạt: **12.00**  
CCP2 đạt: Ttop **108** + % t-CA **99.5**

```powershell
cd C:\Users\lequo\Desktop\BC_TTTN_HC4\BC_TTTN\backend
.\.venv\Scripts\python reset_db.py
.\.venv\Scripts\uvicorn app.main:app --reload --port 8000

cd ..\frontend
npm run dev
```

---

**Thứ tự tập nói:** Phần 1 → Phần 2 một mạch không nhìn bảng → Phần 3 vừa bấm vừa nói một lần → Phần 5 đọc to các câu tồn / nhập / xuất / báo cáo. Phần 6 thuộc lòng để kết thúc gọn.
