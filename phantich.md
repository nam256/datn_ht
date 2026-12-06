# Phân tích cơ sở dữ liệu Oxeyns

Hệ thống dùng **PostgreSQL 16** khi chạy Docker (`docker-compose.yml`). Database tên `oxeyns`, user `oxeyns`, schema `public`. Ứng dụng không viết SQL tay để tạo bảng: SQLAlchemy khai báo model trong `backend/app/models.py`, Alembic tạo và nâng cấp schema.

Khi chạy dev không Docker, mặc định là file SQLite `backend/oxeyns.db` (`database_url` trong `backend/app/config.py`). Cùng một bộ bảng. Tài liệu này mô tả schema trên PostgreSQL.

Ngoài 20 bảng nghiệp vụ còn bảng hệ thống `alembic_version` (Alembic ghi revision đã chạy, hiện head là `a1b2c3d4e5f6`).

## Bảng nào phục vụ chức năng nào

| Bảng | Tạo ra để | Chức năng trên giao diện |
|------|-----------|--------------------------|
| `users` | Tài khoản, mật khẩu băm, vai trò | Đăng nhập, hồ sơ, phân quyền |
| `materials` | Danh mục vật tư (NVL / BTP / TP) | Tồn kho, nhập, sản xuất, YCMH |
| `suppliers` | Nhà cung cấp | Nhập kho (gắn vào lô) |
| `warehouses` | Kho | Nhập kho, FEFO, tồn theo kho |
| `stock_batches` | **Một lô hàng** — trung tâm của hệ thống | Tồn kho, hộ chiếu lô, QR, giải phóng |
| `stock_movements` | Mỗi lần cộng/trừ số lượng của một lô | Nhập kho, xuất kho, sản xuất tiêu hao / nhập thành phẩm |
| `purchase_requests` | Phiếu xin mua khi sắp hết hàng | Yêu cầu mua hàng |
| `production_orders` | Một mẻ / lệnh sản xuất | Sản xuất |
| `material_reservations` | Giữ chỗ lô cho mẻ đã duyệt, chưa chạy | Sản xuất (duyệt mẻ), tồn khả dụng |
| `production_material_usages` | Lô nào, bao nhiêu kg, đã đổ vào mẻ nào | Truy xuất, mô phỏng thu hồi |
| `operation_records` | Thông số vận hành, CCP2 | Sản xuất, giám sát HACCP |
| `mixing_reports` | Biên bản phối trộn của mẻ | Sản xuất |
| `lab_tests` | Kết quả kiểm nghiệm (C14, GC, % t-CA) | Kiểm nghiệm |
| `gc_imports` | File CSV sắc ký đã nhập (chống nhập trùng) | Kiểm nghiệm — import GC |
| `batch_status_histories` | Nhật ký đổi trạng thái chất lượng của lô | Phê duyệt chất lượng |
| `quality_approvals` | Phiếu Lab gửi duyệt và chữ ký ATTP | Phê duyệt, chứng nhận PDF |
| `corrective_actions` | Hồ sơ CAPA (khắc phục) | Khắc phục sai lệch |
| `recall_simulations` | Một lần mô phỏng thu hồi (chỉ đọc, không trừ kho) | Truy xuất lô |
| `audit_logs` | Ai làm gì, trên bản ghi nào | Nhật ký thao tác |
| `assistant_query_logs` | Câu người dùng đã hỏi trợ lý | Trợ lý AI |

## Các bảng nối với nhau thế nào

Mọi thứ xoay quanh **lô** (`stock_batches`). Lô thuộc một vật tư, một kho, có thể thuộc một nhà cung cấp. Lô nguyên liệu đi vào mẻ sản xuất; mẻ tạo ra lô thành phẩm mới.

```mermaid
erDiagram
  users ||--o{ stock_movements : "created_by"
  users ||--o{ production_orders : "created_by / approved_by"
  users ||--o{ lab_tests : "created_by"
  users ||--o{ quality_approvals : "submitted_by / approved_by"
  users ||--o{ batch_status_histories : "changed_by"
  users ||--o{ corrective_actions : "created / verified / closed"
  users ||--o{ audit_logs : "user_id"
  users ||--o{ recall_simulations : "initiated_by"
  users ||--o{ assistant_query_logs : "user_id"
  users ||--o{ gc_imports : "imported_by"
  users ||--o{ purchase_requests : "created_by"

  materials ||--o{ stock_batches : "material_id"
  materials ||--o{ purchase_requests : "material_id"
  materials ||--o{ production_orders : "product_material_id"
  suppliers ||--o{ stock_batches : "supplier_id"
  warehouses ||--o{ stock_batches : "warehouse_id"

  stock_batches ||--o{ stock_movements : "batch_id"
  stock_batches ||--o{ material_reservations : "batch_id"
  stock_batches ||--o{ production_material_usages : "batch_id"
  stock_batches ||--o{ lab_tests : "batch_id"
  stock_batches ||--o{ batch_status_histories : "batch_id"
  stock_batches ||--o{ quality_approvals : "batch_id"
  stock_batches ||--o{ recall_simulations : "batch_id"
  stock_batches }o--o| production_orders : "source_order_id"

  production_orders ||--o{ material_reservations : "order_id"
  production_orders ||--o{ production_material_usages : "order_id"
  production_orders ||--o{ operation_records : "order_id"
  production_orders ||--o{ mixing_reports : "order_id"
  production_orders ||--o{ lab_tests : "order_id"
  production_orders ||--o{ stock_movements : "production_order_id"
  production_orders |o--o| stock_batches : "output_batch_id"
```

Hai chiều giữa mẻ và lô:

- `stock_batches.source_order_id` → mẻ đã **tạo ra** lô thành phẩm này.
- `production_orders.output_batch_id` → lô thành phẩm của mẻ. Khóa ngoại này tạo sau (`fk_production_orders_output_batch_id`) vì hai bảng trỏ lẫn nhau.

`production_material_usages.movement_id` trỏ phiếu xuất kho tương ứng khi mẻ bắt đầu chạy.

`corrective_actions` **không có khóa ngoại** tới bảng nguồn. Cột `source_type` + `source_id` (và cặp `entity_type` + `entity_id`, cùng giá trị khi hệ thống tự tạo) trỏ logic tới:

| `source_type` | Trỏ tới | Khi nào tạo |
|---------------|---------|-------------|
| `lab_test` | `lab_tests.id` | Kết quả kiểm nghiệm không đạt |
| `operation_record` | `operation_records.id` | CCP2 không đạt |
| `stock_batch` | `stock_batches.id` | ATTP từ chối lô |
| `inventory` | không gắn bản ghi | CAPA mẫu seed (cảnh báo hạn) |

## Luồng dữ liệu chính

1. **Danh mục.** `users`, `materials`, `suppliers`, `warehouses` là dữ liệu nền. Seed tạo 6 user demo, kho `KHO-NVL`, nhà cung cấp `NCC-001`, vật tư `NVL-QUE`, `TP-TCA`, `BTP-THO`.
2. **Nhập kho.** Tạo một dòng `stock_batches` (mã lô, số lượng, HSD, trạng thái `quarantine`) và một dòng `stock_movements` loại `IN`.
3. **Hold–Release.** Lab đổi `stock_batches.quality_status` theo chuỗi `quarantine → sampling → under_test → awaiting_release`. Mỗi bước thêm `batch_status_histories`. Khi gửi duyệt, thêm `quality_approvals`. ATTP ký `released` hoặc `rejected` trên phiếu đó. Chứng nhận PDF **không lưu trong database**: API dựng PDF từ lô + phiếu đã ký.
4. **Kiểm nghiệm.** `lab_tests` gắn `batch_id` (và có thể `order_id`). Chỉ số C14 đạt thì cập nhật luôn `stock_batches.ccp1_c14` / `ccp1_status`. File GC: một dòng `gc_imports` (hash SHA-256, không cho nhập lại cùng file) và các dòng `lab_tests`.
5. **Sản xuất.** `production_orders` (nháp → duyệt → chạy → xong). Duyệt thì `material_reservations` giữ chỗ. Tồn khả dụng = `stock_batches.quantity` trừ tổng reservation `active`. FEFO chỉ là câu truy vấn, không có bảng riêng. Chạy mẻ: reservation chuyển `consumed`, thêm `production_material_usages` + `stock_movements` OUT, rồi tạo lô thành phẩm và phiếu IN.
6. **Truy xuất / thu hồi.** Đi từ lô theo `production_material_usages` → mẻ → `production_orders.output_batch_id` để tìm lô thành phẩm phía sau. Kết quả ghi vào `recall_simulations.result_json`. Không đổi tồn, không đổi trạng thái chất lượng.
7. **Nhật ký.** Hầu hết thao tác ghi thêm `audit_logs`. Câu hỏi trợ lý ghi `assistant_query_logs`.

## Chi tiết từng bảng

### `users` — tài khoản

| Cột | Ý nghĩa |
|-----|---------|
| `id` | Khóa chính, các bảng khác trỏ về đây |
| `username` | Đăng nhập, unique |
| `password_hash` | Mật khẩu đã băm, không lưu plain text |
| `full_name` | Tên hiển thị |
| `role` | `admin`, `thu_kho`, `ky_thuat`, `lab`, `ql_nm`, `attp` |
| `is_active` | Còn được đăng nhập hay không |
| `avatar_url` | Đường dẫn ảnh (file nằm thư mục upload, không phải byte trong DB) |
| `created_at` | Lúc tạo |

### `materials` — vật tư

| Cột | Ý nghĩa |
|-----|---------|
| `code` | Mã, unique, ví dụ `NVL-QUE` |
| `name` | Tên |
| `type` | `NVL` nguyên liệu, `BTP` bán thành phẩm, `TP` thành phẩm |
| `unit` | Đơn vị, mặc định `kg` |
| `min_stock` | Ngưỡng tồn tối thiểu để cảnh báo / YCMH |
| `image_url` | Ảnh minh họa, cùng kiểu đường dẫn như avatar |
| `is_active` | Còn dùng trong danh mục hay không |

### `suppliers` — nhà cung cấp

`code`, `name`, `contact`, `is_active`. Gắn vào lô khi nhập kho (`stock_batches.supplier_id`, được phép null với lô thành phẩm nội bộ).

### `warehouses` — kho

`code`, `name`, `is_active`. Seed một kho `KHO-NVL`. Mọi lô bắt buộc thuộc một kho.

### `stock_batches` — lô hàng

Đây là bản ghi nghiệp vụ quan trọng nhất. Một mã lô (`batch_no`, unique) là một dòng.

| Cột | Ý nghĩa |
|-----|---------|
| `material_id` | Vật tư của lô |
| `supplier_id` | Nhà cung cấp; null nếu là lô sinh ra từ sản xuất |
| `warehouse_id` | Kho đang giữ |
| `quantity` | Tồn vật lý hiện tại (kg). Không phải số khả dụng |
| `ccp1_c14`, `ccp1_status` | Kết quả CCP1. `pending` / `pass` / `fail` |
| `quality_status` | Vị trí trong Hold–Release (xem dưới) |
| `mfg_date`, `expiry_date` | Ngày sản xuất, hạn dùng. FEFO sắp theo `expiry_date` |
| `source_order_id` | Mẻ đã tạo lô này, nếu là thành phẩm |
| `receipt_note` | Ghi chú phiếu nhập |
| `created_at` | Lúc tạo lô |

`quality_status`: `quarantine`, `sampling`, `under_test`, `awaiting_release`, `released`, `rejected`, `retest`.

Chỉ lô `released`, CCP1 `pass`, còn hạn, còn số lượng sau khi trừ giữ chỗ mới được FEFO đề xuất xuất.

### `stock_movements` — sổ nhập xuất

Mỗi dòng là một biến động, không sửa đè. `movement_type`: `IN` hoặc `OUT`. `batch_id` + `quantity` + `reference_no` (số phiếu). `production_order_id` có giá trị khi phiếu sinh ra từ mẻ. `notes`, `created_by_id`, `created_at`.

Tồn trên `stock_batches.quantity` là số hiện tại; sổ này là lịch sử vì sao số đó đổi.

### `purchase_requests` — yêu cầu mua hàng

`material_id`, `requested_qty`, `reason`, `status` (`pending`, `approved`, `ordered`, `cancelled`), `created_by_id`, `created_at`. Không có bảng đơn mua hay nhà cung cấp trên phiếu — chỉ là yêu cầu nội bộ.

### `production_orders` — lệnh / mẻ sản xuất

| Cột | Ý nghĩa |
|-----|---------|
| `order_no` | Số mẻ, unique |
| `product_material_id` | Vật tư thành phẩm dự kiến |
| `planned_qty`, `actual_qty` | Kế hoạch và thực tế |
| `status` | `draft`, `approved`, `running`, `done`, `cancelled` |
| `order_type` | `normal` hoặc `redistill` (chưng cất lại) |
| `output_batch_id` | Lô thành phẩm sau khi chạy xong |
| `approved_by_id`, `approved_at` | Quản lý nhà máy duyệt |
| `created_by_id`, `created_at` | Người lập |
| `started_at`, `finished_at` | Mốc chạy và kết thúc |

