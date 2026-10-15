# Giải thích sơ đồ PlantUML

Mỗi mục dưới đây đi kèm một file `.puml` cùng thư mục. Đoạn văn dùng làm chú thích hình trong Word.

## Hình 1.1 — Quy trình sản xuất t-CA

File: `hinh-1-1-quy-trinh-tca.puml`

Sơ đồ hoạt động mô tả dòng vật lý của tinh dầu quế thành t-Cinnamic Aldehyde, bám tài liệu nội bộ của nhà máy. Có hai cửa rẽ tương ứng hai điểm kiểm soát tới hạn. CCP1 đặt ngay sau khi lấy mẫu C14: chỉ khoảng 13,02 đến 14,39 dpm/gC mới được bảo quản và đưa vào chưng cất. CCP2 đặt sau biên bản vận hành: nhiệt độ đỉnh phải nằm trong 107 đến 110 °C và hàm lượng t-CA phải lớn hơn 99%. Nhánh không đạt kết thúc bằng cô lập lô hoặc cô lập mẻ, vì nhà máy không được phép đưa hàng lệch ngưỡng sang công đoạn sau. Phần phối trộn và đóng phuy vẫn được vẽ để đủ quy trình thật, nhưng prototype của luận văn tập trung từ phiếu nhập đến lô thành phẩm.

## Hình 1.2 — Hiện trạng ghi chép phân tán

File: `hinh-1-2-hien-trang.puml`

Năm khối là năm nơi đang giữ dữ liệu, chưa phải năm phân hệ phần mềm. Mũi tên liền chỉ hồ sơ mà an toàn thực phẩm phải đi thu khi thẩm tra 14 ngày. Mũi tên đứt chỉ sự phụ thuộc nghiệp vụ nhưng không có liên kết dữ liệu: kho xuất nguyên liệu cho sản xuất bằng thỏa thuận, Lab trả kết quả chậm so với thời điểm hàng đã nằm trong kho. Chú thích dưới sơ đồ nêu vấn đề trung tâm của chương 1: không có một cơ sở dữ liệu để truy một mã lô xuyên suốt.

## Hình 1.3 — Ca sử dụng tổng quát

File: `hinh-1-3-usecase.puml`

Sáu tác nhân trùng với sáu vai trò trong hệ thống. Ca sử dụng không chia theo số menu mà theo quyết định nghiệp vụ. Thủ kho dừng ở nhập, xuất, tồn. Lab được gửi lô chờ giải phóng và tham gia CAPA, nhưng không có ca “tự giải phóng”. Ca đó chỉ nối với ATTP. Quản lý nhà máy giữ ca duyệt lệnh và giữ chỗ. Mọi người đều đăng nhập; quản trị mới có ca quản lý tài khoản. Trợ lý tra cứu là ca đọc, vẽ chung cho các vai trò được phép hỏi, không phải một tác nhân riêng có quyền ghi.

## Hình 2.1 — Quy trình đề xuất

File: `hinh-2-1-to-be.puml`

Sơ đồ phân làn theo đúng người thực hiện trên phần mềm. Khác với Hình 1.1, cửa rẽ không chỉ là đạt hoặc không đạt của một chỉ số, mà là một trạng thái lô do đúng vai trò chuyển. Thủ kho tạo lô cách ly và dừng ở đó. Lab chỉ gửi chờ giải phóng khi CCP1 đạt; nếu không, hệ thống mở CAPA. ATTP là người duy nhất chốt giải phóng hoặc từ chối. Khi thành phẩm xong, sơ đồ cố ý dừng ở “chờ giải phóng” trước khi ATTP ký lần nữa. Nhánh mô phỏng thu hồi nằm cuối, sau khi đã có lô thành phẩm, vì thu hồi cần đồ thị nguyên liệu đã dùng.

## Hình 2.2 — Kiến trúc ba tầng

File: `hinh-2-2-kien-truc.puml`

