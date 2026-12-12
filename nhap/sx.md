# Kế hoạch code — BTP-THO trong sản xuất

Nguồn: `nhap/sanxuat.txt` mục 1 và 2.

Không phải mẻ nào cũng sinh bán thành phẩm. Mẻ đủ điều kiện đóng thành phẩm thì sản lượng thực tế vào lô `TP-TCA`. Chỉ khi cất ra chưa đủ để đóng thành phẩm, phần giữ lại mới thành lô `BTP-THO`, do mẻ tự tạo. Muốn có TCA từ thành phẩm thô thì là một mẻ khác: đầu vào `BTP-THO` đã giải phóng, đầu ra `TP-TCA`.

Phiếu nhập kho không dùng để tạo `BTP-THO`.

---

## Hiện trạng

| Việc | Code hiện tại |
|------|----------------|
| Tạo mẻ | `Production.tsx` chỉ liệt kê vật tư loại `TP`. API có `order_type` (`normal` / `redistill`) nhưng form không gửi, nên luôn là `normal`. |
| Duyệt / giữ chỗ | `approve_order` trong `backend/app/routers/production.py` luôn lấy nguyên liệu loại `NVL` đầu tiên (`NVL-QUE`) rồi FEFO. |
| Hoàn thành | `complete_order` luôn tạo một lô prefix `TP`, `material_id` = sản phẩm của mẻ (`TP-TCA`). CCP2 fail thì từ chối hoàn thành, không tạo lô nào. |
| Một đầu ra | `production_orders.output_batch_id` chỉ trỏ một lô. |
| Ngưỡng CCP2 | `backend/app/services/ccp.py`: nhiệt độ đỉnh 107–110 °C, hàm lượng t-CA phải lớn hơn 99%. |

---

## Quy tắc sau khi làm

1. **Mẻ thường** (`normal`): duyệt thì giữ chỗ lô `NVL-QUE` đã giải phóng, CCP1 đạt, còn hạn. FEFO giữ nguyên.
2. **Hoàn thành mẻ thường**
   - Chọn **Đủ đóng thành phẩm** và CCP2 đã pass: tạo lô `TP-…` của `TP-TCA`. Không tạo `BTP-THO`.
   - Chọn **Giữ thành phẩm thô**: tạo lô `BTP-…` của `BTP-THO`. Không tạo lô TP.
   - CCP2 fail thì không cho chọn đóng thành phẩm. Vẫn cho giữ thành phẩm thô để phần cất ra vào kho.
   - Phần hao (đầu vào trừ sản lượng ghi nhận) không nhập kho.
3. **Mẻ chưng cất lại** (`redistill`): sản phẩm đích vẫn là `TP-TCA`. Duyệt thì giữ chỗ lô `BTP-THO` đã giải phóng, không đụng dầu quế.
4. **Hoàn thành mẻ chưng cất lại**: cùng hai lựa chọn trên. Đạt thì ra `TP-TCA`. Vẫn chưa đủ thì ra một lô `BTP-THO` mới.
5. Lô sinh từ mẻ vào trạng thái chờ giải phóng, CCP1 đánh pass (giống thành phẩm hiện nay) để sau khi ATTP giải phóng thì mẻ chưng cất lại xuất được. Không bắt thủ kho nhập phiếu cho mã này.

---

## Việc cần sửa

### 1. API hoàn thành mẻ

File: `backend/app/schemas.py`, `backend/app/routers/production.py`.

- `CompleteProduction` thêm `as_finished: bool`.
- `as_finished=true`: bắt buộc có CCP2 pass và không có CCP2 fail. Tạo lô prefix `TP`, vật tư `TP-TCA`.
- `as_finished=false`: được hoàn thành kể cả khi CCP2 fail. Tạo lô prefix `BTP`, vật tư mã `BTP-THO`. Ghi chú phiếu nhập nội bộ nêu rõ “thành phẩm thô từ mẻ …”.
- `output_batch_id` vẫn một lô. Không thêm cột.
- `actual_qty` là số kg của lô được tạo, không phải phần hao.

### 2. API duyệt mẻ theo loại

File: `backend/app/routers/production.py` hàm `approve_order`.