### `material_reservations` — giữ chỗ

`order_id`, `batch_id`, `quantity`, `status` (`active`, `consumed`, `released`), `created_at`, `updated_at`.

- `active`: mẻ đã duyệt, hàng đang bị giữ, chưa trừ tồn vật lý.
- `consumed`: mẻ đã chạy, đã xuất kho.
- `released`: trả giữ chỗ (hủy / không dùng).

### `production_material_usages` — định mức thực tế đã dùng

`order_id`, `batch_id`, `quantity`, `movement_id`. Đây là cạnh của cây truy xuất: lô nguyên liệu → mẻ → lô thành phẩm. Mô phỏng thu hồi đi theo bảng này, không đi theo reservation (reservation có thể đã đóng).

### `operation_records` — vận hành / CCP2

`order_id`, `step`, `temperature`, `pressure`, `t_top`, `t_ca_percent`, `ccp2_status`, `notes`, `created_by_id`, `created_at`. Một mẻ có nhiều bản ghi theo bước. CCP2 không đạt thì tạo CAPA `operation_record`.

### `mixing_reports` — biên bản phối trộn

`order_id`, `formula`, `input_batches` (chuỗi text, không phải khóa ngoại từng lô), `mixed_qty`, `notes`, `created_by_id`, `created_at`. Phục vụ hồ sơ mẻ, không tham gia tính tồn hay truy xuất tự động.

### `lab_tests` — kiểm nghiệm

| Cột | Ý nghĩa |
|-----|---------|
| `order_id` | Mẻ liên quan, có thể null |
| `batch_id` | Lô được thử, có thể null |
| `test_type` | Loại phép thử, ví dụ CCP1 / GC |
| `gc_data` | Dữ liệu thô dạng text |
| `c14` | Chỉ số C14 (CCP1) |
| `t_ca_percent` | % t-CA |
| `result_status` | `pending` / `pass` / `fail` |
| `created_by_id`, `created_at` | Người ghi và thời điểm |

Không đạt thì CAPA `lab_test`. Hộ chiếu lô đọc các dòng này để hiện CCP.

### `gc_imports` — lần import file GC

`filename`, `sha256` (unique — cùng nội dung file không nhập lần hai), `row_count`, `imported_by_id`, `created_at`. Các kết quả đo nằm ở `lab_tests`, không nằm từng dòng trong bảng này.

### `batch_status_histories` — lịch sử Hold–Release

`batch_id`, `from_status`, `to_status`, `reason`, `note`, `changed_by_id`, `changed_at`. Màn «Lịch sử» phê duyệt chất lượng đọc bảng này. Trạng thái hiện tại vẫn nằm trên `stock_batches.quality_status`.

### `quality_approvals` — phiếu trình và chữ ký

`batch_id`, `submitted_by_id` (Lab), `approved_by_id` (ATTP, null khi mới gửi), `decision` (`released` hoặc `rejected`), `submitted_at`, `signed_at`.

Một lô có thể có nhiều phiếu. Chứng nhận tải được khi lô đang `released` và có ít nhất một phiếu `decision = released`, đã có người ký và `signed_at`.

### `corrective_actions` — CAPA

| Cột | Ý nghĩa |
|-----|---------|
| `entity_type`, `entity_id` | Nguồn logic (không FK) |
| `title` | Tiêu đề hồ sơ |
| `source_type`, `source_id` | Cùng nguồn, có index để khỏi tạo trùng hồ sơ đang mở |
| `reason` | Lý do mở |
| `root_cause`, `action_taken` | Nguyên nhân và việc đã làm |
| `due_date` | Hạn |
| `disposition` | `retest`, `rework`, `reject`, `use_as_is` |
| `verification_note` | Ghi chú xác minh |
| `status` | `open` → `investigating` → `action_pending` → `verification` → `closed` |
| `created_by_id`, `verified_by_id`, `verified_at` | Người mở, người xác minh |
| `closed_by_id`, `closed_at` | Người đóng |
| `created_at` | Lúc mở |

`status` lưu dạng chuỗi, không phải enum PostgreSQL.

### `recall_simulations` — mô phỏng thu hồi

`batch_id` (lô gốc), `reason`, `initiated_by_id`, `duration_ms` (thời gian chạy, đo hiệu năng), `result_json` (danh sách lô và mẻ bị ảnh hưởng), `created_at`. Xuất CSV đọc lại JSON này.

### `audit_logs` — nhật ký thao tác

`user_id` (null nếu không gắn user), `action` (ví dụ `QUALITY_TRANSITION`, `QR_ISSUE`), `entity`, `entity_id` (chuỗi, thường là mã lô chứ không phải id số), `detail`, `created_at`. Bảng ghi thêm, không cập nhật nghiệp vụ.

### `assistant_query_logs` — nhật ký trợ lý

`user_id`, `question`, `tools_called` (text, công cụ đã gọi), `created_at`. Trợ lý chỉ đọc dữ liệu các bảng khác; bảng này chỉ lưu vết câu hỏi.

### `alembic_version` — phiên bản schema

Một dòng, cột `version_num`. Không phải dữ liệu nhà máy.

## Những thứ không có bảng

- **Mã QR và token quét.** Ảnh QR sinh lúc xem hộ chiếu. Token là JWT (hết hạn theo giờ), không có bảng token.
- **File chứng nhận PDF, biên bản HACCP, CSV tồn kho.** Sinh khi người dùng bấm tải.
- **File ảnh đại diện / ảnh vật tư.** Đĩa (`uploads/`), database chỉ giữ đường dẫn.
- **Phiên đăng nhập.** JWT, không có bảng session.
- **Tồn khả dụng.** Tính khi truy vấn: `stock_batches.quantity` − tổng `material_reservations` đang `active`.

## Kiểu enum trên PostgreSQL

SQLAlchemy `Enum(...)` mặc định tạo type enum của PostgreSQL, ví dụ vai trò user, loại vật tư, loại phiếu kho, trạng thái mẻ, trạng thái CCP.

Ba trường cố ý lưu **chuỗi** (`native_enum=False`), không tạo type enum: `stock_batches.quality_status`, `batch_status_histories.from_status` / `to_status`, `material_reservations.status`, `corrective_actions.disposition`. `corrective_actions.status` là `varchar(30)`.

Số lượng dùng `numeric(12,3)` (kg, 3 số lẻ). Nhiệt độ / áp suất / C14 dùng `numeric` với độ chính xác riêng trên từng cột.

## Migration

| Revision | Việc làm |
|----------|----------|
| `40c2b4a9e4fc` | Thêm các bảng QMS (CAPA, giữ chỗ, lịch sử trạng thái, phiếu duyệt, thu hồi, GC, trợ lý) nếu database cũ đã có `stock_batches` |
| `dcc79cce7fb4` | Database trống: tạo toàn bộ bảng từ model, rồi gắn FK `production_orders.output_batch_id` |
| `a1b2c3d4e5f6` | Thêm `users.avatar_url`, `materials.image_url` |

Docker chạy `alembic upgrade head` trước khi mở API.

---

# Danh sách câu hỏi ôn tập SQL – Database dự án Oxeyns

Đáp án bám schema trong `backend/app/models.py` và cách API ghi dữ liệu. Câu lý thuyết dùng ví dụ của chính dự án.

## 1. Kiến thức tổng quan về SQL và Database

**1. SQL là gì?**  
SQL (Structured Query Language) là ngôn ngữ làm việc với cơ sở dữ liệu quan hệ: tạo cấu trúc, thêm, sửa, xóa và truy vấn dữ liệu. Ví dụ lấy mã lô: `SELECT batch_no, quantity FROM stock_batches;`.

**2. PostgreSQL là gì?**  
PostgreSQL là hệ quản trị cơ sở dữ liệu quan hệ mã nguồn mở. Dự án dùng PostgreSQL 16 khi chạy Docker. Nó lưu bảng, khóa, transaction, enum và index.

**3. Tại sao dự án sử dụng PostgreSQL?**  
Docker Compose chạy Postgres để nhiều người dùng cùng lúc, có transaction, khóa dòng (`FOR UPDATE` khi giữ chỗ / chạy mẻ) và kiểu dữ liệu chặt. Máy dev không Docker thì dùng SQLite cho nhanh, cùng một bộ model.

**4. Database là gì?**  
Database là nơi lưu toàn bộ dữ liệu có cấu trúc của một hệ thống. Dự án có một database tên `oxeyns`.

**5. Table là gì?**  
Table (bảng) là một tập các dòng cùng cấu trúc, mô tả một loại đối tượng. Ví dụ `materials` chỉ chứa vật tư, `stock_batches` chỉ chứa lô hàng.

**6. Một bảng trong database gồm những thành phần nào?**  
Tên bảng, các cột (tên, kiểu, NULL hay không), dòng dữ liệu, khóa chính, khóa ngoại, ràng buộc UNIQUE, index, và đôi khi giá trị mặc định.

**7. Row và Column khác nhau như thế nào?**  
Column (cột) là một thuộc tính, ví dụ `batch_no`, `quantity`. Row (dòng) là một bản ghi đầy đủ, ví dụ một lô `NVL-001` với mọi cột của nó. Bảng có nhiều cột cố định và số dòng thay đổi theo dữ liệu.

**8. Primary Key là gì?**  
Primary Key (khóa chính) là cột (hoặc nhóm cột) xác định duy nhất một dòng, không trùng, không NULL. Mọi bảng nghiệp vụ của Oxeyns dùng `id` số nguyên tự tăng.

**9. Foreign Key là gì?**  
Foreign Key (khóa ngoại) là cột trỏ tới khóa chính của bảng khác. `stock_batches.material_id` trỏ `materials.id`: lô phải thuộc một vật tư đang tồn tại.

**10. UNIQUE là gì?**  
UNIQUE cấm hai dòng có cùng giá trị ở cột đó (NULL thường được phép lặp tùy hệ, nhưng các mã của dự án đều NOT NULL). Ví dụ `users.username`, `stock_batches.batch_no`, `gc_imports.sha256`.

**11. PRIMARY KEY và UNIQUE khác nhau thế nào?**  
Cả hai đều cấm trùng và đều tạo index. PRIMARY KEY chỉ có một trên mỗi bảng và không được NULL; nó là danh tính của dòng. UNIQUE có thể có nhiều cột, dùng cho mã nghiệp vụ trong khi `id` vẫn là khóa chính.

**12. NULL là gì?**  
NULL nghĩa là «không có giá trị», chưa biết hoặc không áp dụng. Khác với chuỗi rỗng. Ví dụ `stock_batches.supplier_id` NULL khi lô thành phẩm không có nhà cung cấp.

**13. NULL khác gì số 0?**  
0 là một số có thật: tồn bằng 0 kg. NULL là không có dữ liệu: chưa nhập hạn dùng, chưa có người ký. `SUM` bỏ qua NULL; `quantity` bằng 0 vẫn được cộng.

**14. Database quan hệ là gì?**  
Dữ liệu nằm trong các bảng và liên kết bằng khóa. Oxeyns không nhét mọi thứ vào một bảng: vật tư một bảng, lô một bảng, phiếu kho một bảng, nối bằng `material_id`, `batch_id`.

**15. Một database có thể chứa bao nhiêu bảng?**  
Không có giới hạn nhỏ kiểu «vài bảng». PostgreSQL chứa rất nhiều bảng trong một database. Oxeyns cố ý chỉ có 20 bảng nghiệp vụ cộng `alembic_version`.

**16. Một bảng có thể liên kết với nhiều bảng không?**  
Có. `stock_batches` trỏ tới `materials`, `suppliers`, `warehouses`, `production_orders`, và được `stock_movements`, `lab_tests`, `quality_approvals` trỏ ngược lại.

**17. Quan hệ một-một là gì?**  
Một dòng bên A ứng với tối đa một dòng bên B. Trong dự án, gần dạng này là `production_orders.output_batch_id`: một mẻ có tối đa một lô thành phẩm. Cột đó nullable nên mẻ nháp chưa có lô.

**18. Quan hệ một-nhiều là gì?**  
Một dòng cha, nhiều dòng con. Một vật tư có nhiều lô (`materials` 1 — n `stock_batches`). Một lô có nhiều phiếu nhập xuất. Đây là quan hệ chủ yếu của dự án.

**19. Quan hệ nhiều-nhiều là gì?**  
Nhiều dòng A gắn với nhiều dòng B, thường qua bảng trung gian. Mẻ và lô nguyên liệu là nhiều-nhiều: một mẻ dùng nhiều lô, một lô vào nhiều mẻ. Bảng nối là `production_material_usages` (lúc đã xuất) và `material_reservations` (lúc đang giữ chỗ).

