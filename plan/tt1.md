# Thuật toán 1 — So số với ngưỡng

File tính: `backend/app/services/ccp.py`. Ba hàm này không ghi database. Chúng chỉ nhận số và trả một chữ.

## CCP1, hàm `evaluate_ccp1`

Dùng khi nhận tinh dầu quế. Ngưỡng 13,02 đến 14,39.

```python
def evaluate_ccp1(c14):                              # nhận một số C14, hoặc không có số
    if c14 is None:                                  # người chưa nhập
        return "pending"                             # chưa kết luận
    if 13.02 <= c14 <= 14.39:                        # nằm trong khoảng, hai đầu đều tính
        return "pass"                                # đạt
    return "fail"                                    # nhỏ hơn 13,02 hoặc lớn hơn 14,39
```

Hàm nhìn đúng một số. Không có số thì trả `pending`, không đoán. Có số thì chỉ hỏi số đó có nằm từ 13,02 đến 14,39 hay không. 13,50 là đạt. 12,00 là không đạt. Hàm không ghi lên lô. Việc ghi là của `create_test`.

## CCP2, hàm `evaluate_ccp2`

Dùng khi ghi số nồi. Phải đủ hai số mới được kết luận đạt.

```python
def evaluate_ccp2(nhiet_dinh, ham_luong):            # hai số độc lập, số nào cũng có thể trống
    if nhiet_dinh is None and ham_luong is None:     # chưa nhập gì
        return "pending"
    if nhiet_dinh is not None and not (107 <= nhiet_dinh <= 110):
        return "fail"                                # đã có nhiệt mà nằm ngoài 107–110
    if ham_luong is not None and ham_luong <= 99:    # 99 cũng là không đạt, phải lớn hơn 99
        return "fail"
    if nhiet_dinh is not None and ham_luong is not None:
        return "pass"                                # cả hai đều có và đều qua hai cửa trên
    return "pending"                                 # mới có một số, số đó vẫn trong ngưỡng
```

Máy xét từng số đã nhập. Một số hỏng là fail ngay, không cần chờ số kia. Cả hai đều trống, hoặc mới có một số mà số đó vẫn đúng, thì còn `pending`. Nhiệt 108 và hàm lượng 99,5 là đạt. Nhiệt 105 là fail dù hàm lượng tốt. Chỉ có nhiệt 108, chưa có hàm lượng, là chưa kết luận.

Nhiệt độ thân nồi và áp suất không vào hàm này.

## Hàm lượng trên phiếu Lab, `evaluate_lab_tca`

```python
def evaluate_lab_tca(ham_luong):                     # chỉ một số, không có nhiệt độ
    if ham_luong is None:
        return "pending"
    if ham_luong <= 99:                              # bằng 99 vẫn fail
        return "fail"
    return "pass"                                    # lớn hơn 99
```

Phiếu Lab không đo nhiệt độ đỉnh, nên hàm này không gọi luật CCP2. Nó chỉ chặn hàm lượng thấp.

## Ai gọi, rồi ghi vào đâu

`create_test` trong `backend/app/routers/lab.py` gọi `evaluate_ccp1` hoặc `evaluate_lab_tca`, ghi bảng `lab_tests`, và nếu là C14 thì ghi đè `ccp1_c14`, `ccp1_status` trên lô. Fail thì gọi mở CAPA. Lô không tự bị từ chối ở hàm này.

`add_operation` trong `backend/app/routers/production.py` gọi `evaluate_ccp2`, ghi `operation_records.ccp2_status`. Không ghi CCP2 lên bảng lô.

Đạt CCP2 chưa được dùng hàng. Lô thành phẩm vẫn chờ ký.

--------------------------------------------------------------------------------------------------------------

Thuật toán 1 — So sánh số với ngưỡng (CCP)

- CCP1 – evaluate_ccp1: Kiểm tra chỉ số C14 khi nhận tinh dầu quế. Nếu nằm trong khoảng 13,02–14,39 thì đạt (pass), ngoài khoảng thì không đạt (fail), chưa nhập thì chờ (pending).

- CCP2 – evaluate_ccp2: Kiểm tra nhiệt độ đỉnh nồi từ 107–110 và hàm lượng phải lớn hơn 99. Cả hai đạt mới kết luận pass, một chỉ số không đạt thì fail, thiếu dữ liệu thì pending.

- Lab – evaluate_lab_tca: Chỉ kiểm tra hàm lượng. Lớn hơn 99 là đạt, nhỏ hơn hoặc bằng 99 là không đạt, chưa có số thì chờ.

Cách lưu dữ liệu: Các hàm chỉ tính toán và trả kết quả, không tự ghi database. create_test và add_operation gọi các hàm này để lưu trạng thái vào đúng bảng.

Nguyên tắc: So sánh với ngưỡng quy định, không tự suy đoán dữ liệu. CCP2 đạt không đồng nghĩa lô thành phẩm được phép sử dụng.