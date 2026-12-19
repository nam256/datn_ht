# Các bảng và cột trong database `oxeyns`

Database có 22 bảng. Dưới đây là từng bảng, bảng đó để làm gì, rồi từng cột đang có và cột đó lưu cái gì. Cột `id` ở hầu hết bảng là số tự tăng, dùng để các bảng khác trỏ tới đúng dòng đó.

## `users` — tài khoản đăng nhập

Mỗi dòng là một người được vào hệ thống.

- `id`: mã dòng của tài khoản.
- `username`: tên đăng nhập, không trùng.
- `password_hash`: mật khẩu đã băm. Đây là giá trị dùng để kiểm tra lúc đăng nhập, không phải chữ mật khẩu gốc.
- `full_name`: tên hiển thị.
- `role`: vai trò. Một trong các giá trị `admin` (quản trị), `thu_kho` (thủ kho), `ky_thuat` (kỹ thuật), `lab` (kiểm nghiệm), `ql_nm` (quản lý nhà máy), `attp` (an toàn thực phẩm).
- `is_active`: còn được đăng nhập hay đã khóa.
- `avatar_url`: đường dẫn ảnh đại diện. File ảnh nằm trên đĩa, không nằm trong cột này.
- `demo_password`: mật khẩu chữ thường của tài khoản demo, để quản trị xem và cấp lại khi thuyết minh. Đăng nhập vẫn đối chiếu `password_hash`.
- `email`: Gmail, có thể trống. Dùng khi quản trị duy nhất quên mật khẩu và phải đối chiếu liên hệ.
- `phone`: số điện thoại, có thể trống, cùng mục đích với email.
- `created_at`: lúc tạo tài khoản.

## `materials` — danh mục vật tư

Mỗi dòng là một mã hàng. Bảng này không lưu số lượng đang nằm kho.

- `id`: mã dòng của vật tư.
- `code`: mã hàng, không trùng, ví dụ mã nguyên liệu hoặc mã thành phẩm.
- `name`: tên hàng.
- `type`: loại hàng. `NVL` là nguyên liệu, `BTP` là bán thành phẩm, `TP` là thành phẩm.
- `unit`: đơn vị tính, thường là kg.
- `min_stock`: mức tồn tối thiểu. Xuống dưới mức này thì hệ thống cảnh báo sắp hết.
- `image_url`: đường dẫn ảnh vật tư trên đĩa.
- `is_active`: còn dùng mã này hay đã ngừng. Ngừng chứ không xóa, vì các lô cũ vẫn trỏ về đây.

## `suppliers` — nhà cung cấp

Mỗi dòng là một đối tác bán nguyên liệu.

- `id`: mã dòng của nhà cung cấp.
- `code`: mã nhà cung cấp, không trùng.
- `name`: tên.
- `contact`: thông tin liên hệ, có thể trống.
- `is_active`: còn hợp tác hay đã ngừng.

## `warehouses` — kho

Mỗi dòng là một nơi cất hàng.

- `id`: mã dòng của kho.
- `code`: mã kho, không trùng.
- `name`: tên kho.
- `is_active`: kho còn dùng hay đã đóng.

## `stock_batches` — lô hàng

Mỗi dòng là một lô cụ thể. Đây là bảng trung tâm: nhập, xuất, kiểm, sản xuất và truy xuất đều bám vào lô.

- `id`: mã dòng của lô.
- `batch_no`: mã lô nhìn thấy trên màn hình và trên QR, không trùng.
- `material_id`: lô này là vật tư nào, trỏ sang `materials`.
- `supplier_id`: mua của nhà cung cấp nào, trỏ sang `suppliers`. Hàng nhà máy tự làm thì để trống.
- `warehouse_id`: đang nằm kho nào, trỏ sang `warehouses`.
- `quantity`: số lượng còn lại của riêng lô này. Đây là tồn vật lý, chưa trừ phần đang giữ chỗ.
- `ccp1_c14`: chỉ số cacbon-14 của điểm kiểm soát đầu vào. Trống nếu chưa đo.
- `ccp1_status`: kết quả điểm kiểm soát đầu vào. `pending` là chưa có, `pass` là đạt, `fail` là không đạt.
- `ccp1_waived`: đã được miễn kiểm cacbon-14 hay chưa, khi hồ sơ khắc phục chấp nhận dùng lô.
- `quality_status`: bậc chất lượng hiện tại. `quarantine` là mới nhập đang giữ, `sampling` là đang lấy mẫu, `under_test` là đang kiểm, `awaiting_release` là chờ an toàn thực phẩm ký, `released` là được dùng, `rejected` là từ chối, `retest` là phải kiểm lại.
- `mfg_date`: ngày sản xuất, có thể trống.
- `expiry_date`: hạn dùng. Dùng để cảnh báo sắp hết hạn và để chọn lô hết hạn sớm hơn trước.
- `source_order_id`: nếu lô do nhà máy làm ra, đây là mẻ đã tạo ra nó, trỏ sang `production_orders`. Hàng mua vào thì trống.
- `receipt_note`: lời ghi lúc nhập kho.
- `created_at`: lúc tạo lô.

