CHƯƠNG 1. TỔNG QUAN TÀI LIỆU

Chương này đặt bài toán của luận văn trong đúng nhà máy và đúng dòng sản phẩm. Phần đầu giới thiệu Oxeyns Long An, t-Cinnamic Aldehyde và bốn khâu kho, sản xuất, Lab, an toàn thực phẩm. Phần sau mô tả HACCP, FSSC 22000, hai điểm kiểm soát, hiện trạng Excel và giấy, rồi mới đến các khái niệm quản lý chất lượng số và công nghệ sẽ dùng ở chương 2 và chương 3.

1.1. Giới thiệu về đơn vị và bài toán

1.1.1. Giới thiệu Công ty TNHH Oxeyns – Chi nhánh Long An

Công ty TNHH Oxeyns – Chi nhánh Long An sản xuất hương liệu và tinh dầu thiên nhiên. Nhà máy đặt tại Khu công nghiệp Tân Kim, huyện Cần Giuộc, tỉnh Long An, diện tích xưởng khoảng 250 m², công suất khoảng 36 tấn mỗi năm. Nhân sự trực tiếp ở kho, sản xuất, phòng thí nghiệm và an toàn thực phẩm khoảng sáu người. Đây là quy mô vừa và nhỏ, nhưng hồ sơ chất lượng không được hạ chuẩn theo số người. Khách hàng trong nước và xuất khẩu vẫn yêu cầu truy được lô hàng và chứng minh được điểm kiểm soát.

Nhà máy duy trì FSSC 22000, HACCP theo Codex và chứng nhận Kosher. Bộ tài liệu nội bộ gồm Sổ tay an toàn thực phẩm, quy trình, SSOP và biểu mẫu BM-xx/GMPxx. Với sáu người, một người thường vừa vận hành vừa ghi phiếu. Khi phiếu giấy, tệp Excel và tệp sắc ký không nằm chung một chỗ, kỳ thẩm tra CCP mỗi 14 ngày trở thành một lần đi gom hồ sơ.

Bảng 1.1. Thông tin chung

| Mục | Nội dung |
|-----|----------|
| Đơn vị | Công ty TNHH Oxeyns – Chi nhánh Long An |
| Địa điểm | KCN Tân Kim, Cần Giuộc, Long An |
| Lĩnh vực | Hương liệu thiên nhiên, tinh dầu |
| Sản phẩm luận văn | t-Cinnamic Aldehyde từ tinh dầu quế |
| Quy mô | Khoảng 6 người; khoảng 250 m²; khoảng 36 tấn/năm |
| Tiêu chuẩn | FSSC 22000, HACCP, Kosher |
| Ghi chép hiện tại | Excel, phiếu giấy BM-xx/GMPxx, tệp GC riêng |

Luận văn không đề xuất thay hệ thống chứng nhận của công ty. Luận văn đề xuất một prototype web để các khâu trên cùng nhìn một lô hàng, và để quyết định giải phóng lô được tách khỏi người ghi phiếu kho.

1.1.2. Giới thiệu sản phẩm t-Cinnamic Aldehyde

t-Cinnamic Aldehyde, viết tắt t-CA, là hợp chất hương liệu chế biến từ tinh dầu quế. Chất lượng không chỉ nhìn bằng cảm quan. Nguyên liệu đầu vào bị khống chế bởi chỉ số phóng xạ C14. Thành phẩm bị khống chế bởi hàm lượng t-CA và bởi nhiệt độ đỉnh của mẻ chưng cất. Mỗi lô nguyên liệu và mỗi mẻ vì vậy phải mang được kết quả đo, người đo và thời điểm đo.

Phạm vi cài đặt chỉ có t-CA. Các tinh dầu khác của nhà máy không được đưa vào danh mục vận hành của prototype. Cách giới hạn này giúp luật CCP, mã lô và ca chạy thử bám một dòng thật. Danh mục vật tư trong phần mềm vẫn có kiểu nguyên liệu, bán thành phẩm và thành phẩm, đủ để diễn tả dầu quế, bán thành phẩm chưng cất và t-CA đóng phuy.

1.1.3. Quy trình sản xuất t-CA

Quy trình dưới đây lấy từ tài liệu sản xuất và chương trình thẩm tra HACCP nội bộ.

