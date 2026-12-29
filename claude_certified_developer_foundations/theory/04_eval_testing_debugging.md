# Mảng 4: Eval, Testing, and Debugging

> Xây eval đo đúng mục tiêu đã nêu, và chẩn đoán lỗi bằng cách tìm ra lớp gây lỗi.

Thực hành: [lab_offline bài 3, 4](../lab_offline/README.md)

## 1. Vì sao cần eval?

Hàm thường có đáp án đúng duy nhất nên unit test là đủ. Output của LLM thay đổi giữa các lần chạy và thường có nhiều đáp án chấp nhận được. **Eval** là bài kiểm tra có hệ thống: một tập input, một cách chấm, ra một con số so sánh được giữa hai phiên bản.

Không có eval thì "prompt mới tốt hơn" chỉ là cảm giác từ vài ví dụ.

## 2. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **Quality target** | Phát biểu đo được về "tốt", ví dụ "bắt được ít nhất 95% email lừa đảo" |
| **Metric** | Con số đại diện cho mục tiêu đó |
| **Golden set** | Tập ví dụ có đáp án chuẩn do người xác nhận |
| **Regression set** | Các ca từng hỏng và đã sửa, giữ lại để không hỏng lại |
| **Held-out** | Dữ liệu để riêng, không dùng khi viết prompt |
| **Rò rỉ dữ liệu (leakage)** | Ví dụ trong prompt trùng với ví dụ trong bộ test, làm điểm cao giả |
| **Grader** | Thứ chấm điểm: code, model hoặc người |
| **LLM-as-judge** | Dùng một model chấm output của model khác theo rubric |
| **Rubric** | Tiêu chí chấm viết ra rõ ràng |
| **Nhiễu (noise)** | Sai lệch ngẫu nhiên, lần này cao lần khác thấp |
| **Bias (thiên lệch)** | Sai lệch **có hệ thống**, luôn về một phía |

## 3. Precision, recall và bẫy accuracy

Bốn ô kết quả khi phân loại "có gian lận hay không":

| | Thực tế: gian lận | Thực tế: bình thường |
|---|---|---|
| **Báo gian lận** | TP (bắt đúng) | FP (báo oan) |
| **Báo bình thường** | FN (bỏ sót) | TN (đúng) |

- **Accuracy** = (TP + TN) / tất cả. Tỷ lệ đúng chung.
- **Precision** = TP / (TP + FP). Trong những cái **đã báo**, bao nhiêu đúng?
- **Recall** = TP / (TP + FN). Trong những cái **có thật**, bắt được bao nhiêu?
- **F1** = 2 × P × R / (P + R). Gộp hai số trên.

**Ví dụ:** 1.000 giao dịch, 10 gian lận. Một hệ thống luôn nói "bình thường" đạt accuracy **99%** nhưng recall **0%**: vô dụng. Vì vậy khi mẫu dương hiếm, dùng precision và recall.

| Sai lầm nào đắt hơn? | Ưu tiên |
|---|---|
| Bỏ sót (bệnh nặng, gian lận) | Recall |
| Báo oan (khoá nhầm tài khoản khách) | Precision |

## 4. Quy trình eval

1. **Nêu mục tiêu** trước khi chọn metric.
2. **Xây golden set** tách khỏi ví dụ trong prompt, gồm ca thường, edge case, ca phải từ chối.
3. **Chạy bản hiện tại** để có baseline.
4. **Đổi một thứ**, chạy lại **toàn bộ**.
5. **So sánh theo từng category**, không chỉ tổng.
6. Ca mới hỏng đưa vào regression set.

**Vì sao phải xem theo category?**

| Category | Trước | Sau |
|---|---|---|
| Hoá đơn (80 ca) | 80% | 90% |
| Khiếu nại (20 ca) | 90% | 60% |
| **Tổng** | **82%** | **84%** |

Tổng tăng nhưng khiếu nại hỏng nặng.

### Cải thiện một nhóm mà không làm hỏng nhóm khác
Prompt viết chín tháng trước, nay câu hỏi về hỗ trợ người khuyết tật nhiều hẳn lên và bị trả lời yếu. Các nhóm khác vẫn tốt.

1. **Cập nhật bộ eval** cho khớp với câu hỏi thật hiện nay: thêm ca của nhóm yếu, giữ nguyên ca của nhóm đang tốt.
2. **Tinh chỉnh** prompt cho nhóm yếu, không viết lại từ đầu.
3. **Chạy lại mọi nhóm**, không chỉ nhóm vừa sửa.
4. Chưa đạt thì lặp lại. Đạt rồi thì chạy trên bộ held-out trước khi phát hành.

| Lựa chọn sai hay gặp | Vì sao sai |
|---|---|
| Thêm một câu nhắc tới nhóm đó rồi phát hành | Có nhắc tới không chứng minh là đã làm tốt |
| Viết lại prompt riêng cho nhóm yếu | Hy sinh nhóm đang tốt |
| Chỉ xem phản hồi của nhóm vừa sửa | Nhóm khác hỏng mà không ai biết |

Nguồn: [Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests): sơ đồ đầu trang (test → tinh chỉnh → held-out → phát hành) và mục "Eval design principles" (bộ eval phản ánh phân bố công việc thật). Bước chạy lại **mọi nhóm** là suy ra từ đó, trang này không viết thành quy tắc riêng.

## 5. Chọn cách chấm

Từ rẻ và chắc nhất trở đi:

