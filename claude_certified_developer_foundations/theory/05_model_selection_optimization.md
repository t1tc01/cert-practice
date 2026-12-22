# Mảng 5: Model Selection and Optimization

> Dự đoán hành vi từ token, sampling và thinking; chọn tier theo ràng buộc quyết định; xử lý nguồn chi phí lớn nhất trước.

Thực hành: [lab_offline bài 5](../lab_offline/README.md)

## 1. Cơ chế sinh

### Token và đếm token
Tokenizer có thể đổi giữa các thế hệ, nên cùng văn bản có thể tốn nhiều token hơn trên model mới. Trước khi chia chunk hoặc dự báo chi phí, **đếm lại cho đúng model đích**:

```python
n = client.messages.count_tokens(
    model="claude-opus-5-5", system=SYSTEM, messages=messages, tools=tools,
).input_tokens
```

Đừng dùng tokenizer của hãng khác (như `tiktoken`) hay công thức "1 token = 4 ký tự", nhất là với tiếng Việt.

### Sampling
Ở mỗi bước, model có một **phân phối xác suất** trên các token kế tiếp rồi **lấy mẫu** một token.

- **Temperature**: làm phân phối nhọn (thấp, ít bất ngờ) hay phẳng (cao, đa dạng).
- **top_p**: chỉ lấy trong nhóm token có tổng xác suất đạt p.
- **top_k**: chỉ lấy trong k token cao nhất.

Hai điều phải nhớ:
1. Kể cả temperature 0 cũng **không** đảm bảo output giống hệt nhau.
2. Model mới **từ chối** giá trị khác mặc định của cả ba (400). Đáp án "giảm temperature" vì thế thường sai.

Hệ quả cho test: assert trên **cấu trúc hoặc tiêu chí**, chạy nhiều lần, không so chuỗi y hệt.

### Thinking và effort
- **Thinking**: model viết ra phần suy luận trước khi trả lời. Token thinking tính tiền như output và **tính vào `max_tokens`**. `max_tokens` nhỏ có thể bị dùng hết trước khi có chữ nào hiển thị.
- **Adaptive thinking**: model tự quyết định có nghĩ không và nghĩ bao nhiêu, `thinking={"type": "adaptive"}`.
- **Effort**: núm vặn mức công sức tổng thể, `output_config={"effort": "low"}`, từ `low` tới `max`.
- **`budget_tokens`** (cách cũ): deprecated, model mới trả 400.

| Công việc | Effort |
|---|---|
| Phân loại, trích xuất đơn giản, nhạy độ trễ | `low` |
| Việc thường ngày | `medium` / `high` |
| Suy luận khó, code phức tạp | `high` trở lên, khi đo thấy có lợi |

Đổi thinking hoặc effort giữa chừng có thể làm mất cache. Hãy cố định theo từng loại tác vụ.

## 2. Chọn tier model

**Tier** là hạng model trong cùng một họ, đánh đổi giữa năng lực, tốc độ và giá: Haiku (nhanh, rẻ), Sonnet (cân bằng), Opus và Fable (mạnh, đắt hơn).

**Ràng buộc quyết định (binding constraint)** là yêu cầu mà nếu trượt thì mọi thứ khác vô nghĩa.

| Ràng buộc quyết định | Chọn |
|---|---|
| Khối lượng lớn, việc đơn giản | Tier **nhỏ nhất vượt qua eval** |
| Chất lượng của bước đó | Tier **mạnh nhất** |
| Độ trễ tương tác là giới hạn cứng | Tier **nhanh nhất** đạt chất lượng tối thiểu |

Chọn **theo từng bước**, không theo sản phẩm. Ví dụ hệ thống ticket: phân loại (nhỏ) → trích dữ liệu (nhỏ/vừa) → soạn trả lời khiếu nại pháp lý (mạnh).

### Phát hành phiên bản mới
1. Pin phiên bản hiện tại.
2. Chạy regression eval trên bản ứng viên với **prompt giống hệt**, để biết khác biệt đến từ model.
3. So theo **từng category**.
4. Triển khai theo giai đoạn: 5% → 25% → 100%, có đường quay lại.

"Mới hơn" hay "lớn hơn" không tự động là "tốt hơn cho prompt của tôi". Alias trôi lấy mất quyền quyết định thời điểm hành vi thay đổi.

## 3. Tối ưu chi phí

**Đọc `usage` trước, tối ưu sau.**

| Trường | Nghĩa |
|---|---|
| `input_tokens` | Input **không** qua cache, giá đầy đủ |
| `cache_creation_input_tokens` | Ghi vào cache, đắt hơn |
| `cache_read_input_tokens` | Đọc từ cache, rẻ hơn nhiều |
| `output_tokens` | Output, gồm cả thinking |

Tổng input = cộng cả ba trường đầu.