Bước tiếp nhận: đối chiếu chứng từ, kiểm tra sơ bộ, ghi phiếu nhập, lấy mẫu C14. Ngưỡng CCP1 là 13,02 đến 14,39 dpm/gC. Ngoài khoảng này, lô không được đi vào chưng cất.

Bước bảo quản: nhiệt độ phòng, tránh nắng, cho đến khi có lệnh sản xuất và lô đủ điều kiện sử dụng.

Bước chưng cất chân không: khoảng 32 đến 37 giờ mỗi mẻ, nhiệt độ vận hành khoảng 108 đến 115 °C, áp suất khoảng từ −0,99 đến −0,10 MPa. Kỹ thuật viên ghi biên bản vận hành. CCP2 đạt khi nhiệt độ đỉnh Ttop nằm trong 107 đến 110 °C và hàm lượng t-CA lớn hơn 99%. Hai điều kiện này phải đồng thời đúng.

Bước sau chưng cất: chiết rót, bơm nitơ, phối trộn khi có yêu cầu, đóng phuy và dán nhãn thành lô thành phẩm.

Hình 1.1. Mã PlantUML: `sodo/hinh-1-1-quy-trinh-tca.puml`.

Sơ đồ hoạt động vẽ đúng hai cửa rẽ. Cửa CCP1 nằm trước bảo quản dài hạn và trước chưng cất. Cửa CCP2 nằm trước chiết rót. Nhánh không đạt kết thúc bằng cô lập, không nối tiếp sang đóng phuy. Đây là quy trình vật lý của nhà máy. Phần mềm ở các chương sau không đổi thứ tự công đoạn; phần mềm đổi cách ghi nhận, cách giữ lô và cách chứng minh ai đã cho lô đi tiếp. Phối trộn và vận chuyển sau đóng gói được kể để đủ bối cảnh, không phải phân hệ được cài đặt đầy đủ.

1.1.4. Các công đoạn Kho, Sản xuất, Lab và ATTP

Bốn bộ phận dùng chung một lô nhưng trước đây ghi riêng.

Thủ kho nhận tinh dầu quế, viết BM-01/GMP01, cập nhật tồn, xuất theo nhu cầu sản xuất và lập báo cáo tồn BM-02/GMP01 theo tuần hoặc theo tháng. Trên thực tế vận hành cũ, thủ kho cũng là chỗ số C14 xuất hiện trên phiếu, dù người phân tích là Lab.

Kỹ thuật vận hành nồi chưng cất, ghi BM-01/GMP03 gồm nhiệt độ, áp suất và nhiệt độ đỉnh, theo lệnh BM-01/GMP04. Một mẻ kéo dài hơn một ngày đêm nên biên bản không thể chỉ là một dòng Excel cập nhật cuối ngày.

Lab phân tích C14, hàm lượng t-CA và sắc ký khí theo BM-02/GMP05. Kết quả quyết định lô có được coi là đạt ngưỡng hay không. Trong luận văn, Lab còn là người gửi hồ sơ sang cho an toàn thực phẩm, không phải người ký giải phóng.

An toàn thực phẩm giữ Sổ tay, đối chiếu CCP mỗi 14 ngày, và tổ chức thẩm tra nội bộ hằng năm hoặc khi quy trình, thiết bị thay đổi hay có khiếu nại nghiêm trọng. Bộ phận này cần thấy đủ phiếu, kết quả và việc xử lý khi không đạt, kèm dấu vết ai đã sửa dữ liệu.

Nền thực tập đã nối bốn khâu này bằng phiếu nhập, mẻ sản xuất, màn Lab và báo cáo. Luận văn bổ sung lớp quyết định: lô nào được dùng, sai lệch đi hết vòng khắc phục chưa, lô nào phải xuất trước vì sắp hết hạn, và nếu một lô nguyên liệu có vấn đề thì những thành phẩm nào nằm phía sau.

1.2. Quy trình chất lượng

1.2.1. HACCP