Người dùng chỉ chạm trình duyệt. React không ghi cơ sở dữ liệu. Mọi luật CCP, chuyển trạng thái, giữ chỗ và đóng CAPA nằm trong dịch vụ phía FastAPI. JWT được kiểm tra trước khi vào dịch vụ. SQLAlchemy là một lối duy nhất tới cả SQLite lẫn PostgreSQL, nên không có hai bản nghiệp vụ. ReportLab tách riêng vì PDF và CSV là sản phẩm xuất, không phải bản ghi giao dịch. Hai hình trụ cơ sở dữ liệu song song để thấy môi trường phát triển và môi trường demo, không phải hai hệ thống khác nhau.

## Hình 2.3 — Sơ đồ thực thể

File: `hinh-2-3-erd.puml`

Hình chỉ giữ các thực thể luận văn cần để giải thích, không kê hết cột của bảng phụ như nhà cung cấp, kho, biên bản phối trộn hay nhật ký trợ lý. Tâm sơ đồ là `stock_batches`. Xung quanh là phiếu kho, kết quả Lab, lịch sử trạng thái, phê duyệt chất lượng, giữ chỗ và phiên thu hồi. `production_orders` nối với lô theo hai nghĩa: lô nguyên liệu bị sử dụng qua phiếu giữ chỗ, và lô thành phẩm được trỏ bởi `output_batch`. CAPA không vẽ dây khóa ngoại cứng tới một bảng, vì nguồn có thể là kết quả Lab, biên bản vận hành hoặc lô bị từ chối; liên kết nằm ở `source_type` và `source_id`.

## Hình 2.4 — Trạng thái chất lượng của lô

File: `hinh-2-4-trang-thai-lo.puml`

Các mũi tên đúng tập chuyển trạng thái trong `quality_release.py`. Lab đi từ cách ly sang lấy mẫu, đang kiểm, rồi chờ giải phóng chỉ khi CCP1 đã đạt. Từ đang kiểm, Lab còn có thể chuyển từ chối hoặc kiểm lại; kiểm lại quay về đang kiểm. ATTP chỉ có hai mũi tên từ chờ giải phóng: giải phóng hoặc từ chối. Không có mũi tên từ chờ giải phóng sang giải phóng nếu người bấm là Lab, và không có mũi tên tự động khi mẻ sản xuất kết thúc. Chú thích trên hình nhắc điều này vì thành phẩm sau CCP2 đạt cũng được đặt vào đúng trạng thái chờ giải phóng.

## Hình 2.5 — Vòng đời CAPA

File: `hinh-2-5-trang-thai-capa.puml`

Năm trạng thái xếp một chiều: mở, điều tra, chờ hành động, xác minh, đóng. Không có mũi tên nhảy cóc và không có mũi tên quay lại. Phiếu sinh ra từ sự kiện không đạt hoặc từ quyết định từ chối lô, không phải do người dùng tạo tùy ý cho cùng một nguồn đã có phiếu mở. Chú thích nêu điều kiện khóa ở bước đóng: thiếu nguyên nhân, hành động, hướng xử lý hoặc lời xác minh thì trạng thái không sang đóng.

## Hình 2.6 — Lệnh sản xuất và giữ chỗ

File: `hinh-2-6-trang-thai-lenh.puml`

Hai máy trạng thái được vẽ cạnh nhau vì chúng đổi cùng một giao dịch nhưng không phải một thực thể. Lệnh đi nháp, đã duyệt, đang chạy, xong hoặc hủy. Phiếu giữ chỗ đi đang giữ, đã dùng hoặc đã giải tỏa. Mũi tên nối giữa hai máy cho thấy duyệt lệnh sinh phiếu đang giữ, và bắt đầu mẻ chuyển phiếu đó sang đã dùng đồng thời với phiếu xuất kho. Hủy lúc đang chạy không xóa phiếu xuất cũ; xử lý hoàn tồn bằng phiếu đảo được nói trong lời văn chương 3, không làm thành một trạng thái xóa lịch sử.

## Hình 2.7 — Đăng nhập

File: `hinh-2-7-dang-nhap.puml`

Hình tách hai lần từ chối. Lần đầu ở đăng nhập: sai mật khẩu hoặc tài khoản bị khóa thì chưa có JWT. Lần sau ở từng API: đã có JWT nhưng vai trò không nằm trong danh sách của đường dẫn thì máy chủ trả 403. Nhánh này giải thích vì sao việc ẩn menu trên React không đủ để phân quyền. Thủ kho vẫn có thể bị chặn nếu gọi nhầm đường dẫn giải phóng lô.

