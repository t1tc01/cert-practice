# Domain 2: Đánh giá và kiểm soát chất lượng (20%)

> Domain nặng nhất. Mọi output là **bản nháp mà bạn chịu trách nhiệm**. Viết trôi chảy không phải bằng chứng là đúng.

Thực hành: [bài 2](../thuc_hanh/README.md#bài-2-bắt-lỗi-bản-nháp), [bài 3](../thuc_hanh/README.md#bài-3-con-số-phải-đúng).

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **Fitness for purpose** | Dùng được cho **đúng việc này, người đọc này** |
| **Hallucination** | Nội dung nghe hợp lý nhưng không có căn cứ |
| **Fabricated citation** | Trích dẫn, tên nghiên cứu hoặc đường link bịa |
| **Independent verification** | Kiểm chứng bằng nguồn khác, không phải hỏi lại Claude |
| **Bias** | Trình bày lệch về một phía, hoặc bất lợi cho một nhóm |
| **Escalate** | Chuyển lên người có thẩm quyền hoặc chuyên môn |
| **Accountability** | Trách nhiệm giải trình: ai gửi, người đó chịu |
| **Artifact** | Nội dung độc lập Claude tạo ở khung riêng để sửa và chia sẻ |

## 2. Đánh giá theo bốn câu hỏi

| | Hỏi | So với |
|---|---|---|
| Chính xác | Có đúng không? | Tài liệu nguồn |
| Đầy đủ | Thiếu gì so với yêu cầu? | Yêu cầu ban đầu |
| Liên quan | Có phần thừa không? | Mục đích |
| Phù hợp | Người đọc này dùng được không? | Người đọc và chuẩn nghề |

Rồi xếp loại:

| Loại | Khi nào | Tiếp theo |
|---|---|---|
| **Dùng được ngay** | Đạt cả bốn | Gửi |
| **Cần chỉnh** | Claude sửa được nếu chỉ rõ hơn | Yêu cầu bổ sung |
| **Cần người sửa** | Cần dữ kiện hoặc chuyên môn mà Claude không có | Người có chuyên môn |

"Thiếu" khó thấy hơn "sai". Luôn đặt yêu cầu ban đầu cạnh kết quả và dò từng ý.

## 3. Tìm nội dung không có căn cứ

Nghi ngờ nhất những thứ **cụ thể**: phần trăm, ngày tháng, tên nghiên cứu, câu trích, điều luật, đường link.

| Dấu hiệu | Cách kiểm tra |
|---|---|
| Con số kèm tên nguồn | Mở đúng nguồn đó |
| Câu trong ngoặc kép | Tìm **nguyên văn** trong tài liệu |
| Đường link, trích dẫn | Mở ra, đọc xem có nói đúng điều đó không |
| Hai chỗ mâu thuẫn | Quay về nguồn, không chọn cái nghe hay hơn |
| Chỉ nêu mặt lợi | Tìm phần nguồn nói ngược lại |
| "A làm tăng B" | Nguồn nói nguyên nhân, hay chỉ nói đi cùng nhau? |

**Trích dẫn có thật chưa đủ.** Nguồn có thể tồn tại mà không nói điều được gán cho nó. Kết quả Research cũng phải mở nguồn ra xem.

Hai cực sai:
- Hỏi Claude "có chắc không?" rồi tin. Đó không phải kiểm chứng độc lập, và dòng "đã xác minh" do nó viết không chứng minh gì.
- Xoá mọi con số. Bạn mất luôn phần đúng.

Điều không xác nhận được thì tìm nguồn khác, **đánh dấu**, hoặc bỏ.

## 4. Xem kỹ tới đâu

Độ kỹ đi theo **hậu quả nếu sai** và **ai sẽ đọc**.

| Sản phẩm | Mức xem |
|---|---|
| Ý tưởng cho buổi họp nhóm | Đọc lướt |
| Báo cáo nội bộ có số liệu | Kiểm tra số và kết luận |
| Gửi khách hàng, đăng công khai | Từng dòng, từng khẳng định |
| Pháp lý, y tế, tài chính, nhân sự | Người có chuyên môn duyệt trước khi dùng |

- Bản nháp nội bộ đem gửi khách thì phải xem lại theo **chuẩn mới**.
- "Có AI hỗ trợ" không chuyển trách nhiệm đi đâu cả.
- Escalate không phải thú nhận kém: đó là khi quyết định vượt quá chuyên môn hoặc thẩm quyền của bạn.

## 5. Chọn định dạng và chỉnh cho người đọc

| Cần | Chọn |
|---|---|
| Câu trả lời nhanh | Ngay trong chat |
| Tài liệu, trang, bản mẫu sẽ sửa nhiều lần | **Artifact** |
| Dữ liệu để đưa vào công cụ khác | Bảng, CSV |
| Tổng, tỷ lệ, thống kê trên file | **Chạy code** trên file |
| Tài liệu theo mẫu công ty, làm hằng tuần | **Skill** |

Chạy code làm phép tính đúng, nhưng vẫn có thể tính **sai thứ**: nhầm cột, tính cả đơn huỷ. Hỏi nó đã xử lý dữ liệu thế nào và tự kiểm tra vài dòng.

Trước khi gửi, chỉnh cho người nhận: ban giám đốc cần kết luận và quyết định; kỹ thuật cần chi tiết; khách không cần biệt ngữ nội bộ.

## 6. Ví dụ giải đề

> *Claude tóm tắt hợp đồng 30 trang, ghi "được chấm dứt với thông báo trước 30 ngày (điều 14.2)". Bạn sắp báo cho đối tác. Làm gì?*

<details><summary>Lời giải</summary>

Mở **điều 14.2** và đọc, cả các ngoại lệ. Vì đây là quyền theo hợp đồng và gửi ra ngoài, để pháp chế xác nhận cách hiểu. Hỏi lại Claude "điều 14.2 đúng không?" không phải kiểm chứng.
</details>

## Tự kiểm tra
1. Báo cáo Research có 12 nguồn kèm link. Đã đủ tin chưa?
2. Bản tóm tắt đúng mọi chi tiết nhưng bỏ phần rủi ro bạn yêu cầu. Xếp loại nào?

<details><summary>Đáp án</summary>

1. Chưa. Mở các nguồn đỡ những khẳng định quan trọng, xem chúng có nói đúng như vậy.
2. Cần chỉnh: thiếu một phần, Claude bổ sung được khi được nhắc.
</details>

Tiếp theo: [Domain 3](03_capability_model_context.md)