HACCP là cách xác định mối nguy trọng yếu và đặt kiểm soát ở những bước có thể ngăn mối nguy đó. Hai khái niệm đi vào phần mềm là giới hạn tới hạn và điểm kiểm soát tới hạn. Giới hạn tới hạn là một ngưỡng đo được. Điểm kiểm soát là bước mà việc so với ngưỡng đó quyết định lô được đi tiếp hay bị giữ.

Với Oxeyns, HACCP là việc phải đưa ra hồ sơ khi thẩm tra: số đo, người ghi, thời điểm, và việc đã làm nếu số đo lệch. Nếu các con số chỉ nằm trên giấy rồi được chép lại vào Excel, người thẩm tra không tách được “đã đo” khỏi “đã được phép sử dụng”. Prototype đặt phép so ngưỡng trên máy chủ. Người dùng không được tự gõ chữ “đạt” để đi vòng qua luật.

1.2.2. FSSC 22000

FSSC 22000 là khung chứng nhận hệ thống an toàn thực phẩm, dựa trên ISO 22000 và các chương trình tiên quyết. Doanh nghiệp xuất khẩu hương liệu dùng khung này cùng với HACCP và các chứng nhận riêng như Kosher. Khi một phần mềm tham gia giám sát điểm kiểm soát, mục 8.7 của FSSC đòi hỏi phần mềm đó được xác nhận: cài đặt đúng, vận hành đúng luật, và ra kết quả đúng trên dữ liệu thật.

Luận văn chuẩn bị được các mảnh của hồ sơ đó: phân quyền, nhật ký, luật CCP, lịch sử trạng thái, chứng nhận lô. Luận văn không thay một cuộc đánh giá chứng nhận và không kết luận phần mềm đã được xác nhận chính thức. Bản demo chạy cục bộ hoặc bằng Docker. Đưa lên mạng nhà máy là việc sau, khi có biên bản nghiệm thu.

1.2.3. CCP1

CCP1 nằm ở tiếp nhận tinh dầu quế. Chỉ số là C14, đơn vị dpm/gC. Đạt khi giá trị thuộc đoạn đóng 13,02 đến 14,39. Ngoài đoạn này là không đạt.

Ở nền thực tập, thủ kho có thể nhập C14 và hệ thống gán đạt ngay. Cách đó trộn người nhận hàng với người đánh giá. Luật của luận văn là: lô vừa nhập có `ccp1_status` bằng chờ và `quality_status` bằng cách ly. Chỉ Lab ghi kết quả. Thủ kho không có quyền tự chấm và không có quyền giải phóng. Muốn sang trạng thái chờ giải phóng, lô phải đã có CCP1 đạt.

1.2.4. CCP2

CCP2 nằm ở chưng cất. Đạt khi cả hai điều kiện đúng: Ttop từ 107 đến 110 °C, và hàm lượng t-CA lớn hơn 99%. Thiếu một điều kiện là không đạt. Số liệu đến từ biên bản vận hành và từ kết quả Lab.

Khi mẻ hoàn thành và CCP2 đạt, lô thành phẩm được tạo ở trạng thái chờ giải phóng. Không có đoạn mã nào đặt lô này thành đã giải phóng chỉ vì mẻ đã xong. An toàn thực phẩm vẫn phải quyết định. Nhờ vậy nguyên liệu và thành phẩm đi chung một nguyên tắc Hold-Release, dù cửa kiểm là CCP1 hay CCP2.

1.2.5. Các biểu mẫu BM-xx/GMPxx

Bảng 1.2. Biểu mẫu được ánh xạ vào prototype

| Biểu mẫu | Việc của nhà máy | Chỗ tương ứng trong phần mềm |
|----------|------------------|------------------------------|
| BM-01/GMP01 | Phiếu nhập nguyên liệu | Màn nhập kho, bảng lô |
| BM-02/GMP01 | Báo cáo tồn | Màn tồn, tệp CSV |
| BM-01/GMP03 | Biên bản vận hành | Bản ghi nhiệt độ, áp suất, Ttop theo mẻ |
| BM-01/GMP04 | Lệnh và cân đối vật tư | Lệnh sản xuất, dòng sử dụng nguyên liệu |
| BM-01/GMP05 | Biên bản phối trộn | Bảng biên bản trộn |
| BM-02/GMP05 | Kết quả GC và Lab | Màn kiểm nghiệm, nhập CSV |