## `stock_movements` — sổ nhập xuất

Mỗi dòng là một lần cộng hoặc một lần trừ trên đúng một lô.

- `id`: mã dòng của phiếu.
- `movement_type`: `IN` là nhập, cộng vào lô. `OUT` là xuất, trừ khỏi lô.
- `batch_id`: phiếu này đụng lô nào, trỏ sang `stock_batches`.
- `quantity`: số lượng của lần nhập hoặc xuất này.
- `reference_no`: số phiếu, ví dụ số phiếu nhập hoặc số phiếu xuất.
- `production_order_id`: nếu việc này vì một mẻ thì trỏ sang `production_orders`. Xuất tay không gắn mẻ thì trống.
- `notes`: ghi chú.
- `created_by_id`: ai lập phiếu, trỏ sang `users`.
- `created_at`: lúc lập.

## `material_reservations` — giữ chỗ cho mẻ

Mỗi dòng là một phần hàng đã hứa cho một mẻ nhưng có thể chưa trừ kho.

- `id`: mã dòng giữ chỗ.
- `order_id`: giữ cho mẻ nào, trỏ sang `production_orders`.
- `batch_id`: giữ trên lô nào, trỏ sang `stock_batches`.
- `quantity`: số lượng bị giữ.
- `status`: `active` là đang giữ, `consumed` là mẻ đã chạy và phần này đã được dùng, `released` là đã nhả lại vì mẻ không chạy nữa.
- `created_at`: lúc giữ.
- `updated_at`: lần sửa trạng thái gần nhất.

Tồn còn được hứa cho mẻ khác bằng `stock_batches.quantity` trừ các dòng đang `active`.

## `purchase_requests` — yêu cầu mua hàng

Mỗi dòng là một phiếu xin mua thêm.

- `id`: mã dòng của phiếu.
- `material_id`: xin mua vật tư nào, trỏ sang `materials`.
- `requested_qty`: số lượng xin.
- `reason`: lý do, có thể trống.
- `status`: `pending` là chờ, `approved` là đã duyệt, `ordered` là đã đặt, `cancelled` là hủy, `received` là đã nhận hàng.
- `batch_id`: lô nhập kho đã đáp ứng phiếu này, trỏ sang `stock_batches`. Chưa nhận thì trống.
- `created_by_id`: ai lập, trỏ sang `users`.
- `created_at`: lúc lập.

## `production_orders` — lệnh sản xuất

Mỗi dòng là một mẻ.

- `id`: mã dòng của mẻ.
- `order_no`: số mẻ nhìn trên màn hình, không trùng.
- `product_material_id`: mẻ này làm ra vật tư nào, trỏ sang `materials`.
- `planned_qty`: số lượng kế hoạch.
- `actual_qty`: số lượng thực tế khi xong. Đang chạy thì trống.
- `status`: `draft` là nháp, `approved` là đã duyệt, `running` là đang chạy, `done` là xong, `cancelled` là hủy.
- `order_type`: `normal` là mẻ thường, `redistill` là chưng cất lại.
- `output_batch_id`: lô thành phẩm sinh ra khi mẻ xong, trỏ sang `stock_batches`. Chưa xong thì trống.
- `approved_by_id`: ai duyệt, trỏ sang `users`. Chưa duyệt thì trống.
- `approved_at`: lúc duyệt.
- `created_by_id`: ai tạo mẻ, trỏ sang `users`.
- `created_at`: lúc tạo.
- `started_at`: lúc bắt đầu chạy.
- `finished_at`: lúc hoàn thành.

## `production_material_usages` — nguyên liệu đã đổ vào mẻ

Mỗi dòng là một lô đã bị lấy ra cho một mẻ sau khi mẻ chạy. Đây là dấu vết truy xuất, khác với giữ chỗ lúc chưa chạy.

- `id`: mã dòng.
- `order_id`: thuộc mẻ nào, trỏ sang `production_orders`.
- `batch_id`: đã lấy lô nguyên liệu nào, trỏ sang `stock_batches`.
- `quantity`: số lượng đã lấy.
- `movement_id`: phiếu xuất kho đã trừ số đó, trỏ sang `stock_movements`.

## `operation_records` — số đo lúc vận hành

