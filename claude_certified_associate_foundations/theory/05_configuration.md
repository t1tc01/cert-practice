# Domain 5: Cấu hình và quản lý kiến thức (15%)

> Đặt mỗi yêu cầu vào **đúng lớp**. Khi chất lượng tụt, tìm **lớp đã thay đổi**, đừng viết lại tất cả.

Thực hành: [bài 5](../thuc_hanh/README.md#bài-5-project-bị-xuống-cấp).

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **Instructions** | Chỉ dẫn thường trực, áp cho mọi chat trong Project |
| **Knowledge** | Tài liệu tham chiếu của Project |
| **Scoped memory** | Memory riêng của một Project |
| **Upload** | Bản chụp cố định tại lúc tải lên |
| **Connector** | Truy cập dữ liệu hiện hành theo quyền của bạn |
| **Curate** | Chọn lọc: giữ bản đúng, bỏ bản thừa |
| **Stale / superseded** | Lỗi thời / đã bị bản mới thay |
| **Degradation** | Chất lượng giảm dần ở một cấu hình từng tốt |

## 2. Đặt vào lớp nào

| Yêu cầu | Lớp |
|---|---|
| "Luôn viết cho người không chuyên, tối đa 200 từ" | Instructions |
| Bảng giá, chính sách, danh mục sản phẩm | Knowledge |
| "Lập báo cáo tháng theo 6 bước, mẫu này" | Skill |
| "Tôi thích gạch đầu dòng" | Memory |
| "Lần này viết cho khách Nhật" | Prompt của lần đó |

**Instructions hay Skill?** Instructions và knowledge luôn có mặt trong mọi chat của Project. Skill chỉ được nạp **khi việc cần tới nó**, và dùng được ở nhiều Project. Quy tắc phải áp cho mọi câu trả lời thì đừng để trong Skill.

**Tách luồng việc:** mỗi khách hàng một Project. Gộp lại thì tài liệu và memory lẫn sang nhau. Cần tách hẳn khỏi memory chung thì tắt **"Use account memory"** ở trang Project.

## 3. Connector hay upload

| | Connector | Upload |
|---|---|---|
| Nội dung | Hiện hành | Tại thời điểm tải lên |
| Hợp với | File thay đổi thường xuyên | Bản đã duyệt, phân tích tại một ngày cố định |
| Rủi ro | Lấy phải bản nháp trong Drive | Cũ mà không ai biết |
| Quyền | Theo quyền của **từng người** | Ai vào được Project đều dùng được |

- Connector dùng quyền của bạn. Đồng nghiệp không mở được file thì Claude của họ cũng không.
- Nhiều connector **làm được việc**, không chỉ đọc: gửi email, sửa lịch. Xem kỹ quyền và lúc nó xin phép.
- Có trường hợp chép thay vì đọc trực tiếp, và đồng bộ có độ trễ. Con số quan trọng thì kiểm tra lại ở nguồn.
- Chỉ kết nối dịch vụ bạn tin và **thật sự cần**.

**Dọn knowledge:** bỏ bản trùng, bản nháp, bản bị thay thế, file không liên quan. Đặt tên có ngày. Giao một người cập nhật. Nhiều tài liệu hơn không có nghĩa là trả lời tốt hơn.

## 4. Viết instructions dùng lâu dài

| Mơ hồ | Kiểm tra được |
|---|---|
| "Hãy chuyên nghiệp" | "Xưng 'chúng tôi', không dùng biểu tượng cảm xúc" |
| "Ngắn gọn" | "Tối đa 5 câu" |
| "Đừng bịa" | "Không có trong tài liệu thì nói: 'Tôi không tìm thấy' và chỉ sang phòng Hành chính" |

Một bộ instructions tốt có: người đọc, giọng, định dạng, phần bắt buộc, điều cần tránh, và **ca biên**: thiếu dữ liệu, câu hỏi ngoài phạm vi, tài liệu mâu thuẫn.

**Phân chia:** điều gì đúng với **mọi** lần thì vào instructions; điều gì chỉ của lần này thì ở prompt. Viết xong, thử với vài yêu cầu thật, gồm một câu ngoài phạm vi.

## 5. Khi chất lượng tụt

Hỏi trước: **từ khi nào, và lúc đó cái gì đã đổi?**

| Triệu chứng | Lớp nghi ngờ |
|---|---|
| Số liệu, chính sách cũ | **Knowledge** lỗi thời |
| Lẫn thông tin khách khác | **Memory** hoặc knowledge bị lẫn |
| Lúc theo quy tắc này, lúc theo quy tắc kia | **Instructions** mâu thuẫn sau một lần sửa |
| Bố cục đổi hẳn ở mọi tài liệu | **Skill** có phiên bản mới |
| Trả lời "không tìm thấy" dù file có | **Connector** mất quyền, file bị chuyển chỗ |

Sửa một lớp, thử lại **cùng câu hỏi**. Đổi nhiều thứ một lúc thì không biết cái nào có công. Có hai triệu chứng thì có thể có hai nguyên nhân.

Phòng ngừa: ghi nhật ký thay đổi, và xem lại định kỳ knowledge, memory, Skill.

## 6. Ví dụ giải đề

> *Từ thứ Ba, mọi báo cáo của đội đều mất phần "Rủi ro". Knowledge và instructions không đổi. Skill báo cáo vừa được cập nhật hôm thứ Hai. Làm gì?*

<details><summary>Lời giải</summary>

Xem thay đổi của **Skill**, khôi phục phần bị mất, rồi thử lại với một yêu cầu cũ. Thêm dòng "luôn có phần Rủi ro" vào instructions chỉ che lỗi và tạo hai nơi cùng quy định bố cục.
</details>

## Tự kiểm tra
1. Phân tích tồn kho đúng tại ngày 31/12 để kiểm toán. Connector hay upload?
2. Bộ quy tắc thương hiệu 40 trang đang được dán vào mỗi prompt. Chuyển đi đâu?

<details><summary>Đáp án</summary>

1. Upload bản chụp ghi rõ ngày. Connector sẽ cho số của hôm nay.
2. Tài liệu vào knowledge, vài quy tắc phải luôn áp dụng vào instructions. Nếu gắn với một loại tài liệu lặp lại thì đóng thành Skill.
</details>

Tiếp theo: [Domain 6](06_responsible_use.md)