## Hình 3.1 — Hold-Release

File: `hinh-3-1-hold-release.puml`

Tuần tự đi theo một lô nguyên liệu từ thủ kho đến ATTP. Bản ghi tạo ra ngay lúc nhập đã là cách ly, nên không có thông điệp “thủ kho chấm đạt”. Lab đi qua các trạng thái kiểm rồi rẽ theo C14. Nhánh đạt tạo `quality_approvals` với người gửi là Lab, người ký còn trống cho đến khi ATTP quyết định. Nhánh giải phóng có thêm thông điệp tải PDF. Nhánh từ chối và nhánh CCP không đạt đều trỏ tới mở CAPA, để thấy Hold-Release và CAPA nối với nhau bằng sự kiện, không phải bằng một màn hình thủ công.

## Hình 3.2 — CAPA

File: `hinh-3-2-capa.puml`

Thông điệp đầu tiên là hỏi xem nguồn này đã có phiếu mở chưa. Đó là bước chống trùng. Các thông điệp sau đi đúng một bước một. Người cập nhật điều tra là Lab hoặc kỹ thuật tùy nguồn. Thông điệp đóng chỉ xuất phát từ ATTP. Khối `alt` cuối là chỗ hệ thống trả lỗi 400 mà không ghi trạng thái đóng, khi hồ sơ còn thiếu.

## Hình 3.3 — FEFO và giữ chỗ

File: `hinh-3-3-fefo.puml`

QL nhà máy không tự gõ mã lô. Dịch vụ FEFO đọc các lô đã giải phóng, còn hạn, còn lượng khả dụng, rồi sắp theo hạn dùng. Khối `alt` là quy tắc nguyên tử: thiếu hàng thì rollback, không chèn một vài phiếu giữ rồi báo thiếu phần còn lại. PostgreSQL được ghi trên mũi tên khóa dòng vì chỉ môi trường đó mới chứng minh hai lệnh duyệt cùng lúc. Phần bắt đầu mẻ nằm sau, cho thấy giữ chỗ và xuất kho là hai thời điểm khác nhau.

## Hình 3.4 — Mô phỏng thu hồi

File: `hinh-3-4-recall.puml`

Vòng lặp đọc đồ thị xuôi nhiều tầng: lần dùng nguyên liệu, lệnh sản xuất, lô đầu ra. Tập đã thăm nằm trong tự gọi của dịch vụ để cắt vòng lặp. Cơ sở dữ liệu nghiệp vụ chỉ xuất hiện ở chiều đọc. Chiều ghi duy nhất là bảng `recall_simulations`, lưu lý do, người chạy, thời gian và kết quả. Ghi chú trên hình khóa ý “chỉ đọc” đối với tồn, trạng thái lô, giữ chỗ và CAPA. CSV là việc của màn hình sau khi đã có kết quả, không phải một giao dịch kho.

## Hình 3.5 — Nhập tệp sắc ký

File: `hinh-3-5-gc-import.puml`

Có hai cửa từ chối trước khi ghi. Cửa một: bất kỳ dòng nào sai mẫu thì cả tệp bị bỏ, không ghi những dòng đúng phía trên. Cửa hai: mã băm SHA-256 đã có trong `gc_imports` thì từ chối nộp trùng. Chỉ khi qua cả hai cửa, Lab mới nhận trung bình, độ lệch chuẩn và hai giới hạn kiểm soát. Sơ đồ không vẽ máy sắc ký vì luận văn nhận CSV, không nhận tín hiệu từ thiết bị.

## Hình 3.6 — Triển khai demo

File: `hinh-3-6-trien-khai.puml`

Hai nút máy là hai cách chạy, không phải hai sản phẩm. Máy phát triển dùng Vite, Uvicorn và tệp SQLite. Cụm Docker dùng cho buổi demo và cho PostgreSQL. pgAdmin chỉ để xem bảng, không nằm trên đường người dùng nghiệp vụ. Pytest và Playwright nằm ở nút kiểm thử: pytest nói chuyện với luật API trên SQLite trong bộ nhớ; Playwright cần giao diện đang mở. Hình không vẽ máy chủ đặt tại nhà máy vì đó chưa phải phạm vi đã cài.

