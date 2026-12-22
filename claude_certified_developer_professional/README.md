# Claude Certified Developer – Professional (CCDV-P): tài liệu ôn

Tiếp nối [phần Foundations](../claude_certified_developer_foundations/README.md). Foundations hỏi "xây thế nào cho đúng?". Professional hỏi "nó **đang chạy** với người dùng thật, và vừa hỏng: làm gì?".

Bạn nên chắc Foundations trước: exam guide coi toàn bộ phạm vi đó là kiến thức nền.

## Đề thi

| | |
|---|---|
| Số câu | 70 (60 tính điểm, 10 không tính và không được đánh dấu) |
| Thời gian | 120 phút, khoảng 103 giây mỗi câu |
| Dạng câu | Tình huống, chọn một hoặc nhiều; đề nói rõ cần chọn mấy |
| Điểm đạt | 720 trên thang 100–1.000 |
| Lệ phí | 175 USD |
| Điều kiện | Không bắt buộc có Foundations, nhưng được khuyến nghị |
| Hiệu lực | 12 tháng, gia hạn đúng hạn thì miễn phí |
| Thi lại | Chờ 14, 30, rồi 90 ngày; tối đa 4 lần trong 12 tháng |

Nguồn: exam guide v1.0, tháng 11/2026.

## Lộ trình

| Domain | Tỉ trọng | Lý thuyết | Thực hành |
|---|---|---|---|
| 1. Kiến trúc agent và điều phối | 17% | [01](theory/01_agent_architecture.md) | [lab 1](lab_offline/README.md) |
| 2. Tích hợp, độ tin cậy, grounding | **20%** | [02](theory/02_integration_reliability.md) | [lab 2, 3, 4](lab_offline/README.md) |
| 3. Observability và giám sát | 12% | [03](theory/03_observability.md) | [lab 5, 6](lab_offline/README.md) |
| 4. Debug nâng cao và sự cố | 10% | [04](theory/04_debugging_incidents.md) | [lab 5](lab_offline/README.md) |
| 5. Evaluation và chất lượng | 12% | [05](theory/05_evaluation.md) | [lab 7](lab_offline/README.md) |
| 6. Chi phí và độ trễ | 8% | [06](theory/06_cost_latency.md) | [lab 8](lab_offline/README.md) |
| 7. Guardrail và bảo mật | 11% | [07](theory/07_guardrails_security.md) | [lab 9](lab_offline/README.md) |
| 8. Đội agent lập trình | 10% | [08](theory/08_fleet_operations.md) | [lab 10](lab_offline/README.md) |

Sau đó làm [30 câu luyện tập](theory/luyen_tap.md). Từ lạ thì tra [từ điển](theory/tu_dien.md).

**Thứ tự gợi ý:** 2 → 1 → 3 (49% đề), rồi 5 → 4 → 6 (30%), cuối cùng 7 → 8 (21%).

## Sáu phản xạ của đề này
1. **Phân loại rồi mới phản ứng.** Rate limit, output cụt, từ chối, context đầy là bốn việc khác nhau.
2. **Cưỡng chế ngoài model** cho mọi thứ không đảo ngược được.
3. **Cầm máu trước, chẩn đoán sau.**
4. **Đo theo slice và theo cohort.** Số trung bình che lỗi.
5. **Hiệu chỉnh rồi mới trao quyền chặn:** judge, AI review, bộ lọc.
6. **Một thay đổi mỗi lần,** có đường rollback đã diễn tập.

## Phần không học được từ giấy
Exam guide khuyên bạn đã **vận hành** ít nhất một agent dùng tool trong production. Lab ở đây chỉ mô phỏng. Nếu chưa có hệ thống thật, hãy tự dựng một agent nhỏ và làm lần lượt:

- [ ] Gắn trace, metric token và chi phí, bảng phân tích `stop_reason`
- [ ] Đặt một SLO và một cảnh báo burn rate
- [ ] Dựng regression suite chặn CI
- [ ] Hiệu chỉnh judge với khoảng 50 nhãn do người chấm
- [ ] Red-team bằng nội dung độc, đóng đường khai thác, thử lại
- [ ] Gây một sự cố giả, rollback, viết postmortem
- [ ] Chạy hai agent trên hai worktree rồi gộp

## Nguồn và độ chính xác
- **Phạm vi**: [exam guide chính thức v1.0](https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794947325/Claude_Certified_Developer-Professional_Exam_Guide.pdf), đủ 25 kỹ năng. [Practica](https://certprep.practica.asia/vi/ccdv-p) là trang ôn độc lập, có thêm câu hỏi và thi thử.
- **Chi tiết sản phẩm** (mã lỗi, tên tham số, khoá cấu hình): đối chiếu với tài liệu chính thức vào 12/2026. Các mục này đổi nhanh, hãy xem lại trước khi thi: [API](https://platform.claude.com/docs), [Claude Code](https://code.claude.com/docs), [MCP](https://modelcontextprotocol.io).
- **Lời giảng, ví dụ, lab, câu hỏi**: tự soạn. Số liệu trong lab là giả lập.