**20. Tại sao cần thiết kế quan hệ giữa các bảng?**  
Để mỗi sự kiện chỉ lưu một chỗ, khỏi gõ lại tên vật tư trên mọi lô, và để truy xuất được «lô này của vật tư nào, do ai nhập, đã đi vào mẻ nào». Khóa ngoại còn chặn xóa vật tư khi vẫn còn lô.

## 2. Câu hỏi về cấu trúc Database dự án

**21. Database của dự án có bao nhiêu bảng?**  
20 bảng nghiệp vụ, thêm `alembic_version` của công cụ migration. Tổng 21 bảng trong schema `public`.

**22. Có những bảng nào trong hệ thống?**  
`users`, `materials`, `suppliers`, `warehouses`, `stock_batches`, `stock_movements`, `purchase_requests`, `production_orders`, `material_reservations`, `production_material_usages`, `operation_records`, `mixing_reports`, `lab_tests`, `gc_imports`, `batch_status_histories`, `quality_approvals`, `corrective_actions`, `recall_simulations`, `audit_logs`, `assistant_query_logs`, và `alembic_version`.

**23. Bảng nào quan trọng nhất trong hệ thống?**  
`stock_batches`. Hộ chiếu lô, tồn, CCP1, Hold–Release, QR, chứng nhận và truy xuất đều xuất phát từ một dòng lô.

**24. Bảng `users` dùng để làm gì?**  
Lưu tài khoản: `username`, `password_hash`, `full_name`, `role` (sáu vai trò), `is_active`, `avatar_url`. Mọi thao tác «ai làm» trỏ về `users.id`.

**25. Bảng `materials` dùng để làm gì?**  
Danh mục vật tư: mã, tên, loại `NVL` / `BTP` / `TP`, đơn vị, tồn tối thiểu, ảnh, còn dùng hay không.

**26. Bảng `suppliers` dùng để làm gì?**  
Danh mục nhà cung cấp (`code`, `name`, `contact`). Gắn vào lô khi nhập nguyên liệu.

**27. Bảng `warehouses` dùng để làm gì?**  
Danh mục kho. Seed một kho `KHO-NVL`. Mỗi lô bắt buộc có `warehouse_id`.

**28. Bảng `stock_batches` dùng để làm gì?**  
Một dòng là một lô: mã lô, vật tư, kho, nhà cung cấp, tồn vật lý, hạn, CCP1, trạng thái chất lượng, mẻ đã sinh ra lô (nếu có).

**29. Bảng `stock_movements` dùng để làm gì?**  
Sổ nhập xuất. Mỗi dòng là một lần cộng (`IN`) hoặc trừ (`OUT`) trên một lô, kèm số phiếu và người tạo.

**30. Bảng `purchase_requests` dùng để làm gì?**  
Phiếu yêu cầu mua nội bộ: vật tư, số lượng, lý do, trạng thái `pending` / `approved` / `ordered` / `cancelled`.

**31. Bảng `production_orders` dùng để làm gì?**  
Một mẻ sản xuất: số mẻ, thành phẩm dự kiến, số lượng kế hoạch và thực tế, trạng thái, người duyệt, lô đầu ra.

**32. Bảng `material_reservations` dùng để làm gì?**  
Giữ chỗ nguyên liệu cho mẻ đã duyệt nhưng chưa trừ tồn vật lý (khi `active`).

**33. Bảng `production_material_usages` dùng để làm gì?**  
Ghi lô nào, bao nhiêu kg, đã thực sự đổ vào mẻ nào, và phiếu xuất tương ứng. Cây truy xuất đi theo bảng này.

**34. Bảng `operation_records` dùng để làm gì?**  
Thông số từng bước vận hành của mẻ: nhiệt độ, áp suất, Tđỉnh, % t-CA, kết quả CCP2.

**35. Bảng `mixing_reports` dùng để làm gì?**  
Biên bản phối trộn của mẻ: công thức, danh sách lô dạng chữ, khối lượng đã trộn. Không dùng để tính tồn hay truy xuất tự động.

**36. Bảng `lab_tests` dùng để làm gì?**  
Kết quả kiểm nghiệm: loại phép thử, C14, % t-CA, dữ liệu GC, đạt hay không, gắn lô và/hoặc mẻ.

**37. Bảng `gc_imports` dùng để làm gì?**  
Ghi mỗi lần nhập file CSV sắc ký: tên file, hash SHA-256, số dòng, người nhập. Kết quả đo nằm ở `lab_tests`.

**38. Bảng `batch_status_histories` dùng để làm gì?**  
Nhật ký từng lần đổi `quality_status` của lô: từ trạng thái nào sang trạng thái nào, lý do, ai đổi, lúc nào.

**39. Bảng `quality_approvals` dùng để làm gì?**  
Phiếu Lab gửi ATTP duyệt và chữ ký điện tử (`decision`, `signed_at`). Chứng nhận PDF chỉ tải được khi có phiếu giải phóng đã ký.

**40. Bảng `corrective_actions` dùng để làm gì?**  
Hồ sơ CAPA: lý do, nguyên nhân, hành động, hạn, hướng xử lý, trạng thái từ mở đến đóng.

**41. Bảng `recall_simulations` dùng để làm gì?**  
Lưu một lần mô phỏng thu hồi: lô gốc, lý do, người chạy, thời gian chạy (ms), kết quả JSON. Không sửa tồn.

**42. Bảng `audit_logs` dùng để làm gì?**  
Nhật ký thao tác: ai, hành động, thực thể, mã thực thể, chi tiết, thời điểm. Màn nhật ký đọc bảng này.

**43. Bảng `assistant_query_logs` dùng để làm gì?**  
Lưu câu người dùng đã hỏi trợ lý AI và công cụ trợ lý đã gọi. Không chứa câu trả lời nghiệp vụ của kho.

**44. Bảng `alembic_version` dùng để làm gì?**  
Alembic ghi revision schema hiện tại (một dòng `version_num`). Không phải dữ liệu nhà máy.

**45. Tại sao hệ thống cần nhiều bảng khác nhau?**  
Mỗi bảng một việc: danh mục ổn định tách khỏi phát sinh (phiếu, kết quả lab, lịch sử). Nếu gộp vào một bảng sẽ lặp tên vật tư, khó khóa ngoại, và xóa một phiếu có thể kéo mất cả danh mục.

## 3. Câu hỏi về quan hệ giữa các bảng

**46. Bảng `materials` liên kết với `stock_batches` như thế nào?**  
Một-nhiều. `stock_batches.material_id` là khóa ngoại tới `materials.id`. Nhiều lô cùng một vật tư.

**47. Bảng `suppliers` liên kết với `stock_batches` như thế nào?**  
Một-nhiều, và được phép không có nhà cung cấp: `supplier_id` NULL. Lô nhập NVL thì có; lô thành phẩm nội bộ thường NULL.

**48. Bảng `warehouses` liên kết với `stock_batches` như thế nào?**  
Một-nhiều, bắt buộc. `stock_batches.warehouse_id` → `warehouses.id`.

**49. Bảng `stock_batches` liên kết với `stock_movements` như thế nào?**  
Một lô — nhiều phiếu. `stock_movements.batch_id` → `stock_batches.id`.

**50. Bảng `stock_batches` liên kết với `lab_tests` như thế nào?**  
Một lô — nhiều lần thử. `lab_tests.batch_id` → `stock_batches.id`, cột này được phép NULL nếu phép thử chỉ gắn mẻ.

**51. Bảng `stock_batches` liên kết với `production_material_usages` như thế nào?**  
Một lô có thể nằm trên nhiều dòng usage (nhiều mẻ, hoặc nhiều lần). `production_material_usages.batch_id` → `stock_batches.id`.

**52. Bảng `production_orders` liên kết với `material_reservations` như thế nào?**  
Một mẻ — nhiều dòng giữ chỗ (mỗi dòng một lô). `material_reservations.order_id` → `production_orders.id`.

**53. Bảng `production_orders` liên kết với `operation_records` như thế nào?**  
Một mẻ — nhiều bản ghi vận hành theo từng bước. `operation_records.order_id` → `production_orders.id`.

**54. Bảng `production_orders` liên kết với `mixing_reports` như thế nào?**  
Một mẻ — nhiều biên bản (hệ thống lấy bản mới nhất khi cần). `mixing_reports.order_id` → `production_orders.id`.

**55. Bảng `production_orders` liên kết với `lab_tests` như thế nào?**  
Tùy chọn, một-nhiều. `lab_tests.order_id` → `production_orders.id`, nullable.

**56. Bảng `users` liên kết với những bảng nào?**  
Các bảng ghi «ai làm»: `stock_movements`, `production_orders` (người tạo và người duyệt), `operation_records`, `mixing_reports`, `lab_tests`, `purchase_requests`, `batch_status_histories`, `quality_approvals` (người gửi và người ký), `corrective_actions` (tạo, xác minh, đóng), `recall_simulations`, `gc_imports`, `audit_logs`, `assistant_query_logs`.

**57. Một vật tư có thể có nhiều lô hàng không?**  
Có. Cùng `material_id`, khác `batch_no` và thường khác hạn dùng. FEFO chọn lô hết hạn sớm hơn.

**58. Một lô hàng có thể có nhiều lần nhập xuất không?**  
Có. Mỗi lần là một dòng `stock_movements`. Nhập kho ban đầu là `IN`. Xuất là `OUT`. Hủy mẻ đã chạy thì có thêm `IN` hoàn tồn.

**59. Một mẻ sản xuất có thể sử dụng nhiều lô nguyên liệu không?**  
Có. FEFO có thể tách một mẻ thành nhiều allocation, mỗi allocation một dòng `material_reservations` và sau đó một dòng `production_material_usages`.

**60. Một lô nguyên liệu có thể được sử dụng cho nhiều mẻ không?**  
Có, nếu còn tồn khả dụng. Mỗi mẻ một dòng usage / reservation riêng, không sửa đè dòng cũ.

**61. Tại sao `stock_batches` được xem là trung tâm của hệ thống?**  
Tồn, chất lượng, hạn, CCP1, chứng nhận, QR và đầu mối truy xuất đều treo trên `id` của lô. Các bảng khác hoặc mô tả lô, hoặc ghi việc đã xảy ra với lô.

**62. Tại sao `production_orders` và `stock_batches` tham chiếu qua lại?**  
Hai câu hỏi khác nhau. `source_order_id` trên lô: lô thành phẩm này do mẻ nào tạo. `output_batch_id` trên mẻ: mẻ này cho ra lô nào. Khóa ngoại `fk_production_orders_output_batch_id` tạo sau vì hai bảng trỏ lẫn nhau, không tạo cùng một lúc được.

**63. Khóa ngoại giúp giải quyết vấn đề gì?**  
Chặn dữ liệu mồ côi: không tạo lô với `material_id` không tồn tại, không xóa vật tư khi còn lô trỏ tới. Người đọc cũng biết cột nào là đường nối, không phải số tình cờ.

**64. Điều gì xảy ra nếu xóa một bản ghi đang được bảng khác tham chiếu?**  
PostgreSQL từ chối (mặc định NO ACTION / RESTRICT) vì model không khai báo `ON DELETE CASCADE`. Ví dụ xóa `materials` khi còn `stock_batches` sẽ lỗi khóa ngoại, dòng không mất.

**65. Tại sao `corrective_actions` không sử dụng khóa ngoại trực tiếp đến bảng nguồn?**  
Một hồ sơ CAPA có thể phát sinh từ kiểm nghiệm, từ CCP2, hoặc từ lô bị từ chối — ba bảng khác nhau. Một cột khóa ngoại chỉ trỏ được một bảng. Dự án dùng `source_type` + `source_id` (cùng giá trị ghi vào `entity_type` + `entity_id`). Đổi lại, database không tự kiểm tra id nguồn có tồn tại.

## 4. Câu hỏi về các câu lệnh SQL

**66. SELECT dùng để làm gì?**  
Đọc dữ liệu, không sửa. `SELECT batch_no, quantity FROM stock_batches WHERE quality_status = 'released';`

**67. INSERT dùng để làm gì?**  
Thêm dòng mới. Nhập kho là INSERT vào `stock_batches` và INSERT vào `stock_movements`.

**68. UPDATE dùng để làm gì?**  
Sửa cột của dòng đã có. Xuất kho UPDATE `stock_batches.quantity`. Đổi trạng thái chất lượng là UPDATE `quality_status` rồi INSERT lịch sử.

**69. DELETE dùng để làm gì?**  
Xóa dòng. Nghiệp vụ kho của Oxeyns hầu như không DELETE phiếu hay lô; sai thì ghi phiếu đảo. DELETE chủ yếu nguy hiểm với danh mục vì khóa ngoại.

**70. WHERE dùng để làm gì?**  
Lọc dòng trước khi trả về hoặc trước khi sửa. Không có WHERE, `UPDATE`/`DELETE` đụng cả bảng.

**71. ORDER BY dùng để làm gì?**  
Sắp xếp kết quả. FEFO dùng hạn tăng dần: `ORDER BY expiry_date ASC`.

