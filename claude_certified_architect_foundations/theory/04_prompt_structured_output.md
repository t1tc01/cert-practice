# Domain 4: Prompt và output có cấu trúc (20%)

> Schema bảo đảm **hình dạng**. Đúng hay sai về **nội dung** thì vẫn phải kiểm tra riêng.

Nền cần có: [Developer Foundations mảng 6](../../claude_certified_developer_foundations/theory/06_prompt_context_engineering.md). Thực hành: [lab 6, 7](../lab_offline/README.md). Kịch bản chính: CI/CD và trích xuất dữ liệu.

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **Precision** | Trong những thứ đã báo, bao nhiêu phần là đúng |
| **Recall** | Trong những thứ cần báo, bắt được bao nhiêu phần |
| **False positive** | Báo nhầm |
| **Few-shot** | Đưa vài ví dụ mẫu vào prompt |
| **JSON Schema** | Ngôn ngữ mô tả hình dạng của JSON: trường nào, kiểu gì, bắt buộc hay không |
| **Nullable** | Trường được phép mang giá trị `null` |
| **Lỗi cú pháp / lỗi ngữ nghĩa** | JSON sai hình dạng / đúng hình dạng nhưng sai ý nghĩa |
| **Validation-retry loop** | Kiểm tra, gửi lại lỗi cụ thể, trích xuất lại |
| **Batch** | Gửi nhiều request xử lý sau, rẻ hơn, không hẹn giờ xong |

## 2. Tiêu chí rõ ràng (4.1)

| Mơ hồ | Rõ |
|---|---|
| "Kiểm tra comment có đúng không" | "Chỉ báo khi comment mô tả hành vi **trái với** code" |
| "Hãy thận trọng" | "Báo: lỗi logic, bảo mật. Bỏ qua: đặt tên, format, thói quen của module" |
| "Chỉ báo khi chắc chắn" | Định nghĩa từng mức độ, mỗi mức có **ví dụ code** |

- "Thận trọng" và "chắc chắn cao" không cải thiện precision, vì model không có thước đo nào để bám vào.
- Một loại báo nhầm nhiều làm dev bỏ qua **cả** những loại đúng. **Tạm tắt** loại đó, sửa prompt, rồi bật lại.

## 3. Few-shot (4.2)

Dùng khi chỉ dẫn chi tiết vẫn cho kết quả không đều.

- 2–4 ví dụ nhắm vào **ca mơ hồ**, kèm lý do vì sao chọn cách này thay cho cách hợp lý khác. (Tài liệu Anthropic hiện khuyên 3–5 ví dụ, đặt trong thẻ `<example>`.)
- Cho thấy đúng **định dạng** mong muốn: vị trí, vấn đề, mức độ, cách sửa.
- Cho cả ví dụ **chấp nhận được** cạnh ví dụ có lỗi, để giảm báo nhầm.
- Trích xuất: cho ví dụ từ **nhiều kiểu tài liệu** (bảng, văn xuôi, trích dẫn trong dòng, thư mục cuối bài). Trường hay bị rỗng dù tài liệu có ghi thường là vì model chưa thấy kiểu trình bày đó.

Mục tiêu là model học **cách phán đoán**, không phải khớp mẫu.

## 4. Output có cấu trúc (4.3)

Đáp án của đề: định nghĩa một **tool** có `input_schema` là hình dạng bạn cần, đọc dữ liệu từ khối `tool_use`.

| Tình huống | `tool_choice` |
|---|---|
| Chưa biết loại tài liệu, có nhiều schema | `any` |
| Phải trích metadata trước | Ép đúng tool `extract_metadata` |
| Được phép trả lời bằng chữ | `auto` |

> **Đề và sản phẩm khác nhau.** `any` và ép tool trả lỗi 400 trên các model mới, xem [Domain 2](02_tools_mcp.md). Khi làm thật, cách gọn hơn là structured outputs: `output_config.format` với `json_schema`, hoặc tool `strict: true`. Kiểm tra `stop_reason` trước khi đọc kết quả.

### Thiết kế schema
```json
{"type": "object", "additionalProperties": false,
 "required": ["vendor", "due_date", "category", "category_detail"],
 "properties": {
  "vendor": {"type": "string"},
  "due_date": {"type": ["string", "null"], "description": "YYYY-MM-DD; null nếu tài liệu không ghi"},
  "category": {"type": "string", "enum": ["sale", "rental", "unclear", "other"]},
  "category_detail": {"type": ["string", "null"], "description": "Mô tả khi category là other"}}}
```