Mỗi dòng là một lần kỹ thuật ghi số trong một mẻ. Một mẻ có nhiều dòng.

- `id`: mã dòng.
- `order_id`: thuộc mẻ nào, trỏ sang `production_orders`.
- `step`: tên bước công đoạn.
- `temperature`: nhiệt độ, có thể trống.
- `pressure`: áp suất, có thể trống.
- `t_top`: nhiệt đỉnh, có thể trống.
- `t_ca_percent`: hàm lượng trans-cinnamaldehyde đo lúc vận hành, có thể trống.
- `ccp2_status`: kết quả điểm kiểm soát hai. `pending` là chưa chốt, `pass` là đạt, `fail` là không đạt.
- `notes`: ghi chú.
- `created_by_id`: ai ghi, trỏ sang `users`.
- `created_at`: lúc ghi.

## `mixing_reports` — biên bản phối trộn

Mỗi dòng là một tờ biên bản gắn với một mẻ.

- `id`: mã dòng.
- `order_id`: của mẻ nào, trỏ sang `production_orders`.
- `formula`: tên hoặc mô tả công thức.
- `input_batches`: các lô đầu vào viết thành một đoạn chữ, không phải từng dòng khóa ngoại.
- `mixed_qty`: khối lượng đã trộn.
- `notes`: ghi chú.
- `created_by_id`: ai lập, trỏ sang `users`.
- `created_at`: lúc lập.

## `lab_tests` — kết quả kiểm nghiệm

Mỗi dòng là một lần đo.

- `id`: mã dòng.
- `order_id`: đo cho mẻ nào, trỏ sang `production_orders`. Không gắn mẻ thì trống.
- `batch_id`: đo cho lô nào, trỏ sang `stock_batches`. Không gắn lô thì trống.
- `test_type`: loại phép thử, ví dụ đo cacbon-14 hay nhập sắc ký.
- `gc_data`: dữ liệu sắc ký dạng chữ, nếu lần đo này có file hoặc chuỗi kết quả.
- `c14`: chỉ số cacbon-14 của lần đo này.
- `t_ca_percent`: hàm lượng trans-cinnamaldehyde của lần đo này.
- `result_status`: `pending` là chưa chốt, `pass` là đạt, `fail` là không đạt.
- `created_by_id`: ai nhập, trỏ sang `users`.
- `created_at`: lúc nhập.

Khi cacbon-14 của lô nguyên liệu đạt, phần mềm còn ghi đè `ccp1_c14` và `ccp1_status` trên chính lô.

## `gc_imports` — file sắc ký đã đưa vào

Mỗi dòng là một lần nhập file, không phải từng pic. Các số đo tách ra nằm ở `lab_tests`.

- `id`: mã dòng.
- `filename`: tên file đã nhập.
- `sha256`: mã băm nội dung file. Không trùng, nên cùng một file không nhập hai lần.
- `row_count`: số dòng đọc được trong file.
- `imported_by_id`: ai nhập, trỏ sang `users`.
- `created_at`: lúc nhập.

## `batch_status_histories` — lịch sử trạng thái lô

Mỗi dòng là một lần bậc chất lượng của lô đổi. Cột `quality_status` trên lô chỉ còn bậc hiện tại. Các bậc đã đi qua nằm ở đây.

- `id`: mã dòng.
- `batch_id`: lô nào, trỏ sang `stock_batches`.
- `from_status`: bậc trước. Lần đầu có thể trống.
- `to_status`: bậc mới. Cùng các giá trị với `stock_batches.quality_status`.
- `reason`: lý do đổi, ví dụ gửi duyệt hoặc theo hồ sơ khắc phục.
- `note`: lời ghi thêm.
- `changed_by_id`: ai đổi, trỏ sang `users`.
- `changed_at`: lúc đổi.

## `quality_approvals` — phiếu giải phóng lô

Mỗi dòng là một lần phòng kiểm nghiệm gửi lô cho an toàn thực phẩm ký. File PDF không nằm trong bảng.

- `id`: mã dòng của phiếu.
- `batch_id`: phiếu của lô nào, trỏ sang `stock_batches`.
- `submitted_by_id`: ai gửi, trỏ sang `users`.
- `approved_by_id`: ai ký. Chưa ký thì trống.
- `decision`: quyết định sau khi ký, thường là `released` hoặc `rejected`. Chưa ký thì trống.
- `submitted_at`: lúc gửi.
- `signed_at`: lúc ký.

## `corrective_actions` — hồ sơ khắc phục

Mỗi dòng là một hồ sơ CAPA. Nguồn có thể là phiếu kiểm, lần ghi vận hành, hoặc lô, nên không có một khóa ngoại duy nhất.