**72. GROUP BY dùng để làm gì?**  
Gom các dòng cùng khóa rồi tính hàm gộp. Tồn theo vật tư: `GROUP BY material_id`.

**73. HAVING dùng để làm gì?**  
Lọc sau khi đã gom, trên giá trị tổng. `WHERE` lọc từng dòng trước khi gom. Ví dụ chỉ giữ vật tư có tổng tồn dưới ngưỡng.

**74. LIMIT dùng để làm gì?**  
Cắt số dòng trả về. Gợi ý mã lô trên màn truy xuất lấy tối đa 25 dòng.

**75. DISTINCT dùng để làm gì?**  
Bỏ các bộ giá trị trùng trong kết quả SELECT. Hữu ích khi JOIN làm lặp mã vật tư.

**76. LIKE dùng để làm gì?**  
So khớp chuỗi gần đúng. `WHERE batch_no LIKE 'NVL-%'` lấy mọi lô nguyên liệu theo tiền tố mã. `%` là phần bất kỳ.

**77. IN dùng để làm gì?**  
So với một danh sách. `WHERE quality_status IN ('released', 'rejected')`.

**78. BETWEEN dùng để làm gì?**  
Khoảng đóng, gồm hai đầu. `WHERE expiry_date BETWEEN CURRENT_DATE AND CURRENT_DATE + INTERVAL '30 days'` là lô hết hạn trong 30 ngày tới.

**79. AND và OR khác nhau thế nào?**  
AND đúng khi mọi vế đúng. OR đúng khi ít nhất một vế đúng. Xuất kho hợp lệ cần released AND CCP1 pass AND còn hạn. Nên ngoặc khi trộn AND với OR.

**80. ASC và DESC khác nhau thế nào?**  
ASC tăng dần (cũ → mới, nhỏ → lớn, hạn gần → hạn xa). DESC giảm dần. Mặc định ORDER BY là ASC. Nhật ký thường `created_at DESC` để thấy việc mới nhất.

**81. COUNT dùng để làm gì?**  
Đếm dòng. `SELECT COUNT(*) FROM stock_batches WHERE material_id = 1;` đếm số lô của vật tư.

**82. SUM dùng để làm gì?**  
Cộng một cột số. `SUM(quantity)` trên phiếu `IN` là tổng đã nhập.

**83. AVG dùng để làm gì?**  
Trung bình cộng. SPC trong ứng dụng tính mean theo kết quả lab; SQL tương ứng là `AVG(c14)`.

**84. MIN và MAX dùng để làm gì?**  
Giá trị nhỏ nhất và lớn nhất. Hạn thành phẩm của mẻ lấy HSD sớm nhất trong các lô nguyên liệu đã giữ: `MIN(expiry_date)`.

**85. COALESCE dùng để làm gì?**  
Lấy giá trị đầu tiên không NULL. Tồn chưa có lô nào thì `COALESCE(SUM(quantity), 0)` ra 0 thay vì NULL. Giữ chỗ cũng `COALESCE(SUM(...), 0)`.

**86. CASE WHEN dùng để làm gì?**  
Rẽ nhánh trong câu SQL. Khi cộng giữ chỗ, chỉ cộng dòng `active`: `CASE WHEN status = 'active' THEN quantity ELSE 0 END`.

**87. Subquery là gì?**  
Một câu SELECT nằm trong câu khác. Tồn khả dụng so sánh `quantity` với một SELECT tổng reservation của cùng `batch_id`.

**88. EXISTS là gì?**  
Đúng nếu subquery có ít nhất một dòng, không cần lấy dữ liệu đó ra. «Lô đã từng xuất» là `EXISTS (SELECT 1 FROM stock_movements m WHERE m.batch_id = b.id AND m.movement_type = 'OUT')`.

**89. IN và EXISTS khác nhau thế nào?**  
IN so một giá trị với một tập giá trị. EXISTS chỉ hỏi «có dòng không». EXISTS thường rõ hơn khi subquery tương quan theo từng lô, và không vướng NULL trong danh sách như IN.

**90. COUNT(*) và COUNT(column) khác nhau thế nào?**  
`COUNT(*)` đếm mọi dòng, kể cả cột khác đang NULL. `COUNT(supplier_id)` bỏ dòng có `supplier_id` NULL, nên số đó nhỏ hơn số lô nếu có lô thành phẩm không nhà cung cấp.

## 5. Câu hỏi về JOIN

**91. JOIN là gì?**  
Ghép dòng của hai bảng theo điều kiện, thường là khóa ngoại bằng khóa chính, để một câu SELECT có cả mã lô lẫn tên vật tư.

**92. Tại sao phải sử dụng JOIN?**  
Vì tên vật tư không nằm trên `stock_batches`, chỉ có `material_id`. Muốn hiện «NVL-001 — Tinh dầu quế» phải nối `materials`.

**93. INNER JOIN là gì?**  
Chỉ giữ các cặp có hai phía khớp. Lô không có vật tư (dữ liệu hỏng) sẽ biến mất. Lô bắt buộc có vật tư nên INNER JOIN `materials` là đủ.

**94. LEFT JOIN là gì?**  
Giữ mọi dòng bảng bên trái. Bên phải không khớp thì các cột đó NULL. Dùng cho nhà cung cấp vì `supplier_id` có thể NULL.

**95. RIGHT JOIN là gì?**  
Ngược LEFT: giữ mọi dòng bảng bên phải. Cùng một câu có thể viết thành LEFT JOIN bằng cách đổi thứ tự bảng. Dự án không phụ thuộc RIGHT JOIN.

**96. FULL JOIN là gì?**  
Giữ dòng của cả hai phía, chỗ không khớp để NULL. Dùng khi đối soát «có ở A mà không có ở B và ngược lại». Oxeyns không dùng FULL JOIN trong báo cáo.

**97. CROSS JOIN là gì?**  
Ghép mỗi dòng A với mọi dòng B, không điều kiện. N dòng × M dòng. Dễ thành tích Descartes nếu quên `ON`. Không dùng trong nghiệp vụ kho này.

**98. INNER JOIN và LEFT JOIN khác nhau thế nào?**  
INNER bỏ dòng không khớp. LEFT giữ dòng trái. Danh sách vật tư kể cả vật tư chưa có lô phải LEFT JOIN từ `materials` sang `stock_batches`.

**99. ON trong JOIN có ý nghĩa gì?**  
Điều kiện ghép, thường `a.khoa_ngoai = b.khoa_chinh`. Quên ON hoặc nối nhầm cột sẽ ra tích hoặc ra số liệu sai mà câu vẫn chạy.

**100. Một câu SQL có thể JOIN nhiều bảng không?**  
Có. Hộ chiếu lô nối lô + vật tư + kho + nhà cung cấp trong một SELECT.

**101. Bí danh bảng (Alias) là gì?**  
Tên ngắn đặt sau bảng: `stock_batches AS b`. Cột viết `b.batch_no`. Bắt buộc khi một bảng xuất hiện hai lần hoặc khi tên cột trùng.

**102. Tại sao cần đặt bí danh cho bảng?**  
Câu ngắn hơn, và hết mơ hồ khi hai bảng đều có `id`, `created_at`. `b.id` khác `m.id`.

**103. Điều gì xảy ra nếu JOIN sai điều kiện?**  
Câu không báo lỗi cú pháp nhưng số liệu sai: mỗi lô dính mọi vật tư, hoặc tổng tồn bị nhân lên. Phải nối đúng `batch.material_id = material.id`, không nối `batch.id = material.id`.

**104. Nếu hai bảng không có bản ghi khớp thì kết quả JOIN thế nào?**  
INNER JOIN ra rỗng. LEFT JOIN vẫn có dòng trái, cột phải NULL.

**105. Muốn lấy tên vật tư từ bảng `stock_batches` thì JOIN như thế nào?**

```sql
SELECT b.batch_no, m.code, m.name
FROM stock_batches AS b
INNER JOIN materials AS m ON m.id = b.material_id;
```

**106. Muốn lấy tên nhà cung cấp của từng lô thì JOIN như thế nào?**

```sql
SELECT b.batch_no, s.name AS nha_cung_cap
FROM stock_batches AS b
LEFT JOIN suppliers AS s ON s.id = b.supplier_id;
```

LEFT JOIN vì lô thành phẩm có thể không có nhà cung cấp.

**107. Muốn lấy thông tin lô, vật tư, kho và nhà cung cấp thì JOIN những bảng nào?**  
`stock_batches`, `materials`, `warehouses`, `suppliers`. Ba bảng đầu INNER JOIN; `suppliers` LEFT JOIN.

```sql
SELECT b.batch_no, m.name AS vat_tu, w.name AS kho, s.name AS ncc, b.quantity
FROM stock_batches AS b
INNER JOIN materials AS m ON m.id = b.material_id
INNER JOIN warehouses AS w ON w.id = b.warehouse_id
LEFT JOIN suppliers AS s ON s.id = b.supplier_id;
```

**108. Tại sao có trường hợp cần LEFT JOIN thay vì INNER JOIN?**  
Khi phía phải không bắt buộc. INNER JOIN `suppliers` sẽ làm mất mọi lô thành phẩm không có `supplier_id`. INNER JOIN `stock_batches` từ `materials` sẽ làm mất vật tư chưa từng nhập.

**109. Một bảng có thể JOIN với chính nó không?**  
Có, self-join, phải dùng hai bí danh. Oxeyns không mô hình cha-con trong cùng bảng lô; truy xuất đi qua `production_material_usages` và `production_orders`. Self-join vẫn là kỹ thuật SQL hợp lệ, ví dụ so hai lô cùng vật tư.

**110. JOIN có thể làm xuất hiện dữ liệu trùng lặp không?**  
Có. Một lô JOIN nhiều phiếu xuất sẽ lặp `quantity` của lô trên từng dòng phiếu. `SUM(b.quantity)` khi đó cộng tồn nhiều lần. Phải cộng trên bảng phiếu, hoặc gom trước rồi mới nối.

## 6. Câu hỏi về nhập kho và xuất kho

**111. Tồn kho hiện tại được lưu ở bảng nào?**  
`stock_batches.quantity` là tồn vật lý của từng lô. Không có cột tồn tổng trên `materials`; tổng là `SUM(quantity)`.

**112. Bảng `stock_movements` có nhiệm vụ gì?**  
Ghi lịch sử vì sao tồn đổi: loại IN/OUT, số lượng, số phiếu, mẻ liên quan nếu có, người tạo, thời điểm.

**113. `stock_batches` và `stock_movements` khác nhau thế nào?**  
`stock_batches` là trạng thái hiện tại của lô (một dòng, quantity bị sửa). `stock_movements` là nhật ký từng biến động (chỉ thêm dòng, không sửa số cũ).

**114. Khi nhập kho hệ thống thêm dữ liệu vào những bảng nào?**  
INSERT `stock_batches` (tồn bằng số vừa nhập, chất lượng ban đầu `quarantine`) và INSERT `stock_movements` loại `IN`, số phiếu dạng `PN...`. Thêm `audit_logs` hành động `RECEIPT`. Mỗi phiếu nhập là một lô mới, không cộng dồn vào lô cũ.

**115. Khi xuất kho hệ thống cập nhật những bảng nào?**  
UPDATE `stock_batches.quantity` (trừ đi), INSERT `stock_movements` loại `OUT` (phiếu `PX...`), INSERT `audit_logs` hành động `ISSUE`.

**116. `movement_type = IN` có ý nghĩa gì?**  
Phiếu làm tăng tồn: nhập mua, nhập thành phẩm sau mẻ, hoặc hoàn tồn khi hủy mẻ (phiếu `HT`).

**117. `movement_type = OUT` có ý nghĩa gì?**  
Phiếu làm giảm tồn: xuất kho hoặc xuất nguyên liệu cho mẻ đang chạy.

**118. Tại sao phải lưu lịch sử nhập xuất?**  
Để biết ai xuất, phiếu nào, lúc nào, phục vụ truy xuất và đối soát. Chỉ nhìn `quantity` hiện tại thì không giải thích được con số đó.

**119. Làm sao xem lịch sử nhập xuất của một lô?**

```sql
SELECT reference_no, movement_type, quantity, created_at
FROM stock_movements
WHERE batch_id = 1
ORDER BY created_at ASC, id ASC;
```

**120. Làm sao tính tổng lượng nhập của một lô?**

```sql
SELECT COALESCE(SUM(quantity), 0) AS tong_nhap
FROM stock_movements
WHERE batch_id = 1 AND movement_type = 'IN';
```

**121. Làm sao tính tổng lượng xuất của một lô?**

```sql
SELECT COALESCE(SUM(quantity), 0) AS tong_xuat
FROM stock_movements
WHERE batch_id = 1 AND movement_type = 'OUT';
```

**122. Làm sao tính lượng nhập trừ lượng xuất?**

