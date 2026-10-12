# Quy trình làm việc giữa các bộ phận — Oxeyns Digital QMS

> Trả lời 2 câu hỏi trong `nhap/quytrinh.txt`:
> 1. Mỗi bộ phận làm gì, quyền gì ở từng công đoạn?
> 2. Một quy trình nhỏ cụ thể để đóng vai tất cả bộ phận.

**Ứng dụng:** http://localhost:5173  
**Tài khoản demo:** xem `README.md` / `mautest/test0.xlsx`

**Cách đọc hướng dẫn bấm:**  
`Sidebar trái → [Tên menu]` rồi làm theo ô / nút (chữ in đậm đúng như trên màn hình).

---

## 0. Bản đồ menu (sidebar trái)

| Chữ trên menu | Đường dẫn | Dùng chính cho |
|---------------|-----------|----------------|
| Bảng tổng quan | `/` | Xem cảnh báo, tồn, mẻ |
| Tồn kho | `/inventory` | Xem tồn vật lý / khả dụng |
| Nhập kho | `/stock-in` | Thủ kho nhận NVL |
| Xuất kho | `/stock-out` | Thủ kho xuất |
| Sản xuất | `/production` | Tạo mẻ, duyệt, CCP2 |
| Kiểm nghiệm | `/lab` | Lab nhập C14 / GC |
| Phê duyệt chất lượng | `/quality` | Hold-Release (lab gửi, attp giải phóng) |
| Khắc phục sai lệch | `/capa` | CAPA |
| Truy xuất lô | `/trace` | Cây lô, QR, thu hồi |
| Yêu cầu mua hàng | `/purchase` | YCMH |
| Giám sát điểm kiểm soát | `/haccp` | CCP1/CCP2 |
| Nhật ký thao tác | `/audit` | Audit |
| Báo cáo và xuất file | `/reports` | CSV/PDF |
| Quản lý tài khoản | `/users` | Chỉ **admin** |

**Đăng xuất:** góc trên phải → nút **Đăng xuất** (đổi vai trò thì đăng xuất rồi login lại).

---

## 1. Các bộ phận và tài khoản

| Bộ phận (UI) | User | Mật khẩu | Vai trò ngắn |
|--------------|------|----------|--------------|
| Thủ kho | `thu_kho` | `kho123` | Nhập / xuất kho, YCMH, ảnh vật tư |
| Phòng kiểm nghiệm | `lab` | `lab123` | CCP1 (C14), gửi duyệt ATTP, GC/SPC |
| An toàn thực phẩm | `attp` | `attp123` | Giải phóng / từ chối lô, CAPA, thu hồi |
| Nhân viên kỹ thuật | `ky_thuat` | `kt123` | Tạo mẻ, chạy SX, ghi CCP2, hoàn thành |
| Quản lý nhà máy | `ql_nm` | `ql123` | Duyệt mẻ + giữ chỗ FEFO |
| Quản trị viên | `admin` | `admin123` | Toàn quyền + quản lý tài khoản |

---

## 2. Ai làm gì ở từng công đoạn

```
Nhập NVL → Lab CCP1 → ATTP Hold-Release → Tạo mẻ → Duyệt FEFO
    → Chạy mẻ + CCP2 → Lô TP → (ATTP giải phóng TP) → Truy xuất / CAPA
```

### 2.1. Bảng quyền + chỗ bấm

| Công đoạn | Vào menu | Nút / thao tác chính | Ai làm | Ai không |
|-----------|----------|----------------------|--------|----------|
| Nhập kho NVL | **Nhập kho** | Form → **Lưu phiếu nhập kho** | `thu_kho` | lab, ky_thuat, attp |
| Lấy mẫu | **Phê duyệt chất lượng** | Trên dòng lô → **Bắt đầu lấy mẫu** | `lab` | thu_kho |
| Bắt đầu KS | **Phê duyệt chất lượng** | **Bắt đầu kiểm nghiệm** | `lab` | — |
| Nhập C14 | **Kiểm nghiệm** (tab **Nhập thủ công**) | Chọn lô → C14 → **Lưu kết quả** | `lab` | thu_kho |
| Gửi ATTP | **Phê duyệt chất lượng** | **Gửi Bộ phận an toàn thực phẩm phê duyệt** | `lab` | — |
| Giải phóng lô | **Phê duyệt chất lượng** | **Giải phóng lô** (hoặc **Từ chối lô**) | `attp` | thu_kho, lab, ky_thuat |
| Tạo mẻ | **Sản xuất** | Khối **Tạo mẻ sản xuất mới** → **Tạo mẻ sản xuất** | `ky_thuat` | — |
| Duyệt + giữ chỗ | **Sản xuất** | Trên thẻ mẻ nháp → **Duyệt và giữ chỗ nguyên liệu** | `ql_nm` | ky_thuat không duyệt |
| Bắt đầu SX | **Sản xuất** | **Bắt đầu sản xuất** | `ky_thuat` | — |
| Ghi CCP2 | **Sản xuất** | Panel **Điểm kiểm soát 2…** → **Ghi điểm kiểm soát 2** | `ky_thuat` | **ql_nm = 403** |
| Hoàn thành mẻ | **Sản xuất** | **Hoàn thành mẻ** | `ky_thuat` | — |
| Truy xuất | **Truy xuất lô** | Ô mã lô → **Tra cứu** | `attp` (+ xem) | — |
| Thu hồi mô phỏng | **Truy xuất lô** | Khối **Mô phỏng thu hồi** → **Chạy mô phỏng** | `attp` | — |
| CAPA | **Khắc phục sai lệch** | **Bắt đầu điều tra** → … → **Đóng CAPA** | `attp` | thu_kho không đóng |

