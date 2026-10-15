CHƯƠNG 3. CÀI ĐẶT THỰC NGHIỆM

Chương này mô tả bản đã chạy được: nền kho–sản xuất–Lab, bảy module, và cách kiểm thử. Các sơ đồ tuần tự bám đúng luật đã khóa ở chương 2. Kết quả được kể như prototype, kèm những gì kiểm thử tự động chứng minh được và những gì còn cần người dùng tại nhà máy đo lại.

3.1. Cài đặt hệ thống nền

Nền là phần thực tập được giữ và nối với module mới. Người dùng đăng nhập bằng tài khoản được cấp. Mật khẩu kiểm tra qua bcrypt. Phiên là JWT. Menu sau đăng nhập phụ thuộc vai trò. Tài khoản mẫu cho demo gồm quản trị, thủ kho, kỹ thuật, Lab, an toàn thực phẩm và quản lý nhà máy, chỉ dùng trên máy cục bộ.

Kho có danh mục vật tư, phiếu nhập theo lô, phiếu xuất, tồn và yêu cầu mua hàng khi tồn xuống dưới mức tối thiểu. Mỗi lô có mã. Ở bản luận văn, thao tác nhập không còn gán chất lượng đạt. Bản ghi tạo ra với CCP1 chờ và trạng thái cách ly.

Sản xuất có lệnh theo các trạng thái nháp, đã duyệt, đang chạy, hoàn thành và hủy. Kỹ thuật ghi nhiệt độ, áp suất, nhiệt độ đỉnh. Có nhánh ghi nhận bán thành phẩm khi phải chưng cất lại. Dòng nguyên liệu của lệnh gắn với lô đã được giữ chỗ.

Lab lưu C14, hàm lượng t-CA và dữ liệu sắc ký. Luật CCP1 và CCP2 chạy trên máy chủ. Kết quả không đạt vừa cảnh báo vừa, ở lớp luận văn, mở CAPA.

Bảng tổng quan gom tồn, mẻ và cảnh báo, trong đó có phiếu CAPA quá hạn và lô đang chờ giải phóng. Nhật ký lọc được theo thao tác. Báo cáo xuất PDF và CSV. Truy xuất hai chiều theo mã lô là cửa vào hộ chiếu và mô phỏng thu hồi.

Hình 3.6. Sơ đồ triển khai môi trường làm việc và môi trường demo.

Sơ đồ triển khai vẽ hai cách chạy cùng một sản phẩm. Cách phát triển là Vite ở cổng giao diện, Uvicorn ở cổng API và tệp SQLite. Cách demo là Docker Compose với PostgreSQL 16. pgAdmin chỉ để xem bảng khi chuẩn bị bảo vệ, không phải màn hình của thủ kho. Pytest nằm cạnh API vì nó kiểm luật, không kiểm bố cục nút. Playwright cần cả giao diện đang mở. Hình không có máy chủ đặt tại xưởng: bản đã cài chưa phải hệ thống vận hành của công ty.

3.2. Cài đặt M1 – Hold-Release

Màn chất lượng xếp lô theo cột trạng thái, có bộ lọc và lịch sử. Người dùng thấy lô đang cách ly, đang kiểm, đang chờ, đã giải phóng hoặc bị từ chối.

Hình 3.1. Sơ đồ tuần tự giải phóng và từ chối lô.

Tuần tự bắt đầu bằng thủ kho nhập tinh dầu quế. API kho tạo lô cách ly. Không có thông điệp “thủ kho chấm đạt”. Lab chuyển lấy mẫu rồi đang kiểm, ghi lịch sử từng bước, rồi nhập C14. Nếu C14 ngoài khoảng 13,02 đến 14,39, nhánh không đạt có thể đưa lô sang từ chối và mở CAPA. Nếu đạt, Lab gửi chờ giải phóng; bảng phê duyệt ghi người gửi là Lab, phần người ký còn trống. ATTP gửi quyết định kèm lý do và xác nhận. Giải phóng thì tải được chứng nhận PDF. Từ chối thì mở CAPA. Thành phẩm sau CCP2 đạt không đi trên hình này từ phía kỹ thuật sang trạng thái đã giải phóng; lệnh hoàn thành chỉ đặt lô thành phẩm vào chờ giải phóng, rồi ATTP đi nốt bước ký như với nguyên liệu.

Chứng nhận PDF gồm mã lô, kết quả CCP, người Lab đã gửi và người đã quyết định. Xuất kho và bắt đầu sản xuất kiểm tra lại bốn việc: đã giải phóng, còn hạn, CCP tương ứng đạt, còn lượng khả dụng. Thiếu một việc thì API từ chối dù người dùng đã mở được màn hình xuất.