Phần mềm xuất PDF hoặc CSV để in và đối chiếu. Mẫu đang được giám định viên dùng khi đánh giá chứng nhận chưa bị hủy. Muốn coi bản ghi điện tử là hồ sơ chính, nhà máy còn bước xác nhận với bộ phận an toàn thực phẩm. Trong thời gian luận văn, hai lớp hồ sơ được hiểu là song song: giấy vẫn là thói quen nhà máy, phần mềm là bản thử để chứng minh luật.

1.3. Hiện trạng hệ thống

Hình 1.2. Mã PlantUML: `sodo/hinh-1-2-hien-trang.puml`.

Sơ đồ thành phần vẽ năm nơi giữ dữ liệu, không phải năm module. Thủ kho có phiếu giấy và Excel. Kỹ thuật có biên bản giấy. Lab có tệp trên máy cá nhân. Quản lý nhà máy gom báo cáo bằng bảng tính và email. An toàn thực phẩm là nơi các mũi tên hội tụ mỗi 14 ngày. Mũi tên đứt giữa kho và kỹ thuật, giữa Lab và kho, chỉ quan hệ việc nhưng không có khóa dữ liệu: xuất nguyên liệu và trả kết quả đều phụ thuộc người nhớ chuyển phiếu. Đây là hiện trạng As-Is. Các mục dưới tách hiện trạng đó theo công cụ.

1.3.1. Quản lý Excel

Excel dùng cho tồn kho và cho một số bảng tổng hợp. Tệp đủ linh hoạt khi ít dòng, nhưng không biết trạng thái cách ly, không biết lô nào đã được an toàn thực phẩm ký, và không biết một phần tồn đã bị một lệnh sản xuất giữ chỗ. Hai người có thể sửa cùng một ô. Công thức không hoàn tác được thành một phiếu đảo có người ký.

Hậu quả trực tiếp là tồn trên tệp và tồn dưới kho lệch nhau. Báo cáo tuần phải chép số từ phiếu giấy sang tệp. Luận văn vì vậy không chỉ hiện một cột số lượng. Mỗi lô có lượng đang có, lượng đang giữ và lượng khả dụng. Lượng khả dụng mới là lượng được phép hứa cho lệnh sản xuất.

1.3.2. Quản lý bằng giấy

Phiếu nhập, lệnh sản xuất và biên bản vận hành nằm trên giấy hoặc bản in lưu hồ sơ. Giấy hợp lệ với thói quen thẩm tra, nhưng tìm một mã lô sau nhiều tháng phải lật cặp. Mẻ chưng cất dài hơn ba mươi giờ, phiếu nằm ở xưởng, kết quả Lab nằm ở máy khác. Giấy cũng không giữ được lịch sử sửa: khi một số bị viết đè, khó chỉ người viết và giờ viết.

Nhật ký điện tử của prototype chỉ thêm bản ghi. Giao diện không có chức năng sửa hoặc xóa nhật ký. Mỗi lần đổi trạng thái lô còn có một bảng lịch sử riêng, gồm trạng thái trước, trạng thái sau, lý do và người bấm.

1.3.3. Lưu trữ kết quả Lab riêng

Lab lưu C14, phần trăm t-CA và tệp sắc ký kèm BM-02/GMP05. Kho và sản xuất không thấy một trạng thái chung kiểu “đang chờ Lab” hay “đang chờ an toàn thực phẩm”. Lô có thể đã nằm trên kệ trong khi cả nhà máy chưa thống nhất được lô đó có được dùng hay không.

Nhập từng biểu mẫu còn chậm khi một tệp sắc ký có nhiều dòng. Module nhập CSV ở chương 3 xử lý việc này theo lô dòng: hoặc nhận cả tệp, hoặc không ghi dòng nào. Phần mềm vẫn không đọc trực tiếp máy sắc ký. Tệp phải theo mẫu CSV của luận văn.

1.3.4. Ghép hồ sơ khi thẩm tra

Chu kỳ 14 ngày buộc an toàn thực phẩm đối chiếu hồ sơ với thực tế. Người làm phải ghép phiếu kho, biên bản vận hành, kết quả Lab và phiếu xử lý nếu có điểm không đạt. Thiếu một mắt xích thì biên bản thẩm tra chưa kín. Việc truy xuất cho khách hàng cũng đi theo lối gom đó.

