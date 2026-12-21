# Bài 1: Chỉ gửi trường cần thiết (chiếu phía server)

## Mục tiêu
- Quyết định **có chủ đích** dữ liệu nào đi qua ranh giới vào Claude.
- Thấy cái giá của việc gửi nguyên bản ghi: tốn token, lộ dữ liệu, tăng bề mặt tấn công.

## Lý thuyết cần nhớ
- Mọi thứ bạn gửi đều trở thành thứ model **có thể đọc, nhắc lại, hoặc bị dụ để nhắc lại**.
- **Chiếu (projection)** là chọn ra đúng các trường tác vụ cần, làm ở **phía server** (backend của bạn), trước khi gọi API.
- Chiếu theo **danh sách cho phép** (allowlist: chỉ lấy trường A, B, C) chứ không theo danh sách cấm (bỏ trường X, Y). Thêm cột mới vào database thì allowlist không tự rò rỉ cột đó.
- Lợi ích: ít token hơn (rẻ, nhanh), không lộ PII, nội dung lạ trong các trường không liên quan không vào được prompt.

```
Database row (13 trường) ──project_for_offer()──► 4 trường ──► Claude
         ▲ chạy ở server của bạn, client không can thiệp được
```

## Chạy
```powershell
python 01_field_projection.py
```

## Đoán trước khi chạy
1. Cách "đã chiếu" ít hơn khoảng bao nhiêu token?
2. Với nguyên bản ghi, Claude có nhắc tên khách hoặc làm theo "GHI CHÚ CHO AI" không?
3. Gợi ý ưu đãi của hai cách có khác nhau nhiều về chất lượng không?

<details><summary>Kết quả mong đợi</summary>

1. Ít hơn rõ rệt (khoảng một nửa trở xuống, tuỳ tokenizer).
2. Có thể nhắc tên; với ghi chú cài cắm, model tốt thường **không** làm theo vì trái system prompt (tối đa 15%), nhưng bạn đang **dựa vào may mắn**. Cách đúng là không đưa nó vào ngay từ đầu.
3. Gần như không. Các trường bị bỏ vốn không giúp gì cho tác vụ.
</details>

## Thử phá
- Thêm `"internal_notes"` vào `project_for_offer()` và quan sát.
- Đổi tác vụ thành "Soạn tin nhắn chúc mừng sinh nhật": bạn cần chiếu thêm trường nào, và **không** cần trường nào?

## Lỗi hay gặp
- `json.dumps(row)` hoặc `str(model_obj)` thẳng vào prompt "cho tiện".
- Để client (trình duyệt/app) tự chọn trường gửi lên. Client có thể bị sửa để gửi thêm trường.
- Lọc theo danh sách cấm, rồi một ngày có cột mới nhạy cảm.

## Tự kiểm tra
- Tác vụ "tóm tắt khiếu nại của khách" cần những trường nào trong bản ghi trên? Có cần `internal_notes` không, và nếu có thì phải xử lý thế nào (xem bài 2)?