| Nguồn chi phí lớn nhất | Cách xử lý |
|---|---|
| Input có prefix lặp lại | **Prompt caching** |
| Input dài và thừa | Chiếu trường, prune kết quả tool |
| Output dài | Giới hạn độ dài trong prompt, hạ effort |
| Không ai chờ | **Batch** (−50%) |
| Việc dễ chạy trên model to | Đổi tier cho bước đó |

## 4. Prompt caching từ gốc

**Vấn đề:** mỗi lượt đều gửi lại cùng một system prompt dài. **Giải pháp:** máy chủ giữ lại phần đã xử lý, lần sau trùng thì đọc lại.

**Quy tắc duy nhất sinh ra mọi quy tắc khác: cache khớp theo PREFIX chính xác.** Một byte khác là mọi thứ sau nó mất cache.

```
tools ──► system ──► messages            (thứ tự cố định)
[ổn định nhất .................. hay đổi nhất]
              ▲                ▲
         breakpoint 1     breakpoint cuối (cuốn theo hội thoại)
```

| Khái niệm | Nghĩa |
|---|---|
| **Breakpoint** | Dấu `cache_control` nói "lưu tới đây". Tối đa **4** |
| **TTL** | Thời gian sống: **5 phút** mặc định, tuỳ chọn 1 giờ. Mỗi lần đọc làm mới |
| **Cold / warm** | Chưa có cache / đã có |
| **Độ dài tối thiểu** | Prefix ngắn hơn ngưỡng của model thì **âm thầm** không cache (512 tới 4.096 token tuỳ model) |
| **Lookback 20 khối** | Từ breakpoint, hệ thống chỉ dò ngược khoảng 20 khối để tìm cache cũ |

**Giá so với input thường:** ghi 5 phút ≈ 1,25×, ghi 1 giờ ≈ 2×, đọc ≈ 0,1× (một số model mới còn thấp hơn). Với TTL 5 phút, dùng lại **một lần** là đã có lời: 1,25 + 0,1 = 1,35 so với 2.

### Đặt breakpoint
```python
system=[
    {"type": "text", "text": QUY_TAC_VA_TAI_LIEU, "cache_control": {"type": "ephemeral"}},
],
messages=[{"role": "user", "content": f"Hôm nay {today}. {cau_hoi}"}],   # phần hay đổi ở SAU
```

- **Xếp lớp theo nhịp thay đổi:** tools (hiếm khi đổi) → tài liệu (đổi theo ngày) → hội thoại (đổi mỗi lượt).
- **Rolling breakpoint:** hội thoại dài ra thì đặt breakpoint ở khối cuối, dời theo mỗi lượt.

### Kẻ phá cache thầm lặng
| Lỗi | Sửa |
|---|---|
| `datetime.now()` trong system prompt | Đưa ngày vào user message, sau breakpoint |
| Request id hoặc tên user ở đầu prompt | Đưa xuống cuối |
| `json.dumps` không `sort_keys`, thứ tự tool thay đổi | Cố định thứ tự |
| Thêm bớt tool giữa hội thoại | Giữ nguyên bộ tool (tools đứng đầu prefix) |
| Đổi model giữa hội thoại | Cache riêng theo từng model |
| Bắn 50 request cold cùng lúc | Gửi **một** request trước để ghi cache, bắt đầu nhận response rồi gửi phần còn lại |
| Một lượt thêm hơn 20 khối | Thêm breakpoint ở giữa |

**Kiểm chứng:** `cache_read_input_tokens` phải lớn hơn 0 từ lần thứ hai.

## 5. Ví dụ giải đề

> *Chatbot có system prompt 8.000 token, mở đầu bằng "Thời gian hiện tại: 14:03:22". Đã đặt `cache_control` nhưng `cache_read_input_tokens` luôn bằng 0.*

<details><summary>Lời giải</summary>

Dòng thời gian đổi theo giây và nằm đầu prefix, nên không lần nào khớp. Còn tệ hơn không cache vì lần nào cũng trả giá ghi 1,25×. Chuyển thời gian vào user message. Các đáp án "tăng TTL lên 1 giờ" hay "thêm breakpoint" không sửa được prefix khác nhau.
</details>

## Tự kiểm tra
1. `max_tokens=300`, effort cao, câu trả lời trống, `stop_reason: max_tokens`. Vì sao?
2. Agent chạy cả giờ mà `input_tokens` chỉ 4.000. Có phải chi phí input rất thấp?
3. Chi phí: 90% là output. Bật prompt caching có đúng hướng không?

<details><summary>Đáp án</summary>

1. Thinking dùng hết ngân sách. Tăng `max_tokens` hoặc hạ effort.
2. Chưa chắc. Đó chỉ là phần không qua cache, phải cộng thêm hai trường cache.
3. Không. Caching chỉ giảm input. Giới hạn độ dài output và effort trước.
</details>

Tiếp theo: [Mảng 6: Prompt and Context Engineering](06_prompt_context_engineering.md)
