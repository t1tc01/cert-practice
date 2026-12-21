# Bài 3: Prefill bị từ chối → structured outputs

## Mục tiêu
- Thấy model mới từ chối prefill bằng lỗi 400.
- Dùng structured outputs để ép định dạng JSON một cách chắc chắn.

## Lý thuyết cần nhớ
- **Prefill** là gửi message cuối có `role: "assistant"` để "mớm" phần mở đầu câu trả lời (ví dụ `{` để ép JSON). Model từ 4.6 trở đi **trả 400** cho kiểu này.
- Thay thế bằng **structured outputs**: khai báo schema, API đảm bảo output khớp schema.
  - `client.messages.parse(..., output_format=PydanticModel)`: SDK sinh schema từ class và trả `r.parsed_output` đã kiểm tra.
  - `client.messages.create(..., output_config={"format": {"type": "json_schema", "schema": {...}}})`: tự viết schema, rồi `json.loads` khối text.
- Schema thô cần có `required` và `additionalProperties: false`.

## Chạy
```powershell
python 03_prefill_vs_structured_output.py
```

## Đoán trước khi chạy
1. Phần A in ra gì?
2. Phần B: kiểu dữ liệu của `r.parsed_output` là gì?
3. Phần C: có cần `try/except` quanh `json.loads` không?

<details><summary>Kết quả mong đợi</summary>

1. `400 như dự đoán: ...` kèm thông báo lỗi của API về prefill.
2. Một instance `Lead` (Pydantic), truy cập được `.email`, `.wants_demo`.
3. Về định dạng thì không cần, vì API bảo đảm JSON hợp lệ. Nhưng vẫn nên kiểm tra `stop_reason` trước: nếu bị `max_tokens` cắt thì JSON sẽ dở dang.
</details>

## Thử phá
- Đổi `wants_demo: bool` thành `wants_demo: int` và xem Claude điền gì.
- Ở phần C, bỏ `"additionalProperties": False` và xem API phản ứng thế nào.
- Ở phần B, hạ `max_tokens` xuống `20`.

## Lỗi hay gặp
- Dùng tham số cũ `output_format` trên `messages.create()`. Tham số đúng là `output_config.format` (riêng `messages.parse` vẫn nhận `output_format`).
- Nhờ prompt "chỉ trả JSON" rồi dùng regex cắt chuỗi: không đảm bảo được kết quả.

## Tự kiểm tra
- Ứng dụng cũ dùng prefill `"["` để nhận danh sách. Bạn chuyển sang cách mới thế nào?