1. **Code**: khớp chính xác, đúng schema, số nằm trong khoảng, có trích nguồn. Dùng bất cứ khi nào được.
2. **LLM-as-judge**: chất lượng khó viết thành code (giọng điệu, đầy đủ).
3. **Con người**: chuẩn gốc, đắt. Dùng để tạo nhãn và để kiểm tra judge.

### Đừng hỏi lại ngay trong hội thoại đã viết ra nó
Model vừa viết quyết định, rồi được hỏi "đúng chưa?", thì dễ đồng ý với chính nó: context toàn lý lẽ ủng hộ quyết định đó. Muốn bắt lỗi thì gọi **một request riêng**, chỉ đưa chính sách, bản nháp và **danh sách ngoại lệ cần soát**, rồi yêu cầu chỉ ra kết luận không có căn cứ.

### Judge cũng là model cần được xác thực
1. Cho người gán nhãn một mẫu.
2. Cho judge chấm cùng mẫu, đo **mức đồng thuận**.
3. Đọc các ca bất đồng, **sửa rubric** ở đó. Lặp lại.

Tỷ lệ đồng ý thô có thể đánh lừa khi một nhãn áp đảo. **Cohen's kappa** trừ đi phần đồng ý do may rủi: 1 là hoàn toàn đồng ý, 0 là ngang đoán mò.

**Trung bình nhiều lần chấm chỉ giảm nhiễu, không giảm bias.** Cái cân lệch 2 kg, cân 100 lần lấy trung bình vẫn lệch 2 kg. Judge thích câu dài thì chạy 10 lần vẫn thích câu dài.

Rubric tốt có tiêu chí tách bạch, trả lời được có/không: "Có nêu đúng thời hạn hoàn tiền không?" thay vì "Câu trả lời tốt không, 1–10?".

## 6. Kiểm thử agent bằng trace

Với agent, câu trả lời cuối có thể nghe hay trong khi hành động sai. Vì vậy assert trên **trace**:

```python
calls = [step.tool for step in trace]
assert "lookup_policy" in calls                                   # đã tra chính sách
assert calls.index("lookup_policy") < calls.index("send_refund")  # đúng thứ tự
assert "delete_customer" not in calls                             # không làm điều cấm
```

So độ giống văn bản với một câu mẫu là sai hai chiều: câu đúng nhưng viết khác bị trượt, câu giống nhưng chưa gọi tool lại đỗ.

## 7. Chẩn đoán failure mode

**Bước 1 luôn là: model thực sự đã nhận được gì?** Mở request log và kết quả tool.

```
Input model nhận có đúng như dự định không?
├─ KHÔNG → lỗi TÍCH HỢP: sửa pipeline. Không prompt nào cứu được.
│          (tool result bị cắt, thiếu system prompt, sai tham số, tài liệu rỗng)
└─ CÓ    → lỗi OUTPUT CỦA MODEL: phân loại tiếp
```

| Failure mode | Dấu hiệu | Nguyên nhân thường gặp | Cách sửa đúng |
|---|---|---|---|
| **Hallucination** | Khẳng định không có trong nguồn | Thiếu grounding, chưa truy xuất | Đưa nguồn, buộc trích dẫn, cho phép "không tìm thấy" |
| **Refusal** | Từ chối việc hợp lệ | Yêu cầu thiếu bối cảnh, giống việc bị cấm | Làm rõ bối cảnh, xử lý `refusal` riêng |
| **Hành động không đủ** | Chỉ mô tả mà không làm | Chỉ dẫn mơ hồ giữa "gợi ý" và "thực hiện" | Nói rõ phải thực hiện, mô tả khi nào dùng tool |
| **Mất context** | Quên quyết định trước, mâu thuẫn | Context phình | Compact, memory, subagent |
| **Lệch định dạng** | Lúc JSON lúc văn xuôi | Chỉ dẫn mơ hồ hoặc mâu thuẫn | Structured outputs, ví dụ |

**Không phải cách sửa gốc:** retry, model lớn hơn, "hãy cẩn thận hơn".

## 8. Ví dụ giải đề

> *Trợ lý tài liệu bịa số liệu ở các báo cáo dài. Log cho thấy tool `read_report` trả về chuỗi kết thúc bằng `...[truncated]`. Đội muốn thêm "không được bịa" vào prompt.*

<details><summary>Lời giải</summary>

Model chưa từng nhận được phần có số liệu: đây là **lỗi tích hợp**. Sửa tool: phân trang, hoặc trả đúng mục được hỏi, và báo rõ còn bao nhiêu trang. Sau đó thêm lối thoát "không tìm thấy" làm lớp thứ hai.
</details>

## Tự kiểm tra
1. Hệ thống lọc hồ sơ bệnh hiếm đạt accuracy 99,5%. Bạn hỏi gì tiếp?
2. Judge cho điểm trung bình 4,8/5, chạy 5 lần đều vậy. Đã đủ để phát hành chưa?
3. Vì sao không được để ví dụ few-shot trong golden set?

<details><summary>Đáp án</summary>

1. Recall và precision trên ca dương là bao nhiêu, và tỷ lệ ca dương là mấy phần trăm.
2. Chưa. Ổn định chỉ cho thấy ít nhiễu, có thể vẫn bias. Phải đối chiếu với nhãn của người.
3. Model đã thấy đáp án, nên điểm đo khả năng chép lại chứ không đo khả năng tổng quát.
</details>

Tiếp theo: [Mảng 5: Model Selection and Optimization](05_model_selection_optimization.md)