```sql
SELECT
  COALESCE(SUM(CASE WHEN movement_type = 'IN' THEN quantity ELSE 0 END), 0)
  - COALESCE(SUM(CASE WHEN movement_type = 'OUT' THEN quantity ELSE 0 END), 0)
  AS ton_theo_so
FROM stock_movements
WHERE batch_id = 1;
```

Nếu sổ và `stock_batches.quantity` lệch nhau thì dữ liệu đã bị sửa tay hoặc có lỗi ghi nhận.

**123. Nếu chỉ cập nhật tồn kho mà không ghi lịch sử nhập xuất thì sao?**  
Màn tồn vẫn đúng lúc đó, nhưng không truy được phiếu, không biết ai xuất, và không đối soát được. API nhập/xuất luôn ghi cả hai trong một `commit`.

**124. Nếu xuất kho nhưng không cập nhật số lượng tồn thì sao?**  
Sổ bảo đã xuất, `quantity` vẫn còn. Người sau xuất tiếp trên số ảo, hàng thật không còn. Vì vậy trừ tồn và INSERT phiếu phải cùng một transaction.

**125. Nếu số lượng xuất lớn hơn số lượng tồn thì sao?**  
API từ chối, HTTP 400 «Tồn khả dụng của lô không đủ». Nó so với tồn khả dụng (tồn vật lý trừ giữ chỗ `active`), không chỉ so với `quantity`. Không INSERT phiếu, không trừ tồn.

**126. Nếu hai nhân viên cùng xuất một lô hàng thì có thể xảy ra lỗi gì?**  
Cả hai đọc cùng `quantity`, cả hai thấy đủ, cả hai trừ: tồn có thể âm hoặc bị trừ thiếu (lost update). API xuất kho kiểm tra rồi `commit`, nhưng không `SELECT … FOR UPDATE` trên lô. Gợi ý FEFO và lúc bắt đầu mẻ trên PostgreSQL có khóa dòng; phiếu xuất thường thì chưa.

**127. Làm thế nào để tránh xuất kho vượt số lượng tồn?**  
Trong một transaction: khóa dòng lô (`SELECT … FOR UPDATE`), đọc lại tồn khả dụng, chỉ trừ nếu đủ, ghi phiếu, rồi COMMIT. Ứng dụng đã kiểm tra đủ hàng trước khi trừ; khóa dòng là phần còn thiếu ở API xuất thường.

**128. Tại sao không nên xóa lịch sử xuất kho?**  
Xóa phiếu làm đứt đối soát và truy xuất. Sai số thì lập phiếu đảo (nhập lại hoặc xuất điều chỉnh), không DELETE dòng cũ.

**129. Làm sao kiểm tra một lô đã từng được xuất kho chưa?**

```sql
SELECT EXISTS (
  SELECT 1 FROM stock_movements
  WHERE batch_id = 1 AND movement_type = 'OUT'
) AS da_xuat;
```

**130. Làm sao thống kê tổng số lượng nhập và xuất theo từng vật tư?**

```sql
SELECT m.code,
  COALESCE(SUM(CASE WHEN sm.movement_type = 'IN' THEN sm.quantity END), 0) AS tong_nhap,
  COALESCE(SUM(CASE WHEN sm.movement_type = 'OUT' THEN sm.quantity END), 0) AS tong_xuat
FROM materials AS m
LEFT JOIN stock_batches AS b ON b.material_id = m.id
LEFT JOIN stock_movements AS sm ON sm.batch_id = b.id
GROUP BY m.id, m.code
ORDER BY m.code;
```

## 7. Câu hỏi về tồn kho và FEFO

**131. Tồn kho vật lý là gì?**  
Số kilogam đang ghi trên lô: `stock_batches.quantity`. Hàng đã giữ chỗ cho mẻ vẫn nằm trong số này cho đến khi mẻ chạy và xuất.

**132. Tồn kho khả dụng là gì?**  
Phần được phép xuất hoặc giữ chỗ thêm: tồn vật lý trừ các reservation còn `active`.

**133. Tồn kho vật lý và tồn kho khả dụng khác nhau thế nào?**  
Vật lý trả lời «trong kho còn bao nhiêu». Khả dụng trả lời «còn bao nhiêu chưa bị mẻ khác giữ». 500 kg vật lý, 200 kg đang giữ → khả dụng 300 kg.

**134. Tồn kho khả dụng được tính như thế nào?**  
`stock_batches.quantity - SUM(material_reservations.quantity)` với `status = 'active'` cùng `batch_id`. Không có reservation thì trừ 0.

**135. Bảng nào lưu số lượng giữ chỗ?**  
`material_reservations`, cột `quantity`, kèm `order_id`, `batch_id`, `status`.

**136. Bảng `material_reservations` có những trạng thái nào?**  
`active`, `consumed`, `released`.

**137. Trạng thái active có ý nghĩa gì?**  
Mẻ đã duyệt, số lượng đang bị giữ, tồn vật lý chưa trừ. Số này làm giảm tồn khả dụng.

**138. Trạng thái consumed có ý nghĩa gì?**  
Mẻ đã bắt đầu, hệ thống đã xuất đúng lượng giữ, đã trừ `quantity` và đã có phiếu OUT. Dòng này không còn bị trừ vào tồn khả dụng.

**139. Trạng thái released có ý nghĩa gì?**  
Đã nhả giữ chỗ. Hủy mẻ khi còn `active` thì chuyển sang `released`, không hoàn kho vì chưa trừ. Hủy mẻ khi đã `consumed` thì cộng lại tồn, ghi phiếu IN, rồi cũng đặt `released`.

**140. Tại sao chỉ tính reservation có trạng thái active?**  
`consumed` đã trừ vào tồn vật lý rồi; trừ thêm lần nữa sẽ tính thiếu hàng. `released` không còn giữ. Chỉ `active` là «đã hứa cho mẻ, chưa xuất».

**141. FEFO là gì?**  
First Expired, First Out: xuất trước lô hết hạn sớm nhất, để hàng cận date không nằm lại kho.

**142. FEFO khác FIFO như thế nào?**  
FIFO xuất lô nhập trước (`created_at` sớm). FEFO xuất lô hết hạn trước, dù nhập sau. Một lô nhập sau nhưng HSD ngắn vẫn được chọn trước.

**143. FEFO được thực hiện trong dự án như thế nào?**  
Hàm gợi ý lọc lô cùng vật tư, cùng kho, `released`, CCP1 `pass`, còn hạn hoặc không có hạn, còn khả dụng > 0. Sắp `expiry_date` tăng dần (lô không hạn xếp sau), rồi `created_at`, rồi `id`. Trên PostgreSQL có khóa các dòng lô đó khi gợi ý. Duyệt mẻ thì ghi reservation theo các dòng gợi ý này.

**144. FEFO có phải là một bảng trong database không?**  
Không. Là quy tắc sắp xếp khi truy vấn `stock_batches` và `material_reservations`. Không có bảng `fefo`.

**145. Tại sao FEFO sắp xếp theo `expiry_date ASC`?**  
ASC đưa ngày nhỏ hơn (hết hạn sớm hơn) lên trước. Xuất lô đó trước thì giảm hàng quá hạn còn nằm trong kho.

**146. Nếu hai lô có cùng hạn sử dụng thì hệ thống xử lý thế nào?**  
Sau `expiry_date` tới `created_at ASC`, rồi `id ASC`. Lô tạo trước, hoặc id nhỏ hơn, được lấy trước. Thứ tự này ổn định, không phụ thuộc thứ tự vật lý trên đĩa.

**147. Nếu lô còn hàng nhưng đã hết hạn thì có được xuất không?**  
Không. API xuất trả lỗi nếu `expiry_date` nhỏ hơn hôm nay. FEFO cũng loại lô đã quá hạn. Lô không ghi hạn (`NULL`) vẫn được xét và xếp sau các lô có hạn.

**148. Nếu lô đã released nhưng CCP1 fail thì có được xuất không?**  
Không. Điều kiện xuất gồm cả `ccp1_status = pass`. Released mà CCP1 fail là dữ liệu không đi cùng quy tắc gửi duyệt (gửi duyệt bắt CCP1 đạt), và API xuất vẫn chặn.

**149. Nếu lô chưa được kiểm nghiệm thì có được xuất không?**  
Không. `quality_status` còn `quarantine` / `sampling` / `under_test` thì chưa `released`. API xuất chỉ cho `released`. CCP1 còn `pending` cũng bị chặn.

**150. Làm sao tìm các lô đủ điều kiện xuất kho?**

```sql
SELECT b.batch_no, b.quantity
FROM stock_batches AS b
WHERE b.quality_status = 'released'
  AND b.ccp1_status = 'pass'
  AND b.quantity > 0
  AND (b.expiry_date IS NULL OR b.expiry_date >= CURRENT_DATE)
ORDER BY b.expiry_date ASC NULLS LAST, b.created_at ASC, b.id ASC;
```

Câu này chưa trừ giữ chỗ. Tồn khả dụng phải trừ thêm tổng reservation `active`.

## 8. Câu hỏi về sản xuất

**151. Bảng `production_orders` lưu thông tin gì?**  
Số mẻ, vật tư thành phẩm, số lượng kế hoạch và thực tế, trạng thái, loại mẻ (`normal` hoặc `redistill`), người tạo, người duyệt, thời điểm chạy và xong, lô đầu ra.

**152. Một lệnh sản xuất gồm những trạng thái nào?**  
`draft` (nháp), `approved` (đã duyệt, đã giữ chỗ), `running` (đang chạy, đã xuất NVL), `done` (xong, đã có lô thành phẩm), `cancelled` (đã hủy).

**153. `planned_qty` và `actual_qty` khác nhau thế nào?**  
`planned_qty` là số dự kiến lúc lập mẻ, dùng để tính giữ chỗ. `actual_qty` là số thành phẩm thực tế lúc hoàn thành, ghi vào tồn lô đầu ra. Có thể khác nhau.

**154. Một mẻ sản xuất có thể sử dụng nhiều lô nguyên liệu không?**  
Có. Một mẻ nhiều dòng `material_reservations` và nhiều dòng `production_material_usages`.

**155. Bảng `production_material_usages` lưu thông tin gì?**  
`order_id`, `batch_id`, `quantity` đã xuất cho mẻ, `movement_id` trỏ phiếu OUT. Đây là cạnh «lô này đã đi vào mẻ này».

**156. Bảng `material_reservations` và `production_material_usages` khác nhau thế nào?**  
Reservation là lời hứa lúc duyệt: hàng vẫn trong tồn vật lý, trạng thái đổi theo vòng đời. Usage chỉ xuất hiện khi đã xuất thật, và là nguồn truy xuất. Truy xuất không đọc reservation vì giữ chỗ có thể đã `released` mà không sản xuất.

**157. Khi duyệt mẻ sản xuất thì dữ liệu nào được tạo?**  
FEFO chọn các lô, INSERT `material_reservations` trạng thái `active`, UPDATE mẻ thành `approved`, ghi người duyệt và `approved_at`, ghi `audit_logs`. Chưa trừ `stock_batches.quantity`.

**158. Khi bắt đầu chạy mẻ sản xuất thì dữ liệu nào thay đổi?**  
Với mỗi reservation `active`: trừ tồn lô, INSERT phiếu OUT, INSERT `production_material_usages`, reservation chuyển `consumed`. Mẻ thành `running`, có `started_at`. Trên PostgreSQL các dòng reservation của mẻ bị khóa `FOR UPDATE`.

**159. Khi mẻ sản xuất hoàn thành thì lô thành phẩm được lưu ở đâu?**  
Một dòng mới trong `stock_batches` (mã dạng thành phẩm, `source_order_id` = mẻ, số lượng = `actual_qty`, CCP1 `pass`, chất lượng `awaiting_release`). `production_orders.output_batch_id` trỏ lô đó. Thêm phiếu IN, một dòng lịch sử trạng thái, một `quality_approvals` chờ ký, mẻ thành `done`.

**160. `output_batch_id` có ý nghĩa gì?**  
Trên `production_orders`: lô thành phẩm mà mẻ này đã tạo. NULL khi mẻ chưa hoàn thành.

**161. `source_order_id` có ý nghĩa gì?**  
Trên `stock_batches`: mẻ đã sản xuất ra lô này. NULL với lô nhập mua từ nhà cung cấp.

**162. Tại sao cần liên kết lô thành phẩm với mẻ sản xuất?**  
Để đi ngược từ thành phẩm về mẻ, rồi từ mẻ về từng lô nguyên liệu trong `production_material_usages`. Không có liên kết này thì thu hồi không biết thành phẩm nào sinh ra từ nguyên liệu lỗi.

**163. Nếu mẻ sản xuất bị hủy thì lượng giữ chỗ được xử lý thế nào?**  
Mẻ `done` không hủy được. Còn `active`: chỉ đổi reservation sang `released`, tồn vật lý không đổi. Đã `consumed`: cộng lại `quantity`, INSERT phiếu IN (số `HT...`), reservation sang `released`. Mẻ thành `cancelled`.