- `id`: mã dòng của hồ sơ.
- `entity_type`: loại bản ghi nguồn, ví dụ `lab_test`, `operation_record`, `stock_batch`.
- `entity_id`: mã dòng của bản ghi nguồn đó.
- `title`: tiêu đề, có thể trống.
- `source_type`: loại nguồn, cùng ý với `entity_type` khi hệ thống tự mở hồ sơ.
- `source_id`: mã nguồn, cùng ý với `entity_id`.
- `reason`: vì sao mở hồ sơ.
- `root_cause`: nguyên nhân, điền khi điều tra.
- `action_taken`: việc đã làm.
- `due_date`: hạn xử lý.
- `disposition`: hướng xử lý. `retest` là kiểm lại, `rework` là làm lại, `reject` là loại, `use_as_is` là chấp nhận dùng.
- `verification_note`: lời xác minh trước khi đóng.
- `result_ref`: mã để lần lại kết quả xử lý, thường là mã lô hoặc số mẻ liên quan.
- `status`: `open` là mới mở, `investigating` là đang điều tra, `action_pending` là chờ làm, `verification` là đang xác minh, `closed` là đã đóng.
- `created_by_id`: ai mở, trỏ sang `users`.
- `verified_by_id`: ai xác minh.
- `verified_at`: lúc xác minh.
- `closed_by_id`: ai đóng.
- `closed_at`: lúc đóng.
- `created_at`: lúc mở.

## `recall_simulations` — một lần mô phỏng thu hồi

Mỗi dòng là một lần hỏi lô này dính những mẻ và lô thành phẩm nào. Lần chạy không trừ kho và không đổi trạng thái lô.

- `id`: mã dòng.
- `batch_id`: lô xuất phát, trỏ sang `stock_batches`.
- `reason`: vì sao chạy mô phỏng.
- `initiated_by_id`: ai chạy, trỏ sang `users`.
- `duration_ms`: máy tính mất bao nhiêu mili-giây.
- `result_json`: kết quả lúc chạy, lưu thành một chuỗi JSON để mở lại và xuất file.
- `created_at`: lúc chạy.

## `audit_logs` — nhật ký thao tác

Mỗi dòng là một việc ai đó đã làm trên hệ thống. Không thay sổ kho hay lịch sử trạng thái lô.

- `id`: mã dòng.
- `user_id`: ai làm, trỏ sang `users`. Một số việc không gắn người thì trống.
- `action`: tên hành động, ví dụ tạo, sửa, duyệt, đổi trạng thái.
- `entity`: loại bản ghi bị đụng, ví dụ lô, mẻ, tài khoản.
- `entity_id`: mã của bản ghi đó, thường là mã lô hoặc tên đăng nhập chứ không chỉ số `id`.
- `detail`: câu mô tả thêm.
- `created_at`: lúc ghi.

## `assistant_query_logs` — câu đã hỏi trợ lý

Mỗi dòng là một câu gửi vào hộp thoại. Không lưu cả bài trả lời.

- `id`: mã dòng.
- `user_id`: ai hỏi, trỏ sang `users`.
- `question`: nguyên văn câu hỏi.
- `tools_called`: các việc phần mềm đã gọi để trả lời, ghi thành chữ.
- `created_at`: lúc hỏi.

## `password_reset_requests` — xin đặt lại mật khẩu

Mỗi dòng là một lời xin. Mật khẩu mới không nằm ở đây. Khi được cấp, mật khẩu ghi vào `users`.

- `id`: mã dòng.
- `user_id`: tài khoản xin cấp lại, trỏ sang `users`. Xóa tài khoản thì xóa luôn các lời xin của tài khoản đó.
- `reason`: lý do người dùng ghi.
- `status`: `pending` là đang chờ, `done` là đã cấp mật khẩu mới, `dismissed` là quản trị bỏ qua.
- `created_at`: lúc gửi.
- `resolved_at`: lúc xử lý xong.
- `resolved_by_id`: quản trị nào xử lý, trỏ sang `users`. Người xử lý bị xóa thì cột này để trống, lời xin vẫn còn.

## `alembic_version` — mốc schema

Không có dữ liệu nhà máy. Một dòng để phần mềm biết cấu trúc database đã được nâng tới phiên bản nào.

- `version_num`: mã phiên bản schema đã áp, ví dụ mã migration mới nhất.

# Các cột nối bảng nào

`material_id` trỏ `materials`. `supplier_id` trỏ `suppliers`. `warehouse_id` trỏ `warehouses`. `batch_id` trỏ `stock_batches`. `order_id` và `production_order_id` và `source_order_id` trỏ `production_orders`. `movement_id` trỏ `stock_movements`. `user_id`, `created_by_id`, `approved_by_id`, `submitted_by_id`, `changed_by_id`, `imported_by_id`, `initiated_by_id`, `verified_by_id`, `closed_by_id`, `resolved_by_id` đều trỏ `users`.