### 2.2. Số đo khi test

| Điểm KS | Đạt | Không đạt |
|---------|-----|-----------|
| CCP1 C14 | **13.50** | **12.00** |
| CCP2 | Ttop **108** + % t-CA **99.5** | Ttop **105** hoặc % t-CA **98** |

---

## 3. Quy trình nhỏ đóng vai (bấm từng nút)

Mục tiêu: một người đổi tài khoản, làm hết vòng **NVL đạt → mẻ → TP**.

**Chuẩn bị:** Backend `8000`, Frontend `5173`. Nên chạy `backend\reset_db.py` nếu muốn DB sạch.

| Dữ liệu | Mã ghi được |
|---------|-------------|
| Lô NVL (HSD gần) | |
| Mẻ SX | |
| Lô thành phẩm | |

---

### Bước A — Thủ kho: nhận NVL

1. Màn **Đăng nhập** → User `thu_kho` / `kho123` → **Đăng nhập**
2. Sidebar trái → bấm **Nhập kho**
3. Trong form **Thông tin phiếu nhập**:
   - **Vật tư cần nhập** → chọn `NVL-QUE — Tinh dầu quế…`
   - **Số lượng nhập** → `200`
   - **Hạn dùng** → chọn ngày gần (vd. trong vài tháng)
   - (Tuỳ chọn) **Mã lô**, **Ngày sản xuất**, **Ghi chú**
4. Bấm **Lưu phiếu nhập kho**
5. Ghi lại **mã lô** hiện sau khi lưu (hoặc xem **Tồn kho**)  
→ Lô đang **Chờ xử lý / chờ kiểm nghiệm** — chưa xuất SX được.

---

### Bước B — Lab: CCP1 đạt

1. Góc trên phải → **Đăng xuất** → login `lab` / `lab123`
2. Sidebar → **Phê duyệt chất lượng**
3. Tìm dòng lô vừa nhập (trạng thái **Chờ xử lý**):
   - Bấm **Bắt đầu lấy mẫu**
   - Bấm **Bắt đầu kiểm nghiệm**
4. Sidebar → **Kiểm nghiệm**
5. Tab trên trang: chọn **Nhập thủ công** (mặc định)
6. Form **Nhập kết quả sắc ký khí**:
   - **Lô hàng** → chọn mã lô bước A
   - **Chỉ số C14 — điểm kiểm soát 1** → `13.50`
   - (Ô % thành phần chính có thể để trống ở bước này)
7. Bấm **Lưu kết quả** → phải thấy thông báo cập nhật OK
8. Sidebar → lại **Phê duyệt chất lượng**
9. Trên dòng lô đó → bấm **Gửi Bộ phận an toàn thực phẩm phê duyệt**  
→ Trạng thái lô: **Chờ phê duyệt** (chưa giải phóng).

> Nếu nút gửi **disabled**: CCP1 chưa đạt — quay lại bước 6–7.

---

### Bước C — ATTP: giải phóng

1. **Đăng xuất** → login `attp` / `attp123`
2. Sidebar → **Phê duyệt chất lượng**
3. Lọc / tìm lô **Chờ phê duyệt**
4. Bấm **Giải phóng lô** (có thể kèm ghi chú nếu UI hỏi)
5. Sau khi released → bấm **Tải chứng nhận** (nếu hiện)  
→ Lô **Đã giải phóng** — mới đủ tồn khả dụng để duyệt mẻ.

---

### Bước D — Kỹ thuật: tạo mẻ

1. **Đăng xuất** → login `ky_thuat` / `kt123`
2. Sidebar → **Sản xuất**
3. Tab phía trên danh sách: chọn **Đang xử lý** (nếu đang ở tab khác)
4. Khối **Tạo mẻ sản xuất mới**:
   - **Sản phẩm** → `TP-TCA — …`
   - **Số lượng kế hoạch (kg)** → `100`
5. Bấm **Tạo mẻ sản xuất**
6. Ghi mã mẻ trên thẻ (vd. `SX-00x`) — badge **bản nháp / draft**  
→ Chưa có giữ chỗ nguyên liệu.

---

### Bước E — QL nhà máy: duyệt FEFO

1. **Đăng xuất** → login `ql_nm` / `ql123`
2. Sidebar → **Sản xuất**
3. Tìm thẻ mẻ vừa tạo (trạng thái nháp)
4. Trong thẻ mẻ → bấm **Duyệt và giữ chỗ nguyên liệu**
5. Kiểm tra khối **Phân bổ nguyên liệu**: có lô NVL, trạng thái giữ chỗ  
→ Tồn **khả dụng** giảm; tồn **vật lý** chưa giảm.