**164. Nếu mẻ sản xuất sử dụng ba lô nguyên liệu thì database ghi nhận ra sao?**  
Ba dòng `material_reservations` cùng `order_id`, khác `batch_id`. Khi chạy, ba phiếu OUT, ba dòng `production_material_usages`. Một lô thành phẩm duy nhất trỏ về mẻ.

**165. Bảng `operation_records` dùng để làm gì?**  
Lưu từng lần ghi vận hành khi mẻ đang `running`: bước, nhiệt, áp, Tđỉnh, % t-CA, `ccp2_status`. CCP2 fail thì mở CAPA và không cho hoàn thành mẻ.

**166. Bảng `mixing_reports` dùng để làm gì?**  
Lưu biên bản phối trộn (công thức, lô đầu vào dạng chữ, khối lượng). Hồ sơ kèm theo mẻ, không tham gia tính tồn.

**167. Một mẻ có thể có nhiều bản ghi vận hành không?**  
Có. Mỗi lần bấm ghi là một dòng `operation_records`. Hoàn thành mẻ cần ít nhất một dòng CCP2 `pass` và không có dòng `fail`.

**168. Làm sao truy vấn các thông số vận hành của một mẻ?**

```sql
SELECT step, t_top, t_ca_percent, ccp2_status, created_at
FROM operation_records
WHERE order_id = 1
ORDER BY created_at ASC, id ASC;
```

**169. Làm sao lấy danh sách nguyên liệu đã sử dụng cho một mẻ?**

```sql
SELECT b.batch_no, u.quantity
FROM production_material_usages AS u
INNER JOIN stock_batches AS b ON b.id = u.batch_id
WHERE u.order_id = 1;
```

**170. Làm sao kiểm tra một mẻ đã hoàn thành hay chưa?**

```sql
SELECT order_no, status, actual_qty, output_batch_id
FROM production_orders
WHERE order_no = 'ME-001';
```

`status = 'done'` và `output_batch_id` khác NULL nghĩa là đã hoàn thành và đã có lô thành phẩm.

## 9. Câu hỏi về kiểm nghiệm và chất lượng

**171. Bảng `lab_tests` dùng để làm gì?**  
Lưu từng kết quả kiểm nghiệm: loại thử, C14, % t-CA, dữ liệu GC thô, đạt/không đạt, người ghi, lô và mẻ liên quan.

**172. Một lô có thể có nhiều lần kiểm nghiệm không?**  
Có. Nhiều dòng `lab_tests` cùng `batch_id`. Không ghi đè kết quả cũ.

**173. `test_type` có ý nghĩa gì?**  
Chuỗi tên phép thử (ví dụ CCP1 hoặc GC), để phân biệt các dòng trong cùng bảng chứ không phải nhiều bảng cho từng loại máy.

**174. `result_status` có những trạng thái nào?**  
`pending`, `pass`, `fail`. Cùng bộ trạng thái CCP dùng cho CCP1 trên lô và CCP2 trên vận hành.

**175. CCP1 là gì trong hệ thống?**  
Điểm kiểm soát lúc kiểm nghiệm nguyên liệu, dựa trên chỉ số C14. Kết quả nằm trên lô (`ccp1_c14`, `ccp1_status`) và trên dòng `lab_tests`. Ngưỡng đạt tham chiếu trong đề tài là C14 = 13,50.

**176. CCP2 là gì trong hệ thống?**  
Điểm kiểm soát lúc sản xuất, trên bản ghi vận hành: nhiệt độ đỉnh và % t-CA. Ngưỡng đạt tham chiếu là Tđỉnh 108 và % t-CA 99,5.

**177. CCP1 và CCP2 khác nhau thế nào?**  
CCP1 gắn lô đầu vào, trước khi giải phóng và trước khi xuất. CCP2 gắn mẻ đang chạy, chặn hoàn thành mẻ nếu fail. Hai kết quả nằm hai bảng khác nhau.

**178. Kết quả CCP1 được lưu ở bảng nào?**  
Trên chính lô: `stock_batches.ccp1_c14` và `ccp1_status` là trạng thái hiện tại. Chi tiết từng lần đo nằm ở `lab_tests`.

**179. Kết quả CCP2 được lưu ở bảng nào?**  
`operation_records.ccp2_status`, kèm `t_top` và `t_ca_percent`. Không có cột CCP2 trên `stock_batches`.

**180. Nếu kết quả kiểm nghiệm không đạt thì hệ thống xử lý thế nào?**  
`lab_tests.result_status = fail` thì tạo `corrective_actions` với `source_type = 'lab_test'` nếu chưa có CAPA mở cho đúng kết quả đó. Lô không tự bị xóa.

**181. Bảng `quality_approvals` dùng để làm gì?**  
Một phiếu trình: ai gửi (`submitted_by_id`, `submitted_at`), ai ký (`approved_by_id`, `signed_at`), quyết định `released` hoặc `rejected`.

**182. Quy trình Hold–Release hoạt động như thế nào?**  
Lô nhập ở `quarantine`. Lab đi `sampling` → `under_test` → `awaiting_release` (bước này bắt CCP1 đạt và tạo phiếu duyệt), hoặc `rejected` / `retest`. Từ `retest` có thể về `under_test`. Chỉ ATTP (hoặc admin) chuyển `awaiting_release` thành `released` hoặc `rejected`, và bắt buộc có lý do cùng xác nhận. Mỗi bước ghi `batch_status_histories`.

**183. Các trạng thái của `quality_status` gồm những gì?**  
`quarantine`, `sampling`, `under_test`, `awaiting_release`, `released`, `rejected`, `retest`.

**184. Bảng `batch_status_histories` lưu thông tin gì?**  
`batch_id`, trạng thái cũ, trạng thái mới, lý do, ghi chú, người đổi, thời điểm. Trạng thái đang hiệu lực vẫn là cột trên `stock_batches`.

**185. Tại sao cần lưu lịch sử thay đổi trạng thái chất lượng?**  
Cột trên lô chỉ còn trạng thái cuối. Lịch sử trả lời ai đã gửi duyệt, ai đã ký, lúc nào, với lý do gì — yêu cầu của hồ sơ chất lượng, không sửa được bằng cách UPDATE đè.

**186. Bảng `corrective_actions` dùng để làm gì?**  
Theo dõi khắc phục: mở, điều tra, hành động, xác minh, đóng; kèm nguyên nhân, việc đã làm, hạn, hướng xử lý (`retest`, `rework`, `reject`, `use_as_is`).

**187. CAPA là gì?**  
Corrective and Preventive Action: hồ sơ hành động khắc phục sau một sự kiện không đạt, để việc xử lý có người chịu trách nhiệm và có trạng thái đóng.

**188. Những trường hợp nào có thể tạo CAPA?**  
Kiểm nghiệm fail (`lab_test`), CCP2 fail (`operation_record`), ATTP từ chối lô (`stock_batch`). Seed còn một CAPA mẫu `inventory` không gắn bản ghi nguồn.

**189. Tại sao CAPA sử dụng `source_type` và `source_id`?**  
Để một bảng trỏ được nhiều loại nguồn mà không cần ba khóa ngoại, và để không mở hai CAPA chưa đóng cho cùng một nguồn. Cặp này có index.

**190. Nhược điểm của việc liên kết logic thay vì khóa ngoại là gì?**  
Database không kiểm tra `source_id` có tồn tại, không chặn xóa dòng lab hay dòng vận hành khi CAPA còn trỏ tới, và không tự JOIN được — phần mềm phải tự chọn bảng theo `source_type`. Gõ sai chuỗi nguồn thì hồ sơ mồ côi.

**191. Bảng `gc_imports` dùng để làm gì?**  
Ghi nhận file GC đã nhập: tên file, hash, số dòng, người nhập. Các số đo chi tiết không nằm từng peak trong bảng này mà thành các `lab_tests`.

**192. SHA-256 có tác dụng gì khi nhập file GC?**  
Hash nội dung file. Cột `sha256` UNIQUE. Cùng một nội dung thì cùng hash, dù đổi tên file.

**193. Nếu nhập cùng một file GC hai lần thì sao?**  
Lần hai đụng UNIQUE trên `sha256`, hệ thống không tạo thêm kết quả trùng.

**194. Chứng nhận PDF có được lưu trong database không?**  
Không. API tạo PDF từ lô đang `released` và phiếu `quality_approvals` đã ký (`decision = released`, có người ký và `signed_at`). Tắt request là hết file, trừ khi người dùng tự tải về máy.

## 10. Câu hỏi về truy xuất nguồn gốc và thu hồi

**195. Truy xuất nguồn gốc là gì?**  
Đi từ một lô ra các lô và mẻ liên quan phía trước hoặc phía sau: nguyên liệu nào đã vào thành phẩm nào, và ngược lại.

**196. Hệ thống truy xuất nguồn gốc dựa trên những bảng nào?**  
`stock_batches`, `production_material_usages`, `production_orders` (qua `output_batch_id` và `source_order_id`), kèm `materials` để lấy tên. Mô phỏng lưu thêm vào `recall_simulations`.

**197. Làm sao biết một lô nguyên liệu đã được sử dụng trong những mẻ nào?**

```sql
SELECT o.order_no, u.quantity
FROM production_material_usages AS u
INNER JOIN production_orders AS o ON o.id = u.order_id
WHERE u.batch_id = 1;
```

**198. Làm sao tìm lô thành phẩm được tạo ra từ một mẻ?**

```sql
SELECT b.batch_no, b.quantity
FROM production_orders AS o
INNER JOIN stock_batches AS b ON b.id = o.output_batch_id
WHERE o.id = 1;
```

Cùng thông tin có thể đọc `stock_batches.source_order_id = 1`.

**199. Nếu một lô nguyên liệu không đạt thì làm sao tìm thành phẩm bị ảnh hưởng?**  
Từ lô đó, tìm mọi `production_material_usages`, ra các mẻ, rồi lấy `output_batch_id` của từng mẻ. Nếu thành phẩm lại là nguyên liệu của mẻ sau, lặp tiếp. Đó là việc `simulate_recall` làm, theo từng tầng `depth`.

**200. Một lô nguyên liệu có thể ảnh hưởng đến nhiều mẻ không?**  
Có. Một lô xuất cho nhiều mẻ thì mỗi mẻ một usage, mỗi mẻ có thể một lô thành phẩm. Thu hồi phải gom hết, không dừng ở mẻ đầu tiên.

**201. Một mẻ có thể sử dụng nhiều lô nguyên liệu không?**  
Có. Truy xuất ngược từ thành phẩm về mẻ sẽ thấy nhiều lô đầu vào, không chỉ một.

**202. Tại sao truy xuất phải dựa trên `production_material_usages`?**  
Vì đó là lượng đã xuất thật cho mẻ, có phiếu kho. Nó còn sau khi reservation đã `consumed`.

**203. Tại sao không dùng `material_reservations` để truy xuất?**  
Reservation `active` mới chỉ giữ chỗ, chưa sản xuất. `released` có thể là mẻ hủy, hàng không đi vào thành phẩm. Dùng reservation sẽ báo thu hồi nhầm những lô chưa thành sản phẩm.

**204. Bảng `recall_simulations` lưu thông tin gì?**  
Lô gốc, lý do, người chạy, thời gian tính bằng mili giây, và `result_json` (danh sách lô cùng mẻ bị ảnh hưởng).

**205. Mô phỏng thu hồi có làm thay đổi tồn kho không?**  
Không. Hàm chỉ đọc usages và ghi một dòng mô phỏng. `stock_batches.quantity` giữ nguyên.

**206. Mô phỏng thu hồi có thay đổi trạng thái chất lượng không?**  
Không. Không UPDATE `quality_status`, không tạo CAPA, không xuất kho.

**207. Nếu một mẻ sử dụng nhiều lô nguyên liệu thì truy xuất được thực hiện thế nào?**  
Đi xuôi từ một lô lỗi vẫn chỉ theo các usage của lô đó. Đi ngược từ thành phẩm thì một mẻ trả về tất cả usage của mẻ, tức nhiều lô nguyên liệu. Mô phỏng thu hồi trong code đi xuôi (downstream): lô gốc → mẻ đã dùng nó → thành phẩm của mẻ → mẻ sau nếu thành phẩm đó bị dùng tiếp.

**208. Kết quả mô phỏng thu hồi được lưu dưới dạng dữ liệu gì?**  
Chuỗi JSON trong cột `result_json` kiểu text, không phải bảng con từng lô bị ảnh hưởng.

**209. Làm sao xuất kết quả truy xuất ra CSV?**  
API đọc `recall_simulations.result_json`, parse JSON, rồi xuất CSV. Không có bảng CSV trong database.

**210. Truy xuất nguồn gốc giúp ích gì cho nhà máy?**  
Khi một lô nguyên liệu nghi ngờ, biết đúng những mẻ và thành phẩm cần giữ lại, trong thời gian ngắn (`duration_ms`), mà không đợi lục sổ giấy. Đây là yêu cầu của hồ sơ an toàn thực phẩm (truy xuất và thu hồi).

