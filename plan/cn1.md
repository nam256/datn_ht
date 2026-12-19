# SPC — vẽ giới hạn từ các điểm cũ

File tính: `backend/app/services/spc.py`, hàm `calculate_spc`. Không ghi database, không mở CAPA, không thay CCP.

Cửa đọc số: `get_spc` trong `backend/app/routers/lab.py`. Lấy C14 hoặc hàm lượng trong `lab_tests`, xếp từ cũ đến mới.

## Giải thuật

```python
def calculate_spc(cac_so):
    if len(cac_so) < 10:
        return chưa đủ dữ liệu, chưa có giới hạn

    cu = cac_so bỏ số cuối          # số cuối không được tự nới giới hạn
    mean = trung bình của cu
    do_lech = độ lệch chuẩn của cu
    ucl = mean + 3 * do_lech
    lcl = mean - 3 * do_lech

    for so in cac_so:
        if so < lcl hoặc so > ucl:
            đánh dấu mất kiểm soát
```

Nếu độ lệch bằng 0 thì điểm nào không trùng mean là mất kiểm soát.

Dưới 10 điểm vẫn trả các điểm để vẽ, nhưng mean và hai đường giới hạn để trống.

Mất kiểm soát trên biểu đồ không có nghĩa là fail CCP. CCP là so ngưỡng cố định trong `ccp.py`. SPC là so với đám đo trước đó.
-------------------------------------------------------------------------------------------------------------
Thuật toán 6 — Kiểm soát chất lượng bằng biểu đồ SPC

File: backend/app/services/spc.py, hàm calculate_spc.

1. Lấy dữ liệu: Truy vấn các kết quả C14 hoặc hàm lượng từ bảng lab_tests, sắp xếp từ cũ đến mới.
2. Kiểm tra số lượng: Nếu có dưới 10 điểm thì chưa đủ dữ liệu để tính giới hạn kiểm soát, nhưng vẫn trả dữ liệu để vẽ biểu đồ.
3. Tính trung bình: Lấy các điểm cũ (bỏ điểm cuối) để tính giá trị trung bình.
4. Tính giới hạn: Tính độ lệch chuẩn, sau đó xác định giới hạn trên (UCL) và giới hạn dưới (LCL) bằng mức ±3 độ lệch chuẩn.
5. Phát hiện bất thường: So sánh từng điểm với hai giới hạn. Điểm vượt UCL hoặc thấp hơn LCL được đánh dấu mất kiểm soát.
6. Trả kết quả: Trả các điểm đo, đường trung bình và giới hạn kiểm soát để hiển thị biểu đồ.

Nguyên tắc: SPC dùng dữ liệu quá khứ để theo dõi biến động quy trình, không tự ghi database, không mở CAPA và không thay đổi kết quả CCP.

Phân biệt: CCP kiểm tra theo ngưỡng cố định; SPC theo dõi sự ổn định dựa trên dữ liệu đo trước đó.