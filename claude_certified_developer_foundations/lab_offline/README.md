# Lab offline: chạy không cần API key, 0 đồng

Chín bài ngắn để nhìn tận mắt từng cơ chế. Muốn tự sửa code và được chấm thì sang [lab_de_thi](../lab_de_thi/README.md). Chỉ dùng thư viện chuẩn của Python (3.10 trở lên). Phần "model" và "máy chủ" được giả lập, nhờ vậy bạn thấy được những ca hiếm khó gây ra trên API thật.

```powershell
cd claude_certified_developer_foundations\lab_offline
```
```powershell
python 01_error_retry.py
```

| Bài | Code | Mảng | Nguyên tắc |
|---|---|---|---|
| 1 | [01_error_retry.py](01_error_retry.py) | [2](../theory/02_applications_integration.md) | Chỉ retry lỗi tạm thời; đừng chồng retry |
| 2 | [02_stream_assembler.py](02_stream_assembler.py) | [2](../theory/02_applications_integration.md) | Gom delta rồi mới parse; 200 vẫn có thể lỗi |
| 3 | [03_metrics.py](03_metrics.py) | [4](../theory/04_eval_testing_debugging.md) | Mẫu hiếm dùng recall; so theo category |
| 4 | [04_judge_and_trace.py](04_judge_and_trace.py) | [4](../theory/04_eval_testing_debugging.md) | Xác thực judge; assert trên trace |
| 5 | [05_cache_simulator.py](05_cache_simulator.py) | [5](../theory/05_model_selection_optimization.md) | Prefix phải giống từng byte |
| 6 | [06_defensive_parse.py](06_defensive_parse.py) | [6](../theory/06_prompt_context_engineering.md) | Lỗi phải ồn ào, không thành số 0 |
| 7 | [07_grounding_check.py](07_grounding_check.py) | [6](../theory/06_prompt_context_engineering.md) | Escape nguồn, kiểm chứng trích dẫn |
| 8 | [08_guardrails.py](08_guardrails.py) | [7](../theory/07_security_safety.md) | Làm cho hành động phá huỷ bất khả thi |
| 9 | [09_mcp_stdio/client.py](09_mcp_stdio/client.py) | [8](../theory/08_tools_mcp.md) | stdout chỉ mang giao thức |

**Cách học:** đọc câu "Đoán trước", viết dự đoán ra, chạy, rồi làm "Thử phá".

---

## Bài 1: Retry
**Đoán trước:** lỗi 400 được gọi mấy lần? Vòng 5 lần bọc ngoài SDK thì máy chủ nhận mấy request?
**Thử phá:** thêm `400` vào `RETRYABLE`. Bỏ `random.uniform`, thay bằng `base * 2 ** attempt`: nếu 1.000 client cùng hỏng thì sao?
**Tự kiểm tra:** tool `send_payment` bị timeout. Retry có an toàn không? Cần thêm gì?

<details><summary>Đáp án</summary>

Lỗi 400 được gọi 1 lần; máy chủ nhận 15 request. Retry thanh toán chỉ an toàn khi idempotent, ví dụ gửi kèm một khoá idempotency để hệ thống thanh toán bỏ qua lần trùng.
</details>

## Bài 2: Ghép stream
**Đoán trước:** mảnh JSON nào parse riêng được? Khi bị `max_tokens`, `content_block_stop` có tới không?
**Thử phá:** trong `assemble()`, xoá nhánh `case "error"`. Ca cuối còn bị phát hiện không, nhờ dòng nào?

<details><summary>Đáp án</summary>

Không mảnh nào. Trong kịch bản này khối vẫn đóng bình thường, nên phải xem cả `stop_reason`. Khi xoá nhánh `error`, kiểm tra thiếu `message_stop` vẫn bắt được, nhưng bạn mất loại lỗi cụ thể.
</details>

