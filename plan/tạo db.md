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
