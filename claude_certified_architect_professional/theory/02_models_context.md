# Domain 2: Model, prompt và context (13%)

> Mục tiêu không phải là câu trả lời hay nhất, mà là đạt **mọi** ràng buộc bắt buộc với ít token nhất.

Nền cần có: [Developer Foundations mảng 5](../../claude_certified_developer_foundations/theory/05_model_selection_optimization.md) và [mảng 6](../../claude_certified_developer_foundations/theory/06_prompt_context_engineering.md). Thực hành: [lab 4, 5](../lab_offline/README.md).

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **Model tier** | Bậc model: Haiku (nhỏ, nhanh, rẻ), Sonnet (vừa), Opus (lớn) |
| **Quality floor** | Mức chất lượng tối thiểu, chốt trước khi đo |
| **Underspecification** | Prompt bỏ trống điều quan trọng, model tự điền mỗi lần một kiểu |
| **Output contract** | Mô tả chính xác output phải có gì, dạng nào, thiếu thì ghi sao |
| **Native thinking** | Model suy nghĩ trong khối riêng trước khi trả lời |
| **Prompted reasoning** | Bạn viết trong prompt "phân tích từng bước rồi kết luận" |
| **Effort** | Tham số điều khiển mức công sức model bỏ ra |
| **Cache breakpoint** | Điểm đánh dấu: từ đầu tới đây thì lưu lại để dùng tiếp |
| **TTL** | Thời gian một bản cache còn sống |
| **Context editing / compaction / memory tool** | Xoá kết quả tool cũ / tóm tắt lượt cũ / ghi ra ngoài context |

## 2. Chọn tier

1. Liệt kê ràng buộc bắt buộc: độ trễ, chi phí, chất lượng.
2. Chốt ngưỡng chất lượng **trước** khi chạy eval.
3. Loại từng tier bằng cách gọi tên ràng buộc nó **vi phạm**.
4. Trong số còn lại lấy cái rẻ nhất.
5. Đọc điểm **theo nhóm**. Nhóm không đạt thì định tuyến lên tier cao hơn, đừng hạ ngưỡng.

Ví dụ: tier nhỏ đạt trung bình 95% nhưng nhóm tranh chấp chỉ 61%. Định tuyến riêng 5% số ca đó lên tier lớn vẫn rẻ hơn nhiều so với đưa tất cả lên tier vừa.

## 3. Chẩn đoán system prompt

Đọc xem prompt **im lặng** ở đâu.

| Triệu chứng | Prompt thiếu | Bổ sung |
|---|---|---|
| Lúc trả lời dài, lúc ngắn, lúc có bảng | Output contract | Các trường, thứ tự, độ dài, cách ghi khi thiếu |
| Trả lời cả câu hỏi ngoài lề | Phạm vi | Việc trong phạm vi, ngoài phạm vi, và câu trả lời khi ngoài phạm vi |
| Tự hứa điều không được phép | Ràng buộc | Nêu rõ, và **cưỡng chế bằng code** nếu là bắt buộc |
| Từ chối cả ca hợp lệ | Ràng buộc quá tay | Nới, thêm ví dụ ca được chấp nhận |

Viết kịch bản cứng cho mọi tình huống là chữa quá liều. Đổi model lớn hơn để bù cho prompt thiếu là trả tiền cho sự mơ hồ.

## 4. Kỹ thuật prompt: chọn cái nhẹ nhất sửa được lỗi

| Lỗi quan sát thấy | Kỹ thuật |
|---|---|
| Không có lỗi, việc rõ ràng | **Zero-shot** |
| Định dạng hoặc phán đoán khó tả bằng lời | **Few-shot**, ví dụ cân bằng giữa các nhãn |
| Sai ở logic nhiều điều kiện | **Thinking** (hoặc prompted reasoning nếu cần thấy các bước trong output) |
| Hệ thống sau không parse được | **Structured output** |

Mỗi bậc đều thêm token và độ trễ cho **mọi** lần gọi. JSON hỏng thì đừng thêm thinking; suy luận sai thì đừng thêm schema.