## Bài 3: Metric
**Đoán trước:** bộ luôn nói "bình thường" có accuracy bao nhiêu? Cao hay thấp hơn bộ thật?
**Thử phá:** đổi 12 báo oan thành 200. Precision ra sao, recall có đổi không?

<details><summary>Đáp án</summary>

99,0%, cao hơn bộ thật (98,6%). Tăng báo oan làm precision tụt mạnh, recall giữ nguyên vì nó không tính FP.
</details>

## Bài 4: Judge và trace
**Đoán trước:** chấm 1.000 lần, trung bình tiến về 3,0 hay 4,5?
**Thử phá:** sửa `judge` để bắt đúng 1 trong 2 ca hỏng, xem kappa. Thêm luật vào `check_trace`: không gọi `send_refund` quá một lần.

<details><summary>Đáp án</summary>

Về 4,5, tức chất lượng thật cộng bias. Bắt được 1 ca hỏng thì kappa tăng lên khoảng 0,64 dù đồng ý thô chỉ nhích từ 90% lên 95%.
</details>

## Bài 5: Cache
**Đoán trước:** đặt thời gian đầu prompt thì rẻ hơn hay đắt hơn không dùng cache?
**Thử phá:** ở kịch bản 10 phút, đổi `Cache(minimum=minimum)` thành `Cache(ttl=3600, minimum=minimum)` và `WRITE` thành `2.0`. Ba request đã có lời chưa?

<details><summary>Đáp án</summary>

Đắt hơn khoảng 25%, vì lần nào cũng trả giá ghi. Với TTL 1 giờ và ba request thì có lời: phần cache tốn 2 + 0,1 + 0,1 = 2,2 thay vì 3.
</details>

## Bài 6: Parse phòng thủ
**Đoán trước:** cách SAI ghi sổ bao nhiêu tiền?
**Thử phá:** bỏ đoạn kiểm tra `stop_reason`. Điều gì xảy ra với ca `max_tokens`, và vì sao retry y nguyên không giúp?

<details><summary>Đáp án</summary>

0đ, không có cảnh báo nào. Bỏ kiểm tra thì lỗi bị hiểu nhầm là "JSON hỏng", rồi model được yêu cầu sửa định dạng trong khi vấn đề là trần token.
</details>

## Bài 7: Grounding
**Đoán trước:** không escape thì model nhìn thấy mấy tài liệu?
**Thử phá:** thêm khẳng định "Không được đổi trả" trích đúng cụm "không được đổi trả". Vì sao code giữ nó dù kết luận sai ngữ cảnh?

<details><summary>Đáp án</summary>

Ba, gồm một tài liệu giả. Đoạn trích có thật (chỉ áp dụng cho hàng giảm giá) nên code giữ. Kiểm tra khẳng định có được nguồn **ủng hộ** hay không cần judge hoặc người.
</details>

## Bài 8: Guardrail
**Đoán trước:** `drop  table orders` có qua bộ lọc từ khoá không? URL nào trong bốn URL được phép?
**Thử phá:** đổi `egress_allowed` thành `"api.example.com" in url`. Bao nhiêu URL xấu lọt qua?

<details><summary>Đáp án</summary>

Có qua. Chỉ URL đầu tiên được phép. Với cách so chuỗi, hai URL giả mạo cuối cùng lọt qua.
</details>

## Bài 9: MCP qua stdio
```powershell
python 09_mcp_stdio\client.py
```
**Đoán trước:** mã đơn sai định dạng và tool không tồn tại trả về cùng một loại lỗi không?
**Thử phá:** thêm `print("debug")` vào `handle()` và chạy lại. Xoá phần kiểm tra trong `get_order_status` rồi gọi với `order_id=123`.

<details><summary>Đáp án</summary>

Không. Mã sai là `isError: true` để model tự sửa; tool không tồn tại là lỗi giao thức JSON-RPC. `print` ra stdout làm client không parse được.
</details>

`server.py` là bản rút gọn để nhìn thấy thông điệp thật. Làm sản phẩm thì dùng SDK MCP chính thức.
