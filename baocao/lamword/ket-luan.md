CHƯƠNG 4. KẾT LUẬN

Chương này đánh giá những việc đã làm được so với mục tiêu luận văn, những kiến thức được củng cố, những việc còn để ngỏ và hướng đi tiếp nếu nhà máy muốn dùng hệ thống sau giai đoạn kiểm chứng.

4.1. Kết quả đạt được

4.1.1. Đánh giá kết quả

Đề tài đã xây dựng được một bản thử hệ thống quản lý chất lượng số cho sản phẩm t-Cinnamic Aldehyde tại Công ty TNHH Oxeyns – Chi nhánh Long An. Bản thử đặt trên nền quản lý kho, sản xuất và phòng thí nghiệm đã có từ kỳ thực tập, rồi bổ sung các quyết định chất lượng mà nền đó còn thiếu.

Bảng 4.1. Mức độ đạt so với mục tiêu

| Mục tiêu | Việc đã làm | Mức độ |
|----------|-------------|--------|
| Nắm quy trình t-CA, hai điểm kiểm soát và hiện trạng ghi chép | Mô tả nhà máy, CCP1, CCP2, biểu mẫu và chỗ dữ liệu đang nằm rời | Hoàn thành |
| Xác định quy trình đề xuất, vai trò và yêu cầu | Tách người ghi số liệu khỏi người được phép cho lô đi tiếp; chốt sáu vai trò | Hoàn thành |
| Thiết kế dữ liệu và các quy tắc trạng thái | Có sơ đồ bảng nền, bảng chất lượng, đường truy xuất, trạng thái lô, phiếu khắc phục, lệnh sản xuất và phiếu giữ chỗ | Hoàn thành |
| Cài đặt bản chạy được | Nền kho–sản xuất–Lab và bảy nhóm chức năng: giải phóng lô, phiếu khắc phục, chọn lô theo hạn dùng kèm giữ chỗ, hộ chiếu lô và mô phỏng thu hồi, nhập sắc ký, trợ lý tra cứu, hồ sơ và tài khoản | Hoàn thành ở mức bản thử |
| Kiểm tra các quy tắc | Các ca tự động trên SQLite xác nhận luật chính; một ca t-CA đi hết từ nhập quế đến mô phỏng thu hồi | Hoàn thành phần kỹ thuật |

Về chức năng, lô nguyên liệu vừa nhập ở trạng thái cách ly. Chỉ phòng thí nghiệm ghi kết quả và gửi chờ giải phóng. Chỉ an toàn thực phẩm giải phóng hoặc từ chối. Thành phẩm sau khi mẻ đạt cũng dừng ở chờ giải phóng, không tự được dùng. Phiếu khắc phục mở khi có sai lệch, đi hết điều tra, hành động và xác minh, và không đóng nếu hồ sơ còn thiếu. Khi duyệt lệnh, hệ thống giữ chỗ những lô hết hạn sớm nhất. Nếu không đủ hàng thì không giữ dở. Hộ chiếu lô và mô phỏng thu hồi cho thấy vùng ảnh hưởng mà không sửa tồn. Nhập tệp sắc ký nhận cả tệp hoặc bỏ cả tệp, và không nhận lại đúng nội dung đã nộp. Trợ lý chỉ trả lời từ dữ liệu người đang đăng nhập được phép xem, không giải phóng lô và không đóng phiếu.

Bộ kiểm thử tự động trên SQLite, lần ghi ngày 18/07/2026, có 46 ca đạt. Con số này cho thấy các luật đã được mã hóa đúng trên dữ liệu kiểm thử. Đây chưa phải biên bản người dùng ký tại nhà máy, và chưa phải số phút tiết kiệm so với sổ giấy.

4.1.2. Nội dung kiến thức, lý thuyết đã được củng cố

Qua đề tài, em củng cố được cách gắn yêu cầu an toàn thực phẩm vào phần mềm, không chỉ số hóa phiếu cho có màn hình.

Về nghiệp vụ, em nắm chắc hai ngưỡng của nhà máy. Điểm kiểm soát thứ nhất là chỉ số C14 của tinh dầu quế, từ 13,02 đến 14,39 dpm/gC. Điểm kiểm soát thứ hai là nhiệt độ đỉnh từ 107 đến 110 °C và hàm lượng t-CA lớn hơn 99%. Em cũng phân biệt được kết quả đo với quyết định được phép sử dụng. Một lô có thể đã đạt chỉ số nhưng vẫn phải chờ an toàn thực phẩm ký. Đó là nội dung của Hold-Release. Phiếu khắc phục phải có vòng đời và không được lập trùng cho cùng một nguồn. Chọn hàng xuất theo hạn dùng sớm hơn theo ngày nhập. Truy xuất phải đi được từ nguyên liệu sang thành phẩm và đi ngược lại. Mô phỏng thu hồi chỉ để ước lượng vùng ảnh hưởng, không được sửa sổ kho.

Về kỹ thuật, em củng cố cách chia ứng dụng thành giao diện, máy chủ và cơ sở dữ liệu. Giao diện dùng React và TypeScript. Máy chủ dùng FastAPI. Quyền được kiểm tra trên máy chủ theo sáu vai trò, không chỉ ẩn nút trên màn hình. Cùng một cấu trúc bảng chạy trên SQLite khi lập trình và trên PostgreSQL 16 khi cần khóa dữ liệu lúc hai lệnh cùng giữ hàng. Nhật ký thao tác chỉ thêm, để còn giải trình được ai đã đổi trạng thái lô.

4.2. Kinh nghiệm thực tiễn đã tích lũy được