`output_batch_id` trên mẻ trỏ lô thành phẩm. `source_order_id` trên lô trỏ ngược về mẻ đã làm ra lô đó.

`corrective_actions` không trỏ cứng. `entity_type` với `entity_id`, và `source_type` với `source_id`, cho biết hồ sơ sinh từ dòng nào của bảng nào. `audit_logs` cũng vậy: `entity` với `entity_id` là tên loại việc và mã nhìn thấy, không phải khóa ngoại.
-----------------------------------------------------------------------------------------------------------------
Dưới đây là bản trình bày dạng văn bản thuần, không dùng sơ đồ hay bảng, bạn có thể sao chép trực tiếp vào Word hoặc tài liệu báo cáo.

Đang viết

GIẢI THÍCH THUẬT TOÁN HOẠT ĐỘNG CỦA DATABASE OXEYNS

1. Tổng quan về thuật toán hoạt động

Database Oxeyns được xây dựng nhằm quản lý toàn bộ quy trình hoạt động của nhà máy, bao gồm quản lý tài khoản, danh mục nguyên liệu, nhà cung cấp, kho hàng, nhập xuất tồn, sản xuất, kiểm nghiệm chất lượng và truy xuất nguồn gốc sản phẩm.

Hệ thống hoạt động dựa trên mô hình quản lý theo lô hàng (Batch Management). Mỗi lô nguyên liệu hoặc thành phẩm có một mã định danh riêng. Các hoạt động nhập kho, xuất kho, giữ chỗ nguyên liệu, sản xuất và kiểm nghiệm đều được liên kết với mã lô tương ứng.

Quy trình hoạt động tổng quát của hệ thống gồm các bước:

- Quản lý danh mục nguyên liệu, nhà cung cấp, kho và tài khoản người dùng.
- Tiếp nhận nguyên liệu và tạo lô hàng nhập kho.
- Kiểm tra chất lượng nguyên liệu đầu vào.
- Lập kế hoạch và tạo lệnh sản xuất.
- Giữ chỗ nguyên liệu cho từng lệnh sản xuất.
- Xuất nguyên liệu và ghi nhận quá trình sản xuất.
- Kiểm nghiệm chất lượng sản phẩm sau sản xuất.
- Phê duyệt và giải phóng lô hàng.
- Quản lý tồn kho và truy xuất nguồn gốc khi có sự cố.

2. Thuật toán nhập nguyên liệu vào kho

Khi nhà máy nhập nguyên liệu từ nhà cung cấp, hệ thống thực hiện việc kiểm tra thông tin nguyên liệu, nhà cung cấp và kho tiếp nhận.

Đầu tiên, hệ thống tìm mã nguyên liệu trong bảng materials để xác định nguyên liệu cần nhập. Tiếp theo, hệ thống kiểm tra nhà cung cấp trong bảng suppliers và kho nhận hàng trong bảng warehouses.

Sau khi thông tin hợp lệ, hệ thống tạo một bản ghi mới trong bảng stock_batches để đại diện cho lô hàng vừa nhập. Mỗi lô sẽ có mã lô riêng, số lượng, nhà cung cấp, kho lưu trữ, ngày sản xuất và hạn sử dụng.

Tiếp theo, hệ thống tạo một bản ghi trong bảng stock_movements với movement_type là IN để ghi nhận giao dịch nhập kho.

Ví dụ: Nhà máy nhập 1.000 kg nguyên liệu quế. Hệ thống tạo lô hàng Q001 với số lượng 1.000 kg và ghi nhận một giao dịch nhập tương ứng.


......................
Công thức tính tồn kho:

Tồn kho = Tổng số lượng nhập - Tổng số lượng xuất.

Hệ thống quản lý tồn kho theo từng lô riêng biệt, giúp xác định chính xác số lượng còn lại của từng lô hàng.

3. Thuật toán giữ chỗ nguyên liệu cho sản xuất

Khi người dùng tạo lệnh sản xuất, hệ thống cần kiểm tra xem kho có đủ nguyên liệu để thực hiện hay không.

Hệ thống sử dụng bảng material_reservations để ghi nhận số lượng nguyên liệu được giữ chỗ cho từng lệnh sản xuất.

Khác với xuất kho, giữ chỗ chỉ đánh dấu một phần nguyên liệu đã được dành cho một mẻ sản xuất, chưa làm giảm số lượng tồn kho vật lý.

Công thức tính tồn kho khả dụng:

