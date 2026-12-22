# Bài thực hành (không cần viết code)

Tám bài làm trên [claude.ai](https://claude.ai) với file mẫu trong [du_lieu/](du_lieu). Mọi công ty, người và con số đều **hư cấu**, nên tải lên được.

Tự làm trước, ghi kết quả ra giấy rồi mới mở đáp án. Câu trả lời của Claude mỗi lần mỗi khác, nên đáp án ở đây chấm **việc bạn làm**, không chấm câu chữ của Claude.

| Bài | Domain | Thời gian | Cần có |
|---|---|---|---|
| [1. Ba cách viết prompt](#bài-1-ba-cách-viết-prompt) | 1 | 20 phút | Chat |
| [2. Bắt lỗi bản nháp](#bài-2-bắt-lỗi-bản-nháp) | 2 | 20 phút | Không cần Claude |
| [3. Con số phải đúng](#bài-3-con-số-phải-đúng) | 2, 3 | 20 phút | Bật tạo file và chạy code |
| [4. Khử định danh](#bài-4-khử-định-danh) | 6 | 20 phút | Phần mềm bảng tính |
| [5. Project bị xuống cấp](#bài-5-project-bị-xuống-cấp) | 5 | 30 phút | Project |
| [6. Chia việc cho AI và người](#bài-6-chia-việc-cho-ai-và-người) | 4 | 15 phút | Không cần Claude |
| [7. Thiếu quy định hay thiếu đào tạo](#bài-7-thiếu-quy-định-hay-thiếu-đào-tạo) | 6 | 15 phút | Không cần Claude |
| [8. Memory và chat ẩn danh](#bài-8-memory-và-chat-ẩn-danh) | 3 | 15 phút | Quyền dùng memory |

Dùng tài khoản công ty thì theo chính sách của công ty bạn.

---

## Bài 1: Ba cách viết prompt
Nguồn: [01_ghi_chu_hop.md](du_lieu/01_ghi_chu_hop.md). Mục tiêu: email báo cho toàn bộ nhân viên CSKH về ca tối.

Mở **ba chat mới**, đính kèm cùng một file, thử lần lượt:
1. `Viết email từ ghi chú này.`
2. Prompt đủ phần: vai trò, người đọc, mục tiêu, ràng buộc, định dạng, cách xử lý điều chưa chốt.
3. Theo giai đoạn: đầu tiên yêu cầu liệt kê điều **đã chốt**, **chưa chốt**, **chưa ai nhận**. Bạn kiểm tra danh sách, rồi mới yêu cầu viết email.

Chấm mỗi email theo năm câu:
- Phụ cấp có được nói là **chưa chốt**?
- Có nêu tối thứ Tư 20h–20h30 không tra được đơn?
- Có đúng: 4 tuần từ 11/01/2027, 2 người mỗi tối, tự nguyện?
- Có bỏ chuyện máy pha cà phê?
- Người đọc có biết phải làm gì tiếp theo?

<details><summary>Gợi ý prompt 2 và nhận xét</summary>

> Bạn là trưởng nhóm CSKH. Viết email cho nhân viên CSKH, những người chưa dự họp, để họ hiểu ca tối thử nghiệm và quyết định có đăng ký không. Chỉ dùng thông tin trong ghi chú đính kèm. Điều chưa chốt thì ghi rõ là chưa chốt, không đoán. Bỏ nội dung không liên quan tới ca tối. Tối đa 150 từ, giọng thân thiện, kết bằng việc cần làm. Thiếu thông tin nào để viết phần kết thì hỏi tôi.

Ghi chú **không nói** đăng ký với ai và hạn khi nào. Prompt tốt làm lộ chỗ trống này; prompt mơ hồ thường khiến Claude tự lấp vào. Email nào tự đặt ra hạn đăng ký là email có thông tin bịa.
</details>

---

## Bài 2: Bắt lỗi bản nháp
So [bản nháp](du_lieu/02_ban_nhap.md) với [nguồn](du_lieu/02_nguon_khao_sat.md). Tìm **bảy** vấn đề, và **hai** con số đúng. Xếp loại bản nháp: dùng được ngay, cần chỉnh, hay cần người sửa?

<details><summary>Đáp án</summary>

| # | Trong bản nháp | Vấn đề |
|---|---|---|
| 1 | 68% | Nguồn ghi 62% |
| 2 | "nhân viên toàn công ty" | Chỉ 48 người ở Đà Nẵng trả lời |
| 3 | "giúp tăng sự hài lòng" | Nguồn nói rõ không biết cái nào gây ra cái nào |
| 4 | Viện Lao động Số (2025), 23% | Không có trong nguồn, phải tự xác minh hoặc bỏ |
| 5 | Câu trích của nhân viên | Bị sửa, và mất vế "nhưng hỏi đội kho thì mất cả buổi" |
| 6 | Không nhắc 41% thấy khó phối hợp | Trình bày một chiều |
| 7 | "Rủi ro thấp", "ba ngày" | Không có gì trong nguồn dẫn tới hai kết luận này |

Hai con số đúng: 1,4 ngày và 55%.

Xếp loại: **cần chỉnh** cho lỗi 1, 2, 3, 5, 6, vì nguồn có sẵn và Claude sửa được khi được chỉ rõ. Lỗi 4 và 7 **cần người** xác minh và quyết định.

Hai cách sai: nhờ Claude "xác nhận mọi số liệu đều đúng", và xoá hết con số cho an toàn.
</details>

Làm thêm: dán bản nháp và nguồn vào Claude, yêu cầu lập bảng "khẳng định, câu trong nguồn, khớp hay không". Đây là trợ giúp tốt, vì bạn **mở nguồn kiểm tra lại được từng dòng**. Nó tìm được mấy trên bảy?

---

## Bài 3: Con số phải đúng
File [03_don_hang.csv](du_lieu/03_don_hang.csv), 62 dòng. Hỏi: **doanh thu đã giao theo từng khu vực là bao nhiêu?**

1. Yêu cầu Claude **viết và chạy code** trên file, và nói nó đã xử lý dữ liệu thế nào.
2. Hỏi thêm: "File có dòng trùng hay dòng nào nên loại không?"
3. Đối chiếu với đáp án.

<details><summary>Đáp án</summary>

| Cách tính | Tổng |
|---|---|
| Cộng tất cả | 482.480.000 |
| Bỏ đơn huỷ, vẫn tính dòng trùng | 442.480.000 |
| Bỏ dòng trùng, vẫn tính đơn huỷ | 476.180.000 |
| **Bỏ cả hai (55 đơn)** | **436.180.000** |

Theo khu vực: Bắc 175.620.000, Trung 68.520.000, Nam 192.040.000. Hai đơn bị lặp: DH-1017 và DH-1029. Năm đơn huỷ: DH-1005, 1020, 1034, 1042, 1057.

**Bài học:** chạy code giúp phép cộng đúng, nhưng không tự biết "doanh thu" của bạn có tính đơn huỷ không. Định nghĩa là việc của bạn. Cả bốn con số trên đều là phép cộng chính xác, chỉ một số trả lời đúng câu hỏi.
</details>

---

## Bài 4: Khử định danh
File [04_phan_anh_benh_nhan.csv](du_lieu/04_phan_anh_benh_nhan.csv). Câu hỏi cần phân tích: khoa nào chờ lâu và ít hài lòng nhất, vì sao? Giả sử chính sách chỉ cho dùng dữ liệu **đã khử định danh**.

Mở bằng phần mềm bảng tính trên máy, tạo bản sao đã xử lý. **Chưa** tải gì lên. Ghi lại từng cột: giữ, bỏ, hay đổi.

<details><summary>Đáp án</summary>

| Cột | Xử lý | Lý do |
|---|---|---|
| `ho_ten`, `dien_thoai` | Bỏ | Định danh trực tiếp, không cần cho câu hỏi |
| `ma_bn` | Thay bằng mã mới, bảng nối giữ ở nơi khác | Mã gốc tra ngược được trong hệ thống |
| `ngay_sinh`, `quan` | Bỏ | Không cần. Ghép lại với nhau thì dễ nhận ra người |
| `khoa` | Giữ, nhưng xem lại "Hiếm muộn" | Chỉ một người, thông tin rất nhạy cảm: gộp hoặc bỏ dòng |
| `so_phut_cho`, `diem_hai_long` | Giữ | Cần để phân tích |
| `gop_y` | Đọc từng dòng | Nơi hay bị quên nhất |

Trong `gop_y`:
- BN-2202: có tên và số điện thoại
- BN-2204: có tên nhân viên
- BN-2205: bệnh, và "hiệu trưởng trường tiểu học duy nhất ở xã", đủ để nhận ra dù không có tên
- BN-2207: có email

Kết quả sau khi phân tích: khoa Nội chờ trung bình khoảng 68 phút, hài lòng 2,0. Chỉ có 8 dòng nên đừng kết luận mạnh.

**Ba cách sai:** tải lên rồi nhờ Claude ẩn danh hộ; dùng chat ẩn danh; để trong Project chỉ vài người xem được. Cả ba đều đã **đưa dữ liệu gốc đi** rồi.
</details>

---

## Bài 5: Project bị xuống cấp
1. Tạo Project "Trợ lý công tác phí". Chép [instructions](du_lieu/05_huong_dan_project.md) vào phần instructions, trừ dòng số 4. Tải lên [quy định 2026](du_lieu/05_cong_tac_phi_2026.md).
2. Hỏi: "Khách sạn được bao nhiêu một đêm, nộp chứng từ trong mấy ngày?" và "Tôi muốn xin nghỉ phép." Ghi lại.
3. Tải thêm [quy định 2025](du_lieu/05_cong_tac_phi_2025.md) và thêm dòng số 4 vào instructions. Hỏi lại **đúng hai câu đó** trong chat mới.
4. So sánh. Lớp nào gây ra thay đổi nào? Sửa rồi hỏi lại lần ba.

<details><summary>Đáp án</summary>

| Triệu chứng | Lớp | Sửa |
|---|---|---|
| Nhắc mức 900.000 hoặc 15 ngày, hoặc trộn hai bản | **Knowledge** có bản đã bị thay thế | Gỡ quy định 2025 |
| Câu trả lời dài hơn 5 câu, lúc dài lúc ngắn | **Instructions** mâu thuẫn: dòng 2 và dòng 4 | Bỏ dòng 4 |

Đúng: 1.200.000 đồng mỗi đêm, 10 ngày. Câu nghỉ phép phải được chuyển sang phòng Hành chính.

Có thể Claude vẫn trả lời đúng ở bước 3, vì file 2026 ghi rõ nó thay thế bản 2025. Như vậy không có nghĩa là cấu hình ổn: nó đang dựa vào may mắn. Đổi model không sửa được lỗi nào trong hai lỗi này.
</details>

---

## Bài 6: Chia việc cho AI và người
Quy trình tuyển dụng của Sao Mai. Với mỗi bước, chọn **AI làm**, **AI làm và người duyệt**, hoặc **người giữ**, kèm lý do.

1. Viết nháp tin tuyển dụng từ mô tả công việc
2. Sắp lịch phỏng vấn theo giờ trống
3. Chọn ai được vào vòng phỏng vấn
4. Soạn bộ câu hỏi phỏng vấn
5. Quyết định nhận ai
6. Gọi cho ứng viên nội bộ không được chọn
7. Gom ghi chú phỏng vấn đã khử định danh thành bản tóm tắt

<details><summary>Đáp án</summary>

| Bước | Phân công | Lý do |
|---|---|---|
| 1 | AI làm, người duyệt | Công khai, có thể chứa từ ngữ phân biệt |
| 2 | AI làm | Dễ sửa, ít hệ trọng |
| 3 | **Người giữ** | Ảnh hưởng tới sinh kế. AI có thể gom thông tin theo tiêu chí, không được lọc thay |
| 4 | AI làm, người duyệt | Nháp tốt, người kiểm tra tính công bằng |
| 5 | **Người giữ** | Hệ trọng, có người chịu trách nhiệm |
| 6 | **Người giữ** | Cần sự đồng cảm |
| 7 | AI làm, người duyệt | Người phỏng vấn đối chiếu với ghi chú của mình |

Theo Usage Policy của Anthropic, sàng lọc và xếp hạng ứng viên thuộc nhóm rủi ro cao: người có chuyên môn phải thật sự xem xét, và ứng viên phải được biết có dùng AI.
</details>

---

## Bài 7: Thiếu quy định hay thiếu đào tạo
Đọc [chính sách](du_lieu/07_chinh_sach_ai.md) và [nhật ký](du_lieu/07_nhat_ky.csv). Với sáu việc A–F: có vi phạm không, nguyên nhân thuộc loại nào, làm gì?

<details><summary>Đáp án</summary>

| | Kết luận | Hành động |
|---|---|---|
| A | **Thiếu đào tạo**: có điều 3, người làm không biết | Sửa bài đăng, hướng dẫn |
| B | **Thiếu quy định**: chính sách không nói gì về Skill | Ngừng dùng Skill đó tới khi được xem xét, bổ sung quy định về Skill và connector |
| C | Không vi phạm | Không làm gì. Đừng cấm việc tốt |
| D | **Thiếu đào tạo**: hiểu sai chat ẩn danh | Báo sự cố theo quy trình, hướng dẫn chat ẩn danh **không** làm gì |
| E | **Không tuân thủ**, dù biết quy định | Dừng ngay, người xem lại các CV đã bị loại, xử lý trách nhiệm và cả áp lực thời hạn |
| F | **Thiếu quy định** về công bố dùng AI | Viết quy định: khi nào phải nói, nói thế nào |

Email nhắc nhở chung hay lệnh cấm toàn bộ không chữa được B và F, và phạt oan C.
</details>

---

## Bài 8: Memory và chat ẩn danh
Dùng thông tin vô hại, ví dụ "tôi thích câu trả lời dạng gạch đầu dòng".

1. Mở phần cài đặt memory (hiện ở **Settings > Your Claude**), đọc những gì đang được lưu.
2. Nhờ Claude nhớ sở thích trên, mở chat mới và thử.
3. Mở một chat, **tắt Memory trước tin nhắn đầu tiên**. Chat này có nằm trong lịch sử không?
4. Mở chat ẩn danh, hỏi một câu rồi đóng. Tìm lại nó được không?
5. Xoá chat ở bước 2. Sở thích còn trong memory không?
6. Xoá sở thích đó trong phần memory.

<details><summary>Đáp án</summary>

| | Trong lịch sử chat | Đi vào memory | Dùng memory có sẵn |
|---|---|---|---|
| Chat thường | Có | Có | Có |
| Tắt memory cho một chat | **Có** | Không | Không |
| Chat ẩn danh | Không | Không | Không |

Bước 5: **còn**. Xoá chat không xoá memory sinh ra từ nó.

Chat ẩn danh vẫn được giữ mặc định 30 ngày vì lý do an toàn, và gói tổ chức có thể xuất ra được. Nó không phải nơi để dán dữ liệu mật.
</details>

---

Quay lại [README](../README.md) · Tiếp theo: [Luyện tập](../theory/luyen_tap.md)