Làm việc với hồ sơ của nhà máy giúp em thấy phải chốt luật nghiệp vụ trước khi vẽ màn hình. Nếu để thủ kho vừa nhập hàng vừa tự kết luận đạt, phần mềm chỉ là bản chép phiếu giấy. Việc tách phòng thí nghiệm và an toàn thực phẩm mất thêm một bước bấm, nhưng đúng với cách nhà máy phải giải trình khi thẩm tra.

Em cũng thấy một lô hàng phải là chỗ dữ liệu đứng giữa. Phiếu nhập, kết quả thí nghiệm, lệnh sản xuất, phiếu giữ chỗ và phiên thu hồi đều phải tìm về mã lô. Khi các bảng không cùng trỏ về lô, truy xuất lại trở thành việc ghép hồ sơ bằng tay.

Một kinh nghiệm nữa là kiểm thử phải bám tình huống cấm, không chỉ tình huống đúng. Các ca hữu ích là thủ kho không giải phóng được lô, phiếu khắc phục không đóng khi thiếu xác minh, duyệt lệnh thiếu hàng thì không giữ một phần, và nộp lại đúng tệp sắc ký thì bị từ chối. Những ca này mới chứng minh luật đang nằm trên máy chủ.

Cuối cùng, em học được giới hạn của một bản thử. Chạy được một ca t-CA trên máy cá nhân chưa có nghĩa nhà máy đã bỏ sổ giấy. Muốn nói hệ thống nhanh hơn cách làm cũ, phải có người tại xưởng bấm giờ. Em không lấy thời gian chạy kiểm thử tự động để thay cho số đo đó.

4.3. Những vấn đề chưa được giải quyết

Bản thử chưa thay hồ sơ đang dùng khi nhà máy đánh giá chứng nhận. Phiếu giấy và tệp Excel vẫn là hồ sơ quen thuộc của các bộ phận. Phần mềm mới chứng minh một cách ghi nhận khác, chưa được an toàn thực phẩm chấp nhận làm hồ sơ chính.

Chưa có biên bản nghiệm thu có chữ ký của thủ kho, phòng thí nghiệm, kỹ thuật và an toàn thực phẩm. Các phiếu đo thời gian cho việc giải phóng lô, xử lý phiếu khắc phục, chọn lô theo hạn dùng, mô phỏng thu hồi và nhập mười dòng sắc ký vẫn để trống. Vì vậy luận văn không kết luận một tỷ lệ thời gian tiết kiệm.

Tệp sắc ký mà chương trình nhận là tệp mẫu của luận văn. Máy sắc ký đang đặt tại phòng thí nghiệm chưa được nối trực tiếp. Nếu máy xuất một dạng tệp khác, người dùng vẫn phải chuyển về đúng mẫu trước khi nộp.

PostgreSQL được dùng cho bản demo và cho việc khóa dòng khi hai lệnh cùng giữ một lượng hàng. Việc đặt máy chủ trong mạng nhà máy, sao lưu hằng ngày và phân quyền vận hành chưa làm. Bản đang chạy phục vụ bảo vệ và kiểm thử, chưa phải hệ thống vận hành chính thức.

Xác nhận phần mềm theo mục 8.7 của FSSC 22000 mới dừng ở mức tài liệu tham khảo. Chưa có đủ biên bản lắp đặt, vận hành và hiệu năng do bộ phận an toàn thực phẩm phê duyệt. Chưa có bước này thì không nên dùng phần mềm để ra quyết định chất lượng trong kỳ đánh giá chính thức.

4.4. Hướng phát triển

Nếu sau khi bảo vệ nhà máy muốn đi tiếp, em đề xuất làm theo từng bước, không mở rộng một lúc nhiều hướng.

Bước trước mắt là cho sáu vai trò dùng thử song song với sổ đang có, trên đúng một dòng sản phẩm t-CA. Mỗi bộ phận cử một người ghi nhận chỗ còn vướng trên màn hình. An toàn thực phẩm đối chiếu một kỳ thẩm tra 14 ngày giữa hồ sơ giấy và hồ sơ trên phần mềm. Đồng thời điền các phiếu đo thời gian còn trống, để có căn cứ nói hệ thống đỡ việc ở khâu nào.

Bước tiếp theo là hoàn thiện điều kiện để cân nhắc dùng thật. Cần biên bản xác nhận phần mềm theo yêu cầu của nhà máy, bản hướng dẫn ngắn cho từng vai trò, và một máy chủ có sao lưu nếu rời khỏi máy cá nhân. PostgreSQL nên là cơ sở dữ liệu của bản đó, vì đây là môi trường đã được tính cho việc hai lệnh giữ chỗ cùng lúc.

Những việc nên để sau, khi bản web đã được nhà máy chấp nhận, gồm đọc đúng tệp do máy sắc ký tại Lab xuất ra, trao đổi mã lô với phần mềm kế toán hoặc điều hành sản xuất nếu nhà máy có các hệ thống ấy, và xem xét nhập liệu trên điện thoại cho kỹ thuật viên đứng tại xưởng. Biểu đồ theo dõi chất lượng có thể kéo dài theo nhiều mẻ, không chỉ một tệp. Trợ lý có thể gợi ý câu hỏi tra cứu tốt hơn, nhưng không được tự giải phóng lô và không được tự đóng phiếu khắc phục. Quyết định đó vẫn phải do người có trách nhiệm ký.

Với phạm vi đã làm, luận văn đạt mục tiêu xây dựng và kiểm tra một bản thử quản lý chất lượng số cho nhà máy tinh dầu. Bước dùng chính thức thuộc quyết định của Oxeyns, sau khi có nghiệm thu và xác nhận phù hợp với hồ sơ an toàn thực phẩm của công ty.