| Vấn đề | Thiết kế |
|---|---|
| Thông tin có thể không tồn tại | **Nullable**. Bắt buộc có giá trị là ép model bịa |
| Danh mục sẽ mở rộng | `"other"` kèm trường chi tiết |
| Tài liệu mập mờ | `"unclear"` |
| Nguồn ghi ngày, tiền nhiều kiểu | Quy tắc chuẩn hoá trong prompt |

## 5. Kiểm tra và thử lại (4.4)

Lần thử lại gửi đủ ba thứ: **tài liệu gốc**, **kết quả sai**, **lỗi cụ thể**. "Sai rồi, làm lại" là thử vận may.

| Lỗi | Thử lại có ích? |
|---|---|
| Ngày sai định dạng, trường đặt nhầm chỗ | Có |
| Thông tin **không có** trong tài liệu | **Không**. Lấy nguồn khác hoặc để null |
| Bản thân tài liệu mâu thuẫn | Không. Đánh dấu cho người xem |

**Tự phát hiện sai lệch:** trích cả `stated_total` (số ghi trên giấy) lẫn `calculated_total` (tổng các dòng). Lệch nhau thì gắn cờ, đừng chọn hộ. Nguồn mâu thuẫn thì đặt `conflict_detected: true`. Phép cộng nên làm lại bằng code.

**`detected_pattern`:** mỗi phát hiện ghi kèm mẫu code đã kích hoạt nó. Khi dev bác bỏ, bạn thống kê được mẫu nào hay báo nhầm.

## 6. Batch (4.5)

| | API thường | Message Batches |
|---|---|---|
| Giá | 100% | **50%** |
| Khi nào có | Ngay | Trong 24 giờ, không cam kết sớm hơn |
| Hợp với | Có người đang chờ: chặn merge | Báo cáo đêm, kiểm toán tuần |
| Gọi tool nhiều lượt trong một request | Bạn tự chạy vòng lặp | Không |

**Tính nhịp gửi:** tệ nhất = *cửa sổ gom* + 24 giờ. SLA 30 giờ thì gom tối đa 6 giờ, nên chọn **4 giờ** để còn 2 giờ xử lý lỗi.

**Khi có lỗi:** kết quả không theo thứ tự gửi, nên ghép bằng `custom_id`. Chỉ gửi lại phần hỏng, và **sửa nguyên nhân** trước (chia nhỏ tài liệu quá dài). Trước khi chạy hàng loạt, tinh chỉnh prompt trên mẫu nhỏ.

## 7. Review nhiều lượt, nhiều phiên (4.6)

| Vấn đề | Kiến trúc |
|---|---|
| Model duyệt code nó vừa viết | **Phiên độc lập**, không có lý lẽ của phiên trước |
| PR nhiều file, nhận xét không đều | Mỗi file một lượt + một lượt xuyên file |
| Quá nhiều phát hiện cần người xem | Lượt xác minh: mỗi phát hiện kèm độ tin cậy để **định tuyến** |

Bảo model "tự phê bình lại" hay bật suy nghĩ lâu hơn trong cùng phiên thì yếu hơn một phiên độc lập. Chạy ba lần rồi chỉ giữ lỗi xuất hiện hai lần sẽ **bỏ mất** lỗi khó.

**Tách tìm khỏi lọc:** lượt đầu báo hết, lượt sau lọc theo tiêu chí. Bắt một lượt vừa tìm vừa dè dặt thì nó tự giấu bớt lỗi thật.

## 8. Ví dụ giải đề

> *Hợp đồng không ghi ngày gia hạn, nhưng hệ thống vẫn trả về một ngày hợp lý. Trường `renewal_date` là string bắt buộc. Sửa gì trước?*

<details><summary>Lời giải</summary>

Cho `renewal_date` **nullable** và ghi rõ "null nếu tài liệu không nêu". Schema đang ép phải có giá trị. Thử lại không giúp vì thông tin không tồn tại. Kiểm tra định dạng ngày cũng vô ích: ngày bịa vẫn đúng định dạng.
</details>

## Tự kiểm tra
1. Review tự động báo 60% là chuyện đặt tên, dev bắt đầu bỏ qua tất cả. Làm gì trước?
2. SLA 28 giờ, dùng batch. Gom tối đa bao lâu?
3. JSON đúng schema 100% mà kế toán vẫn thấy sai tổng. Vì sao?

<details><summary>Đáp án</summary>

1. Tạm tắt loại "đặt tên", và định nghĩa rõ loại nào báo, loại nào bỏ qua.
2. 4 giờ là vừa khít (4 + 24). Muốn có dự phòng thì 2–3 giờ.
3. Schema chặn lỗi cú pháp, không chặn lỗi ngữ nghĩa. Thêm `calculated_total` và so với `stated_total`.
</details>

Tiếp theo: [Domain 5](05_context_reliability.md)
