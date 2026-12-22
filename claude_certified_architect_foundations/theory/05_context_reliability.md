# Domain 5: Quản lý context và độ tin cậy (15%)

> Thông tin mất đi trong im lặng: qua tóm tắt, qua lỗi bị nuốt, qua con số trung bình. Domain này hỏi cách giữ chúng lại.

Domain nhẹ điểm nhất nhưng xuất hiện trong 4 trên 6 kịch bản. Thực hành: [lab 4, 8, 9, 10](../lab_offline/README.md).

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **Progressive summarization** | Tóm tắt dần các lượt cũ khi hội thoại dài ra |
| **Case facts** | Khối dữ kiện nguyên văn (số tiền, ngày, mã) nằm ngoài phần tóm tắt |
| **Lost in the middle** | Model bám tốt đầu và cuối input dài, dễ sót phần giữa |
| **Context degradation** | Phiên dài làm model trả lời thiếu nhất quán, nói chung chung |
| **Scratchpad** | File ghi phát hiện chính, sống qua ranh giới context |
| **Manifest** | File liệt kê trạng thái từng agent để chạy tiếp sau crash |
| **Provenance** | Nguồn gốc của một khẳng định |
| **Stratified sampling** | Lấy mẫu theo từng nhóm, để nhóm nhỏ không bị chìm |
| **Calibration** | Làm cho điểm tin cậy khớp với tỷ lệ đúng thật |

## 2. Giữ thông tin qua hội thoại dài (5.1)

| Vấn đề | Cách chữa |
|---|---|
| Tóm tắt biến "hoàn 15% trước 20/11" thành "hoàn một phần sớm" | Khối **case facts** gửi kèm mọi request |
| Khách có nhiều vấn đề | Mỗi vấn đề một bản ghi có cấu trúc: mã đơn, số tiền, trạng thái |
| Tool trả 40 trường, cần 5 | **Tỉa** trước khi vào context |
| Phát hiện quan trọng nằm giữa input dài | Tóm tắt chính lên **đầu**, phần chi tiết có tiêu đề rõ |
| Agent phía sau ít ngân sách context | Agent phía trước trả dữ kiện, trích dẫn, điểm liên quan; không trả nguyên văn dài và lý lẽ |

API không nhớ gì giữa hai lần gọi: mỗi request phải mang **đủ lịch sử** thì hội thoại mới liền mạch. Vấn đề đã giải quyết thì tóm tắt được, vấn đề đang mở thì giữ nguyên.

## 3. Khi nào chuyển cho người (5.2)

| Tình huống | Hành động |
|---|---|
| Khách **nói rõ** muốn gặp người | Chuyển **ngay**, không điều tra trước |
| Khách bực, việc nằm trong khả năng | Ghi nhận, đề nghị giải quyết; khách nhắc lại thì chuyển |
| Chính sách im lặng hoặc mơ hồ về yêu cầu | Chuyển |
| Không tiến triển được nữa | Chuyển, kèm tóm tắt |
| Việc phức tạp nhưng chính sách có quy định | **Tự làm** |
| Tìm ra ba khách trùng tên | **Hỏi thêm** thông tin định danh, đừng đoán |

**Hai thước đo tồi:** cảm xúc của khách (bực không có nghĩa là khó) và điểm tin cậy model tự chấm (nó tự tin cả khi sai). Cách sửa đầu tiên khi chuyển sai: **tiêu chí rõ kèm few-shot** trong system prompt.

## 4. Truyền lỗi giữa các agent (5.3)

Subagent hỏng thì báo lên bốn thứ: **loại lỗi**, **đã thử gì**, **kết quả dở dang**, **hướng khác**.

| Anti-pattern | Hậu quả |
|---|---|
| "Search unavailable" | Coordinator không biết nên thử lại, đổi hướng hay bỏ qua |
| Trả rỗng, báo thành công | Báo cáo thiếu mà không ai biết |
| Một lỗi làm sập cả quy trình | Mất phần đã làm xong |

Báo cáo cuối nên có **ghi chú độ phủ**: phần nào chắc, phần nào thiếu nguồn và vì sao.

## 5. Khảo sát codebase lớn (5.4)

