CHƯƠNG 2. PHƯƠNG PHÁP THỰC HIỆN

Chương này đi từ hiện trạng sang bản thiết kế. Mục 2.1 chốt quy trình đang làm và các nhu cầu số hóa. Mục 2.2 chốt quy trình đề xuất và sáu vai trò. Mục 2.3 liệt kê yêu cầu chức năng và phi chức năng. Mục 2.4 mô tả kiến trúc, API, cơ sở dữ liệu và các sơ đồ trạng thái mà chương 3 sẽ cài đúng theo đó.

2.1. Phân tích hiện trạng

2.1.1. Phân tích quy trình As-Is

Quy trình đang chạy bắt đầu khi tinh dầu quế về kho. Thủ kho đối chiếu chứng từ và cảm quan, viết BM-01/GMP01, ghi C14 nếu đã có số. Tồn được sửa lại trên Excel sau đó, thường không phải ngay tại thời điểm đặt phuy vào kho. Nếu Lab chưa trả kết quả, lô vẫn nằm trên kệ nhưng không có một trạng thái mà kỹ thuật và an toàn thực phẩm cùng nhìn thấy.

Kế hoạch sản xuất được quản lý nhà máy duyệt trên giấy hoặc qua trao đổi trực tiếp. Kỹ thuật tính lượng dầu cần dùng bằng tay, chọn phuy theo kinh nghiệm hoặc theo ngày nhập, rồi ghi BM-01/GMP03 trong suốt mẻ. Lab trả C14 và hàm lượng t-CA bằng tệp riêng. Khi một chỉ số không đạt, cô lập lô là một thỏa thuận kèm phiếu giấy. Không có một phiếu điện tử bắt buộc phải đi hết điều tra, hành động và xác minh, cũng không có khóa để cùng một sự cố không bị lập hai phiếu.

Đến ngày thẩm tra, an toàn thực phẩm thu phiếu kho, biên bản vận hành, kết quả Lab và phiếu xử lý. Truy xuất cho khách hàng đi cùng một lối gom hồ sơ. Hình 1.2 ở chương 1 là bản vẽ của quy trình này.

2.1.2. Xác định các vấn đề

Có hai lớp vấn đề, và luận văn không trộn hai lớp đó thành một đóng góp.

Lớp ghi chép gồm tồn cập nhật tay, phiếu xuất chưa dính mẻ, kết quả Lab nằm riêng, hồ sơ 14 ngày phải ghép, và không có nhật ký sửa. Nền thực tập đã đưa các việc này lên web: nhập theo lô, tồn, lệnh sản xuất, luật so ngưỡng CCP, bảng tổng quan, truy xuất hai chiều, PDF và CSV.

Lớp quyết định chất lượng còn trống sau nền đó. Lô có thể bị đánh dấu đạt từ khâu kho. Không có chữ ký giải phóng tách biệt. Phiếu khắc phục chưa có trạng thái và chưa chống trùng. Người xuất tự chọn lô. Truy xuất dừng ở xem cây, chưa ước lượng vùng thu hồi. Lab vẫn gõ từng form khi có nhiều dòng sắc ký. Tài khoản demo được gán sẵn, chưa có màn hồ sơ và ảnh vật tư cho vận hành hằng ngày.

2.1.3. Xác định nhu cầu số hóa

Nhu cầu được giới hạn theo sáu người và theo một sản phẩm t-CA.

Cần một cơ sở dữ liệu cho lô, mẻ, kết quả và quyết định. Cần luật trên máy chủ cho ngưỡng CCP, cho phép xuất, cho phép đóng phiếu sai lệch, cho phép giữ chỗ. Cần đúng người mới được bấm. Cần hồ sơ giải trình: lịch sử trạng thái, chứng nhận, nhật ký, hộ chiếu lô, kết quả mô phỏng. Cần chạy SQLite khi lập trình và PostgreSQL khi demo hoặc khi thử hai lệnh giữ cùng một tồn.

