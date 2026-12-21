# Bài 5: Đọc trace, chỉ ra pattern còn thiếu (bài tập trên giấy)

Không cần chạy code. Đọc từng trace, tìm **triệu chứng lặp lại**, rồi gọi tên **pattern cấu trúc còn thiếu**. Đáp án ẩn bên dưới mỗi trace.

## Bảng tra cứu
| Triệu chứng trong trace | Pattern còn thiếu |
|---|---|
| Gọi đi gọi lại cùng một tool với cùng input | Tool error **có thể hành động** + **theo dõi trạng thái** (phát hiện lặp) + **giới hạn vòng** |
| Quên điều đã phát hiện ở bước trước / phiên trước | **Memory**: file ghi chú, kho lưu trữ ngoài, nạp lại khi cần |
| Context đầy output thô, càng về sau càng kém | **Prune** kết quả tool, **compact**, hoặc **subagent** cô lập việc nhiễu, chỉ trả tóm tắt |
| Tuyên bố "xong" mà không có bằng chứng | **Bước xác minh ở cấp harness** (chạy test, kiểm tra output) trước khi chấp nhận |

**Các cách sửa SAI (chỉ chữa triệu chứng):** tăng `max_turns`, giảm temperature, thêm "hãy cẩn thận / hãy kiểm tra kỹ" vào prompt.

---

## Trace 1
```
[vòng 1] → get_invoice({"id": "INV-2024-77"})      ← "Error"
[vòng 2] → get_invoice({"id": "INV-2024-77"})      ← "Error"
[vòng 3] → get_invoice({"id": "INV-2024-077"})     ← "Error"
[vòng 4] → get_invoice({"id": "INV-2024-77"})      ← "Error"
...
[vòng 25] ! Chạm giới hạn 25 vòng
```
Đồng nghiệp đề xuất: "Tăng max_turns lên 50 cho nó đủ thời gian thử."

<details><summary>Chẩn đoán</summary>

- **Triệu chứng:** lặp cùng một lệnh gọi.
- **Thiếu:** (1) lỗi **có thể hành động**: `"Error"` không nói gì. Phải là `"Không có hoá đơn INV-2024-77. Mã hoá đơn có dạng INV-YYYY-NNNNN (5 chữ số). Dùng search_invoices(customer=...) nếu không chắc mã."`; (2) harness **theo dõi** các lệnh đã gọi và chặn lệnh trùng; (3) giới hạn vòng **thấp** để thất bại sớm.
- Tăng `max_turns` chỉ làm tốn gấp đôi tiền cho cùng một vòng lặp vô ích.
</details>

## Trace 2
```
Phiên thứ Hai:  agent phát hiện "lỗi 502 chỉ xảy ra khi đơn > 50 sản phẩm". Kết thúc phiên.
Phiên thứ Ba:   người dùng: "tiếp tục điều tra lỗi 502 hôm qua"
                agent: → read_logs(...) → read_logs(...) → ... (đọc lại từ đầu)
                agent: "Có vẻ lỗi liên quan đến đơn hàng lớn?"
```

<details><summary>Chẩn đoán</summary>

- **Triệu chứng:** quên phát hiện trước đó.
- **Thiếu:** **memory**. Agent cần tool ghi phát hiện vào file ghi chú (ví dụ `notes/loi-502.md`) hoặc kho lưu trữ ngoài, và phiên sau nạp lại file đó khi cần. Bản thân API không nhớ gì giữa các lần gọi.
</details>

## Trace 3
```
[vòng 1]  → run_sql("SELECT * FROM orders")             ← 48.000 dòng (95.000 token)
[vòng 2]  → run_sql("SELECT * FROM order_items")        ← 210.000 dòng (bị cắt)
[vòng 3]  → grep_logs("error")                          ← 12.000 dòng
[vòng 4]  agent trả lời sai câu hỏi ban đầu, lặp lại một số liệu đã đọc ở vòng 1 không chính xác
```
Đồng nghiệp đề xuất: "Thêm vào system prompt: 'Hãy chú ý kỹ câu hỏi ban đầu'."

<details><summary>Chẩn đoán</summary>

- **Triệu chứng:** context đầy output thô.
- **Thiếu:** (1) **prune** ở cấp tool: tool trả về tối đa N dòng + tổng số dòng + gợi ý lọc; (2) **compact** hoặc context editing để dọn kết quả tool cũ; (3) **subagent** làm phần đọc dữ liệu nặng và chỉ trả về tóm tắt vài dòng cho agent chính.
- Câu nhắc trong prompt không làm context nhỏ đi.
</details>

## Trace 4
```
[vòng 6] → edit_file("checkout.py", ...)
[vòng 7] agent: "Tôi đã sửa xong lỗi tính phí vận chuyển. Mọi thứ hoạt động tốt." [end_turn]
```
Sau khi deploy, test `test_shipping_fee` đỏ.
Đồng nghiệp đề xuất: "Giảm temperature để nó cẩn thận hơn" và "thêm 'luôn chạy test' vào prompt".

<details><summary>Chẩn đoán</summary>

- **Triệu chứng:** tuyên bố thành công không có bằng chứng.
- **Thiếu:** **bước xác minh ở cấp harness**. Ví dụ Stop hook chạy test suite, đỏ thì không cho kết thúc (xem bài 4). Harness, không phải model, quyết định khi nào "xong" được chấp nhận.
- "Luôn chạy test" trong prompt là lời đề nghị. Temperature không liên quan đến việc có bằng chứng hay không (và trên các model mới, tham số sampling thậm chí không còn được nhận).
</details>

## Trace 5 (tổng hợp)
```
Subagent "code-reviewer" có tool: read_file, edit_file, run_bash, git_push
[vòng 3] reviewer → edit_file("auth.py", ...)     # "sửa luôn cho nhanh"
[vòng 4] reviewer → git_push(...)
```

<details><summary>Chẩn đoán</summary>

- **Triệu chứng:** subagent làm việc vượt vai trò.
- **Thiếu:** **least privilege**: reviewer chỉ cần `read_file` (có thể thêm `run_bash` ở chế độ chỉ đọc). Không đưa tool thì không thể gọi. Thêm PreToolUse chặn `git push` làm lớp thứ hai.
</details>

## Tự kiểm tra
Với mỗi trace, viết một câu theo mẫu: "Triệu chứng là ___, thiếu pattern ___, sửa ở tầng ___ (tool / harness / kiến trúc), không phải ở prompt vì ___."
