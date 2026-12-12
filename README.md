# Oxeyns — Digital QMS (Kho · Sản xuất · Lab · ATTP)

Hệ thống quản lý chất lượng số cho nhà máy tinh dầu (ứng dụng tại **Công ty TNHH Oxeyns – Chi nhánh Long An**).

Số hóa quy trình theo **FSSC 22000 / HACCP**: Hold-Release, CAPA, FEFO, truy xuất & mô phỏng thu hồi, GC/SPC, báo cáo, trợ lý AI chỉ đọc.

> Đề tài luận văn / TTTN — xem `decuong/decuong.md`. Hướng dẫn người dùng: [`docs/user-manual.md`](docs/user-manual.md).

---

## Tính năng chính

| Module | Nội dung |
|--------|----------|
| **Kho** | Nhập / xuất, tồn vật lý · khả dụng · giữ chỗ, FEFO, YCMH, ảnh vật tư |
| **M1 Hold-Release** | Lab gửi duyệt → ATTP giải phóng / từ chối; chứng nhận PDF |
| **M2 CAPA** | Vòng đời điều tra → hành động → xác minh → đóng |
| **M3 Sản xuất** | Mẻ, duyệt & giữ chỗ nguyên liệu, CCP2, lô thành phẩm |
| **M4 Truy xuất** | Cây upstream/downstream, QR hộ chiếu, mô phỏng thu hồi |
| **M5 Lab / GC-SPC** | CCP1 (C14), import CSV GC, SPC (mean / UCL / LCL) |
| **M6 Trợ lý AI** | Tra cứu chỉ đọc, theo quyền RBAC |
| **M7 Hồ sơ** | Đổi hồ sơ / mật khẩu; admin quản lý tài khoản |

**Vai trò:** `admin` · `thu_kho` · `ky_thuat` · `lab` · `attp` · `ql_nm`

**Điểm kiểm soát (tham chiếu test):**

| CCP | Đạt | Không đạt |
|-----|-----|-----------|
| CCP1 C14 | 13.50 | 12.00 |
| CCP2 | Ttop 108 + % t-CA 99.5 | Ttop 105 hoặc % t-CA 98 |

---

## Stack

| Tầng | Công nghệ |
|------|-----------|
| Frontend | React 19 · TypeScript · Vite 6 |
| Backend | FastAPI · SQLAlchemy 2 · Alembic · JWT/RBAC |
| CSDL | SQLite (dev/test) · PostgreSQL 16 (Docker / demo) |
| Xuất file | PDF (ReportLab) · CSV · QR |
| Kiểm thử | pytest · Playwright |

---

## Yêu cầu

- Windows 10/11 (PowerShell)
- Python 3.11+
- Node.js 20+
- (Tuỳ chọn) Docker Desktop — chạy Postgres + full stack

---

## Chạy nhanh (dev — SQLite)

Hai terminal. Lần đầu cần cài dependency.

### 1. Backend — cổng `8000`

```powershell
cd C:\Users\nam\Desktop\BC_TTTN\backend
py -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
Copy-Item .env.example .env   # nếu chưa có .env
.\.venv\Scripts\alembic upgrade head
.\.venv\Scripts\uvicorn app.main:app --reload --port 8000
```

- API docs: http://127.0.0.1:8000/docs  
- Health: http://127.0.0.1:8000/health  

Khi khởi động, seed tự tạo user demo + vật tư master (`NVL-QUE`, `TP-TCA`, `BTP-THO`).

### 2. Frontend — cổng `5173`

```powershell
cd C:\Users\nam\Desktop\BC_TTTN\frontend
npm install
npm run dev
```

- UI: http://localhost:5173  
- Vite proxy `/api` và `/uploads` → backend `8000`

### Reset dữ liệu (khuyến nghị trước khi test chu kỳ)

```powershell
cd C:\Users\nam\Desktop\BC_TTTN\backend
.\.venv\Scripts\python reset_db.py
```

Đưa DB về master data ban đầu (user + vật tư), xóa lô/mẻ/CAPA đã tạo khi test.

---

## Tài khoản demo

| Vai trò (UI) | User | Mật khẩu |
|--------------|------|----------|
| Quản trị viên | `admin` | `admin123` |
| Thủ kho | `thu_kho` | `kho123` |
| Nhân viên kỹ thuật | `ky_thuat` | `kt123` |
| Phòng kiểm nghiệm | `lab` | `lab123` |
| An toàn thực phẩm | `attp` | `attp123` |
| Quản lý nhà máy | `ql_nm` | `ql123` |

Chỉ dùng trên môi trường local / demo.

---

## Docker (Postgres + API + Web)

```powershell
cd C:\Users\nam\Desktop\BC_TTTN
docker compose up --build
```

| Dịch vụ | URL |
|---------|-----|
| Web | http://localhost:5173 |
| API | http://localhost:8000 |
| Postgres | `localhost:5432` (user/db mặc định trong compose) |

Chi tiết profile SQLite / Postgres local: [`docs/deploy.md`](docs/deploy.md).

---

## Kiểm thử

### Tự động

```powershell
# Backend (SQLite — bỏ qua test cần Postgres)
cd backend
.\.venv\Scripts\python -m pytest tests -q -m "not postgres"

# Frontend build
cd ..\frontend
npm run build

# E2E smoke (cần backend + frontend đang chạy)
npx playwright test
```

### Thủ công (bộ Excel)

Thư mục [`mautest/`](mautest/):