Nằm ngoài nhu cầu: kế toán, nhân sự, ứng dụng điện thoại, đọc số từ máy sắc ký, và mở hệ thống ra internet để vận hành thật.

2.2. Phân tích quy trình đề xuất

2.2.1. Xây dựng quy trình To-Be

Hình 2.1. Mã PlantUML: `sodo/hinh-2-1-to-be.puml`.

Sơ đồ phân làn theo vai trò. Thủ kho chỉ tạo lô cách ly. Lab rẽ theo CCP1: đạt thì gửi chờ giải phóng, không đạt thì hệ thống mở CAPA và dừng. ATTP rẽ lần nữa: giải phóng thì có chứng nhận, từ chối thì lại mở CAPA. Quản lý nhà máy duyệt lệnh sau khi lô đã được giải phóng; giữ chỗ FEFO xảy ra trong bước duyệt, không phải do thủ kho tự tick phuy. Kỹ thuật chạy mẻ. Lab nhập CCP2. Thành phẩm dừng ở chờ giải phóng cho đến khi ATTP ký tiếp. Hộ chiếu và mô phỏng thu hồi nằm cuối vì lúc đó đồ thị nguyên liệu đã có dữ liệu.

So với Hình 1.1, thứ tự vật lý của nhà máy không đổi. Thứ tự người được phép kết luận thì đổi. Cửa “đạt CCP” không còn đồng nghĩa với “được dùng”.

2.2.2. Xác định vai trò người dùng

Sáu vai trò khớp công việc tại nhà máy và khớp tài khoản demo.

Quản trị viên tạo tài khoản, khóa hoặc mở tài khoản, và có thể thực hiện các bước chất lượng khi cần xử lý ngoại lệ kỹ thuật. Thủ kho nhập, xuất, xem tồn và ảnh vật tư. Kỹ thuật tạo số liệu vận hành của mẻ. Lab nhập kết quả, chuyển trạng thái kiểm, gửi chờ duyệt, nhập tệp sắc ký, cập nhật phần điều tra của phiếu thuộc nguồn Lab. Quản lý nhà máy duyệt mẻ và theo dõi bảng tổng quan. An toàn thực phẩm giải phóng hoặc từ chối, xác minh và đóng CAPA, xem hồ sơ thẩm tra.

Không có trang đăng ký công khai. Muốn có tài khoản thì quản trị viên tạo.

2.2.3. Xây dựng ma trận phân quyền

Quyền kiểm tra tại API. Bảng dưới là các việc nhạy cảm, không phải danh sách mọi nút trên giao diện.

Bảng 2.1. Phân quyền các quyết định chính

| Việc | Thủ kho | Kỹ thuật | Lab | QL nhà máy | ATTP | Quản trị |
|------|---------|----------|-----|------------|------|----------|
| Nhập kho, xem tồn | Có | | | Có | | Có |
| Tự chấm CCP1 hoặc tự giải phóng | Không | Không | Không | Không | | |
| Ghi kết quả, gửi chờ giải phóng | | | Có | | | Có |
| Giải phóng hoặc từ chối lô | | | | | Có | Có |
| Duyệt lệnh, tạo giữ chỗ | | | | Có | | Có |
| Ghi vận hành mẻ | | Có | | | | Có |
| Cập nhật điều tra CAPA đúng nguồn | | Có | Có | | | Có |
| Xác minh và đóng CAPA | | | | | Có | Có |
| Chấp nhận lô kèm giải trình | | | | | Có | Có |
| Tạo hoặc khóa tài khoản | | | | | | Có |
| Đổi hồ sơ và mật khẩu của mình | Có | Có | Có | Có | Có | Có |
| Mô phỏng thu hồi | Xem theo quyền màn truy xuất; không ghi tồn | | | | | |

Trợ lý chỉ gọi hàm đọc. Hàm nào JWT hiện tại không gọi được thì câu trả lời cũng không có số liệu đó.