- `normal`: giữ chỗ `NVL-QUE`.
- `redistill`: giữ chỗ `BTP-THO`.
- Không đủ tồn khả dụng thì 400, nói rõ mã đang thiếu.
- Tạo mẻ: nếu `order_type=redistill` thì `product_material_id` phải là `TP-TCA`.

### 3. Màn Sản xuất

File: `frontend/src/pages/Production.tsx`, `frontend/src/api.ts`.

- Form tạo mẻ thêm **Loại mẻ**: Mẻ thường / Chưng cất lại. Gửi `order_type`.
- Sản phẩm vẫn là `TP-TCA` cho cả hai loại. Dòng gợi ý nói đầu vào: dầu quế hoặc thành phẩm thô đã giải phóng.
- Thẻ mẻ hiện loại mẻ. Nút duyệt đổi chữ theo loại: “Duyệt và giữ chỗ dầu quế” hoặc “Duyệt và giữ chỗ thành phẩm thô”.
- Panel hoàn thành thêm hai lựa chọn: **Đủ đóng thành phẩm** và **Giữ thành phẩm thô**. CCP2 fail thì khóa lựa chọn thành phẩm và ghi một dòng vì sao.
- `completeProductionOrder` gửi thêm `as_finished`.

### 4. Nhập kho

File: `frontend/src/pages/StockIn.tsx`.

- Danh sách vật tư nhập chỉ còn loại `NVL`. `BTP-THO` và `TP-TCA` không hiện trên phiếu nhập, vì hai mã này ra từ mẻ.

### 5. Kiểm thử

File: `backend/tests/` (thêm vào test sản xuất hiện có, hoặc file mới `test_production_btp.py`).

- Mẻ thường, CCP2 pass, `as_finished=true` → một lô `TP-…` / `TP-TCA`, không có lô `BTP-THO` mới.
- Mẻ thường, CCP2 fail, `as_finished=true` → 400.
- Mẻ thường, CCP2 fail, `as_finished=false` → một lô `BTP-…` / `BTP-THO`, trạng thái chờ giải phóng.
- Mẻ thường, duyệt → giữ chỗ `NVL-QUE`, không giữ `BTP-THO`.
- Mẻ `redistill`, duyệt → giữ chỗ `BTP-THO`, không giữ `NVL-QUE`.
- Mẻ `redistill` khi `BTP-THO` chưa giải phóng hoặc không đủ kg → 400.

### 6. Câu trả lời trong app

File: `backend/app/services/report_kb.py`.

- Một đoạn ngắn: mẻ thường lấy `NVL-QUE`; chưa đủ đóng thành phẩm thì hoàn thành bằng “Giữ thành phẩm thô”; chưng cất lại lấy `BTP-THO` đã giải phóng để ra `TP-TCA`. Không nhập kho mã `BTP-THO`.

---

## Checklist

- [x] API hoàn thành: `as_finished=true` tạo lô `TP-TCA` khi CCP2 đạt; `false` tạo lô `BTP-THO` kể cả khi CCP2 fail
- [x] API duyệt: mẻ thường giữ chỗ `NVL-QUE`; mẻ `redistill` giữ chỗ `BTP-THO`; thiếu tồn thì báo đúng mã
- [x] Tạo mẻ chưng cất lại bắt sản phẩm là `TP-TCA`
- [x] Màn Sản xuất: chọn loại mẻ, hiện loại trên thẻ, nút duyệt đúng đầu vào, hai lựa chọn khi hoàn thành
- [x] CCP2 fail thì khóa “Đủ đóng thành phẩm”
- [x] Phiếu nhập chỉ còn vật tư loại `NVL`
- [x] Test `tests/test_production_btp.py`: 5 ca, cùng `test_e2e_flow` vẫn qua
- [x] `report_kb.py` nói mẻ thường, giữ thành phẩm thô, và chưng cất lại

## Không làm trong đợt này

- Không sinh đồng thời một lô TP và một lô BTP trên cùng một lần hoàn thành.
- Không tự tính kg BTP bằng kế hoạch trừ thực tế.
- Không đổi ngưỡng CCP2.
- Không xóa mã `BTP-THO` khỏi danh mục. Chỉ ngừng cho nhập tay trên phiếu nhập.