Tồn kho khả dụng = Tồn kho vật lý - Số lượng đang được giữ chỗ.

Ví dụ: Kho có 1.000 kg nguyên liệu, trong đó 600 kg được giữ cho một lệnh sản xuất. Khi đó, số lượng còn có thể sử dụng cho các lệnh khác là:

1.000 - 600 = 400 kg.

Nếu số lượng khả dụng lớn hơn hoặc bằng số lượng nguyên liệu cần thiết, hệ thống cho phép tạo yêu cầu giữ chỗ. Ngược lại, hệ thống thông báo không đủ nguyên liệu.

Khi mẻ sản xuất bắt đầu, phần nguyên liệu đã giữ chỗ được chuyển sang trạng thái consumed. Đồng thời, hệ thống ghi nhận lượng nguyên liệu thực tế đã sử dụng trong bảng production_material_usages và tạo phiếu xuất kho trong bảng stock_movements.

Như vậy, thuật toán này giúp tránh tình trạng nhiều lệnh sản xuất cùng sử dụng một lượng nguyên liệu vượt quá số lượng thực tế trong kho.

4. Thuật toán quản lý lệnh sản xuất

Bảng production_orders là bảng trung tâm quản lý các lệnh sản xuất của nhà máy.

Khi tạo một lệnh sản xuất mới, hệ thống ghi nhận mã mẻ, sản phẩm cần sản xuất, số lượng kế hoạch, người tạo và thời gian tạo.

Mỗi lệnh sản xuất sẽ trải qua các trạng thái:

- draft: Lệnh sản xuất mới được tạo, chưa được phê duyệt.
- approved: Lệnh sản xuất đã được người có quyền phê duyệt.
- running: Mẻ sản xuất đang được thực hiện.
- done: Mẻ sản xuất đã hoàn thành.
- cancelled: Lệnh sản xuất đã bị hủy.

Trong quá trình sản xuất, hệ thống phối hợp nhiều bảng để ghi nhận thông tin.

Bảng production_material_usages lưu lại các lô nguyên liệu đã sử dụng và số lượng thực tế đã lấy.

Bảng operation_records lưu các thông số kỹ thuật trong quá trình vận hành như nhiệt độ, áp suất, nhiệt đỉnh và hàm lượng trans-cinnamaldehyde.

Bảng mixing_reports lưu thông tin về công thức phối trộn, các lô nguyên liệu đầu vào và khối lượng đã trộn.

Khi quá trình sản xuất hoàn thành, hệ thống cập nhật sản lượng thực tế vào actual_qty và chuyển trạng thái lệnh sản xuất thành done.

Sau đó, hệ thống tạo một lô thành phẩm mới trong bảng stock_batches. Mã lô thành phẩm được liên kết với lệnh sản xuất thông qua output_batch_id.

Đồng thời, lô thành phẩm lưu source_order_id để xác định nó được tạo ra từ lệnh sản xuất nào.

Cơ chế này giúp hệ thống truy xuất được nguồn gốc của từng lô thành phẩm.

5. Thuật toán kiểm nghiệm chất lượng

Hệ thống sử dụng bảng lab_tests để lưu kết quả kiểm nghiệm nguyên liệu và thành phẩm.

Mỗi lần kiểm nghiệm sẽ tạo một bản ghi mới, bao gồm loại phép thử, dữ liệu sắc ký, chỉ số cacbon-14, hàm lượng trans-cinnamaldehyde và kết quả kiểm nghiệm.

Kết quả kiểm nghiệm có ba trạng thái chính:

- pending: Chưa có kết luận.
- pass: Kết quả đạt yêu cầu.
- fail: Kết quả không đạt yêu cầu.

Khi có kết quả kiểm nghiệm, hệ thống kiểm tra trạng thái của kết quả và cập nhật thông tin chất lượng tương ứng trên lô hàng nếu nghiệp vụ yêu cầu.

Ví dụ: Nếu kết quả kiểm tra cacbon-14 đạt yêu cầu, hệ thống cập nhật giá trị c14 vào cột ccp1_c14 và trạng thái ccp1_status trên bảng stock_batches.

Nếu kết quả không đạt, hệ thống có thể tạo hồ sơ khắc phục trong bảng corrective_actions để theo dõi nguyên nhân và phương án xử lý.

Đối với dữ liệu sắc ký, hệ thống sử dụng bảng gc_imports để lưu thông tin file đã nhập. Các kết quả đo được lưu riêng trong bảng lab_tests.

Cách tổ chức này giúp quản lý được cả thông tin file gốc và dữ liệu kiểm nghiệm được trích xuất từ file.

6. Thuật toán phê duyệt và giải phóng lô hàng