2.3. Phân tích yêu cầu

2.3.1. Yêu cầu chức năng

Nhóm nền, tái sử dụng từ thực tập, gồm: đăng nhập; danh mục nguyên liệu, bán thành phẩm, thành phẩm và nhà cung cấp; phiếu nhập theo lô; phiếu xuất gắn mẻ; tồn; lệnh sản xuất và biên bản vận hành; nhập kết quả Lab; cảnh báo lệch CCP; bảng tổng quan; nhật ký; truy xuất hai chiều; xuất PDF và CSV.

Nhóm Hold-Release: lô nhập ở cách ly và CCP1 chờ; Lab chỉ gửi chờ giải phóng khi CCP1 đạt; ATTP quyết định giải phóng hoặc từ chối, có lý do và xác nhận; thành phẩm CCP2 đạt không tự giải phóng; chặn xuất và chặn bắt đầu mẻ nếu lô chưa giải phóng; lịch sử trạng thái; chứng nhận PDF; màn hình theo cột trạng thái và lỗi tiếng Việt.

Nhóm CAPA: một phiếu cho một nguồn đang mở; năm trạng thái không nhảy bước; đủ nguyên nhân, hành động, hạn, hướng xử lý; cấm đóng khi thiếu xác minh; đánh dấu quá hạn.

Nhóm FEFO và giữ chỗ: ngày sản xuất, hạn dùng, lượng khả dụng; gợi ý nhiều lô; duyệt lệnh thì giữ nguyên tử hoặc không giữ gì; bắt đầu mẻ thì chuyển đã dùng và xuất kho; hủy thì giải tỏa hoặc phiếu đảo.

Nhóm truy xuất và thu hồi: hộ chiếu lô; QR mở đúng mã; duyệt nhiều tầng phía sau; CSV; không sửa dữ liệu nghiệp vụ.

Nhóm sắc ký: nhận cả tệp hoặc bỏ cả tệp; chống trùng bằng SHA-256; tính trung bình, độ lệch chuẩn, giới hạn kiểm soát, điểm ngoài kiểm soát.

Nhóm trợ lý: tiếng Việt; chỉ đọc; theo quyền; không bịa số; tắt được khi không có dịch vụ mô hình ngôn ngữ.

Nhóm tài khoản: hồ sơ, đổi mật khẩu có xác nhận mật khẩu cũ, ảnh đại diện, quản lý người dùng cho quản trị, ảnh vật tư trên màn kho.

2.3.2. Yêu cầu phi chức năng

Giao diện và báo cáo dùng tiếng Việt. Mật khẩu không lưu dạng đọc được. Nhật ký chỉ thêm. Đổi trạng thái lô, giữ chỗ và nhập tệp sắc ký phải toàn vẹn theo giao dịch: hoặc xong hết, hoặc không để dữ liệu dở.

Cùng mô hình dữ liệu chạy trên SQLite và PostgreSQL 16. Mỗi module có cả API lẫn màn hình, dùng chung thành phần giao diện với phần nền. Lỗi hiện bằng câu tiếng Việt, có trạng thái đang tải và trạng thái rỗng. Quyền nằm ở máy chủ. Kiểm thử tự động đi kèm từng luật. Không lấy thời gian chạy pytest để kết luận số phút tiết kiệm tại xưởng. Khóa đồng thời chỉ được kể là đã thử khi lệnh đó chạy trên PostgreSQL.

Bản bảo vệ chạy trên máy cục bộ hoặc Docker. Sao lưu vận hành, tên miền và máy chủ đặt trong nhà máy không thuộc bản cài đặt này.

2.4. Thiết kế hệ thống

2.4.1. Kiến trúc tổng thể

Hình 2.2. Mã PlantUML: `sodo/hinh-2-2-kien-truc.puml`.

