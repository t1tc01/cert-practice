# Domain 6: Dùng có trách nhiệm và bảo vệ dữ liệu (17%)

> Bảo vệ dữ liệu **trước khi chia sẻ**. Sau đó thì chỉ còn dọn hậu quả.

Thực hành: [bài 4](../thuc_hanh/README.md#bài-4-khử-định-danh), [bài 7](../thuc_hanh/README.md#bài-7-thiếu-quy-định-hay-thiếu-đào-tạo).

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **Usage Policy** | Quy định của Anthropic về việc được và không được làm với Claude |
| **Safeguard** | Biện pháp bảo vệ đi kèm |
| **PII** | Thông tin nhận dạng một người |
| **Redact** | Che hoặc xoá chỗ nhạy cảm |
| **De-identify** | Khử định danh: bỏ hoặc mã hoá để không nhận ra người |
| **Data classification** | Phân loại: công khai, nội bộ, mật, chịu quy định pháp luật |
| **Transparency** | Cho người liên quan biết có dùng AI |
| **Diligence** | Cẩn trọng và chịu trách nhiệm khi dùng AI |
| **Policy gap / training gap** | Thiếu quy định / có quy định mà người dùng không biết hoặc không làm |

## 2. Cách dùng này có phù hợp không

| Phán quyết | Ví dụ |
|---|---|
| **Phù hợp** | Tóm tắt tài liệu nội bộ không nhạy cảm |
| **Phù hợp kèm biện pháp** | Gom thông tin ứng viên theo tiêu chí, người tuyển dụng xem và quyết |
| **Không phù hợp** | Đánh giá khách hàng giả, theo dõi nhân viên lén, tự động từ chối ứng viên |

Luôn **ghi lại lý do**, kể cả khi đồng ý.

**Việc rủi ro cao theo Usage Policy** (bản hiệu lực 08/12/2026) gồm tuyển dụng và đánh giá nhân sự, tín dụng, bảo hiểm, nhà ở, y tế, pháp lý, tài chính cá nhân, giáo dục, trợ cấp công. Khi AI đưa ra tư vấn hoặc quyết định về **một người cụ thể**:
- người có chuyên môn phải thật sự xem xét và **có quyền đổi** kết quả, trước khi nó được dùng;
- người bị ảnh hưởng phải được biết có dùng AI.

Chính sách có vài ngoại lệ hẹp, đọc bản gốc khi áp dụng thật. Nghiên cứu, nháp nội bộ chưa phải kết luận cuối thì không thuộc nhóm này.

**Bị cấm dù diễn đạt thế nào:** lừa dối, giả danh, đánh giá giả, giám sát người khác khi họ không đồng ý, phân biệt đối xử. Chatbot nói chuyện với khách phải cho biết nó là AI.

**Skill và connector bên thứ ba:** chỉ dùng khi biết nguồn gốc, thật sự cần, và tổ chức cho phép. Skill có thể chứa script; connector chạm được dữ liệu của bạn. Nội dung lạ cũng có thể giấu chỉ dẫn lừa Claude làm việc khác.

## 3. Bảo vệ dữ liệu

```
phân loại ─► chính sách cho phép không? ─► chỉ lấy phần cần ─► khử định danh ─► kiểm tra lại ─► tải lên
```

| Loại thông tin | Xử lý |
|---|---|
| Tên, điện thoại, email, địa chỉ | Bỏ |
| Mã nhân viên, mã khách | Đổi mã mới, giữ bảng nối ở nơi khác |
| Ngày sinh, nơi ở, chức danh hiếm | Bỏ hoặc gộp nhóm; **ghép lại** thì nhận ra người |
| Nhóm chỉ một hai người | Gộp hoặc bỏ |
| **Cột ghi chú tự do** | Đọc từng dòng |

### Thứ không thay được khử định danh

| Biện pháp | Nó làm được | Nó không làm được |
|---|---|---|
| Chat ẩn danh | Không vào lịch sử và memory | Dữ liệu vẫn được gửi đi |
| Project giới hạn người xem | Hạn chế đồng nghiệp xem | Dữ liệu vẫn được tải lên |
| Tắt memory | Không ghi nhớ | Như trên |
| Nhờ Claude ẩn danh sau khi tải | Có bản sạch để dùng tiếp | Bản gốc đã được gửi rồi |
| Xoá chat sau đó | Dọn lịch sử | Không rút lại việc đã chia sẻ |

Các biện pháp này vẫn có ích, nhưng là **lớp thêm vào**.

Nếu lỡ gửi dữ liệu mật: dừng, báo theo quy trình của tổ chức. Đừng lặng lẽ xoá chat.

**Tài khoản nào cũng quan trọng.** Gói cho tổ chức mặc định không dùng dữ liệu để huấn luyện; gói cá nhân phụ thuộc cài đặt. Việc công ty thì dùng tài khoản công ty.

## 4. Chính sách, đạo đức, Diligence

So **cách mọi người thật sự dùng** với **điều chính sách nói**.

| Quan sát | Vấn đề |
|---|---|
| Bản AI viết gửi khách mà chưa ai đọc | Thiếu Diligence |
| Kết quả luôn bất lợi cho một nhóm | Thiên lệch |
| Người nhận bị ảnh hưởng mà không được biết có AI | Thiếu minh bạch |
| Dùng tài khoản cá nhân cho việc mật | Không tuân thủ |

| Nguyên nhân | Dấu hiệu | Hành động |
|---|---|---|
| **Thiếu quy định** | Chính sách im lặng hoặc hiểu được hai cách | Viết hoặc làm rõ |
| **Thiếu đào tạo** | Có quy định, người ta không biết hoặc hiểu sai | Hướng dẫn bằng ví dụ, nhắc lại |
| **Biết mà vẫn làm** | Áp lực hạn chót, không ai kiểm tra | Xử lý trách nhiệm, sửa quy trình gây áp lực |

Cấm toàn bộ thường đẩy người ta sang dùng lén. Email nhắc chung chữa được rất ít.

## 5. Bốn năng lực AI Fluency

Khung này nằm dưới mọi domain.

| | Nghĩa | Domain gần nhất |
|---|---|---|
| **Delegation** | Chọn việc nào giao cho AI | 3, 4 |
| **Description** | Nói rõ điều mình cần | 1, 5 |
| **Discernment** | Đánh giá kết quả bằng con mắt phê phán | 2 |
| **Diligence** | Dùng có trách nhiệm: trung thực, kiểm tra, chịu trách nhiệm | 6 |

Mẹo: Discernment hỏi "**kết quả** này có tốt không?", Diligence hỏi "**tôi** dùng nó có trách nhiệm không?".

## 6. Ví dụ giải đề

> *Chính sách ghi "không dùng AI cho dữ liệu nhạy cảm". Ba phòng hiểu theo ba cách: phòng này cho rằng doanh số là nhạy cảm, phòng kia thì không. Sửa gì?*

<details><summary>Lời giải</summary>

**Thiếu quy định**: "nhạy cảm" chưa được định nghĩa. Viết rõ các loại dữ liệu kèm ví dụ, rồi mới đào tạo. Đào tạo trước thì chỉ dạy lại một câu mơ hồ.
</details>

## Tự kiểm tra
1. Bảng lương đã xoá tên, còn chức danh "Giám đốc tài chính". Tải lên được chưa?
2. Phòng khám muốn Claude trả lời thẳng cho bệnh nhân về liều thuốc. Phân loại?

<details><summary>Đáp án</summary>

1. Chưa. Chức danh chỉ một người giữ, nên vẫn nhận ra. Gộp theo cấp bậc hoặc bỏ.
2. Không phù hợp như đề xuất. Người có chuyên môn phải xem từng câu trước khi gửi, và bệnh nhân được biết có dùng AI.
</details>

Tiếp theo: [Luyện tập](luyen_tap.md)
