# Chat — nhìn từ khóa rồi đọc kho

Demo đang `AI_PROVIDER=local` trong `backend/.env`. Không gọi ChatGPT.

Ô trên web `frontend/src/components/AssistantWidget.tsx` chỉ gửi câu. Luật ở server.

Cửa: `ask_assistant` trong `backend/app/routers/assistant.py`.

Phân loại: `classify_intent` trong `backend/app/services/assistant_intent.py`.

Chọn hàm và ghép câu: `answer_question`, `_route_local_tools`, `run_tool` trong `backend/app/services/assistant.py`.

## Giải thuật

```python
def answer_question(cau, user):
    y = classify_intent(cau)          # chữ thường, gộp khoảng trắng
    if y là chào hoặc cảm ơn hoặc ngoài phạm vi:
        trả câu có sẵn
        không đọc kho

    ten_ham, tham_so = nhin_tu_khoa(cau)
    # "tồn kho"        → đọc tồn
    # "thu hồi" + mã   → simulate_recall
    # "thu hồi" thiếu mã → báo thiếu mã, không gọi
    # "CAPA"           → danh sách phiếu đang mở
    # "hạn dùng"       → lô sắp hết hạn

    if ten_ham không có trong danh sách cho phép:
        lỗi
    so_lieu = ham_do_database(tham_so, user)
    return ghép chữ từ so_lieu          # không bịa thêm số
```

`classify_intent` xét lần lượt: chào, cảm ơn, hướng dẫn màn hình, thu hồi, CAPA, hạn dùng, trạng thái lô, tồn kho. Không khớp thì từ chối. Không có nhánh “không hiểu thì cứ trả tồn kho”.

Hàm đọc hạn dùng kiểm tra vai trò. Lab hỏi hạn dùng thì 403.

Sau khi trả lời, router ghi `assistant_query_logs`: ai hỏi, nguyên câu, tên hàm. Không ghi câu trả lời làm số liệu gốc.

Chat gọi `simulate_recall` giống nút thu hồi, nhưng không lưu bảng `recall_simulations`.

Nếu đổi sang `openai` hoặc `ollama`, mô hình chỉ được chọn tên hàm. Số vẫn do hàm Python của server tính. Mai demo thì nói đúng nhánh local.
