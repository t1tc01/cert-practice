# Bài 6: Message Batches

## Mục tiêu
- Gửi nhiều request một lúc theo kiểu bất đồng bộ.
- Lấy kết quả và ghép đúng theo `custom_id`.
- Biết khi nào nên dùng batch.

## Lý thuyết cần nhớ
- Batch là **bất đồng bộ**: gửi xong nhận `batch.id`, kết quả có sau (thường vài phút, tối đa 24 giờ).
- **Giảm 50%** giá so với gọi thường.
- Mỗi request có `custom_id` do bạn đặt. Kết quả về **không theo thứ tự** nên phải ghép theo `custom_id`, không theo vị trí.
- Mỗi kết quả có `result.type`: `succeeded` / `errored` / `canceled` / `expired`. Một request lỗi không làm hỏng cả batch.
- Không dùng được với streaming, `fallbacks`, `speed`.
- Phù hợp với việc **không ai đang ngồi chờ**: chấm điểm hàng loạt, tóm tắt tài liệu qua đêm, gán nhãn dữ liệu.

Vòng đời: `create` → `retrieve` (đợi `processing_status == "ended"`) → `results`.

## Chạy
```powershell
python 06_batch.py
# vài phút sau, thay <id> bằng id vừa in ra:
python 06_batch.py <id>
```

## Đoán trước khi chạy
1. Lần chạy đầu tiên có in câu trả lời nào không?
2. Thứ tự in "về theo thứ tự" có giống `7, 12, 97, 221` không?
3. Có `stop_reason` không?

<details><summary>Kết quả mong đợi</summary>

1. Không. Chỉ có `batch.id`.
2. Có thể khác. Đó là lý do có `custom_id`.
3. Có, nằm trong `res.result.message.stop_reason`. Mỗi kết quả thành công là một `Message` bình thường, nên vẫn phải xử lý `max_tokens`, `refusal` như mọi khi.
</details>

## Thử phá
- Thêm một request có `model="khong-ton-tai"` để thấy chỉ request đó `errored`.
- Đặt trùng `custom_id` cho hai request và xem API phản ứng thế nào.

## Lỗi hay gặp
- Ghép kết quả theo index (`results[0]` ứng với câu hỏi đầu tiên).
- Dùng batch cho chatbot: người dùng phải chờ hàng phút.

## Tự kiểm tra
- Bạn cần phân loại 50.000 email cũ, và cần trả lời 1 email khách vừa gửi. Mỗi việc chọn batch hay gọi thường? Vì sao?