## Hình 3.7 — Ca chạy thử t-CA

File: `hinh-3-7-ca-demo.puml`

Một đường thẳng từ nhập quế đến xuất CSV thu hồi, dùng khi bảo vệ hoặc khi viết biên bản chạy thử. Mỗi bước là một vai trò khác nhau, nên ca này cũng là kịch bản phân quyền: thủ kho không xuất hiện lại ở bước giải phóng, thành phẩm không bị bỏ qua trạng thái chờ. Sơ đồ không chứa nhánh lỗi; các nhánh đó đã có ở Hình 3.1, 3.2 và 3.3.

## Hình 3.8 — Thực thể nền

File: `hinh-3-8-erd-nen.puml`

Hình vẽ các bảng kho, sản xuất và Lab. `stock_batches` đứng giữa: thuộc vật tư và kho, có thể thuộc nhà cung cấp, có nhiều phiếu nhập xuất, nhiều lần dùng trong mẻ và nhiều kết quả Lab. Lệnh sản xuất nối ra lô thành phẩm bằng `output_batch_id`. Các mũi tên từ `users` chỉ người tạo phiếu, người tạo lệnh, người ghi vận hành và người ghi kết quả Lab. Nhật ký không có mũi tên ngược lại bảng nghiệp vụ vì cột `entity` và `entity_id` là chuỗi, không phải một khóa ngoại duy nhất.

## Hình 3.9 — Thực thể lớp chất lượng số

File: `hinh-3-9-erd-qms.puml`

Hình chỉ thêm những bảng luận văn gắn vào lô và người dùng. Lịch sử trạng thái và phê duyệt chất lượng bám `stock_batches`. Phiếu giữ chỗ bám cả lô và lệnh. CAPA có chú thích riêng: `source_type` với `source_id` thay cho một khóa ngoại, vì nguồn có thể là kết quả Lab, biên bản vận hành hoặc chính lô bị từ chối. Phiên thu hồi, lần nhập sắc ký và nhật ký trợ lý đều trỏ về người thực hiện, không trỏ sang một bảng làm thay đổi tồn.

## Hình 3.10 — Đường truy xuất

File: `hinh-3-10-duong-truy-xuat.puml`

Năm khối là năm chỗ dữ liệu mà thuật toán thu hồi đi qua. Mũi tên liền là đường đọc: lô nguyên liệu, dòng sử dụng, lệnh, phiếu xuất, lô thành phẩm, rồi có thể quay lại dòng sử dụng nếu bán thành phẩm đi vào mẻ sau. Mũi tên đứt từ lô gốc sang phiên mô phỏng là đường ghi duy nhất, và đường đó không sửa lô gốc.

## Hình 3.11 — Trạng thái lô trong cơ sở dữ liệu

File: `hinh-3-11-trang-thai-lo.puml`

Mỗi cạnh tương ứng một lần ghi `quality_status` và một dòng lịch sử. Nhãn trên cạnh ghi thêm bảng phụ khi bước đó tạo chữ ký: gửi duyệt thì có `quality_approvals`, giải phóng hoặc từ chối thì điền quyết định. Chú thích nhắc thành phẩm cũng dừng ở chờ giải phóng.

## Hình 3.12 — Trạng thái CAPA trong cơ sở dữ liệu

File: `hinh-3-12-trang-thai-capa.puml`

Năm giá trị là năm giá trị hợp lệ của cột `status`. Không có cạnh nhảy. Chú thích khóa điều kiện đóng và điều kiện chống hai phiếu mở cho cùng một nguồn.

## Hình 3.13 — Trạng thái lệnh và giữ chỗ

File: `hinh-3-13-trang-thai-lenh.puml`

Hai máy trạng thái là hai cột `status` trên hai bảng. Mũi tên nối giữa chúng đánh dấu hai thời điểm phải nằm trong một giao dịch: duyệt lệnh thì tạo phiếu đang giữ, bắt đầu mẻ thì chuyển phiếu đó sang đã dùng cùng với phiếu xuất.
