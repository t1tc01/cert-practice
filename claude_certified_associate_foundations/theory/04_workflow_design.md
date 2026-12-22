# Domain 4: Thiết kế quy trình (18%)

> Câu hỏi không phải "bước này Claude làm được không?" mà là "bước này **nên** để ai làm, và ai chịu trách nhiệm?".

Thực hành: [bài 6](../thuc_hanh/README.md#bài-6-chia-việc-cho-ai-và-người).

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **Deliverable** | Sản phẩm phải giao: báo cáo, kế hoạch |
| **Synthesis** | Tổng hợp các phát hiện thành kết luận |
| **Delegation** | Quyết định việc gì giao cho AI |
| **AI-executed** | AI làm, không cần duyệt từng lần |
| **Human-reviewed** | AI làm, người duyệt |
| **Human-retained** | Người giữ, AI chỉ chuẩn bị |
| **Over-delegation** | Giao cho AI việc đáng lẽ người phải giữ |
| **Handoff** | Bàn giao quy trình cho người khác |
| **Stakeholder** | Người liên quan: sếp, khách, đồng nghiệp |

## 2. Một sản phẩm từ đầu tới cuối

| Giai đoạn | Claude | Bạn |
|---|---|---|
| 1. Làm rõ yêu cầu | Phỏng vấn bạn, liệt kê chỗ chưa rõ | Chốt câu hỏi cần trả lời |
| 2. Thu thập | Research, có dẫn nguồn | Mở nguồn quan trọng |
| 3. Phân tích | Chạy code trên file | Định nghĩa chỉ số, kiểm tra mẫu |
| 4. Tổng hợp | Nối phát hiện thành kế hoạch | Phán đoán cuối cùng |

**Quy tắc truy ngược:** mỗi khuyến nghị phải chỉ được về một phát hiện, mỗi phát hiện chỉ được về một nguồn. Con số xuất hiện lần đầu ở bản tổng hợp là con số không có gốc.

Bẫy: nhảy thẳng tới khuyến nghị; để Claude ước lượng con số mà file tính được.

## 3. Phân công từng bước

Bốn phép thử:

| Hỏi | Nghiêng về người khi |
|---|---|
| Có **đảo ngược** được không? | Không |
| **Hệ trọng** cỡ nào? | Ảnh hưởng tới tiền, sức khoẻ, việc làm, uy tín |
| Cần **phán đoán hoặc đồng cảm**? | Có |
| Ai **chịu trách nhiệm**? | Phải là một người có thẩm quyền |

| Bước | Phân công |
|---|---|
| Gộp ghi chú, đổi định dạng | AI làm |
| Nháp email cho khách | AI làm, người duyệt |
| Phê duyệt ngân sách, kỷ luật, cho thôi việc | Người giữ |
| Báo tin xấu | Người giữ, AI có thể giúp chuẩn bị |

**Hai lỗi ngược nhau:** giao quá nhiều (AI chọn người bị cắt giảm) và giao quá ít (cấm AI nháp biên bản họp). Đề có cả hai.

Người duyệt phải có **thời gian và quyền** để đổi kết quả. Bấm đồng ý 200 lần mỗi giờ không phải là duyệt.

## 4. Quy trình lặp lại

| Thành phần | Đặt ở |
|---|---|
| Quy tắc luôn đúng | Instructions của Project |
| Tài liệu tham chiếu | Knowledge |
| Các bước và mẫu | Skill |
| Dữ liệu thay đổi | Connector |
| Con số | Bước chạy code |

Mục tiêu: **ai chạy cũng ra kết quả tương đương**. Nếu chỉ tác giả làm được thì thứ còn thiếu thường nằm trong memory hoặc trong đầu người đó. Chuyển nó vào instructions.

**Bàn giao** cần ghi: mục đích, đầu vào, các bước, cách kiểm tra kết quả, giới hạn, khi nào phải hỏi ai, và ai sở hữu. Người nhận phải tự kết nối connector bằng tài khoản của mình, và cần quyền **sửa** Project nếu họ là chủ mới.

## 5. Nói về khả năng của Claude

Cho người chưa quen AI, nói đủ bốn phần:

1. **Làm tốt** việc gì trong tình huống này
2. **Không chắc chắn** ở đâu
3. **Người vẫn giữ** việc gì
4. **Kết quả thực tế** nên mong đợi

> "Claude soạn được bản nháp trả lời cho phần lớn câu hỏi thường gặp từ tài liệu của ta. Nó có thể nói sai rất tự tin, nhất là khi tài liệu thiếu. Nhân viên vẫn đọc trước khi gửi. Ta mong rút ngắn thời gian soạn, và sẽ đo trong bốn tuần thử."

| Nói quá | Nói giảm |
|---|---|
| "Không bao giờ sai", "thay được cả đội" | "Chỉ đoán bừa", "không dùng được cho việc nghiêm túc" |

## 6. Ví dụ giải đề

> *Phòng nhân sự đề xuất: Claude đọc đánh giá năm, chọn 10 người cho thôi việc, gửi thông báo tự động. Góp ý?*

<details><summary>Lời giải</summary>

Giao quá mức: không đảo ngược được, rất hệ trọng, cần đồng cảm. Người có thẩm quyền quyết định và trực tiếp trao đổi. Claude có thể giúp soạn khung nội dung hoặc sắp xếp thông tin đã được phép dùng. Thêm một bước "trưởng phòng bấm duyệt danh sách" mà không xem xét thật thì chưa đủ.
</details>

## Tự kiểm tra
1. Quy trình của An chạy tốt, Bình chạy thì sai giọng văn. Nghi gì trước?
2. Sếp hỏi "Claude có thay được kế toán không?". Trả lời thế nào?

<details><summary>Đáp án</summary>

1. Giọng văn đang nằm trong memory hoặc sở thích cá nhân của An. Đưa vào instructions dùng chung.
2. Nêu việc cụ thể nó giúp (đối chiếu, nháp giải trình), chỗ không chắc, việc người vẫn ký duyệt, và đề xuất thử nghiệm nhỏ có đo.
</details>

Tiếp theo: [Domain 5](05_configuration.md)
