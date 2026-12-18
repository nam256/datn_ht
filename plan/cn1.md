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
