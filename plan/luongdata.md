# Một lô đi qua các hàm nào

Mỗi bước là một hàm. Hàm sai thì rollback, không giữ dòng dở.

```text
1. stock_receipt                         stock.py
   tạo lô: quantity = số nhập
           ccp1_status = pending
           quality_status = quarantine
   thêm phiếu nhập
   chưa gọi ccp.py

2. create_test                           lab.py
   gọi evaluate_ccp1                     ccp.py
   ghi lab_tests
   ghi ccp1_c14, ccp1_status lên lô
   fail thì create_capa_for_failure      capa.py
   lô vẫn chưa bị từ chối

3. change_batch_status                   quality.py
   gọi transition_batch                  quality_release.py
   đi từng bậc tới "chờ ký"
   chỉ vào chờ ký khi ccp1 đã pass
   thêm lịch sử, thêm phiếu ký chưa có người ký

4. change_batch_status lần nữa
   attp ký: released hoặc rejected
   rejected thì mở CAPA
   PDF dựng sau, khi đã released và đã có giờ ký

5. approve_order                         production.py
   gọi suggest_fefo                      fefo.py
   không đủ → rollback, mẻ vẫn nháp
   đủ → ghi material_reservations active
   quantity của lô chưa giảm
   mẻ = approved

6. start_order                           production.py
   kiểm tra lại đã ký, CCP1, hạn, tồn
   trừ quantity
   phiếu xuất
   ghi production_material_usages
   giữ chỗ = consumed
   mẻ = running

7. add_operation                         production.py
   gọi evaluate_ccp2                     ccp.py
   ghi operation_records.ccp2_status
   fail thì mở CAPA
   không ghi CCP2 lên lô

8. complete_order                        production.py
   muốn ra thành phẩm: phải có CCP2 pass và không có CCP2 fail
   tạo lô mới quality_status = awaiting_release
   lô mới chưa được dùng
   mẻ = done, output_batch_id trỏ lô mới

9. ký lô thành phẩm                      lại transition_batch

10. simulate_recall                      recall.py
    đi usage → mẻ → lô ra
    create_recall_simulation             reports.py
    chỉ thêm recall_simulations
    không sửa quantity
```

Nhìn một hơi: nhập thì cách ly, Lab nhập số, An toàn thực phẩm ký, duyệt mẻ chỉ hứa hàng, chạy mẻ mới trừ hàng, đo đạt ở nồi vẫn phải ký lần nữa, thu hồi chỉ đọc cây.
