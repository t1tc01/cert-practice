# Domain 1: Xác định công việc và viết prompt (15%)

> Kết quả tệ thường không phải vì Claude kém, mà vì yêu cầu còn **chỗ trống**. Tìm chỗ trống trước khi đổi bất cứ thứ gì.

Thực hành: [bài 1](../thuc_hanh/README.md#bài-1-ba-cách-viết-prompt).

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **Prompt** | Yêu cầu bạn viết cho Claude |
| **Context** | Thông tin nền: ai đọc, vì sao cần, tài liệu gốc |
| **Constraint** | Ràng buộc: độ dài, giọng, điều phải tránh |
| **Output format** | Dạng kết quả: email, bảng, gạch đầu dòng |
| **Specification** | Bản mô tả công việc đủ rõ để người khác làm được |
| **Specification gap** | Chỗ trống trong bản mô tả đó |
| **Decomposition** | Chia việc lớn thành các bước nhỏ |
| **Checkpoint** | Điểm dừng để bạn kiểm tra trước khi đi tiếp |
| **Iterate / restart** | Sửa tiếp trong chat này / mở chat mới |

## 2. Dựng một prompt

| Phần | Câu hỏi nó trả lời | Ví dụ |
|---|---|---|
| Vai trò | Nhìn việc này từ góc ai? | "Bạn là trưởng nhóm CSKH" |
| Context | Vì sao cần, ai đọc? | "Người đọc chưa dự họp" |
| Nhiệm vụ | Làm đúng việc gì? | "Viết email mời đăng ký ca tối" |
| Nguồn | Dựa vào đâu? | "Chỉ dùng ghi chú đính kèm" |
| Ràng buộc | Giới hạn nào? | "Tối đa 150 từ, không đoán điều chưa chốt" |
| Định dạng | Trông ra sao? | "Một đoạn mở, ba gạch đầu dòng" |

**Claude không tự biết** thuật ngữ nội bộ, cuộc họp hôm qua, văn phong công ty, khách này từng phàn nàn gì. Đính kèm **tài liệu thật**, đừng kể lại theo trí nhớ. Vai trò không thay được tài liệu: "bạn là chuyên gia của công ty tôi" không cho Claude biết thêm điều gì về công ty bạn.

Hai thói quen có ích: đặt ràng buộc quan trọng nhất ở chỗ dễ thấy, và nói rõ **thiếu thông tin thì làm gì** (hỏi lại, hay ghi "chưa có").

## 3. Chia việc và xếp thứ tự

Chia khi sản phẩm quá lớn, hoặc khi sai ở bước đầu sẽ kéo sai tất cả.

```
dàn ý ─► [bạn duyệt] ─► viết từng phần ─► [bạn duyệt] ─► ghép và biên tập
```

| Loại việc | Chiến lược |
|---|---|
| Nghĩ ý tưởng | Xin **nhiều phương án khác nhau**, rồi mới thu hẹp theo tiêu chí |
| Định dạng lặp lại | Đưa template |
| Giọng văn khó tả | Đưa vài ví dụ mẫu |
| Phân tích | Nêu câu hỏi, tiêu chí, dữ liệu; yêu cầu tách phát hiện khỏi suy luận |
| Tài liệu dài | Theo giai đoạn, có checkpoint |
| Kéo dài nhiều ngày | Giữ quyết định và tài liệu trong Project |

Checkpoint phải đặt ở nơi sửa còn rẻ. Duyệt dàn ý mất hai phút, viết lại 20 trang mất cả buổi.

## 4. Chẩn đoán prompt yếu

| Kết quả | Chỗ trống | Sửa |
|---|---|---|
| Chung chung, ai dùng cũng được | Thiếu context | Thêm người đọc, mục tiêu, tài liệu |
| Hiểu sai việc | Chỉ dẫn mơ hồ | Viết lại nhiệm vụ, một nghĩa duy nhất |
| Đúng ý nhưng quá dài, sai giọng | Thiếu ràng buộc | Nêu con số, đưa ví dụ |
| Mười tagline na ná nhau | Sai chiến lược | Xin các hướng khác hẳn nhau |

**Sửa tiếp hay làm lại?**

| Tình huống | Làm |
|---|---|
| Đúng hướng, sai chi tiết | Một yêu cầu bổ sung nhắm đúng chỗ |
| Chat đã tích nhiều giả định sai | Mở chat mới, mang theo prompt đã sửa |
| Cách tiếp cận sai | Đổi cách, ví dụ chia giai đoạn |

Không có tác dụng: nhắc lại y nguyên, viết hoa, "làm tốt hơn đi", hoặc đổi model khi chưa xem lại prompt.

## 5. Ví dụ giải đề

> *Prompt: "Viết báo cáo về dự án kho mới." Claude trả về ba trang chung chung về quản lý kho. Làm gì trước?*

<details><summary>Lời giải</summary>

Chỗ trống là **context và mục đích**: ai đọc, để quyết định điều gì, dự án đang ở đâu. Bổ sung ba điều đó và đính kèm tài liệu dự án. Model lớn hơn sẽ viết ba trang chung chung hay hơn, vẫn không biết gì về dự án.
</details>

## Tự kiểm tra
1. Email nháp đúng nội dung nhưng dài gấp đôi. Mở chat mới không?
2. Bạn cần giáo trình 8 buổi. Prompt đầu tiên nên xin gì?

<details><summary>Đáp án</summary>

1. Không. Một yêu cầu bổ sung: "rút còn 120 từ, giữ ngày và việc cần làm".
2. Dàn ý 8 buổi kèm mục tiêu từng buổi. Duyệt xong mới viết buổi 1.
</details>

Tiếp theo: [Domain 2](02_output_evaluation.md)