Nhu cầu không dừng ở một file nén các tờ scan. Cần một hồ sơ lô trên phần mềm: nguồn gốc, kết quả, quyết định giải phóng, chứng nhận, và nếu phải ước lượng thu hồi thì danh sách lô thành phẩm phía sau.

1.3.5. Các vấn đề tồn tại

Bảng 1.3. Nhóm vấn đề và chỗ luận văn xử lý

| Việc đang khó | Biểu hiện | Phần xử lý |
|---------------|-----------|------------|
| Tồn không tức thời | Excel lệch phiếu giấy | Nền kho, cột khả dụng |
| Khó truy xuất | Lần từng tờ từ NVL sang thành phẩm | Truy xuất hai chiều, hộ chiếu lô |
| Xuất chưa khóa với mẻ | Chọn lô bằng tay | Giữ chỗ khi duyệt lệnh |
| CCP so bằng mắt | Không cảnh báo vượt ngưỡng | Luật CCP trên máy chủ |
| Hồ sơ thẩm tra rời | Ghép 14 ngày | Một cơ sở dữ liệu, PDF, CSV |
| Người kho tự chấm đạt | C14 gán pass ngay khi nhập | Lô vào cách ly, chỉ Lab ghi |
| Không có người ký giải phóng | Đạt CCP là được dùng | Hold-Release hai bước |
| Sai lệch không có vòng đời | Phiếu giấy, dễ trùng | CAPA từ mở đến đóng |
| Chọn lô theo thói quen | Sắp ngày nhập, tự tick | FEFO theo hạn dùng |
| Chưa ước lượng thu hồi | Ngoài khả năng của nền thực tập | Mô phỏng nhiều tầng, chỉ đọc |

Năm dòng đầu là phần nền thực tập đã đỡ được một phần. Năm dòng sau là khoảng trống mà luận văn lấp bằng M1 đến M4. Nhập sắc ký hàng loạt, trợ lý tra cứu, hồ sơ cá nhân và ảnh vật tư là phần mở rộng đã cài thêm trên cùng hệ thống, không thay bốn module lõi.

1.4. Cơ sở lý thuyết

1.4.1. Digital QMS

Trong luận văn, quản lý chất lượng số là lớp quyết định đặt trên kho và sản xuất đã có. Lớp này không phải phần mềm kế toán, không phải điều hành toàn bộ xưởng, và không phải ERP. Đối tượng là lô hàng: có được dùng không, sai lệch đã được xử lý đến đâu, lô nào xuất trước, và vùng ảnh hưởng nếu phải thu hồi.

Hình 1.3. Mã PlantUML: `sodo/hinh-1-3-usecase.puml`.

Sơ đồ ca sử dụng gắn sáu tác nhân với các việc họ được phép làm. Điểm cần nhìn là đường không được vẽ: thủ kho không nối tới “giải phóng lô”, Lab không nối tới việc đó, quản trị không phải người vận hành ca sản xuất hằng ngày dù có quyền quản lý tài khoản. Trợ lý là ca đọc thêm, không phải tác nhân thứ bảy. Chi tiết từng ca sẽ được đặc tả ở chương 2 và cài ở chương 3.

Bốn module lõi là Hold-Release, CAPA, FEFO kèm giữ chỗ, hộ chiếu lô kèm mô phỏng thu hồi. Ba module mở rộng là nhập GC và SPC, trợ lý chỉ đọc, hồ sơ người dùng và ảnh vật tư.

1.4.2. Hold-Release

Hold-Release nghĩa là giữ lô cho đến khi đủ căn cứ và đúng người cho đi. Luận văn chia làm hai bước có chủ đích. Lab lấy mẫu, nhập số và gửi duyệt. An toàn thực phẩm hoặc quản trị viên quyết định giải phóng hay từ chối, có lý do và có xác nhận.

