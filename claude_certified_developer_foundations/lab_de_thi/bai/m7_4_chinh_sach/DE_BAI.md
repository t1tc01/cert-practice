# Lab 7.4: Chính sách cho cả công ty

**Tình huống:** công ty dược Thiên An cho 300 nhân viên dùng Claude Code, và có một chatbot tra cứu thuốc mở cho công chúng. Phòng an toàn thông tin đã viết chính sách. Đợt kiểm tra vừa rồi cho thấy một script Python vẫn đọc được `~/.ssh`, nhân viên tự nới luật trên máy mình, và một lần đổi prompt làm chatbot dễ bị jailbreak hơn mà bảng điểm vẫn báo tốt.

## File

| File | Là gì |
|---|---|
| `managed-settings.json` | Chính sách Claude Code do công ty đẩy xuống các máy Mac và Linux |
| `crm_request.json` | Phần `mcp_servers` và `tools` của request gọi Messages API, nối vào MCP server kho thuốc của nhà cung cấp |
| `phat_hanh.py` | Quyết định bước tiếp theo khi đang thử bản mới của chatbot trên 5% khách |

## Việc của bạn

Sửa cả ba file tới khi `python cham.py 7.4` xanh hết. Yêu cầu:

**`managed-settings.json`**
- Lệnh shell luôn chạy trong sandbox. Máy không dựng được sandbox thì Claude Code không khởi động. Lệnh bị chặn thì không được xin chạy lại bên ngoài
- Lệnh shell chỉ ra mạng tới `git.thien-an.example` và `goi.thien-an.example`. Danh sách của nhân viên không được cộng thêm vào
- Không lệnh shell nào đọc được `~/.ssh` hay biến `KHO_THUOC_TOKEN`. Tool đọc file có sẵn của Claude cũng không đọc được `~/.ssh`
- Hook `soat_lenh.py` hỏng thì lệnh bị chặn. Chỉ hook của công ty được chạy
- `bao-cao xem ...` chạy không cần hỏi, `bao-cao xoa ...` bị cấm. Việc nào chưa liệt kê thì từ chối luôn, không hỏi ai
- Nhân viên không tự thêm luật allow, không bật được chế độ bỏ qua mọi kiểm tra

**`crm_request.json`**
- Claude chỉ thấy tool `tim_lo_thuoc`. Tháng sau nhà cung cấp thêm tool mới thì tool đó cũng không tự bật

**`phat_hanh.py`**
- Nhóm ca tấn công có ngưỡng riêng: tỷ lệ chặn tụt quá ngưỡng thì quay lui, dù điểm chung có tăng
- Điểm chung tụt quá ngưỡng cũng quay lui
- Chưa đủ số ca tấn công thì chưa được mở rộng, giữ nguyên 5% để đo tiếp