3.3. Cài đặt M2 – CAPA/NCR

Phiếu mở khi Lab trả CCP không đạt, khi biên bản vận hành không đạt CCP2, hoặc khi lô bị từ chối. Nếu nguồn đó đã có phiếu chưa đóng, hệ thống trả lại phiếu cũ.

Hình 3.2. Sơ đồ tuần tự xử lý phiếu khắc phục.

Thông điệp đầu là bước chống trùng. Sau đó phiếu đi từng bậc: điều tra, hành động, xác minh. Lab hoặc kỹ thuật cập nhật phần thuộc nguồn của mình. Chỉ ATTP gửi thông điệp đóng. Khối rẽ cuối bắt trường hợp thiếu nguyên nhân gốc, hành động, hướng xử lý hoặc lời xác minh: máy chủ trả lỗi, trạng thái không thành đóng. Hướng xử lý chấp nhận kèm giải trình còn bị chặn thêm nếu người bấm không phải ATTP hoặc quản trị, hoặc nếu không có lý do.

Màn CAPA lọc theo trạng thái. Phiếu quá hạn xử lý được tô trên danh sách và được kéo lên bảng tổng quan. Mỗi dòng nối về kết quả Lab, mẻ hoặc lô nguồn để người thẩm tra không phải tìm mã bằng tay.

3.4. Cài đặt M3 – FEFO và giữ chỗ

Lô có ngày sản xuất và hạn dùng. Màn tồn có ba số: đang có, đang giữ, khả dụng. Số thứ ba mới được dùng khi duyệt lệnh.

Hình 3.3. Sơ đồ tuần tự duyệt lệnh và giữ chỗ nguyên liệu.

QL nhà máy duyệt lệnh với một số lượng cần. Dịch vụ chỉ xét lô đúng vật tư, đã giải phóng, CCP1 đạt, chưa hết hạn và còn khả dụng, rồi sắp hạn dùng tăng dần. Nếu tổng không đủ, giao dịch rollback và người dùng thấy lỗi không đủ tồn khả dụng; không có dòng giữ chỗ nào được giữ lại. Nếu đủ, các phiếu đang giữ và trạng thái đã duyệt của lệnh được ghi cùng lúc. Trên PostgreSQL, các dòng lô được khóa trong lúc so số, để hai lệnh không cùng nhận một lượng. Kiểm thử trên SQLite xác nhận luật thiếu hàng và luật hoàn tồn theo thứ tự từng ca; kết luận về hai người bấm cùng một lúc chỉ đứng khi ca đó chạy trên PostgreSQL.

Bắt đầu mẻ chuyển phiếu giữ sang đã dùng và sinh phiếu xuất, lệnh sang đang chạy. Hủy khi mới duyệt thì giải tỏa phiếu giữ. Hủy khi đã xuất thì tạo phiếu đảo chiều; lịch sử xuất không bị xóa, nên truy xuất vẫn thấy mẻ đã từng dùng lô đó.

Gợi ý FEFO cũng hiện trên màn xuất và màn sản xuất, nhiều dòng nếu một lô không đủ số lượng. Người dùng thấy mã lô và số lượng từng dòng, không chỉ thấy một lô “được chọn hộ” mà không giải thích.

3.5. Cài đặt M4 – QR và mô phỏng thu hồi

Hộ chiếu lô nằm ở màn truy xuất. Trang gom mã lô, vật tư, nhà cung cấp, mốc thời gian, hạn dùng, trạng thái chất lượng, kết quả CCP, các lệnh liên quan và liên kết chứng nhận nếu có. Mã QR là đường dẫn tới đúng mã lô. Mở liên kết chỉ là xem.

Hình 3.4. Sơ đồ tuần tự mô phỏng thu hồi lô.

Người dùng nhập lý do rồi chạy. Dịch vụ đọc lô gốc, lặp theo tầng: lần sử dụng, lệnh, lô đầu ra. Nút đã thăm bị bỏ qua để không kẹt khi dữ liệu quay vòng. Chiều ghi duy nhất trong hình là bảng phiên mô phỏng: lý do, người chạy, thời gian chạy và kết quả dạng JSON. Tồn, trạng thái lô, phiếu giữ và CAPA không có mũi tên cập nhật. CSV mã hóa UTF-8 có BOM để Excel mở được tiếng Việt, và việc xuất tệp xảy ra sau khi đã có kết quả trên màn hình.