## 5. Thành phần context và kinh tế token

Đo bằng trường `usage`, đừng đoán. Với mỗi phần, hỏi "bước này có cần không?".

| Phần chiếm chỗ | Cách giảm |
|---|---|
| Kho kiến thức gửi lại mỗi lần | Truy xuất đúng lúc cần |
| Trạng thái thời gian thực dán vào prompt | Tool |
| Lịch sử dài | Tóm tắt lượt cũ, giữ nguyên văn con số |
| Output tool | Tỉa trường không dùng |

Lập ngân sách theo **phiên thực tế lớn nhất**, không theo cả cửa sổ. Cache làm token lặp **rẻ hơn** nhưng chúng vẫn **chiếm chỗ** trong cửa sổ.

## 6. Cache và đóng gói

```
[tool] [system: chỉ dẫn, guardrail, định nghĩa]  ← breakpoint
[nội dung riêng của từng request: ngày giờ, tên khách, tài liệu]
```
Cache khớp theo tiền tố. Một dấu thời gian ở dòng đầu làm mọi lần gọi đều trượt.

**Có đáng cache không?** Ghi cache 5 phút tốn 1,25 lần giá input, ghi 1 giờ tốn 2 lần, đọc lại thường khoảng 0,1 lần (vài model mới còn thấp hơn). Loại 5 phút có lời từ lần dùng thứ **hai**, loại 1 giờ từ lần thứ **ba**. Request thưa hơn TTL thì chỉ có lỗ.

**Dùng lại giữa các đội:** quy trình ổn định thì đóng thành **Skill có phiên bản**, không sao chép đoạn prompt. Sửa một chỗ, rollback một chỗ.

## 7. Effort và vòng đời context

- Suy luận là **tiền** và **thời gian**. Model hiện tại điều khiển bằng adaptive thinking và `effort`, không bằng `budget_tokens`.
- Tăng effort ở bước mà eval cho thấy thiếu chính xác. Bước định tuyến, phân loại đơn giản thì để thấp.

| Vấn đề của phiên dài | Chiến lược |
|---|---|
| Kết quả tool cũ chất đống, tra lại được | **Context editing** |
| Dữ kiện phải sống lâu: mã, quyết định | **Memory tool** |
| Hội thoại dài, cần giữ mạch | **Compaction** (mất chi tiết, không lấy lại được) |

Thường phải kết hợp: ghi dữ kiện quan trọng ra memory **trước** khi compaction. Chi tiết và cái giá về cache ở [Developer Professional domain 1](../../claude_certified_developer_professional/theory/01_agent_architecture.md).

## 8. Ví dụ giải đề

> *Prompt 12.000 token giống nhau cho mọi request, 200 request mỗi phút, tỷ lệ cache hit 0%. Dòng đầu của system prompt là "Bây giờ là {thời gian}". Sửa gì?*

<details><summary>Lời giải</summary>

Chuyển thời gian xuống **sau** breakpoint. TTL 1 giờ không giúp vì tiền tố khác nhau ở mỗi lần gọi. Rút ngắn prompt có ích nhưng không chữa nguyên nhân.
</details>

## Tự kiểm tra
1. Eval: Sonnet 91%, Opus 96%, ngưỡng 90%, độ trễ tối đa 2 giây, Opus 3 giây. Chọn gì?
2. Agent 6 tiếng quên quyết định ở giờ đầu sau khi compaction. Thiết kế thiếu gì?
3. Tác vụ chạy 1 lần mỗi ngày, prompt 50.000 token. Có nên cache?

<details><summary>Đáp án</summary>

1. Sonnet, sau khi kiểm tra từng nhóm. Nó đạt mọi ràng buộc; Opus vi phạm độ trễ.
2. Ghi quyết định ra memory tool, ngoài context.
3. Không, trừ khi trong lần chạy đó prompt được gọi nhiều lần. Cache hết hạn từ lâu trước lần sau.
</details>

Tiếp theo: [Domain 3](03_integration.md)