Sau khi hoàn thành kiểm nghiệm, lô hàng cần được xem xét và phê duyệt trước khi được phép sử dụng theo quy trình chất lượng của nhà máy.

Hệ thống sử dụng bảng quality_approvals để lưu thông tin gửi duyệt và kết quả phê duyệt.

Quy trình thực hiện như sau:

Bước 1: Phòng kiểm nghiệm hoàn thành các phép thử cần thiết.

Bước 2: Hệ thống tạo phiếu phê duyệt trong bảng quality_approvals.

Bước 3: Người có quyền thuộc bộ phận an toàn thực phẩm tiếp nhận và xem xét hồ sơ.

Bước 4: Người có quyền đưa ra quyết định phê duyệt hoặc từ chối.

Bước 5: Hệ thống cập nhật kết quả vào cột decision và cập nhật trạng thái chất lượng tương ứng trên bảng stock_batches.

Nếu lô được chấp nhận, trạng thái quality_status có thể chuyển thành released.

Nếu lô bị từ chối, trạng thái quality_status chuyển thành rejected.

Mỗi lần thay đổi trạng thái, hệ thống ghi nhận một bản ghi mới trong bảng batch_status_histories để lưu lại trạng thái cũ, trạng thái mới, lý do thay đổi, người thực hiện và thời gian thực hiện.

Nhờ vậy, hệ thống có thể kiểm tra toàn bộ lịch sử chất lượng của một lô hàng.

7. Thuật toán truy xuất nguồn gốc sản phẩm (Recall)

Đây là một trong những chức năng quan trọng nhất của hệ thống Oxeyns.

Khi phát hiện một lô nguyên liệu có vấn đề về chất lượng, nhà máy cần xác định những mẻ sản xuất đã sử dụng nguyên liệu đó và những lô thành phẩm có liên quan.

Hệ thống thực hiện truy xuất dựa trên các bảng stock_batches, production_material_usages, production_orders và recall_simulations.

Quy trình truy xuất như sau:

Bước 1: Người dùng chọn mã lô nguyên liệu cần truy xuất.

Bước 2: Hệ thống tìm kiếm trong bảng production_material_usages để xác định những mẻ sản xuất đã sử dụng lô nguyên liệu này.

Bước 3: Từ mã lệnh sản xuất, hệ thống truy xuất thông tin tương ứng trong bảng production_orders.

Bước 4: Hệ thống lấy output_batch_id để xác định các lô thành phẩm được tạo ra từ những mẻ sản xuất đó.

Bước 5: Tổng hợp danh sách các lô thành phẩm bị ảnh hưởng.

Bước 6: Lưu kết quả truy xuất vào bảng recall_simulations dưới dạng JSON trong cột result_json.

Ví dụ: Lô nguyên liệu Q001 được sử dụng trong hai mẻ PO001 và PO002. Mẻ PO001 tạo ra lô thành phẩm TP001, còn mẻ PO002 tạo ra lô thành phẩm TP002.

Khi truy xuất Q001, hệ thống xác định được hai lô thành phẩm TP001 và TP002 có liên quan.

Điểm đặc biệt là chức năng recall_simulations chỉ thực hiện mô phỏng truy xuất, không làm thay đổi số lượng tồn kho hoặc trạng thái chất lượng của các lô hàng.

8. Thuật toán quản lý sự cố và khắc phục (CAPA)

Khi phát hiện lỗi trong quá trình sản xuất hoặc kiểm nghiệm, hệ thống sử dụng bảng corrective_actions để quản lý hồ sơ khắc phục.

Mỗi hồ sơ có thể liên kết với một đối tượng nguồn thông qua entity_type và entity_id.

Ví dụ: Hồ sơ có thể được tạo từ một kết quả kiểm nghiệm không đạt, một bản ghi vận hành hoặc một lô hàng.

Quy trình xử lý gồm các trạng thái:

- open: Hồ sơ mới được mở.
- investigating: Đang điều tra nguyên nhân.
- action_pending: Đang chờ thực hiện biện pháp khắc phục.
- verification: Đang xác minh kết quả xử lý.
- closed: Hồ sơ đã được đóng.

Trong quá trình xử lý, người phụ trách sẽ xác định nguyên nhân gốc rễ, ghi nhận biện pháp khắc phục, thời hạn hoàn thành và kết quả xác minh.

Hệ thống hỗ trợ các hướng xử lý như kiểm nghiệm lại, làm lại, loại bỏ hoặc chấp nhận sử dụng theo quyết định được phê duyệt.

Thuật toán này giúp nhà máy quản lý sự cố một cách có hệ thống và lưu lại đầy đủ lịch sử xử lý.