| File | Nội dung |
|------|----------|
| `test0.xlsx` | Chuẩn bị, tài khoản, điểm KS, sổ ghi mã |
| `test1.xlsx` | PHẦN 1 — test từng chức năng (A→K) |
| `test2.xlsx` | PHẦN 2 chu kỳ t-CA + PHẦN 3 ca phụ |

Nguồn checklist: `nhap/mauthu.txt`.

---

## Cấu trúc thư mục

```
BC_TTTN/
├── backend/           # FastAPI, Alembic, pytest, reset_db.py
├── frontend/          # React + Vite + Playwright
├── docs/              # Đặc tả, UAT, deploy, user-manual, báo cáo
├── mautest/           # Bộ Excel kiểm thử thủ công
├── plan/              # Ghi chú kế hoạch / luận văn
├── decuong/           # Đề cương đồ án
├── docker-compose.yml
├── CONTRIBUTING.md
└── README.md
```

### Menu UI chính

`/` Dashboard · `/inventory` · `/stock-in` · `/stock-out` · `/production` · `/lab` · `/quality` · `/capa` · `/trace` · `/purchase` · `/haccp` · `/audit` · `/reports` · `/profile` · `/users` (admin)

---

## Tài liệu liên quan

| Tài liệu | Mô tả |
|----------|--------|
| [`docs/user-manual.md`](docs/user-manual.md) | Hướng dẫn sử dụng theo màn hình |
| [`docs/deploy.md`](docs/deploy.md) | Triển khai SQLite / Postgres / Docker |
| [`docs/api-spec.md`](docs/api-spec.md) | Đặc tả API |
| [`docs/database-design.md`](docs/database-design.md) | Thiết kế CSDL |
| [`docs/uat-test-cases.md`](docs/uat-test-cases.md) | Case UAT |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Nhánh Git, commit, PR |
| [`docs/superpowers/sdd/progress.md`](docs/superpowers/sdd/progress.md) | Tiến độ SDD / checklist kỹ thuật |

---

## Cấu hình nhanh (backend `.env`)

Sao chép từ `.env.example` (SQLite mặc định):

```env
DATABASE_URL=sqlite:///./oxeyns.db
SECRET_KEY=dev-secret-change-in-production
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
AI_ASSISTANT_ENABLED=true
AI_PROVIDER=local
```

- Đổi CSDL **chỉ bằng `DATABASE_URL`** — không sửa mã nguồn.
- Staging/máy dùng chung: **đổi `SECRET_KEY`**, không giữ giá trị mẫu.
Chưa. Lệnh `.\.venv\Scripts\python reset_db.py` không xóa database đang mở trong pgAdmin 4.

File `backend/.env` đang trỏ `DATABASE_URL` vào SQLite `backend/oxeyns.db`. Lệnh đó chỉ xóa và tạo lại dữ liệu trong file này. pgAdmin 4 mở PostgreSQL `oxeyns` trên cổng 5432, nên lần bạn tự chạy lệnh, bảng trong pgAdmin vẫn giữ dữ liệu cũ.

Database PostgreSQL đã được reset riêng ở lượt trước. Trong pgAdmin nếu chưa bấm refresh thì vẫn thấy số liệu cũ trên màn hình. Sau khi refresh, chỉ còn dữ liệu nền: 6 tài khoản, 3 vật tư, 1 kho, 1 nhà cung cấp, 1 yêu cầu mua mẫu và 1 phiếu CAPA mẫu. Lô, mẻ và kết quả kiểm nghiệm đã hết.

Lần sau, lệnh reset mặc định vẫn chỉ đụng file SQLite. Muốn nó xóa đúng database trong pgAdmin thì phải đổi `DATABASE_URL` trong `.env` sang PostgreSQL, rồi khởi động lại backend.

`gc.md` đã có phần giải thích `BTP-THO`. Database trong pgAdmin cũng đã được đưa về trạng thái ban đầu.

**Vì sao `reset_db.py` lúc nãy không đụng tới pgAdmin.** Ứng dụng đang trỏ vào file SQLite `backend/oxeyns.db`. Lệnh reset xóa đúng file đó. pgAdmin mở database PostgreSQL `oxeyns` trên cổng 5432, nên dữ liệu cũ vẫn còn: 5 lô, 2 mẻ, 125 dòng nhật ký. Mình đã chạy lại reset thẳng vào database đó. Trong pgAdmin bấm refresh (hoặc chạy lại câu `SELECT`) sẽ thấy chỉ còn dữ liệu nền: 6 tài khoản, 3 vật tư (`NVL-QUE`, `TP-TCA`, `BTP-THO`), 1 kho, 1 nhà cung cấp, 1 yêu cầu mua mẫu và 1 CAPA mẫu. Không còn lô, mẻ, kết quả kiểm nghiệm.

Trang web vẫn ghi vào SQLite. Thao tác trên web sẽ không hiện trong pgAdmin cho đến khi file `backend/.env` đổi `DATABASE_URL` sang PostgreSQL rồi khởi động lại backend.

**`BTP-THO` không phải hàng nhập từ file GC.** Nhà máy chỉ mua tinh dầu quế (`NVL-QUE`) rồi chưng cất ra thành phẩm (`TP-TCA`). `BTP-THO` là mã kho của thành phẩm thô: phần cất ra chưa đủ để đóng phuy, được giữ lại và chưng cất lần nữa. Khi hàm lượng t-CA lớn hơn 99% nhưng chưa phối trộn, hàng đó mang mã này. Seed luôn tạo sẵn mã với tồn 0 kg để danh mục có nhánh chưng cất lại. Không nhập kho mã này thay cho bước chưng cất.