> Lỗi *Không đủ tồn khả dụng*: chưa làm xong A→C hoặc SL mẻ lớn hơn tồn.

---

### Bước F — Kỹ thuật: chạy mẻ + CCP2

1. **Đăng xuất** → login lại `ky_thuat` / `kt123`
2. Sidebar → **Sản xuất** → tìm mẻ đã duyệt
3. Bấm **Bắt đầu sản xuất**  
→ Badge **Đang sản xuất**; NVL chuyển **Đã xuất dùng**
4. Trong panel **Điểm kiểm soát 2 và hoàn thành mẻ**:
   - **Nhiệt độ đỉnh (°C)** → `108`
   - **Hàm lượng thành phần chính (%)** → `99.5` (dùng dấu **chấm**)
5. Bấm **Ghi điểm kiểm soát 2** → chờ thông báo *Đã ghi thông số…*
6. **Sản lượng thực tế (kg)** → vd. `80`
7. Bấm **Hoàn thành mẻ**
8. Ghi **Lô thành phẩm** trên thẻ mẻ (ô không còn `—`)

> **Không** bấm Hoàn thành trước khi Ghi CCP2 thành công.  
> Nếu đang `ql_nm` mà thấy form CCP2 → ghi sẽ **403**; phải dùng `ky_thuat`.

---

### Bước G — ATTP: đóng vòng (tuỳ chọn)

**Giải phóng lô TP (nếu còn Chờ phê duyệt):**
1. Login `attp` → **Phê duyệt chất lượng**
2. Lab có thể cần gửi duyệt trước (giống B) nếu nút giải phóng chưa hiện
3. Bấm **Giải phóng lô** trên lô TP → **Tải chứng nhận** nếu có

**Truy xuất:**
1. Sidebar → **Truy xuất lô**
2. Ô tìm kiếm → gõ / chọn mã NVL hoặc TP
3. Bấm **Tra cứu**
4. Xem cây upstream/downstream, khối **QR hộ chiếu số**
5. (Tuỳ chọn) **Tải chứng nhận giải phóng**

**Mô phỏng thu hồi:**
1. Cùng trang **Truy xuất lô** → khối **Mô phỏng thu hồi**
2. Nhập lý do → bấm **Chạy mô phỏng**
3. (Tuỳ chọn) **Tải CSV**

**CAPA (nếu có phiếu fail trước đó):**
1. Sidebar → **Khắc phục sai lệch**
2. Tab **Đang mở** → chọn phiếu → lần lượt: **Bắt đầu điều tra** → **Ghi nhận hành động** → **Xác minh CAPA** → **Đóng CAPA**

---

## 4. Checklist đóng vai nhanh

- [ ] A `thu_kho` — **Nhập kho** → **Lưu phiếu nhập kho**
- [ ] B `lab` — **Phê duyệt chất lượng** (lấy mẫu / KS) + **Kiểm nghiệm** → **Lưu kết quả** + **Gửi … phê duyệt**
- [ ] C `attp` — **Phê duyệt chất lượng** → **Giải phóng lô**
- [ ] D `ky_thuat` — **Sản xuất** → **Tạo mẻ sản xuất**
- [ ] E `ql_nm` — **Sản xuất** → **Duyệt và giữ chỗ nguyên liệu**
- [ ] F `ky_thuat` — **Bắt đầu sản xuất** → **Ghi điểm kiểm soát 2** → **Hoàn thành mẻ**
- [ ] G `attp` — **Truy xuất lô** / giải phóng TP / CAPA

---

## 5. Lỗi hay gặp

| Hiện tượng | Nguyên nhân | Cách xử lý |
|------------|-------------|------------|
| Duyệt mẻ **400** — không đủ tồn khả dụng | Chưa giải phóng NVL | Làm đủ A→C trước E |
| Ghi CCP2 **403** | Đang login `ql_nm` | Đổi `ky_thuat` |
| *Chưa có CCP2 pass* | Chưa ghi CCP2 OK / gửi sai field (đã sửa) / nhập `99,5` | F5; ghi CCP2 trước; dùng `99.5` |
| Nút gửi ATTP disabled | CCP1 chưa đạt | Lab **Lưu kết quả** C14 13.50 |
| Lab không thấy **Giải phóng lô** | Đúng thiết kế | Chỉ `attp` |
| Không thấy **Quản lý tài khoản** | Không phải admin | Login `admin` |

---

## 6. Tài liệu liên quan

| File | Nội dung |
|------|----------|
| `README.md` | Chạy hệ thống, tài khoản |
| `docs/user-manual.md` | Hướng dẫn từng màn hình |
| `mautest/test0.xlsx` | Chuẩn bị + sổ ghi mã |
| `mautest/test2.xlsx` | PHẦN 2 chu kỳ đầy đủ + ca phụ |
| `nhap/mauthu.txt` | Checklist gốc |

---

*Tài liệu kế hoạch nội bộ — hỗ trợ hiểu RBAC và tập đóng vai trước khi làm UAT / demo.*
