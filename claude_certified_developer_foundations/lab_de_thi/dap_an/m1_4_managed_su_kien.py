"""Lời giải lab 1.4: Sự kiện của Claude Managed Agents"""


class TheoDoi:

    def __init__(self, events, session_id, hien, kho_tool, hoi_nguoi):
        self.events, self.session_id = events, session_id
        self.hien, self.kho_tool, self.hoi_nguoi = hien, kho_tool, hoi_nguoi
        self.da_thay = set()            # sống qua mọi lần nối lại
        self.da_tra_loi, self.da_duyet = set(), {}

    def ket_noi(self):
        with self.events.stream(self.session_id) as luong:      # 1. mở trước để khỏi hụt
            lich_su = list(self.events.list(self.session_id))   # 2. bù phần đã lỡ
            # Đọc trước các câu trả lời cũ: app có thể vừa khởi động lại và không nhớ gì
            for ev in lich_su:
                self.nho_cau_tra_loi(ev)
            for ev in lich_su:
                if self.xu_ly(ev):
                    return True
            for ev in luong:                                    # 3. nghe tiếp
                if self.xu_ly(ev):
                    return True

    def nho_cau_tra_loi(self, ev):
        if ev["type"] == "user.custom_tool_result":
            self.da_tra_loi.add(ev["custom_tool_use_id"])
        elif ev["type"] == "user.tool_confirmation":
            self.da_duyet[ev["tool_use_id"]] = ev["result"]

    def xu_ly(self, ev):
        """Trả True nếu agent đã xong lượt."""
        if ev["id"] in self.da_thay:
            return False
        if ev["type"] == "agent.message":
            self.hien(ev["text"])
        elif ev["type"] == "agent.custom_tool_use":
            self.tra_loi_tool(ev)
        self.da_thay.add(ev["id"])
        # requires_action là đang chờ mình trả lời, chưa phải là xong
        return ev["type"] == "session.status_idle" and ev["stop_reason"]["type"] == "end_turn"

    def tra_loi_tool(self, ev):
        if ev["id"] in self.da_tra_loi:
            return
        if ev["evaluated_permission"] == "ask":
            if ev["id"] not in self.da_duyet:
                dong_y = self.hoi_nguoi(ev["name"], ev["input"])
                self.da_duyet[ev["id"]] = "allow" if dong_y else "deny"
                self.gui({"type": "user.tool_confirmation", "tool_use_id": ev["id"],
                          "result": self.da_duyet[ev["id"]]})
            if self.da_duyet[ev["id"]] == "deny":
                return                  # server tự trả lời lệnh bị từ chối
        try:
            chu = str(self.kho_tool[ev["name"]](ev["input"]))
        except Exception as e:          # tool hỏng vẫn phải trả lời, nếu không session chờ mãi
            chu = f"Lỗi: {type(e).__name__}: {e}"
        self.da_tra_loi.add(ev["id"])
        self.gui({"type": "user.custom_tool_result", "custom_tool_use_id": ev["id"],
                  "content": [{"type": "text", "text": chu}]})

    def gui(self, su_kien):
        self.events.send(self.session_id, events=[su_kien])


def gan_quy_dinh(memory_store_id):
    # Mặc định là read_write: một đánh giá độc có thể khiến agent sửa quy định
    return {"type": "memory_store", "memory_store_id": memory_store_id, "access": "read_only"}