**Dấu hiệu context xuống cấp:** Claude bắt đầu nói "thường thì dự án kiểu này..." thay vì nhắc lớp cụ thể nó đã tìm ra.

| Công cụ | Dùng khi |
|---|---|
| **Scratchpad** | Ghi phát hiện chính, đọc lại cho câu hỏi sau |
| **Subagent** cho câu hỏi cụ thể | "Tìm mọi file test", "lần luồng hoàn tiền" |
| **Tóm tắt giữa các giai đoạn** | Đưa tóm tắt giai đoạn 1 vào prompt của subagent giai đoạn 2 |
| **`/compact`** | Context đầy output khảo sát, vẫn đang cùng một việc |
| **Manifest** | Việc dài có thể chết giữa chừng: mỗi agent ghi trạng thái ra nơi biết trước, coordinator đọc lại và đưa vào prompt |

## 6. Người duyệt và hiệu chỉnh độ tin cậy (5.5)

"97% chính xác" có thể gồm 99% trên hoá đơn in và 60% trên chữ viết tay.

1. **Chia nhỏ** độ chính xác theo loại tài liệu **và** theo trường.
2. Cho model trả độ tin cậy **theo từng trường**.
3. **Hiệu chỉnh** ngưỡng trên tập có nhãn do người chấm. Điểm tự báo chưa hiệu chỉnh thì không dùng để định tuyến được.
4. Chuyển người: ca tin cậy thấp, ca nguồn mâu thuẫn.
5. Tiếp tục **lấy mẫu phân tầng** cả những ca tin cậy cao, để đo lỗi thật và bắt kiểu lỗi mới.

Điểm tin cậy ở đây khác mục 3: ở đó là cảm giác tổng quát của model, chưa hiệu chỉnh; ở đây là theo trường, đã đối chiếu với nhãn.

## 7. Nguồn gốc và sự không chắc chắn (5.6)

Mỗi phát hiện đi kèm nguồn suốt đường ống:
```json
{"claim": "Thị phần 30%", "evidence": "trích đoạn ngắn", "source": "Viện A, tr. 12",
 "published": "2025-03", "method": "khảo sát 2.000 người"}
```

| Tình huống | Xử lý |
|---|---|
| Hai nguồn uy tín, hai con số | Giữ **cả hai** kèm nguồn, đánh dấu còn tranh cãi. Không chọn bừa, không lấy trung bình |
| Số khác nhau vì khác năm | Đó là **xu hướng**. Vì vậy ngày là trường bắt buộc |
| Agent phân tích gặp mâu thuẫn | Báo cả hai lên, để coordinator quyết định |
| Báo cáo | Tách phần **đã xác lập** khỏi phần **còn tranh cãi** |
| Nhiều loại nội dung | Tài chính → bảng; tin tức → văn xuôi; kỹ thuật → danh sách |

## 8. Ví dụ giải đề

> *Khách: "Cho tôi gặp nhân viên." Agent thấy đây chỉ là lỗi đổi địa chỉ, tự sửa được trong 10 giây. Nên làm gì?*

<details><summary>Lời giải</summary>

**Chuyển ngay** kèm tóm tắt. Khách đã yêu cầu rõ ràng. "Đề nghị tự giải quyết trước" chỉ đúng khi khách *bực bội* mà **chưa** đòi gặp người. Độ dễ của việc không phủ quyết lựa chọn của khách.
</details>

## Tự kiểm tra
1. Sau 60 lượt, agent quên khách được hứa hoàn 15%. Tăng cửa sổ context có phải cách sửa?
2. Độ chính xác chung 97%, sếp muốn bỏ người duyệt. Bạn cần xem gì trước?
3. Hai báo cáo nói 120 và 180 nghìn xe điện. Bạn hỏi điều gì đầu tiên?

<details><summary>Đáp án</summary>

1. Không. Đưa con số vào khối case facts, nằm ngoài phần tóm tắt.
2. Độ chính xác theo từng loại tài liệu và từng trường, cộng mẫu phân tầng của các ca tin cậy cao.
3. Số liệu của **năm nào**, đo bằng cách nào. Khác năm thì là xu hướng.
</details>

Tiếp theo: [Luyện tập](luyen_tap.md)
