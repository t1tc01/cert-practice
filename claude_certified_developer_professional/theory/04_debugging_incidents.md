# Domain 4: Debug nâng cao và ứng phó sự cố (10%)

> Hai kỹ năng khác nhau. **Trong** sự cố: cầm máu trước. **Sau** sự cố: tìm lớp gây lỗi, chứng minh bằng replay, và để lại một ca eval.

Nền cần có: [Foundations mảng 4](../../claude_certified_developer_foundations/theory/04_eval_testing_debugging.md). Thực hành: [lab 5](../lab_offline/README.md).

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **Harness** | Code quanh model: vòng lặp, ghép context, chạy tool, xử lý stop |
| **Triage** | Phân loại nhanh mức nghiêm trọng và phạm vi |
| **Mitigation** | Giảm thiệt hại ngay, chưa cần biết nguyên nhân |
| **Root cause** | Nguyên nhân gốc |
| **Rollback / roll forward** | Quay về bản cũ / vá rồi đi tiếp |
| **Shed load** | Chủ động từ chối bớt tải để phần còn lại sống |
| **Runbook** | Hướng dẫn từng bước cho một loại sự cố |
| **Blameless postmortem** | Phân tích sự cố tập trung vào hệ thống, không vào người |
| **Non-deterministic** | Cùng input, kết quả có thể khác |

## 2. Tìm lớp gây lỗi

**Bước 0 luôn là: đọc đúng request mà model đã nhận.** Không phải code sinh ra nó, mà là payload thật.

| Lớp | Câu hỏi kiểm tra | Ví dụ |
|---|---|---|
| **Dữ liệu** | Nguồn có đúng, còn mới, có mặt trong context? | Index còn chính sách cũ |
| **Tool** | Tool trả gì? Lỗi có rõ ràng không? | Timeout trả về `[]`, model tưởng "không có đơn" |
| **Harness** | Context có bị cắt, đảo thứ tự, thiếu `tool_result`? | Cắt lịch sử làm mất yêu cầu gốc |
| **Model** | Mọi thứ trên đều đúng mà vẫn sai? | Suy luận sai, lúc này mới sửa prompt hoặc model |

Kiểm tra từ dưới lên: "tại model" là kết luận **cuối cùng**, sau khi loại trừ ba lớp kia.

### Theo loại lỗi
**Không tất định.** Một lần chạy không chứng minh gì. Chạy cùng input N lần trước và sau khi sửa, so **tỷ lệ**. Nếu lỗi xảy ra 10%, chạy 5 lần không lỗi vẫn có xác suất 59% dù chưa sửa gì (0,9⁵).

**Nhiều lượt.** Tìm lượt **đầu tiên** đi sai, không phải lượt lộ ra lỗi. Các lượt sau chỉ xây trên cái sai đó.

**Nhiều agent.** Tìm lần bàn giao sai đầu tiên: so thứ supervisor giao với thứ worker hiểu, thứ worker trả với thứ supervisor dùng.

**Refusal.** Là một lớp lỗi riêng: xem `stop_reason` và `stop_details`, nhóm theo chủ đề, kiểm tra nội dung lạ trong context (ví dụ tài liệu truy xuất chứa đoạn nhạy cảm). Tăng retry không chữa.

**Grounding.** Chunk đúng có trong context không? Không thì lỗi ở retrieval ([Domain 2](02_integration_reliability.md)). Có thì lỗi ở generation.

### Quy tắc chứng minh
1. Một giả thuyết, **một** thay đổi.
2. Replay ca lỗi: tỷ lệ lỗi phải giảm.
3. Chạy regression suite: không hỏng chỗ khác.

## 3. Ứng phó sự cố

```
Phát hiện → Triage → MITIGATE → Thông báo → Chẩn đoán → Sửa gốc → Postmortem → Eval mới
                        ▲
              làm ngay, chưa cần biết vì sao
```

| Tình huống | Mitigation |
|---|---|
| Vừa đổi prompt, model hoặc config | **Rollback** thay đổi gần nhất |
| Nhà cung cấp quá tải | Circuit breaker, fallback, chế độ suy giảm |
| Tải tăng vọt | Shed load, ưu tiên việc tương tác |
| Agent làm hành động gây hại | Tắt tool hoặc thu hồi credential |
| Chi phí tăng mất kiểm soát | Trần ngân sách, dừng tenant gây ra |

**Tìm tác nhân:** mở lịch sử thay đổi trước. Phần lớn sự cố bắt đầu ngay sau một thay đổi, kể cả thay đổi "nhỏ" như mô tả tool hay cấu hình gateway. Vì vậy prompt và config phải nằm trong lịch sử deploy như code.

**Thông báo:** ảnh hưởng gì, tới ai, đang làm gì, khi nào cập nhật tiếp. Đừng đoán nguyên nhân khi chưa chắc.

**Rollback model:** prompt có thể đã được chỉnh cho model mới. Phải rollback **cả cặp** đã từng được eval cùng nhau.

## 4. Vòng lặp học hỏi

Một sự cố chỉ "đóng" khi để lại:

| Tài sản | Ví dụ |
|---|---|
| **Regression eval** từ trace lỗi thật (đã ẩn danh) | 12 ca hoàn tiền bị trả lời cụt |
| **Alert hoặc SLI** bắt được sớm hơn | Tỷ lệ `max_tokens` theo tính năng |
| **Runbook** cập nhật | "Cách rollback cặp prompt + model" |
| **Thay đổi hệ thống** | Cổng CI chặn nếu tỷ lệ cụt tăng |

"Nhắc mọi người cẩn thận hơn" không phải hành động khắc phục.

## 5. Ví dụ giải đề

> *14:00 deploy prompt mới. 14:20 tỷ lệ tác vụ hoàn thành giảm từ 92% xuống 70%. Một kỹ sư muốn đọc trace để tìm nguyên nhân trước khi làm gì. Bạn làm gì đầu tiên?*

<details><summary>Lời giải</summary>

**Rollback prompt, xác nhận chỉ số hồi phục, thông báo; rồi mới chẩn đoán trên trace đã lưu.** Bằng chứng không mất đi khi rollback. Vá nóng prompt trên production là thay đổi thứ hai chưa được eval.
</details>

## Tự kiểm tra
1. Agent trả lời "bạn không có đơn nào" cho khách có 5 đơn. Kiểm tra gì trước?
2. Sửa prompt xong, chạy lại 3 lần đều đúng. Đủ chưa?
3. Rollback xong chỉ số không hồi phục. Kết luận gì?

<details><summary>Đáp án</summary>

1. Output thật của tool trong trace: có thể tool lỗi nhưng trả danh sách rỗng.
2. Chưa. Biết tỷ lệ lỗi trước khi sửa, chạy đủ nhiều lần để thấy khác biệt, rồi chạy regression suite.
3. Thay đổi đó có thể không phải tác nhân. Xem các thay đổi khác quanh thời điểm đó: tool, index, gateway, nền tảng, phân phối input.
</details>

Tiếp theo: [Domain 5](05_evaluation.md)