9. Các thuật toán hỗ trợ khác

Ngoài những thuật toán nghiệp vụ chính, hệ thống còn có một số chức năng hỗ trợ.

Thuật toán cảnh báo tồn kho thấp:

Hệ thống tính toán số lượng tồn khả dụng của từng nguyên liệu và so sánh với giá trị min_stock trong bảng materials. Nếu tồn khả dụng thấp hơn mức tối thiểu, hệ thống phát cảnh báo để người quản lý có kế hoạch nhập thêm hàng.

Thuật toán cảnh báo hết hạn:

Hệ thống sử dụng expiry_date trong bảng stock_batches để xác định những lô hàng sắp hết hạn hoặc đã hết hạn, từ đó hỗ trợ quản lý và ưu tiên sử dụng các lô phù hợp.

Thuật toán chống nhập file trùng:

Khi người dùng nhập file sắc ký, hệ thống tạo mã băm SHA256 của nội dung file và lưu vào bảng gc_imports. Nếu mã SHA256 đã tồn tại, hệ thống có thể phát hiện file đã được nhập trước đó và ngăn việc nhập trùng.

Thuật toán phân quyền:

Hệ thống kiểm tra role và is_active trong bảng users để xác định người dùng có được đăng nhập và thực hiện chức năng tương ứng hay không.

Thuật toán ghi nhật ký:

Mỗi thao tác quan trọng của người dùng được ghi vào bảng audit_logs, bao gồm người thực hiện, hành động, đối tượng bị tác động và thời gian thực hiện.

10. Các nguyên tắc quan trọng trong quá trình vận hành

Để đảm bảo dữ liệu chính xác và hệ thống hoạt động ổn định, cần đảm bảo một số nguyên tắc sau:

Thứ nhất, không cho phép xuất kho vượt quá số lượng tồn khả dụng. Trước khi xuất, hệ thống phải kiểm tra số lượng thực tế còn lại sau khi trừ các phần đang được giữ chỗ.

Thứ hai, không cho phép nhiều lệnh sản xuất giữ chỗ vượt quá số lượng nguyên liệu thực tế trong kho. Việc kiểm tra và cập nhật giữ chỗ cần được thực hiện an toàn trong các giao dịch database.

Thứ ba, phải kiểm tra trạng thái chất lượng của lô trước khi cho phép sử dụng trong sản xuất. Những lô chưa được giải phóng không được tự động coi là đủ điều kiện sử dụng.

Thứ tư, phải kiểm tra quyền người dùng trước khi thực hiện các thao tác quan trọng như phê duyệt, giải phóng lô hoặc thay đổi trạng thái sản xuất.

Thứ năm, các nghiệp vụ nhập kho, xuất kho và sản xuất phải được liên kết với đúng mã lô để đảm bảo khả năng truy xuất nguồn gốc.

11. Kết luận

Database Oxeyns được thiết kế theo hướng quản lý toàn bộ quy trình sản xuất và kiểm soát chất lượng của nhà máy.

Thuật toán cốt lõi của hệ thống dựa trên việc quản lý dữ liệu theo từng lô hàng. Mỗi lô có thông tin riêng về nguyên liệu, số lượng, nhà cung cấp, kho lưu trữ, trạng thái chất lượng và lịch sử sử dụng.

Trong quá trình sản xuất, hệ thống ghi nhận nguyên liệu đầu vào, thông số vận hành, kết quả phối trộn và sản phẩm đầu ra. Các dữ liệu này được liên kết thông qua mã lô và mã lệnh sản xuất.

Bên cạnh đó, hệ thống còn quản lý quy trình kiểm nghiệm, phê duyệt chất lượng, xử lý sự cố và mô phỏng thu hồi sản phẩm.

Điểm nổi bật của database Oxeyns là khả năng truy xuất nguồn gốc hai chiều. Từ một lô nguyên liệu, nhà máy có thể xác định những mẻ sản xuất và lô thành phẩm đã sử dụng nguyên liệu đó. Ngược lại, từ một lô thành phẩm, nhà máy có thể truy ngược về mẻ sản xuất và các lô nguyên liệu đầu vào.

Nhìn chung, ba thuật toán quan trọng nhất của hệ thống là thuật toán quản lý tồn kho và giữ chỗ nguyên liệu, thuật toán quản lý trạng thái chất lượng và phê duyệt lô hàng, và thuật toán truy xuất nguồn gốc từ nguyên liệu đầu vào đến thành phẩm đầu ra.

Ba thuật toán này tạo thành nền tảng giúp Oxeyns quản lý hoạt động sản xuất, kiểm soát chất lượng và đảm bảo khả năng truy xuất nguồn gốc trong nhà máy.