## 11. Câu hỏi về Transaction và bảo đảm dữ liệu

**211. Transaction là gì?**  
Một nhóm thao tác thành một đơn vị: hoặc mọi câu cùng thành công, hoặc không câu nào được giữ. Nhập kho INSERT lô và INSERT phiếu rồi mới `commit` một lần.

**212. COMMIT là gì?**  
Chốt transaction: các INSERT/UPDATE từ lúc bắt đầu đến giờ trở thành dữ liệu bền, người khác nhìn thấy. API gọi `db.commit()` sau khi ghi đủ lô, phiếu và nhật ký.

**213. ROLLBACK là gì?**  
Hủy mọi thay đổi chưa commit của transaction hiện tại. Duyệt mẻ mà FEFO không đủ hàng thì `db.rollback()` trước khi trả lỗi, để không giữ chỗ dở.

**214. ACID là gì?**  
Bốn tính chất transaction: Atomicity, Consistency, Isolation, Durability. PostgreSQL cung cấp chúng; ứng dụng phải đặt các bước liên quan trong cùng một transaction thì mới hưởng đủ.

**215. Atomicity có ý nghĩa gì?**  
Nguyên tử: không có trạng thái «đã tạo lô nhưng quên phiếu nhập». Lỗi giữa chừng thì rollback cả nhóm.

**216. Consistency có ý nghĩa gì?**  
Sau commit, dữ liệu thỏa ràng buộc: khóa ngoại đúng, UNIQUE không vỡ, tồn không bị API cố tình ghi âm vì đã kiểm tra trước. Database từ chối commit nếu vi phạm ràng buộc.

**217. Isolation có ý nghĩa gì?**  
Hai transaction đồng thời không đọc lẫn trạng thái dở của nhau theo mức cô lập đang dùng. Khóa dòng khi chạy mẻ giúp transaction kia không lấy cùng reservation `active`.

**218. Durability có ý nghĩa gì?**  
Sau COMMIT, sự cố điện không làm mất dữ liệu đã chốt. PostgreSQL ghi WAL trước khi báo commit xong.

**219. Nếu xảy ra lỗi giữa quá trình xuất kho thì xử lý thế nào?**  
Nếu lỗi xảy ra trước `commit`, session đóng hoặc rollback thì trừ tồn và phiếu OUT cùng biến mất. Nếu đã commit rồi mới lỗi ở bước khác (ví dụ gửi email — dự án không làm vậy) thì dữ liệu kho đã chốt. API xuất gói trừ tồn, INSERT phiếu và audit trong một commit.

**220. Tại sao nhập kho và ghi lịch sử cần được thực hiện nhất quán?**  
Lô và phiếu IN mô tả cùng một sự kiện. Thiếu một trong hai thì tồn và sổ lệch. Chúng nằm trong một transaction.

**221. Làm thế nào tránh hai nhân viên cùng xuất vượt số lượng tồn?**  
Khóa dòng lô trong transaction (`SELECT … FOR UPDATE`), kiểm tra tồn khả dụng trên số vừa khóa, trừ và ghi phiếu, rồi commit. Chạy mẻ đã khóa reservation trên PostgreSQL. API xuất kho thường mới kiểm tra bằng đọc thường, nên hai phiếu xuất đồng thời vẫn có thể lọt — đó là chỗ cần khóa nếu bảo vệ hội đồng.

**222. Khóa bản ghi (Row Lock) là gì?**  
Transaction giữ một dòng, transaction khác muốn sửa hoặc khóa dòng đó phải đợi. `with_for_update()` của SQLAlchemy sinh `FOR UPDATE`. Khóa hết khi commit hoặc rollback. Không khóa cả bảng.

**223. Database có thể xử lý nhiều người dùng cùng lúc không?**  
Có. PostgreSQL phục vụ nhiều kết nối. Mỗi request API mở một session, ghi xong thì commit và đóng. SQLite một file yếu hơn khi nhiều tiến trình ghi cùng lúc — đó là lý do bản chạy chung dùng Postgres.

**224. Nếu mất kết nối database giữa transaction thì điều gì xảy ra?**  
Transaction chưa commit bị hủy, không giữ một nửa phiếu. Client nhận lỗi, người dùng thao tác lại. Dữ liệu đã commit từ request trước vẫn còn.

**225. Tại sao cần kiểm tra dữ liệu trước khi COMMIT?**  
Ràng buộc database chặn khóa ngoại và UNIQUE, nhưng không biết quy tắc «không xuất lô chưa released» hay «CCP2 fail thì không hoàn thành mẻ». Những quy tắc đó nằm trong API, kiểm tra xong mới commit. Commit rồi muốn đảo phải có phiếu mới, không phải undo ngầm.

## 12. Câu hỏi về Index, View và chuẩn hóa

**226. Index là gì?**  
Cấu trúc tra cứu nhanh theo giá trị cột, giống mục lục, tách khỏi dữ liệu dòng. PostgreSQL dùng index để tìm `batch_no` mà không quét cả bảng.

**227. Index có tác dụng gì?**  
`WHERE`, `JOIN` và `ORDER BY` trên cột có index nhanh hơn khi bảng lớn. Khóa chính và UNIQUE luôn có index.

**228. Index có nhược điểm gì?**  
Mỗi INSERT/UPDATE/DELETE phải cập nhật index, tốn chỗ và chậm ghi hơn. Index thừa trên cột ít khi tìm thì có hại. Cột độ chọn thấp (ví dụ chỉ vài trạng thái) đôi khi không lợi bằng quét bảng nhỏ.

**229. Primary Key có tự tạo Index không?**  
Có. PostgreSQL tạo unique index cho khóa chính `id`. JOIN theo `batch_id = stock_batches.id` nhờ index này.

**230. UNIQUE có tạo chỉ mục không?**  
Có, unique index. `batch_no`, `username`, `materials.code`, `gc_imports.sha256` đều tra cứu nhanh và cấm trùng.

**231. View là gì?**  
Câu SELECT được đặt tên. Đọc view như đọc bảng, nhưng dữ liệu vẫn nằm ở bảng gốc, tính lại mỗi lần gọi. Oxeyns không tạo view trong database; báo cáo là truy vấn trong API.

**232. View khác Table như thế nào?**  
Table lưu dòng. View lưu định nghĩa câu hỏi. INSERT vào table là thêm dữ liệu thật. View thường chỉ để đọc (trừ view đơn giản một số hệ cho sửa).

**233. Materialized View là gì?**  
Kết quả SELECT được lưu thành dữ liệu thật, đọc nhanh, nhưng cũ đi cho đến khi REFRESH. Phù hợp báo cáo nặng. Dự án không dùng; tồn tính trực tiếp từ `stock_batches`.

**234. Normalization là gì?**  
Chuẩn hóa: tách dữ liệu để mỗi sự thật một chỗ, giảm lặp, phụ thuộc vào khóa. Đưa nhà cung cấp sang bảng riêng thay vì ghi tên nhà cung cấp trên từng lô là chuẩn hóa.

**235. Tại sao phải chuẩn hóa database?**  
Sửa tên nhà cung cấp một lần là xong mọi lô. Tách phiếu kho khỏi danh mục vật tư để xóa nhầm một thứ không xóa thứ kia, và để khóa ngoại có chỗ để trỏ.

**236. Chuẩn hóa giúp giảm vấn đề gì?**  
Trùng lặp, mâu thuẫn (cùng nhà cung cấp hai cách viết), dị thường khi thêm/sửa/xóa, và ô chứa nhiều giá trị (danh sách lô nhét trong một chuỗi — `mixing_reports.input_batches` là chỗ dự án cố ý chưa chuẩn hóa hết).

**237. Nếu lưu tên nhà cung cấp trực tiếp trong bảng lô thì có nhược điểm gì?**  
Đổi tên phải sửa mọi lô. Dễ lệch chính tả nên không gom được báo cáo. Không cấm được «nhà cung cấp không tồn tại» vì không còn khóa ngoại.

**238. Dữ liệu trùng lặp gây ra vấn đề gì?**  
Hai bản ghi cùng một sự thật mà khác giá trị: không biết tên nào đúng, sửa sót một chỗ, file GC nhập hai lần ra hai bộ kết quả lab. UNIQUE trên `sha256` và trên `batch_no` là cách chặn một phần.

**239. Làm thế nào để giảm trùng lặp dữ liệu?**  
Tách bảng danh mục, trỏ bằng id, đặt UNIQUE trên mã nghiệp vụ, và với quan hệ nhiều-nhiều thì dùng bảng nối thay vì nhét nhiều mã vào một cột.

**240. Database của dự án có những ràng buộc dữ liệu nào?**  
Khóa chính `id`; UNIQUE trên username, mã vật tư, mã lô, số mẻ, mã nhà cung cấp, mã kho, hash GC; khóa ngoại giữa các bảng đã nêu; NOT NULL trên các cột bắt buộc (vai trò, số lượng, mã lô, …); enum PostgreSQL với vai trò, loại vật tư, loại phiếu, trạng thái mẻ, trạng thái CCP. Một số trạng thái chất lượng lưu chuỗi có kiểm soát ở ứng dụng (`native_enum=False`). Ứng dụng còn chặn bước chuyển trạng thái không hợp lệ trước khi ghi.

## 13. Câu hỏi về SQLAlchemy, Alembic và PostgreSQL

**241. SQLAlchemy là gì?**  
Thư viện Python để nói chuyện với database. Dự án dùng phần ORM: class Python ánh xạ bảng, session phát sinh SQL.

**242. ORM là gì?**  
Object-Relational Mapping: một object `StockBatch` tương ứng một dòng `stock_batches`. Gán `batch.quantity` rồi commit thì thành UPDATE, không cần tự viết câu SQL cho thao tác thường.

**243. Model là gì?**  
Class khai báo bảng. `class StockBatch` với `__tablename__ = "stock_batches"` là model của bảng lô, nằm trong `backend/app/models.py`.

**244. Model khác Table như thế nào?**  
Model là định nghĩa trong code. Table là cấu trúc thật trong PostgreSQL. Hai thứ khớp nhau nhờ migration. Sửa model mà không migration thì code và database lệch.

**245. SQLAlchemy có vai trò gì trong dự án?**  
Khai báo toàn bộ bảng, mở kết nối theo `DATABASE_URL`, và để router thêm/sửa/đọc qua session. Một vài chỗ vẫn nhờ SQLAlchemy sinh `FOR UPDATE`, `CASE`, `SUM`.

**246. Dự án có viết SQL trực tiếp để tạo bảng không?**  
Không có file `.sql` tạo schema bằng tay. Alembic và metadata của model tạo bảng. Đọc/ghi nghiệp vụ cũng đi qua ORM.

**247. Alembic là gì?**  
Công cụ migration của SQLAlchemy. Mỗi lần đổi schema là một revision trong `backend/alembic/versions`, có `upgrade` và `downgrade`.

**248. Migration là gì?**  
Một bước thay đổi schema có phiên bản: thêm bảng, thêm cột, thêm khóa. Chạy lại trên máy khác sẽ ra cùng cấu trúc, không phụ thuộc việc «tôi đã bấm tay trên pgAdmin».

**249. Tại sao phải sử dụng Migration?**  
Database trên máy dev, máy hội đồng và container Docker phải cùng schema với code. Sửa model rồi quên nâng database sẽ lỗi lúc chạy. Migration là lịch sử các lần sửa đó.

**250. `alembic_version` dùng để làm gì?**  
Lưu revision đã áp dụng. Alembic đọc dòng này để biết bước tiếp theo, không chạy lại migration cũ.

**251. `alembic upgrade head` có tác dụng gì?**  
Nâng database lên revision mới nhất trong chuỗi. Docker chạy lệnh này trước khi mở API. Head hiện tại là `a1b2c3d4e5f6` (thêm `avatar_url` và `image_url`).

**252. PostgreSQL khác SQLite như thế nào?**  
PostgreSQL là máy chủ riêng, nhiều kết nối, enum, khóa dòng tốt, phù hợp dùng chung. SQLite là một file (`oxeyns.db`), không cần cài server, tiện test và dev, yếu hơn khi nhiều người ghi. Cùng model nhưng một vài câu (FOR UPDATE) chỉ bật khi dialect là PostgreSQL.

**253. Tại sao dự án hỗ trợ cả PostgreSQL và SQLite?**  
SQLite để chạy và test trên máy không Docker. PostgreSQL để bản demo nhiều service (db, api, web) sát môi trường dùng thật. `database_url` chọn cái nào.

**254. Database khi chạy Docker sử dụng thông tin gì?**  
Service `db`, ảnh `postgres:16-alpine`, user/password/database mặc định đều là `oxeyns`, cổng máy chủ `5432`, dữ liệu nằm volume `pgdata`. API nối `postgresql+psycopg2://oxeyns:oxeyns@db:5432/oxeyns`.

