**Temperature** là tham số điều chỉnh mức độ ngẫu nhiên khi mô hình AI chọn từ tiếp theo. Temperature thấp cho câu trả lời ổn định, dễ đoán; temperature cao cho câu trả lời đa dạng, bất ngờ hơn.

**Cách hoạt động:** mô hình ngôn ngữ viết từng token (mảnh từ) một. Ở mỗi bước, nó tính xác suất cho các token có thể đi tiếp, rồi chọn một. Ví dụ với câu "Trời hôm nay rất...", xác suất có thể thay đổi như sau (số minh họa, giả sử chỉ có 3 lựa chọn):

| Từ | Temperature 0.5 | Temperature 1 | Temperature 2 |
|---|---|---|---|
| đẹp | 78% | 60% | 47% |
| nóng | 20% | 30% | 33% |
| lạ | 2% | 10% | 19% |

Temperature thấp dồn xác suất vào từ khả dĩ nhất, còn temperature cao san đều cơ hội cho các từ ít gặp.

**Gợi ý chọn mức:**

- **0 đến 0.3:** trích xuất dữ liệu, phân loại, viết code, hỏi đáp cần chính xác
- **0.5 đến 0.8:** viết email, tóm tắt, trò chuyện thông thường
- **0.8 đến 1 hoặc hơn:** brainstorm, đặt tên, viết sáng tạo

Đây chỉ là mốc tham khảo. Thang giá trị tùy nhà cung cấp, thường là 0 đến 1 hoặc 0 đến 2, và một số mô hình mới không cho chỉnh tham số này.

**Hai điều hay bị hiểu nhầm:**

- Temperature thấp không làm AI đúng hơn. Nếu mô hình hiểu sai, nó sẽ sai một cách nhất quán.
- Temperature bằng 0 vẫn không đảm bảo kết quả giống hệt nhau 100% giữa các lần chạy.

Bạn thường chỉnh temperature khi gọi API hoặc dùng công cụ dành cho nhà phát triển.
Trong các ứng dụng chat thông thường, bạn có thể đạt hiệu quả gần tương tự bằng cách yêu cầu trực tiếp, như "cho tôi 10 ý tưởng thật khác nhau".