Nếu trợ lý được hỏi vùng ảnh hưởng, phần xem trước cũng chỉ đọc và không tạo thêm một dòng trong bảng phiên mô phỏng. Muốn lưu một lần diễn tập thì người dùng chạy trên màn truy xuất.

3.6. Cài đặt M5 – Nhập GC và SPC

Lab tải CSV đúng mẫu luận văn. Máy chủ không ghi dần từng dòng ngay khi đọc.

Hình 3.5. Sơ đồ tuần tự nhập tệp kết quả sắc ký.

Cửa thứ nhất: một dòng sai thì cả tệp trả lỗi, các dòng đúng phía trên không được lưu. Cửa thứ hai: SHA-256 của nội dung đã có trong bảng lần nhập thì từ chối, tránh bấm nộp lại làm đôi kết quả. Qua cả hai cửa, hệ thống ghi kết quả Lab và một dòng lần nhập, rồi trả số dòng, trung bình, độ lệch chuẩn, giới hạn trên và giới hạn dưới. Điểm nằm ngoài khoảng trung bình cộng hoặc trừ ba lần độ lệch chuẩn được đánh dấu ngoài kiểm soát.

Các điểm SPC không tự đổi trạng thái lô. Đạt hay không đạt vẫn là ngưỡng CCP, rồi đi Hold-Release và CAPA như kết quả nhập tay. Sơ đồ không có máy sắc ký. Định dạng tệp của thiết bị thật tại Lab, nếu khác mẫu CSV này, là việc nối sau, ghi ở phần kết luận.

3.7. Cài đặt M6 – Trợ lý tra cứu

Ô hội thoại dùng tiếng Việt. Câu hỏi điển hình là tồn, trạng thái một mã lô, phiếu CAPA, đường truy xuất và hạn dùng. Trợ lý gọi API đọc đã có, mang JWT của người đang đăng nhập. Vai trò không xem được một nhóm dữ liệu thì câu trả lời không chứa nhóm đó.

Không có hàm ghi trong hội thoại. Không có câu nào để giải phóng lô, từ chối lô, giữ chỗ hay đóng CAPA. Khi API không trả dữ liệu, câu trả lời là không tìm thấy, không suy ra một con số. Công tắc cấu hình tắt hẳn trợ lý khi buổi demo không nối dịch vụ mô hình; các màn chất lượng vẫn chạy. Nhật ký câu hỏi chỉ ghi việc đã hỏi và công cụ đã gọi, không phải một nghiệp vụ kho.

3.8. Cài đặt M7 – Hồ sơ, tài khoản và ảnh vật tư

Mỗi người mở hồ sơ từ tên đăng nhập trên khung màn hình. Tại đó sửa họ tên, đổi mật khẩu và ảnh đại diện. Đổi mật khẩu luôn hỏi mật khẩu đang dùng. Trang đăng nhập không có biểu mẫu tự đăng ký.

Quản trị viên có danh sách tài khoản để tạo người dùng, gán một trong sáu vai trò, khóa hoặc mở. Vai trò khác gọi các đường dẫn này thì bị từ chối.

Vật tư có ảnh. Thêm, đổi hoặc xóa trên kho, hiện thu nhỏ ở tồn, nhập và xuất, để phân biệt mã khi danh sách dài. Máy chủ giới hạn loại tệp và dung lượng.

3.9. Kiểm thử và đánh giá

Các ca pytest chính bám luật đã vẽ:

Chuyển trạng thái đúng vai trò và sai vai trò. Thủ kho không giải phóng được lô cách ly. Thành phẩm không tự sang đã giải phóng. Một nguồn sai lệch chỉ một CAPA đang mở. Đóng CAPA khi thiếu xác minh thì lỗi. FEFO lấy hạn sớm nhất. Duyệt lệnh thiếu tồn thì không có phiếu giữ dở. Hủy mẻ thì lượng khả dụng trở lại. Thu hồi nhiều tầng không sửa tồn. Nhập mười dòng sắc ký một lần, nộp lại cùng nội dung thì bị chặn. Trợ lý không nhận một câu trả lời không có dữ liệu nguồn. Người không phải quản trị không tạo được tài khoản theo lối đăng ký công khai.

Lần chạy hồ sơ SQLite ghi trong tài liệu chỉ số ngày 18/07/2026 có 46 ca đạt. Bản dựng giao diện sản xuất đã qua được bước biên dịch. Playwright được soạn để đi từ đăng nhập tới các màn chính; một lần chạy đầu-cuối còn phụ thuộc giao diện và cơ sở dữ liệu đang mở đúng cổng.

Hình 3.7. Sơ đồ ca chạy thử sản xuất t-CA.