Ba tầng: trình duyệt, API, cơ sở dữ liệu. React gửi JSON kèm JWT. FastAPI kiểm tra quyền rồi gọi dịch vụ. Dịch vụ giữ luật Hold-Release, CAPA, FEFO, thu hồi và nhập sắc ký. SQLAlchemy và Alembic là một đường tới SQLite hoặc PostgreSQL. ReportLab chỉ tham gia khi người dùng tải PDF. Cách tách này giúp chương 3 cài thêm module mà không viết lại màn kho.

2.4.2. Kiến trúc giao diện

Ứng dụng một trang. Khung chung có thanh bên theo vai trò và vùng nội dung. Các đường dẫn đã có gồm bảng tổng quan, tồn kho, nhập, xuất, sản xuất, kiểm nghiệm, chất lượng, CAPA, truy xuất, yêu cầu mua hàng, nhật ký, giám sát HACCP, báo cáo, hồ sơ và quản lý người dùng.

Màn Hold-Release và CAPA dùng cùng kiểu bảng, nhãn trạng thái và hộp thông báo với màn kho, để không thành một giao diện thứ hai. Mỗi thao tác bất đồng bộ có trạng thái đang tải, dữ liệu trống và lỗi.

2.4.3. Kiến trúc máy chủ

Mã máy chủ chia mô hình, lược đồ kiểm tra, bộ định tuyến và dịch vụ. Bộ định tuyến nhận yêu cầu. Dịch vụ quyết định có được chuyển trạng thái hay không. Các tiền tố đã gắn trên ứng dụng gồm xác thực, người dùng, vật tư, kho, nhà cung cấp, bảng tổng quan, sản xuất, Lab, báo cáo, chất lượng và trợ lý. Khi chạy demo, hệ thống tạo sẵn tài khoản sáu vai trò và các mã vật tư phục vụ ca t-CA.

2.4.4. REST API

API đặt dưới tiền tố phiên bản `/api/v1`. Dữ liệu nghiệp vụ đi bằng JSON. PDF và CSV trả về dạng tệp. Mã lỗi tách tình huống: chưa đăng nhập, không đủ quyền, sai bước trạng thái, không đủ tồn, thiếu dữ liệu để đóng CAPA. Câu lỗi đưa ra giao diện là tiếng Việt.

Một số tình huống cố định của luận văn: duyệt lệnh thiếu hàng trả lỗi và không giữ một phần; chuyển trạng thái lô không có trong bảng cho phép thì bị từ chối; Lab gọi bước của ATTP thì bị từ chối dù đoán đúng địa chỉ.

2.4.5. Cơ sở dữ liệu

Bảng nền gồm người dùng, vật tư, nhà cung cấp, kho, lô, phiếu nhập xuất, lệnh sản xuất, dòng sử dụng nguyên liệu, biên bản vận hành, kết quả Lab, yêu cầu mua hàng, biên bản phối trộn, nhật ký và phiếu khắc phục.

Phần luận văn thêm hoặc mở rộng: trạng thái chất lượng, ngày sản xuất và hạn dùng trên lô; lịch sử trạng thái; phê duyệt chất lượng; phiếu giữ chỗ; phiên mô phỏng thu hồi; lần nhập tệp sắc ký; nhật ký câu hỏi trợ lý; ảnh đại diện; ảnh vật tư.

Bảng 2.2. Quy tắc mã

| Đối tượng | Dạng | Ví dụ |
|-----------|------|--------|
| Lô nguyên liệu | NVL-ngày-số | NVL-20260824-001 |
| Phiếu nhập | PN-ngày-số | PN-20260824-001 |
| Mẻ sản xuất | SX-ngày-số | SX-20260824-001 |
| Lô thành phẩm | TP-ngày-số | TP-20260824-001 |

Mã đọc được trên phiếu in và đưa vào đường dẫn của mã QR.

2.4.6. Sơ đồ thực thể và sơ đồ trạng thái

Hình 2.3. Mã PlantUML: `sodo/hinh-2-3-erd.puml`.

