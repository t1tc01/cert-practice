# Claude Certified Associate – Foundations (CCAO-F): tài liệu ôn

Kỳ thi dành cho người đi làm dùng Claude hằng ngày, **không cần viết code**: vận hành, marketing, nhân sự, quản lý dự án, đào tạo. Đề đưa tình huống công việc và hỏi bạn **quyết định thế nào**.

## Đề thi

| | |
|---|---|
| Số câu | 70 (60 tính điểm, 10 không tính và không được đánh dấu) |
| Thời gian | 120 phút, khoảng 103 giây mỗi câu |
| Dạng câu | Tình huống, chọn một hoặc nhiều; đề nói rõ cần chọn mấy |
| Điểm đạt | 720 trên thang 100–1.000 |
| Lệ phí | 99 USD |
| Điều kiện | Không có; nên dùng Claude thường xuyên trong công việc |
| Nơi thi | Pearson: tại nhà (OnVUE) hoặc trung tâm |
| Hiệu lực | 12 tháng, gia hạn đúng hạn thì miễn phí |
| Thi lại | Chờ 14, 30, rồi 90 ngày; tối đa 4 lần trong 12 tháng |

Nguồn: exam guide v1.1, áp dụng **từ 7/12/2026**. Đề trước ngày đó có 7 domain và 60 câu; tài liệu ôn cũ chia tỉ trọng khác. Đề **không** hỏi thuộc lòng giá, giới hạn hay kích thước context.

## Lộ trình

| Domain | Tỉ trọng | Lý thuyết | Thực hành |
|---|---|---|---|
| 1. Xác định công việc và viết prompt | 15% | [01](theory/01_prompting.md) | [Bài 1](thuc_hanh/README.md#bài-1-ba-cách-viết-prompt) |
| 2. Đánh giá và kiểm soát chất lượng | **20%** | [02](theory/02_output_evaluation.md) | [Bài 2](thuc_hanh/README.md#bài-2-bắt-lỗi-bản-nháp), [3](thuc_hanh/README.md#bài-3-con-số-phải-đúng) |
| 3. Chọn tính năng, model, context | 15% | [03](theory/03_capability_model_context.md) | [Bài 3](thuc_hanh/README.md#bài-3-con-số-phải-đúng), [8](thuc_hanh/README.md#bài-8-memory-và-chat-ẩn-danh) |
| 4. Thiết kế quy trình | 18% | [04](theory/04_workflow_design.md) | [Bài 6](thuc_hanh/README.md#bài-6-chia-việc-cho-ai-và-người) |
| 5. Cấu hình và quản lý kiến thức | 15% | [05](theory/05_configuration.md) | [Bài 5](thuc_hanh/README.md#bài-5-project-bị-xuống-cấp) |
| 6. Dùng có trách nhiệm, bảo vệ dữ liệu | 17% | [06](theory/06_responsible_use.md) | [Bài 4](thuc_hanh/README.md#bài-4-khử-định-danh), [7](thuc_hanh/README.md#bài-7-thiếu-quy-định-hay-thiếu-đào-tạo) |

Sau đó làm [35 câu luyện tập](theory/luyen_tap.md). Từ lạ thì tra [từ điển](theory/tu_dien.md), nhất là bảng đầu tiên, vì đề bằng tiếng Anh.

**Thứ tự gợi ý:** 1 → 2 (35% đề), rồi 4 → 6 (35%), cuối cùng 3 → 5 (30%).

## Sáu phản xạ của đề này
1. **Kết quả tệ thì xem lại yêu cầu trước,** đổi model sau.
2. **Hỏi lại Claude không phải kiểm chứng.** Mở nguồn.
3. **Độ kỹ đi theo hậu quả và người đọc.**
4. **Việc không đảo ngược, hệ trọng, cần đồng cảm thì người giữ.** Việc thường ngày thì giao đi.
5. **Khử định danh trước khi tải lên.** Chat ẩn danh không thay được.
6. **Chất lượng tụt thì tìm lớp vừa thay đổi.**

Đáp án đúng thường nằm **giữa hai cực**: không tin mù quáng, cũng không cấm sạch.

## Đề và sản phẩm

| Đề có thể nói | Khi dùng thật (12/2026) |
|---|---|
| Vị trí nút, tên menu | Giao diện đổi thường xuyên; nhớ **tính năng làm gì**, đừng nhớ chỗ bấm |
| Connector luôn cho dữ liệu hiện hành | Vài trường hợp là bản sao hoặc đồng bộ có độ trễ |
| Chat ẩn danh không để lại gì | Vẫn giữ mặc định 30 ngày; gói tổ chức có thể xuất ra |
| Skill dùng được ngay | Cần bật tạo file và chạy code; tổ chức có thể giới hạn |
| Chia sẻ Project | Chỉ có ở gói Team và Enterprise |

## Tự đánh giá trước khi đăng ký
- [ ] Viết được prompt đủ sáu phần mà không nhìn tài liệu
- [ ] Đã mở nguồn của ít nhất 10 trích dẫn trong một báo cáo Research
- [ ] Đã tạo một Project có instructions, knowledge và một Skill cho việc thật
- [ ] Đã xem, sửa và xoá một mục memory
- [ ] Phân công được từng bước của một quy trình ở chỗ làm, kèm lý do
- [ ] Đã đọc chính sách AI của công ty mình và tìm được một chỗ chưa rõ
- [ ] Đạt ít nhất 80% ở mỗi domain trong phần luyện tập

## Học tiếp
Muốn thiết kế hệ thống: [Architect Foundations](../claude_certified_architect_foundations/README.md). Muốn viết code với Claude API: [Developer Foundations](../claude_certified_developer_foundations/README.md).

## Nguồn và độ chính xác
- **Phạm vi**: [exam guide chính thức v1.1, từ 7/12/2026](https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946609/Claude_Certified_Associate_-_Foundations_Exam_Guide_Updated_Dec_7.pdf), đủ 21 kỹ năng. [Practica](https://certprep.practica.asia/vi/ccao-f) là trang ôn độc lập, có thêm câu hỏi và thi thử.
- **Tính năng claude.ai**: đối chiếu với [Help Center](https://support.claude.com/en/) ngày 22/12/2026, gồm [memory](https://support.claude.com/en/articles/11817273), [chat ẩn danh](https://support.claude.com/en/articles/12260368), [Project](https://support.claude.com/en/articles/9517075), [Skill](https://support.claude.com/en/articles/12512180-use-skills-in-claude), [connector](https://support.claude.com/en/articles/11176164-use-connectors-to-extend-claude-s-capabilities).
- **Chính sách**: [Usage Policy](https://www.anthropic.com/legal/aup), [khoá AI Fluency](https://academy.claude.com/courses/ai-fluency-framework-foundations) (miễn phí, nên học).
- **Lời giảng, dữ liệu mẫu, câu hỏi**: tự soạn; công ty và con người đều hư cấu. Phần dữ liệu và pháp lý là kiến thức ôn thi, không phải tư vấn pháp lý.