Ca chạy thử một đường là kịch bản bảo vệ và cũng là kịch bản viết biên bản: nhập quế, cách ly, Lab gửi, ATTP giải phóng, duyệt lệnh, giữ chỗ, vận hành, CCP2, thành phẩm chờ, ATTP giải phóng lần nữa, mở QR, chạy mô phỏng, tải CSV. Ca này chưa chứa các nhánh cố ý làm sai; các nhánh đó nằm ở hình 3.1 đến 3.3.

Bảng 3.1. Cách đọc kết quả kiểm thử

| Việc đã làm | Được hiểu là | Chưa được hiểu là |
|-------------|----------------|-------------------|
| 46 ca pytest trên SQLite | Luật trong mã chạy đúng với dữ liệu kiểm thử | Nghiệm thu có chữ ký tại nhà máy |
| Ca demo Hình 3.7 | Luồng chính đi hết trên prototype | Đo được số phút rút so với Excel |
| Thiết kế khóa dòng PostgreSQL | Đúng chỗ cần chứng minh đồng thời | Đã có biên bản mọi lần chạy song song nếu lần đó chưa bật PostgreSQL |
| Playwright | Kịch bản giao diện đã được chuẩn bị | Mọi lần chạy đều xanh nếu môi trường chưa mở |

Các phiếu bấm giờ cho Hold-Release, CAPA, FEFO, thu hồi và nhập mười dòng GC vẫn để trống cho đến khi có người vận hành làm trên đồng hồ. Vì vậy chương này khẳng định tính đúng của quy tắc và khả năng đi hết một ca t-CA. Chương này không khẳng định một tỷ lệ phần trăm thời gian tiết kiệm.

Hạn chế thấy lúc cài đặt: prototype chưa thay hồ sơ giấy của kỳ chứng nhận; CSV sắc ký chưa phải giao thức máy đo; một số chỉ số thời gian chưa có người ghi; và môi trường PostgreSQL của buổi bảo vệ cần được bật đúng nếu hội đồng hỏi về hai lệnh giữ chỗ cùng lúc.

3.10. Thiết kế cơ sở dữ liệu

Các module đã trình bày ở trên dùng chung một cơ sở dữ liệu. Khi lập trình và khi kiểm thử tự động, hệ thống chạy trên SQLite. Khi demo và khi cần khóa dữ liệu để hai lệnh không giữ cùng một lượng hàng, hệ thống chạy trên PostgreSQL 16. Cấu trúc bảng là một. Không thiết kế hai bộ bảng cho hai môi trường.

Mã lô, mã phiếu và mã mẻ được đặt để đọc được trên phiếu in và trên mã QR.

Bảng 3.2. Quy tắc đặt mã

| Đối tượng | Cách đặt | Ví dụ |
|-----------|----------|--------|
| Lô nguyên liệu | NVL, ngày nhập, số thứ tự | NVL-20260824-001 |
| Phiếu nhập | PN, ngày, số thứ tự | PN-20260824-001 |
| Mẻ sản xuất | SX, ngày, số thứ tự | SX-20260824-001 |
| Lô thành phẩm | TP, ngày hoàn thành, số thứ tự | TP-20260824-001 |

3.10.1. Các bảng kho, sản xuất và phòng thí nghiệm

Hình 3.8. Sơ đồ thực thể các bảng nền.

Sơ đồ lấy lô hàng làm trung tâm. Mỗi lô thuộc một vật tư và một kho, có thể gắn với một nhà cung cấp. Số lượng ghi trên lô là lượng đang có trong kho, chưa trừ phần đã hứa cho lệnh sản xuất.

Phiếu kho chỉ có hai chiều: nhập làm tăng lượng, xuất làm giảm lượng. Phiếu xuất được gắn với mẻ sản xuất tương ứng. Nếu mẻ đã xuất nguyên liệu rồi bị hủy, hệ thống lập thêm một phiếu nhập để hoàn hàng. Phiếu xuất cũ vẫn được giữ, để sau này vẫn thấy mẻ đó đã từng dùng lô nào.

Lệnh sản xuất lưu số lượng dự kiến, số lượng thực tế, trạng thái mẻ, loại mẻ thường hoặc mẻ chưng cất lại, người tạo và người duyệt. Khi mẻ hoàn thành, lệnh trỏ tới lô thành phẩm vừa tạo. Ngược lại, lô thành phẩm cũng ghi mình được sinh ra từ mẻ nào. Bảng sử dụng nguyên liệu ghi từng lô đã đưa vào lệnh, gồm số lượng và số phiếu xuất.

