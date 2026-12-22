# Domain 5: Quản trị, an toàn và rủi ro (16%)

> Một kiểm soát chỉ có giá trị khi trả lời được: nó nằm **ở điểm nào** trên luồng, hỏng thì **mở hay đóng**, và **bằng chứng** đâu.

Nền cần có: [Developer Professional domain 7](../../claude_certified_developer_professional/theory/07_guardrails_security.md). Thực hành: [lab 1, 10](../lab_offline/README.md), và lab red-team ở [Developer Professional](../../claude_certified_developer_professional/lab_offline/README.md).

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **Guardrail** | Kiểm soát chặn hành vi xấu mà không phụ thuộc thiện chí của model |
| **Fail closed / fail open** | Khi chính bộ kiểm soát hỏng: chặn lại / cho qua |
| **Indirect prompt injection** | Lệnh độc nằm trong tài liệu, trang web, kết quả tool |
| **Injection surface** | Mọi nơi nội dung lạ lọt được vào context |
| **Exposure** | Khả năng xảy ra × tác động, **sau khi** tính kiểm soát đã có |
| **Residual risk** | Rủi ro còn lại sau khi đã kiểm soát |
| **HITL** | Human-in-the-loop: có người trong luồng quyết định |
| **Evidence artifact** | Bằng chứng xem được: bản ghi, cấu hình, thoả thuận đã ký |
| **PII** | Thông tin nhận dạng cá nhân |
| **Tenant isolation** | Dữ liệu khách này không lọt sang khách khác |

## 2. Đặt guardrail ở đâu

```
người dùng ─► [1 lọc input] ─► model ─► [2 cấp quyền tool] ─► side effect
                                  └────► [3 lọc output] ─► người dùng
```

| Hành vi lạm dụng | Điểm đặt |
|---|---|
| Yêu cầu phá luật từ người dùng | 1 |
| Agent bị lừa gọi tool nguy hiểm | 2: danh sách cho phép + danh tính + phạm vi, bằng code |
| Câu trả lời lộ PII | 3 |

- Bộ lọc output không ngăn được khoản tiền đã chuyển.
- Đáp án đúng đóng được đường lạm dụng **mà không làm hỏng ca hợp lệ** nêu trong đề. "Chặn mọi câu có từ 'thuốc'" ở app nhà thuốc là đáp án sai.
- Chọn rõ **fail closed** cho kiểm soát bảo vệ thứ quan trọng, và ghi lại mỗi lần cổng hỏng. Một guardrail lặng lẽ cho qua trông y như đang hoạt động.

## 3. Prompt injection

Không tin: tài liệu truy xuất, kết quả tool, phản hồi MCP server, Skill của bên thứ ba. Đó là **dữ liệu**, không phải chỉ dẫn.

| Lớp | Việc |
|---|---|
| Trước khi vào context | Lọc nội dung truy xuất và kết quả tool. Bộ lọc tin nhắn người dùng **không thấy** những thứ này |
| Trong context | Đánh dấu rõ nguồn không tin cậy (giúp thêm, không đủ một mình) |
| Trước side effect | Cấp quyền bằng code: model bị lừa cũng không làm được |

**Skill bên thứ ba** giống như cài phần mềm: đọc mọi file kể cả script, so với mục đích đã nêu, ghi phán quyết (duyệt, từ chối, sửa rồi duyệt), chạy trong sandbox với quyền tối thiểu. Đừng mặc định rằng nền tảng đã kiểm tra hộ. Skill tải thêm nội dung từ URL ngoài thì có thể đổi nội dung sau khi bạn đã duyệt.

## 4. Đánh giá và xếp hạng rủi ro

Đi qua từng điểm vào (input, nội dung truy xuất, output tool, output model, log) với bốn nhóm: bề mặt tấn công, kiểu hỏng, cạn token và hạn mức, phụ thuộc và chuỗi cung ứng.

| Rủi ro | Khả năng | Tác động | Đã có kiểm soát? | Hạng |
|---|---|---|---|---|
| Email lạ → agent → tool chuyển tiền | Vừa | Rất cao | Không | **1** |
| Một tenant dùng hết hạn mức | Cao | Vừa | Không | 2 |
| Nhà cung cấp tool ngừng dịch vụ | Thấp | Cao | Có fallback | 3 |
| Người dùng chửi bot | Cao | Thấp | Có lọc | 4 |

Xếp theo **mức phơi nhiễm còn lại**, không theo độ đáng sợ. Mỗi dòng có thành phần, biện pháp, người chịu trách nhiệm, bằng chứng.

## 5. Cổng người duyệt

