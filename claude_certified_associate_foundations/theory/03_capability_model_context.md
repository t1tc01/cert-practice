# Domain 3: Chọn tính năng, model và context (15%)

> Đề không hỏi giá hay giới hạn. Đề hỏi: việc này dùng **cái gì**, và **vì sao không phải** cái kia.

Thực hành: [bài 3](../thuc_hanh/README.md#bài-3-con-số-phải-đúng), [bài 8](../thuc_hanh/README.md#bài-8-memory-và-chat-ẩn-danh).

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **Project** | Không gian riêng cho một luồng việc: instructions, tài liệu, memory |
| **Artifact** | Nội dung độc lập để sửa dần và chia sẻ |
| **Research** | Claude tìm nhiều lượt từ nhiều nguồn, rồi viết báo cáo |
| **Code-executed analysis** | Claude viết và chạy code để tính hoặc xử lý file |
| **Skill** | Gói quy trình làm một loại việc, dùng lại được |
| **Connector** | Kết nối tới Google Drive, Gmail, lịch và công cụ khác |
| **Memory** | Điều Claude nhớ về bạn qua các chat |
| **Effort** | Mức công sức Claude bỏ ra cho câu trả lời |
| **Context window** | Lượng nội dung Claude nhìn được cùng lúc |

## 2. Chọn tính năng

| Dấu hiệu trong đề | Chọn |
|---|---|
| Hỏi một lần, viết nháp nhanh | **Chat** |
| Lặp lại, cùng tài liệu và quy tắc | **Project** |
| Tài liệu sẽ sửa nhiều vòng, chia sẻ | **Artifact** |
| Thông tin mới, nhiều nguồn, cần dẫn nguồn | **Research** |
| Con số phải chính xác, có file | **Chạy code** |
| Cùng một quy trình, cùng một mẫu | **Skill** |
| Dữ liệu sống trong Drive, Gmail, lịch | **Connector** |
| Sở thích cá nhân ổn định | **Memory** |

**Thường phải kết hợp.** Báo cáo doanh số hằng tuần theo mẫu công ty: Project (quy tắc) + connector (file mới nhất) + chạy code (con số) + Skill (mẫu báo cáo).

**Hai bẫy:** dùng công cụ nặng cho câu hỏi đơn giản, và dùng chat thường cho phép tính cần chính xác.

**Ba thứ hay lẫn:** Project là **nơi làm việc**, Skill là **cách làm**, connector là **đường lấy dữ liệu**.

## 3. Chọn model và effort

| Việc | Model, effort |
|---|---|
| Định dạng lại, phân loại đơn giản, tóm tắt ngắn, khối lượng lớn | Nhanh, nhẹ |
| Việc văn phòng hằng ngày | Vừa |
| Nhiều điều kiện chồng nhau, mơ hồ, hệ trọng | Mạnh, effort cao |

Biện minh bằng ba thứ: chất lượng cần đạt, tốc độ, chi phí. Model nhanh mà đạt yêu cầu thì là **đáp án đúng**, không phải tạm bợ.

**Đổi model không sửa được:**

| Vấn đề | Sửa đúng chỗ |
|---|---|
| Prompt mơ hồ | Viết lại prompt |
| Tài liệu cũ | Thay tài liệu |
| Claude không có thông tin | Cung cấp thông tin |

Đổi model hoặc tăng effort có ích khi thông tin đã đủ mà **suy luận** vẫn sai.

## 4. Quản lý context

| Tình huống | Làm |
|---|---|
| Chat dài, bắt đầu nhầm điều đã sửa | Tóm tắt quyết định, **tự kiểm tra bản tóm tắt**, mở chat mới |
| Việc kéo dài nhiều tuần | Project: đưa bản tóm tắt và tài liệu vào knowledge |
| Sở thích trình bày | Memory |
| Số liệu phải đúng, hay đổi | Tài liệu hoặc connector, **không** phải memory |

Các chat trong cùng một Project không tự chia sẻ nội dung đầy đủ với nhau. Điều quan trọng thì đưa vào **knowledge**.

## 5. Memory và chat ẩn danh

| Bạn muốn | Dùng |
|---|---|
| Xem, sửa, xoá điều Claude nhớ | Phần memory trong Settings |
| Ngừng dùng nhưng giữ lại | Tạm dừng (pause) |
| Xoá sạch, không khôi phục được | Đặt lại (reset), gồm cả memory của các Project |
| Chat còn trong lịch sử, không vào memory | Tắt memory **trước tin nhắn đầu tiên** |
| Không vào lịch sử lẫn memory | Chat ẩn danh |
| Project không dùng memory chung | Tắt "Use account memory" ở trang Project |

Điều hay bị hiểu sai:
- **Xoá chat không xoá memory** sinh ra từ nó.
- Trong Project, Claude dùng memory của Project đó và memory tài khoản, **không** dùng memory của Project khác.
- Chat ẩn danh **không** làm dữ liệu trở nên an toàn. Mặc định vẫn giữ 30 ngày vì lý do an toàn, và ở gói tổ chức, chủ tài khoản có thể xuất ra. Nó cũng không có trong Project.

## 6. Ví dụ giải đề

> *Mỗi thứ Hai bạn tổng hợp số liệu từ một bảng tính luôn thay đổi trên Drive, viết theo mẫu cố định. Tuần nào cũng dán lại 2 trang hướng dẫn. Thiết kế lại?*

<details><summary>Lời giải</summary>

Hướng dẫn cố định vào **instructions của Project**, mẫu và các bước vào **Skill**, bảng tính lấy qua **connector**, con số tính bằng **code**. Memory không hợp: quy tắc phải chắc chắn có mặt mỗi lần.
</details>

## Tự kiểm tra
1. Phân loại 500 phản hồi ngắn vào 4 nhóm rõ ràng. Model nào?
2. Claude cứ nhắc sản phẩm đã ngừng bán từ năm ngoái. Tăng effort không?

<details><summary>Đáp án</summary>

1. Nhanh, nhẹ, rồi kiểm tra một mẫu. Việc đơn giản, khối lượng lớn.
2. Không. Tìm nguồn gây ra: knowledge cũ hoặc mục memory cũ, rồi sửa.
</details>

Tiếp theo: [Domain 4](04_workflow_design.md)
