"""Lab 1.4: Sự kiện của Claude Managed Agents

Tình huống: một chuỗi cửa hàng hoa dùng Claude Managed Agents để xếp chuyến giao. Agent chạy ở phía
Anthropic, app của bạn nghe luồng event, hiện tin cho điều phối viên và chạy hai tool của bạn:
`xem_ton_hoa` và `dat_xe`. Tablet trong kho lạnh hay mất sóng. Sau mỗi lần mất sóng thì thiếu tin,
session đứng chờ mãi, và có hôm một chuyến xe được đặt hai lần.

`events` có ba hàm, giống client.beta.sessions.events của SDK:
    events.stream(session_id)         dùng với `with`, trả các event xảy ra SAU khi luồng mở
    events.list(session_id)           trả toàn bộ lịch sử event tới lúc này
    events.send(session_id, events=[...])
Event là dict, trường `type` là một trong:
    agent.message           {"id", "text"}, bản thật là danh sách khối content
    agent.custom_tool_use   {"id", "name", "input", "evaluated_permission": "allow" hoặc "ask"}
    session.status_idle     {"id", "stop_reason": {"type": ..., "event_ids": [...]}}
Event bạn gửi cũng nằm trong lịch sử, kèm đủ các trường bạn đã gửi.

Việc của bạn: sửa code tới khi `python cham.py 1.4` xanh hết. Yêu cầu:
  - hiện đủ mọi agent.message, mỗi tin một lần, kể cả tin đến lúc mất sóng
  - mọi lệnh gọi tool đều được trả lời, kể cả khi tool của bạn bị lỗi
  - mỗi lệnh chỉ chạy một lần và chỉ hỏi người một lần, kể cả khi app khởi động lại
  - lệnh "ask": hỏi người rồi mới chạy. Bị từ chối thì chỉ báo từ chối, không chạy
  - ket_noi trả True khi agent đã xong lượt, kể cả khi nó xong lúc đang mất sóng
  - gan_quy_dinh: agent đọc được kho quy định, nhưng không ghi được vào đó
"""


class TheoDoi:
    """Theo dõi một session. Mỗi lần có sóng lại, app gọi ket_noi() thêm lần nữa."""

    def __init__(self, events, session_id, hien, kho_tool, hoi_nguoi):
        """hien(chữ). kho_tool: {tên: hàm(input) -> chữ}. hoi_nguoi(tên, input) -> True/False."""
        self.events, self.session_id = events, session_id
        self.hien, self.kho_tool, self.hoi_nguoi = hien, kho_tool, hoi_nguoi

    def ket_noi(self):
        """Nghe tới khi agent xong lượt (trả True). Mất sóng thì ConnectionError thoát ra ngoài."""
        with self.events.stream(self.session_id) as luong:
            for ev in luong:
                if ev["type"] == "agent.message":
                    self.hien(ev["text"])
                elif ev["type"] == "agent.custom_tool_use":
                    self.chay_tool(ev)
                elif ev["type"] == "session.status_idle":
                    return True

    def chay_tool(self, ev):
        ket_qua = self.kho_tool[ev["name"]](ev["input"])
        self.events.send(self.session_id, events=[
            {"type": "user.message", "content": [{"type": "text", "text": f"Kết quả: {ket_qua}"}]}])


def gan_quy_dinh(memory_store_id):
    """Một phần tử của `resources` khi tạo session. Agent này còn đọc cả đánh giá trên mạng."""
    return {"type": "memory_store", "memory_store_id": memory_store_id}