Chuỗi trạng thái dùng trong mã là: cách ly, đang lấy mẫu, đang kiểm, chờ giải phóng, đã giải phóng, từ chối, kiểm lại. Lab được đi các bước kiểm. Chỉ từ chờ giải phóng, an toàn thực phẩm mới sang đã giải phóng hoặc từ chối. Thành phẩm sau CCP2 đạt dừng ở chờ giải phóng. Xuất kho và bắt đầu mẻ chỉ chấp nhận lô đã giải phóng, còn hạn, đúng kết quả CCP và còn lượng khả dụng.

Mỗi lần chuyển trạng thái ghi một dòng lịch sử bất biến. Lô đã giải phóng có chứng nhận PDF: mã lô, kết quả CCP, người Lab gửi, người đã ký.

1.4.3. CAPA và NCR

CAPA là hành động khắc phục và phòng ngừa. NCR là phiếu sự không phù hợp. Trong hệ thống, một phiếu được mở khi kết quả CCP không đạt, biên bản vận hành không đạt, hoặc lô bị từ chối. Cùng một nguồn chỉ được một phiếu đang mở. Thao tác lặp không sinh phiếu thứ hai.

Vòng đời một chiều: mở, đang điều tra, chờ hành động, chờ xác minh, đóng. Phiếu giữ tiêu đề, loại nguồn, mã nguồn, lý do, nguyên nhân gốc, việc đã làm, hạn xử lý và hướng xử lý. Hướng xử lý gồm kiểm lại, làm lại, loại bỏ, hoặc chấp nhận kèm giải trình. Hướng chấp nhận kèm giải trình chỉ dành cho an toàn thực phẩm hoặc quản trị viên và bắt buộc có lý do. Đóng phiếu khi thiếu nguyên nhân, hành động, hướng xử lý hoặc bước xác minh thì bị từ chối. Phiếu quá hạn được đánh dấu trên màn CAPA và trên bảng tổng quan.

1.4.4. FEFO

FEFO ưu tiên lô hết hạn sớm nhất, không ưu tiên lô nhập sớm nhất. Với hương liệu, hạn dùng gắn trực tiếp với rủi ro chất lượng. Một lô nhập sau nhưng hạn gần hơn phải được đề xuất trước.

Điều kiện để một lô lọt vào danh sách đề xuất: đúng vật tư, đúng kho, đã giải phóng, CCP1 đạt, chưa hết hạn, lượng khả dụng lớn hơn không. Sắp xếp theo ngày hết hạn tăng dần; lô không có hạn dùng xếp sau; cùng hạn thì xét thời điểm tạo. Nếu một lệnh cần nhiều hơn một lô, hệ thống chia dần đến khi đủ và trả từng dòng mã lô với số lượng.

1.4.5. Giữ chỗ nguyên liệu

Giữ chỗ ngăn hai lệnh cùng hứa một lượng hàng. Lượng khả dụng bằng lượng đang có trừ lượng các phiếu giữ còn hiệu lực.

Khi quản lý nhà máy duyệt lệnh, các phiếu giữ được tạo trong cùng một giao dịch với việc đổi trạng thái lệnh. Nếu tổng khả dụng không đủ, giao dịch hủy hết, không để lại vài dòng đã giữ. Khi mẻ bắt đầu, phiếu giữ chuyển thành đã dùng và sinh phiếu xuất. Hủy trước lúc chạy thì phiếu giữ được giải tỏa. Hủy sau khi đã xuất thì sinh phiếu nhập đảo, phiếu xuất cũ vẫn còn trong lịch sử. Khóa dòng khi hai người duyệt cùng lúc được thiết kế cho PostgreSQL. SQLite dùng để lập trình và kiểm thử tuần tự, không dùng để kết luận về xung đột đồng thời.

1.4.6. Truy xuất nguồn gốc

Truy xuất hai chiều trả lời hai câu hỏi ngược nhau. Đi xuôi: lô nguyên liệu này đã vào mẻ nào và ra thành phẩm nào. Đi ngược: thành phẩm này làm từ những lô nào. Nền thực tập đã có cây theo mã lô. Luận văn thêm hộ chiếu lô: vật tư, nhà cung cấp, ngày, hạn dùng, trạng thái chất lượng, kết quả CCP, lệnh liên quan và đường dẫn chứng nhận nếu đã giải phóng. Mã QR chỉ mở đúng trang của mã lô đó.

1.4.7. Mô phỏng thu hồi

