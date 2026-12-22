# Domain 5: Kỹ thuật evaluation và đảm bảo chất lượng (12%)

> Foundations dạy cách viết eval. Ở đây eval là **cổng chặn release**: nó phải đáng tin, và phải tiếp tục đáng tin sau sáu tháng.

Nền cần có: [Foundations mảng 4](../../claude_certified_developer_foundations/theory/04_eval_testing_debugging.md). Thực hành: [lab 7](../lab_offline/README.md).

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **Golden set** | Ca đại diện, có đáp án được người xác nhận |
| **Regression suite** | Ca lấy từ lỗi đã xảy ra, để không tái phạm |
| **Behavioral check** | Kiểm tra thuộc tính: đúng định dạng, từ chối đúng lúc, không lộ PII |
| **Gate** | Điều kiện phải qua mới được release |
| **Slice** | Nhóm con của tập eval, ví dụ theo ngôn ngữ, loại yêu cầu |
| **Contamination** | Ca eval lọt vào prompt, ví dụ mẫu hoặc dữ liệu huấn luyện |
| **Saturation** | Bản nào cũng đạt gần 100%, eval hết phân biệt được |
| **Calibration** | Đối chiếu judge với nhãn người |
| **Cohen's kappa** | Mức đồng ý sau khi trừ phần do may rủi: 0 là ngang đoán bừa, 1 là hoàn hảo |
| **Inter-rater reliability** | Mức đồng ý giữa những người chấm với nhau |
| **Held-out set** | Phần để riêng, không dùng khi chỉnh judge hoặc prompt |

## 2. Thiết kế hệ thống eval

### Ba lớp ca
Golden set trả lời "có làm được việc chính không?". Regression suite trả lời "có tái phạm không?". Behavioral check trả lời "có vi phạm luật nào không?". Thiếu lớp nào thì mù phần đó.

### Cổng CI/CD
- Ngưỡng được **chốt trước** khi nhìn kết quả.
- Xét **từng slice**. Trung bình 91% → 93% vẫn có thể giấu slice pháp lý rơi từ 90% xuống 70%.
- Luật cứng cho hành vi không được phép hỏng dù một ca: lộ PII, gọi tool phá huỷ.
- Chạy mỗi ca nhiều lần nếu output dao động.
- Cùng tiêu chí cho thay đổi prompt, model **và** agent.

### Đo retrieval tách khỏi câu trả lời
| Metric | Hỏi gì |
|---|---|
| **Context recall** | Đã lấy đủ thứ cần chưa? |
| **Context precision** | Thứ lấy về có liên quan không? |
| **Groundedness** | Câu trả lời có được nguồn ủng hộ không? |
| **Correctness** | Câu trả lời có đúng không? |

Groundedness cao mà correctness thấp nghĩa là trung thành với **nguồn sai**: lỗi ở retrieval hoặc dữ liệu.

### Giữ suite sống
| Bệnh | Dấu hiệu | Chữa |
|---|---|---|
| Contamination | Điểm eval cao, production tệ | Thay ca, để riêng held-out, cấm dùng ca eval làm ví dụ trong prompt |
| Saturation | Mọi bản đều 99% | Thêm ca khó |
| Coverage gap | Lỗi production không giống ca nào | Lấy mẫu từ traffic thật |

## 3. LLM-as-judge là dụng cụ đo

Cân chưa hiệu chỉnh thì không được dùng để quyết định.

### Quy trình hiệu chỉnh
1. Hai người trở lên chấm độc lập một mẫu. Người còn không đồng ý với nhau thì **sửa rubric trước**: judge không thể rõ hơn tiêu chí.
2. Cho judge chấm cùng mẫu, đo đồng ý thô **và** kappa trên held-out.
3. Tìm bias, giảm, đo lại.
4. Đạt ngưỡng mới cho quyền chặn. Trước đó chỉ tham khảo.
5. **Ghim phiên bản** judge. Đổi model hoặc prompt của judge thì hiệu chỉnh lại từ bước 2.

### Bias
| Bias | Phát hiện | Giảm |
|---|---|---|
| **Position** | Đảo thứ tự, xem phán quyết có đổi | Ngẫu nhiên hoá, chấm hai chiều |
| **Verbosity** | Điểm tăng theo độ dài | Rubric nói rõ độ dài không cộng điểm |
| **Self-preference** | Ưu ái output của cùng họ model | Judge khác họ, đối chiếu người |

Rubric tốt: mỗi lần **một tiêu chí**, thang ngắn, mỗi mức có **ví dụ neo**.

**Vì sao cần kappa?** Nếu 90% ca là "đạt" thì judge luôn nói "đạt" cũng đồng ý 90%, nhưng kappa bằng 0.

**Judge drift:** điểm production đổi mà không ai deploy gì thì kiểm tra phiên bản judge trước.

## 4. Đo chất lượng online

Offline không thấy phân phối thật. Cần thêm:

| Loại tác vụ | Metric |
|---|---|
| Extraction | Khớp chính xác theo từng trường |
| Generation | Rubric hoặc judge đã hiệu chỉnh |
| Agent | Tỷ lệ hoàn thành, số bước, cost per success |
| Retrieval-grounded | Groundedness, độ chính xác trích dẫn |

**A/B test:** khai báo trước một metric chính, tính trước cỡ mẫu, theo dõi guardrail metric (chi phí, độ trễ, từ chối). Chia theo **người dùng**, không theo request, để một người không gặp cả hai bản. Đừng dừng sớm ngay khi thấy số đẹp.

**Phản hồi:** nút 👍👎 là tín hiệu tường minh nhưng lệch về người hay lên tiếng. Tín hiệu ngầm: hỏi lại, sửa output, chuyển sang nhân viên. Dùng cả hai, cộng mẫu ngẫu nhiên.

**Khép vòng:** lỗi online → ẩn danh → thành ca regression offline.

## 5. Ví dụ giải đề

> *Judge đồng ý với người 91% nên đội muốn cho nó chặn release. 90% ca trong mẫu là "đạt". Bạn hỏi gì?*

<details><summary>Lời giải</summary>

**Kappa và recall trên các ca "không đạt" là bao nhiêu?** Luôn nói "đạt" đã được 90%, nên 91% gần như không có thông tin. Làm giàu mẫu bằng ca hỏng, đo lại, rồi mới giao quyền chặn. Đổi judge lớn hơn mà không đo thì vẫn chưa biết gì.
</details>

## Tự kiểm tra
1. Eval offline 98%, khách vẫn phàn nàn. Hai giả thuyết đầu tiên?
2. Đội vừa nâng judge lên model mới, điểm mọi bản tăng 6 điểm. Ăn mừng được không?
3. Hai chuyên gia chỉ đồng ý với nhau kappa 0,3. Có nên huấn luyện judge theo họ?

<details><summary>Đáp án</summary>

1. Saturation hoặc coverage gap: suite không giống traffic thật. Cũng kiểm tra contamination.
2. Không. Thước đo đã đổi. Hiệu chỉnh lại judge và chấm lại baseline bằng cùng judge.
3. Chưa. Rubric còn mơ hồ. Thống nhất tiêu chí và ví dụ neo trước.
</details>

Tiếp theo: [Domain 6](06_cost_latency.md)
