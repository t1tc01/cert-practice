# Claude Certified Architect – Professional (CCAR-P): tài liệu ôn

Tiếp nối [Architect Foundations](../claude_certified_architect_foundations/README.md). Foundations hỏi "chọn thiết kế nào?". Professional đưa bạn một **bản thiết kế, log, cấu hình hoặc SLA của người khác** và hỏi: ràng buộc nào quyết định, chỗ nào hỏng trước, và cái giá của cách sửa là gì.

Phạm vi Foundations được coi là kiến thức nền, nên hãy chắc phần đó trước.

## Đề thi

| | |
|---|---|
| Số câu | 70 (60 tính điểm, 10 không tính và không được đánh dấu) |
| Thời gian | 120 phút, khoảng 103 giây mỗi câu |
| Dạng câu | Tình huống, chọn một hoặc nhiều; đề nói rõ cần chọn mấy |
| Điểm đạt | 720 trên thang 100–1.000 |
| Lệ phí | 175 USD |
| Điều kiện | Không bắt buộc có Foundations, nhưng được khuyến nghị |
| Nơi thi | Pearson: tại nhà (OnVUE) hoặc trung tâm |
| Hiệu lực | 12 tháng, gia hạn đúng hạn thì miễn phí |
| Thi lại | Chờ 14, 30, rồi 90 ngày; tối đa 4 lần trong 12 tháng |

Nguồn: exam guide v1.1, áp dụng **từ 7/12/2026**. Tài liệu ôn viết cho bản cũ (63 câu) có tỉ trọng domain khác, đừng dùng để chia thời gian học.

## Lộ trình

| Domain | Tỉ trọng | Lý thuyết | Thực hành |
|---|---|---|---|
| 1. Thiết kế giải pháp và kiến trúc | 18% | [01](theory/01_solution_design.md) | [lab 1, 2, 3](lab_offline/README.md) |
| 2. Model, prompt và context | 13% | [02](theory/02_models_context.md) | [lab 4, 5](lab_offline/README.md) |
| 3. Tích hợp | **21%** | [03](theory/03_integration.md) | [lab 5, 6, 7](lab_offline/README.md) |
| 4. Evaluation, kiểm thử, tối ưu | 17% | [04](theory/04_evaluation_optimization.md) | [lab 8, 9](lab_offline/README.md) |
| 5. Quản trị, an toàn, rủi ro | 16% | [05](theory/05_governance_risk.md) | [lab 1, 10](lab_offline/README.md) |
| 6. Stakeholder và vòng đời | 7% | [06](theory/06_stakeholder_lifecycle.md) | [lab 11](lab_offline/README.md) |
| 7. Hỗ trợ đội phát triển | 8% | [07](theory/07_enablement.md) | [lab 12](lab_offline/README.md) |

Sau đó làm [35 câu luyện tập](theory/luyen_tap.md). Từ lạ thì tra [từ điển](theory/tu_dien.md).

**Thứ tự gợi ý:** 1 → 3 (39% đề), rồi 4 → 5 (33%), cuối cùng 2 → 6 → 7 (28%).

## Sáu phản xạ của đề này
1. **Tìm ràng buộc cứng trước.** Nó loại phương án trước khi bạn bàn sở thích.
2. **Phương án nào cũng có giá.** Đáp án "không có trade-off" là sai.
3. **Cổng duyệt đặt theo khả năng đảo ngược và mức hệ trọng,** không theo độ tự tin của model.
4. **Danh tính và quyền nằm ở server,** không nằm trong prompt.
5. **Đọc theo nhóm, chốt ngưỡng trước.** Trung bình che lỗi.
6. **Hứa bằng số đo kèm phạm vi,** và ghi rõ rủi ro còn lại.

## Cách đọc một câu hỏi có tài liệu kèm theo
1. Đọc **câu hỏi cuối** trước, để biết cần tìm gì.
2. Gạch các ràng buộc có số hoặc có chữ "phải", "chỉ được".
3. Tìm **dòng bất thường**: hai số không khớp, một tham số thừa, một bước không ai kiểm tra.
4. Loại đáp án sửa một lớp khác với lớp đang hỏng.
5. Còn hai đáp án thì chọn cái **cưỡng chế được**, không phải cái nhắc nhở.

## Học chung với các kỳ thi khác trong repo

| Bạn đã học | Phần đọc nhanh được | Phần mới |
|---|---|---|
| [CCAR-F](../claude_certified_architect_foundations/README.md) | Orchestrator, tool, MCP | Nơi triển khai, quản trị, SLA, ADR |
| [CCDV-P](../claude_certified_developer_professional/README.md) | Retry, idempotency, judge, chi phí, cấu hình Claude Code | Phân công người và AI, tuân thủ, bàn giao |

## Thực hành thật
Exam guide mô tả người thi có khoảng 3 năm làm kiến trúc hoặc nền tảng, và ít nhất 6 tháng với Claude trong production. Lab ở đây chỉ mô phỏng. Hãy tự làm với một hệ thống bạn biết:

- [ ] Vẽ luồng input → xử lý → output → feedback, chỉ ra thành phần hỏng đầu tiên khi tải tăng 10 lần
- [ ] Viết một ADR đủ mục, kể cả rủi ro còn lại và người chấp nhận
- [ ] Rà danh sách tool của một agent, gỡ hoặc thu hẹp ít nhất một cái
- [ ] Lập bảng nghĩa vụ → kiểm soát → bằng chứng → người phụ trách
- [ ] So hai prompt với nhiều lượt mỗi ca, chốt mức chênh trước khi chạy
- [ ] Nhờ một người ngoài dự án thử vận hành chỉ bằng gói bàn giao của bạn
- [ ] Đóng một workflow Claude Code thành plugin, cài thử ở repo khác

## Nguồn và độ chính xác
- **Phạm vi**: [exam guide chính thức v1.1, từ 7/12/2026](https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946420/Claude_Certified_Architect_-_Professional_Exam_Guide_Updated_Dec_7.pdf), đủ 39 kỹ năng. [Practica](https://certprep.practica.asia/vi/ccar-p) là trang ôn độc lập, có thêm câu hỏi và thi thử.
- **Chi tiết sản phẩm** (nơi triển khai, ZDR, khoá managed settings, permission mode): đối chiếu với tài liệu chính thức vào 12/2026. Đây là phần đổi nhanh nhất, hãy xem lại trước khi thi và trước khi tư vấn khách: [API](https://platform.claude.com/docs), [Claude Code](https://code.claude.com/docs).
- **Chỗ đề khác sản phẩm**: đề giả định cloud marketplace không có runtime do Anthropic chạy; tài liệu Managed Agents hiện liệt kê cả Amazon Bedrock. Xem [Domain 1](theory/01_solution_design.md).
- **Lời giảng, ví dụ, lab, câu hỏi**: tự soạn. Số liệu trong lab và câu hỏi là giả lập. Phần tuân thủ là kiến thức ôn thi, không phải tư vấn pháp lý.