Mô phỏng thu hồi ước lượng vùng ảnh hưởng trước khi có quyết định thu hồi thật. Từ lô gốc, thuật toán đi qua các lần sử dụng, tới lệnh sản xuất, tới lô đầu ra, rồi lặp nếu lô đầu ra lại là đầu vào của lệnh khác. Các nút đã gặp được ghi nhớ để dừng khi dữ liệu có vòng.

Kết quả gồm lô, lệnh, số lượng, trạng thái giải phóng, lý do, người chạy và thời gian chạy, xuất được CSV. Suốt phiên chạy, tồn không đổi, phiếu giữ không đổi, trạng thái lô không đổi và CAPA không bị đóng. Đây là chức năng đọc trên dữ liệu nghiệp vụ. Bản ghi phiên mô phỏng chỉ lưu việc đã chạy, không phải một phiếu kho.

1.4.8. SPC

SPC nhìn một chuỗi số để thấy quá trình lệch, không chỉ so từng điểm với ngưỡng CCP. Sau khi nhập tệp sắc ký, hệ thống tính trung bình, độ lệch chuẩn, giới hạn trên và dưới theo ba lần độ lệch chuẩn quanh trung bình, rồi đánh dấu điểm nằm ngoài. Ngưỡng CCP vẫn quyết định đạt hay không đạt của từng lô. SPC là lớp quan sát thêm. Tệp không đúng mẫu hoặc bị nộp trùng thì không vào chuỗi tính.

1.4.9. JWT và RBAC

JWT là chuỗi gắn với phiên sau khi đăng nhập. Máy khách gửi kèm mỗi yêu cầu. Máy chủ kiểm tra chữ ký rồi mới xét vai trò.

RBAC gán quyền theo vai trò. Sáu vai trò là quản trị viên, thủ kho, kỹ thuật, Lab, quản lý nhà máy và an toàn thực phẩm. Mật khẩu lưu dạng băm bcrypt. Ẩn nút trên giao diện chỉ để đỡ bấm nhầm. Nếu một vai trò gọi thẳng đường dẫn không được phép, máy chủ trả lỗi. Trợ lý tra cứu dùng đúng JWT của người đang hỏi, không có lối đi riêng để xem dữ liệu của vai trò khác.

1.5. Công nghệ sử dụng

Bảng 1.4. Công nghệ và chỗ dùng

| Nhóm | Công nghệ | Vai trò trong luận văn |
|------|-----------|------------------------|
| Giao diện | React 19, TypeScript, Vite | Ứng dụng một trang, tiếng Việt |
| Máy chủ | FastAPI, Pydantic | API REST, kiểm tra dữ liệu vào |
| Dữ liệu | SQLAlchemy 2, Alembic | Một mô hình cho hai hệ quản trị |
| Phiên | JWT, bcrypt | Đăng nhập và phân quyền |
| Phát triển | SQLite | Tệp demo và pytest |
| Demo | PostgreSQL 16, Docker Compose | Bản chạy bảo vệ, khóa dòng |
| Báo cáo | ReportLab | PDF tiếng Việt, CSV UTF-8 |
| Kiểm thử | pytest, Playwright | Luật API và kịch bản giao diện |

React chỉ là tầng trình bày. Luật nằm ở FastAPI. Cùng một mô hình SQLAlchemy chạy trên SQLite khi lập trình và trên PostgreSQL 16 khi demo hoặc khi cần khóa dòng. Không viết hai nhánh nghiệp vụ cho hai cơ sở dữ liệu.

Giao diện dùng chung thanh điều hướng, bảng, nút và thông báo. Lỗi trả về câu tiếng Việt, không trả vết ngăn xếp cho người vận hành. Bộ pytest trên SQLite, lần ghi trong tài liệu chỉ số ngày 18/07/2026, có 46 ca đạt. Con số này chứng minh các luật đã được mã hóa. Đây chưa phải biên bản nghiệm thu có chữ ký tại nhà máy, và chưa phải số phút đo bằng đồng hồ trên thao tác của thủ kho hay của an toàn thực phẩm.

Chương 2 sẽ chuyển các khái niệm trên thành quy trình đề xuất, bảng yêu cầu và thiết kế. Chương 3 mô tả cách từng module được cài và được thử.
