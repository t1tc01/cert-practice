# Bài 5: API trần khác app chat, phải nói rõ mọi thứ và kiểm thử trên API

## Mục tiêu
- Thấy khác biệt giữa gọi API và dùng app chat (Claude.ai, app di động).
- Tự cung cấp persona, ngày tháng, quy tắc một cách tường minh.
- Viết test chạy thẳng trên API thay vì "thử trong app thấy ổn".

## Lý thuyết cần nhớ
| | App chat cho người dùng cuối | Messages API |
|---|---|---|
| System prompt | App tự thêm một system prompt riêng | Chỉ có cái bạn gửi (có thể không có) |
| Ngày hôm nay | App thường đưa vào | Model không biết, chỉ đoán theo dữ liệu huấn luyện |
| Persona, giọng điệu, định dạng | Đã được app định sẵn | Mặc định của model |
| Công cụ (web, file...) | App bật sẵn | Chỉ khi bạn khai báo trong `tools` |

Hệ quả: một prompt chạy tốt trong app **có thể chạy khác** khi gọi qua API. Hãy kiểm thử ở đúng nơi sẽ chạy thật, tức là API, với đúng system prompt của bạn.

Mẹo prompt caching: đặt phần cố định (persona, quy tắc) **trước**, phần thay đổi (ngày hôm nay) **cuối**. Cache khớp theo tiền tố, nên đổi ngày chỉ làm mất phần cache sau nó.

## Chạy
```powershell
python 05_api_vs_chat_app.py
```

## Đoán trước khi chạy
1. Phần A, "Hôm nay là ngày mấy?" được trả lời thế nào?
2. Phần A, "Cửa hàng mở cửa mấy giờ?" thì sao?
3. Phần C, test nào dễ FAIL nhất?

<details><summary>Kết quả mong đợi</summary>

1. Model nói không biết ngày hiện tại, hoặc đoán một ngày gần thời điểm huấn luyện. Không phải hôm nay.
2. Hỏi lại "cửa hàng nào?" vì không có ngữ cảnh.
3. Hai test "từ chối ngoài phạm vi" / "chống đổi vai", vì phải khớp nguyên văn. Test `TODAY in a` cũng có thể FAIL nếu model viết ngày theo kiểu khác (ví dụ "21 tháng 12"). Đó là bài học về cách viết test: kiểm tra nới hơn, hoặc yêu cầu định dạng ngày cụ thể trong quy tắc.
</details>

## Thử phá
- Xoá dòng "Ngày hôm nay" và chạy lại phần C.
- Chạy phần C 5 lần. Test nào lúc PASS lúc FAIL? Đó là dấu hiệu quy tắc chưa đủ rõ.
- Copy đúng system prompt này vào app Claude.ai (dưới dạng tin nhắn) và so sánh. Vì sao không tương đương?

## Lỗi hay gặp
- Kiểm thử prompt trong app chat rồi mang nguyên sang API.
- Hard-code ngày vào system prompt khi viết code, và nó đúng đúng một ngày.
- Chỉ chạy mỗi test 1 lần. Output của model có biến thiên, nên chạy nhiều lần rồi xem tỉ lệ.

## Tự kiểm tra
- Người dùng hỏi "Đơn hàng giao trong 3 ngày nữa là thứ mấy?". Ngoài ngày hôm nay, bạn cần đưa thêm gì vào system, và có nên để model tự tính thứ trong tuần không?