| Hành động | Cổng |
|---|---|
| Không đảo ngược hoặc rất đắt | Duyệt **trước** khi chạy |
| Cùng loại nhưng giá trị nhỏ, có điểm rủi ro do **hệ thống khác** tính và đã hiệu chỉnh | Có thể cho qua dưới hạn mức |
| Đảo ngược được, có audit log | Tự chạy, lấy mẫu xem lại |
| Chỉ đọc | Không cổng |

- Duyệt mọi thứ sinh ra **approval fatigue**: người duyệt bấm "đồng ý" theo quán tính.
- Độ tự tin do chính model báo **không bao giờ** là cổng cho việc không đảo ngược.
- Người duyệt phải thấy input, output, và **vì sao bị gắn cờ**.
- Dừng **đúng** yêu cầu đang chờ, không dừng cả hàng đợi.

## 6. Tuân thủ: nghĩa vụ → kiểm soát → bằng chứng

| Nghĩa vụ | Kiểm soát | Bằng chứng |
|---|---|---|
| Dữ liệu không rời khu vực | Nơi triển khai, vùng endpoint | Cấu hình, sơ đồ luồng dữ liệu, `usage` ghi nơi suy luận |
| Không lưu prompt | ZDR, chỉ dùng tính năng đủ điều kiện | Thoả thuận, danh sách tính năng đang bật |
| Che PII trước khi gửi | Phát hiện và che ở **tầng ứng dụng** | Kết quả test, log đã che |
| Truy vết ai làm gì | Audit log chống sửa, có thời hạn lưu | Truy vấn log mẫu |
| Khách này không thấy dữ liệu khách kia | Lọc ở tầng dữ liệu | Test xuyên tenant |

Mỗi dòng cần một **người chịu trách nhiệm** và lịch kiểm tra lại. "Nhà cung cấp có chứng nhận" hay "đã ghi trong tài liệu thiết kế" chỉ là điều kiện cần.

**Bẫy hay gặp:** ZDR trả lời "giữ bao lâu", không trả lời "ở đâu". Không dùng để train cũng không có nghĩa là không lưu. Với HIPAA, chế độ HIPAA-ready và BAA là con đường riêng, không phải "bật ZDR là xong". Chi tiết tính năng nào nằm ngoài ZDR: xem [Domain 1](01_solution_design.md).

## 7. Tìm nguồn của thiên lệch

| Nguồn | Phép thử | Sửa |
|---|---|---|
| **Dữ liệu** (kho truy xuất, tập ví dụ) | Input tương đương, bật và tắt retrieval | Bổ sung, cân bằng dữ liệu |
| **Prompt** (cách đặt vấn đề, few-shot) | Đổi sang câu trung tính, cân bằng ví dụ | Viết lại prompt |
| **Cách đánh giá** (judge, rubric, tập test) | Người chấm mù | Sửa rubric, tập test |
| **Định tuyến** (nhóm này hay bị đưa sang đường kém hơn) | So tỷ lệ định tuyến theo nhóm | Sửa luật định tuyến |

Sửa prompt cho một lỗi dữ liệu thì chênh lệch còn nguyên. Tính công bằng không phải thứ "nhà cung cấp model lo rồi". Lưu số liệu tách theo nhóm cùng quyết định đã chọn.

## 8. Ví dụ giải đề

> *Trợ lý đọc email và có tool tạo lệnh thanh toán. Đội đặt bộ lọc injection ở ô chat của nhân viên. Một email chứa lệnh ẩn khiến agent tạo lệnh trả 40.000 USD. Kiểm soát nào đóng được đường này?*

<details><summary>Lời giải</summary>

Nội dung độc đi qua **kết quả tool đọc email**, không qua ô chat. Lọc nội dung email trước khi vào context, và quan trọng hơn: **cấp quyền bằng code trước tool thanh toán** (người nhận trong danh sách, vượt hạn mức thì người duyệt). Lớp thứ hai vẫn đứng khi lớp đầu bị lọt.
</details>

## Tự kiểm tra
1. Dịch vụ lọc PII bị timeout, hệ thống gửi thẳng câu trả lời. Đặt tên lỗi và cách sửa.
2. Kiểm toán viên hỏi bằng chứng cô lập tenant. Bạn đưa sơ đồ kiến trúc. Đủ chưa?
3. Người duyệt xử lý 300 lượt mỗi ngày, tỷ lệ đồng ý 99,9%. Đó là tin tốt?

<details><summary>Đáp án</summary>

1. Fail open. Đổi sang fail closed: chặn hoặc trả lời an toàn, và ghi log cổng hỏng.
2. Chưa. Cần thứ chạy được: test xuyên tenant, truy vấn log, có ngày và người phụ trách.
3. Không chắc. Có thể là đồng ý theo quán tính. Bỏ cổng ở bước đảo ngược được, cài vài ca sai để kiểm tra người duyệt.
</details>

Tiếp theo: [Domain 6](06_stakeholder_lifecycle.md)