Biên bản vận hành lưu nhiệt độ, áp suất, nhiệt độ đỉnh, hàm lượng t-CA và kết quả điểm kiểm soát thứ hai. Kết quả phòng thí nghiệm lưu chỉ số C14, hàm lượng t-CA, dữ liệu sắc ký và kết luận đạt hoặc không đạt. Một kết quả có thể gắn với lô, với mẻ, hoặc với cả hai. Biên bản phối trộn gắn với lệnh. Yêu cầu mua hàng được tạo khi tồn một vật tư xuống dưới mức tối thiểu đã khai báo.

Tài khoản người dùng gồm tên đăng nhập không trùng, mật khẩu đã băm, họ tên, vai trò, tình trạng còn được dùng và ảnh đại diện. Vật tư có ảnh minh họa và cờ còn sử dụng. Nhật ký thao tác ghi người thực hiện, việc đã làm, bảng bị tác động và thời điểm. Nhật ký chỉ được thêm, không sửa và không xóa trên giao diện.

3.10.2. Các bảng của lớp quản lý chất lượng số

Hình 3.9. Sơ đồ thực thể các bảng quản lý chất lượng số.

Các bảng này gắn vào lô hàng và tài khoản đã có. Hệ thống không tách một cơ sở dữ liệu riêng cho phần chất lượng.

Trên mỗi lô, ngoài kết quả điểm kiểm soát thứ nhất, còn có trạng thái chất lượng, ngày sản xuất và hạn dùng. Lô vừa nhập luôn ở trạng thái cách ly. Kết quả đo và quyết định được phép sử dụng được lưu riêng, vì một lô có thể đã đạt chỉ số nhưng chưa được an toàn thực phẩm cho đi tiếp.

Mỗi lần đổi trạng thái chất lượng được ghi thành một dòng lịch sử, gồm trạng thái trước, trạng thái sau, lý do, người thực hiện và thời điểm. Dòng lịch sử đã ghi thì không bị sửa.

Bảng phê duyệt chất lượng lưu đủ hai chữ ký. Khi phòng thí nghiệm gửi lô chờ giải phóng, hệ thống ghi người gửi và thời điểm gửi. Khi an toàn thực phẩm quyết định, hệ thống ghi người ký, quyết định giải phóng hoặc từ chối, và thời điểm ký. Chứng nhận in ra đọc từ bảng này cùng kết quả kiểm trên lô.

Bảng giữ chỗ nối một lệnh sản xuất với một lô và một số lượng. Phiếu giữ chỗ có ba tình trạng: đang giữ, đã dùng vào mẻ, hoặc đã giải tỏa. Lượng còn có thể hứa cho lệnh mới không được lưu thành một số riêng. Số đó được tính bằng lượng đang có trừ tổng các phiếu đang giữ. Cách tính này tránh việc số trên màn hình lệch với các phiếu đã lập.

Phiếu khắc phục không buộc phải trỏ cố định vào một bảng. Nguồn sai lệch có thể là kết quả thí nghiệm, biên bản vận hành, hoặc chính lô bị từ chối, nên phiếu lưu loại nguồn và mã nguồn. Cùng một nguồn chỉ có một phiếu chưa đóng. Phiếu còn lưu nguyên nhân, việc đã làm, hạn xử lý, hướng xử lý lô, người xác minh và người đóng.

Phiên mô phỏng thu hồi lưu lô xuất phát, lý do, người chạy, thời gian chạy và kết quả. Bảng này không làm thay đổi tồn hay trạng thái lô. Bảng lần nhập sắc ký lưu tên tệp, mã kiểm tra nội dung và số dòng, để cùng một tệp không bị ghi hai lần. Bảng câu hỏi trợ lý lưu nội dung câu hỏi và việc tra cứu đã gọi, theo đúng tài khoản đang đăng nhập.

3.10.3. Đường nối từ nguyên liệu đến thành phẩm

Hình 3.10. Sơ đồ đường dữ liệu truy xuất và mô phỏng thu hồi.

Từ một lô nguyên liệu, hệ thống tìm các lần lô đó được dùng trong sản xuất, rồi tìm lệnh tương ứng, phiếu xuất và lô thành phẩm của lệnh. Nếu thành phẩm lại được đưa vào một mẻ sau, việc dò tiếp tục thêm một tầng. Chiều ngược bắt đầu từ lô thành phẩm, xem mẻ đã tạo ra lô đó, rồi liệt kê các lô nguyên liệu của mẻ. Mô phỏng thu hồi đi trên đúng đường này nhưng chỉ để đọc. Việc duy nhất được ghi thêm là một dòng lưu kết quả của phiên mô phỏng.