Tâm là lô hàng. Lô thuộc vật tư, có phiếu nhập xuất, kết quả Lab, lịch sử trạng thái, phê duyệt, giữ chỗ và phiên thu hồi. Lệnh sản xuất có nhiều dòng giữ chỗ và nhiều dòng vận hành, đồng thời trỏ tới một lô đầu ra. CAPA nối nguồn bằng loại nguồn và mã nguồn, vì nguồn không chỉ là một bảng. Sơ đồ cố ý bỏ bớt bảng phụ để còn đọc được trên một trang Word. Bản đủ cột dùng khi vẽ phụ lục từ chính file mô hình SQLAlchemy, để hình không lệch bảng đang chạy.

Hình 2.4. Mã PlantUML: `sodo/hinh-2-4-trang-thai-lo.puml`.

Máy trạng thái này là hợp đồng giữa chương 2 và chương 3. Các cạnh đúng tập cho phép trong dịch vụ chất lượng. Lab đi cách ly, lấy mẫu, đang kiểm. Sang chờ giải phóng chỉ khi CCP1 đạt. Từ đang kiểm có thể sang từ chối hoặc kiểm lại; kiểm lại quay về đang kiểm. ATTP chỉ rời trạng thái chờ giải phóng bằng giải phóng hoặc từ chối. Không có cạnh tự động từ “mẻ đã xong” sang “đã giải phóng”.

Hình 2.5. Mã PlantUML: `sodo/hinh-2-5-trang-thai-capa.puml`.

CAPA đi một chiều năm bậc. Không vẽ cạnh nhảy vì mã không cho nhảy. Không vẽ cạnh quay lui. Điều kiện đóng ghi trên chú thích của hình: thiếu nguyên nhân, hành động, hướng xử lý hoặc xác minh thì không sang đóng.

Hình 2.6. Mã PlantUML: `sodo/hinh-2-6-trang-thai-lenh.puml`.

Lệnh và phiếu giữ chỗ là hai máy. Duyệt lệnh, nếu đủ hàng, vừa đặt lệnh sang đã duyệt vừa tạo phiếu đang giữ. Bắt đầu mẻ đặt lệnh sang đang chạy, phiếu giữ sang đã dùng, và sinh phiếu xuất. Hủy từ nháp hoặc từ đã duyệt thì chưa đụng hàng hoặc chỉ giải tỏa. Hủy khi đang chạy thì hoàn tồn bằng phiếu đảo, nói rõ ở chương 3.

2.4.7. JWT và RBAC

Hình 2.7. Mã PlantUML: `sodo/hinh-2-7-dang-nhap.puml`.

Tuần tự có hai lần có thể bị từ chối. Lần đăng nhập: sai mật khẩu hoặc tài khoản khóa thì không phát JWT. Lần gọi API: có JWT nhưng vai trò không được phép thì 403. Hình này là căn cứ để chương 3 không coi việc ẩn menu là đủ an toàn.

Đổi mật khẩu luôn đòi mật khẩu hiện tại. Quản trị viên không tự đăng ký hộ bằng một trang công khai; quản trị tạo mới trên màn người dùng.

2.4.8. Nhật ký thao tác

Bảng nhật ký lưu người dùng, hành động, thực thể, mã thực thể, chi tiết và thời điểm. Đổi trạng thái lô, duyệt hoặc từ chối, tạo và đóng CAPA, giữ chỗ, hủy mẻ, nhập tệp sắc ký đều ghi. Giao diện chỉ xem và lọc, không sửa và không xóa. Nhật ký phục vụ giải trình. Nó không thay biên bản giấy nếu nhà máy vẫn bắt buộc lưu bản in trong kỳ chứng nhận.

Thiết kế ở chương này là chuẩn để đối chiếu khi cài đặt. Chương 3 không thêm trạng thái mới ngoài các hình 2.4, 2.5 và 2.6.