**255. Schema `public` là gì?**  
Schema là không gian tên bên trong một database. `public` là schema mặc định của PostgreSQL. Bảng dự án nằm ở `public` nếu không khai báo schema khác. Một database có thể có nhiều schema; Oxeyns chỉ dùng `public`.

**256. Enum trong PostgreSQL là gì?**  
Một kiểu tự đặt, chỉ nhận đúng các nhãn đã khai báo. Ví dụ vai trò user không ghi được chuỗi lạ. Khác với varchar, nơi database không biết danh sách hợp lệ.

**257. Tại sao một số trường dùng Enum, một số trường dùng chuỗi?**  
Vai trò, loại vật tư, IN/OUT, trạng thái mẻ, trạng thái CCP dùng enum PostgreSQL. `quality_status`, trạng thái giữ chỗ và hướng xử lý CAPA cố ý `native_enum=False` (lưu chuỗi) để đổi giá trị không phải `ALTER TYPE`. `corrective_actions.status` là `varchar(30)`. Ứng dụng vẫn kiểm tra giá trị trước khi ghi.

**258. Kiểu `numeric(12,3)` có ý nghĩa gì?**  
Số chính xác tối đa 12 chữ số, trong đó 3 số sau dấu thập phân. Ví dụ kilogam `100.500`. Không dùng float nhị phân vì số kg sẽ bị lệch khi cộng trừ.

**259. Tại sao số lượng nguyên liệu sử dụng kiểu Numeric?**  
Tồn, xuất, giữ chỗ cần cộng trừ đúng. Float (`double`) không biểu diễn hết 0,1. `numeric` làm sai số làm tròn theo cơ số 10, phù hợp số lượng và chỉ số lab (`numeric(10,4)` cho C14).

**260. Database và Backend liên kết với nhau như thế nào?**  
FastAPI nhận request, mở session SQLAlchemy tới `DATABASE_URL`, ORM đọc/ghi PostgreSQL, `commit` rồi trả JSON cho React. Trình duyệt không nối thẳng vào cổng 5432.

## 14. Câu hỏi tình huống thực tế và phản biện

**261. Nếu một vật tư có 10 lô hàng thì database lưu như thế nào?**  
Một dòng `materials` và mười dòng `stock_batches` cùng `material_id`, mười `batch_no` khác nhau. Mỗi lô có hạn, tồn, trạng thái riêng.

**262. Nếu một lô được nhập nhiều lần thì hệ thống xử lý thế nào?**  
API nhập luôn tạo lô mới kèm một phiếu IN, không cộng vào `batch_no` cũ. «Nhập nhiều lần» thành nhiều lô. Muốn nhiều biến động trên cùng một lô thì đó là các phiếu OUT/IN sau, không phải gọi lại API nhập cho cùng mã.

**263. Nếu một lô có số lượng bằng 0 thì có được xuất không?**  
Không. Tồn khả dụng không dương, API trả «không đủ». FEFO cũng bỏ lô `quantity` không còn khả dụng.

**264. Nếu tồn kho vật lý là 500 kg và giữ chỗ 200 kg thì tồn khả dụng là bao nhiêu?**  
300 kg. 200 kg vẫn nằm trong `stock_batches.quantity` cho đến khi mẻ chạy.

**265. Nếu giữ chỗ 200 kg nhưng chỉ sử dụng 150 kg thì 50 kg còn lại xử lý thế nào?**  
Code hiện tại không tách phần dư. Lúc chạy mẻ, hệ thống xuất đúng `reservation.quantity` (200 kg) và chuyển `consumed`. Không có bước tự trả 50 kg. Muốn nhả thì hủy mẻ (hoàn tồn nếu đã xuất) hoặc phải sửa thiết kế để cho phép giữ chỗ từng phần — hiện chưa có.

**266. Nếu nhân viên nhập sai số lượng thì có thể điều chỉnh như thế nào?**  
Không xóa phiếu. Lập phiếu OUT nếu nhập thừa, hoặc phiếu IN điều chỉnh nếu nhập thiếu, và ghi rõ trong `notes` cùng `audit_logs`. Danh mục sai tên thì UPDATE đúng một dòng danh mục, không sửa từng lô.

**267. Nếu nhà cung cấp bị ngừng hoạt động thì các lô cũ có bị mất không?**  
Không. `suppliers.is_active = false` chỉ để ngừng chọn nhà cung cấp mới. Lô vẫn trỏ `supplier_id`, JOIN vẫn ra tên. Không DELETE nhà cung cấp nếu còn lô, vì khóa ngoại.

**268. Nếu vật tư bị ngừng sử dụng thì có nên xóa khỏi database không?**  
Không nên xóa. Đặt `materials.is_active = false` để thôi dùng cho phiếu mới. Lô cũ, phiếu cũ và truy xuất vẫn cần dòng vật tư. Xóa sẽ vướng khóa ngoại.

**269. Nếu hai lô có cùng mã lô thì database xử lý thế nào?**  
`batch_no` UNIQUE. Dòng thứ hai bị từ chối lúc INSERT. API phải sinh mã chưa dùng.

**270. Nếu một lô chưa có nhà cung cấp thì có lưu được không?**  
Có. `supplier_id` được NULL. Lô thành phẩm từ mẻ không gắn nhà cung cấp. Vật tư, kho và mã lô thì bắt buộc.

**271. Nếu một mẻ sản xuất có kết quả kiểm nghiệm không đạt thì xử lý thế nào?**  
Dòng `lab_tests` ghi `fail` và mở CAPA `lab_test` nếu chưa có hồ sơ mở cho đúng kết quả đó. Mẻ không tự bị xóa. Nếu đó là CCP2 trên vận hành, mẻ đang chạy không hoàn thành được cho đến khi không còn bản ghi fail.

**272. Nếu CCP2 không đạt thì hệ thống ghi nhận những gì?**  
Một `operation_records` với `ccp2_status = fail`, một `corrective_actions` nguồn `operation_record`, và một `audit_logs`. Không tạo lô thành phẩm ở bước này.

**273. Nếu ATTP từ chối một lô thì dữ liệu thay đổi ở những bảng nào?**  
UPDATE `stock_batches.quality_status` thành `rejected`. INSERT `batch_status_histories`. UPDATE `quality_approvals` gần nhất: `decision = rejected`, người ký, `signed_at`. INSERT `audit_logs`. Có thể thêm CAPA `stock_batch`. Tồn không tự về 0.

**274. Nếu một lô nguyên liệu bị thu hồi thì làm thế nào xác định các thành phẩm liên quan?**  
Chạy mô phỏng thu hồi: đi `production_material_usages` của lô đó tới các mẻ, lấy `output_batch_id`, rồi lặp nếu thành phẩm lại bị đem sản xuất tiếp. Đọc kết quả trong `recall_simulations.result_json`.

**275. Nếu một lô thành phẩm có nhiều nguồn nguyên liệu thì truy xuất ngược thế nào?**  
Từ thành phẩm sang mẻ bằng `source_order_id` hoặc `output_batch_id`, rồi SELECT mọi `production_material_usages` của mẻ đó. Mỗi dòng là một lô nguyên liệu và số kg đã dùng.

**276. Nếu database mất kết nối trong lúc nhập kho thì hệ thống xử lý thế nào?**  
Chưa commit thì không còn lô và không còn phiếu. Người dùng thấy lỗi và nhập lại. Không cần xóa «nửa phiếu» vì transaction chưa chốt.

**277. Nếu hai nhân viên cùng cập nhật một lô thì có thể xảy ra vấn đề gì?**  
Hai transaction đọc cùng tồn rồi cùng ghi: một lần trừ bị ghi đè. Mẻ sản xuất trên Postgres giảm rủi ro này bằng `FOR UPDATE` trên reservation. Xuất kho thường chưa khóa dòng lô, nên vẫn có cửa sổ tranh chấp.

**278. Nếu xóa một bản ghi vật tư đang được lô hàng tham chiếu thì sao?**  
PostgreSQL báo lỗi khóa ngoại, dòng `materials` không xóa, các lô không mất. Muốn ngừng dùng thì `is_active = false`.

**279. Nếu dữ liệu trong `stock_batches` khác với lịch sử `stock_movements` thì xử lý thế nào?**  
Đối soát `quantity` với tổng IN trừ tổng OUT. Lệch nghĩa là đã có UPDATE tồn không kèm phiếu, hoặc sửa tay trong database. Cách xử lý vận hành: tìm mốc lệch bằng sổ, lập phiếu điều chỉnh cho khớp thực tế, không sửa âm thầm cột tồn nếu không ghi lý do vào audit. Ứng dụng không có job tự cân hai phía.

**280. Nếu muốn thống kê tồn kho theo từng kho thì cần truy vấn những bảng nào?**  
`warehouses` và `stock_batches`. Nối `warehouse_id`, `SUM(quantity)`, `GROUP BY` kho. Muốn kèm tên vật tư thì thêm `materials`.

```sql
SELECT w.code, m.code, COALESCE(SUM(b.quantity), 0) AS ton
FROM warehouses AS w
INNER JOIN stock_batches AS b ON b.warehouse_id = w.id
INNER JOIN materials AS m ON m.id = b.material_id
GROUP BY w.code, m.code
ORDER BY w.code, m.code;
```

**281. Nếu muốn thống kê số lượng vật tư theo từng loại thì dùng câu lệnh nào?**  
Đếm danh mục, không cộng kilogam:

```sql
SELECT type, COUNT(*) AS so_vat_tu
FROM materials
WHERE is_active = TRUE
GROUP BY type
ORDER BY type;
```

`type` là `NVL`, `BTP` hoặc `TP`.

**282. Nếu muốn tìm các lô sắp hết hạn thì cần điều kiện gì?**  
Có `expiry_date`, hạn còn nằm trong khoảng cần xem (ví dụ 30 ngày), và thường chỉ lô còn hàng:

```sql
SELECT batch_no, expiry_date, quantity
FROM stock_batches
WHERE expiry_date IS NOT NULL
  AND expiry_date >= CURRENT_DATE
  AND expiry_date < CURRENT_DATE + INTERVAL '30 days'
  AND quantity > 0
ORDER BY expiry_date ASC;
```

**283. Nếu muốn tìm các vật tư dưới ngưỡng tồn tối thiểu thì cần truy vấn thế nào?**

```sql
SELECT m.code, m.name, m.min_stock,
       COALESCE(SUM(b.quantity), 0) AS ton_vat_ly
FROM materials AS m
LEFT JOIN stock_batches AS b ON b.material_id = m.id
GROUP BY m.id, m.code, m.name, m.min_stock
HAVING COALESCE(SUM(b.quantity), 0) < m.min_stock
ORDER BY m.code;
```

LEFT JOIN để vật tư chưa có lô nào (tổng NULL → 0) vẫn hiện nếu ngưỡng lớn hơn 0.

**284. Nếu muốn xem lịch sử thao tác của một nhân viên thì truy vấn bảng nào?**  
`audit_logs`, lọc `user_id`, sắp `created_at DESC`. Muốn hiện tên thì JOIN `users`.

**285. Nếu muốn biết ai đã tạo một phiếu xuất thì dựa vào cột nào?**  
`stock_movements.created_by_id` trỏ `users.id`. Phiếu xuất là dòng `movement_type = 'OUT'`. Tên người lấy từ `users.full_name`.

**286. Nếu muốn tìm tất cả mẻ sản xuất sử dụng một lô nguyên liệu thì JOIN những bảng nào?**  
`production_material_usages` với `production_orders` theo `order_id`, lọc `batch_id` của lô. Xem câu 197.

**287. Nếu muốn tìm tất cả thành phẩm được tạo ra từ một mẻ thì truy vấn thế nào?**  
Một mẻ thiết kế một lô đầu ra: `output_batch_id` hoặc `source_order_id`. Xem câu 198. «Tất cả» ở đây thường là một lô, trừ khi sau này thành phẩm đó đi vào mẻ khác — khi đó mới đi tiếp bằng usage.

**288. Nếu muốn ngăn nhập trùng file GC thì sử dụng cơ chế gì?**  
SHA-256 của nội dung file, lưu `gc_imports.sha256`, ràng buộc UNIQUE. Trùng hash thì INSERT thất bại.

**289. Nếu muốn tăng tốc tìm kiếm theo mã lô thì sử dụng gì?**  
Index. `batch_no` đã UNIQUE nên đã có unique index. Câu `WHERE batch_no = 'NVL-001'` dùng index đó, không cần tạo thêm nếu mã là đẳng thức. Tìm `LIKE '%001'` thì index thường không giúp.

**290. Nếu muốn thêm một bảng mới vào database thì cần thực hiện những bước nào?**  
Thêm model trong `models.py` (tên bảng, cột, khóa ngoại). Tạo revision Alembic (`upgrade` tạo bảng, `downgrade` xóa). Chạy `alembic upgrade head` trên từng môi trường, gồm lúc container API khởi động. Sau đó mới viết API đọc/ghi. Không tạo bảng tay trên một máy rồi để máy khác tự lệch.
