from khung import BoCa, bang, dung

ca = BoCa("Sự kiện của Claude Managed Agents")
MA = "01_agents_workflows.md#claude-managed-agents-năm-điều-hay-bị-hỏi"

XONG = {"type": "session.status_idle", "stop_reason": {"type": "end_turn"}}
MAT_SONG = "mat_song"       # luồng đứt tại đây
MO_LAI = "mo_lai"           # các event trước mốc này xảy ra khi không ai nghe
TRUOC_LIST = "truoc_list"   # các event trước mốc này đến sau khi mở luồng, trước khi đọc lịch sử
SAU_LIST = "sau_list"       # các event trước mốc này đến ngay sau khi đọc lịch sử


def tin(id, text):
    return {"id": id, "type": "agent.message", "text": text}


def goi(id, name="xem_ton_hoa", quyen="allow", **input):
    return {"id": id, "type": "agent.custom_tool_use", "name": name, "input": input,
            "evaluated_permission": quyen}


def dang_cho(*ids):
    return {"type": "session.status_idle",
            "stop_reason": {"type": "requires_action", "event_ids": list(ids)}}


class MayChu:
    """Một session giả. kich_ban là các event theo thứ tự thời gian, xen các mốc ở trên."""

    def __init__(self, *kich_ban, lich_su=()):
        self.con, self.lich_su, self.da_gui = list(kich_ban), list(lich_su), []
        self.mat_song, self.dem = False, 0

    # phía máy chủ
    def cho_ai(self):
        """Các lệnh gọi tool chưa được trả lời đủ."""
        xong = {e["custom_tool_use_id"] for e in self.lich_su
                if e["type"] == "user.custom_tool_result"}
        xong |= {e["tool_use_id"] for e in self.lich_su
                 if e["type"] == "user.tool_confirmation" and e["result"] == "deny"}
        return [e["id"] for e in self.lich_su
                if e["type"] == "agent.custom_tool_use" and e["id"] not in xong]

    def phat(self):
        """Cho agent chạy thêm một bước. Trả về mốc, hoặc None."""
        if not self.con:
            raise ConnectionError("luồng im lặng quá lâu")
        e = self.con.pop(0)
        if isinstance(e, str):
            return e
        if e == XONG and self.cho_ai():
            raise AssertionError(f"Session đứng chờ mãi: lệnh {self.cho_ai()} chưa có câu trả lời")
        self.them(e)
        if e["type"] == "agent.custom_tool_use":    # server báo đang chờ, dù bạn trả lời rất nhanh
            self.con.insert(0, dang_cho(e["id"]))

    def them(self, e):
        self.dem += 1
        self.lich_su.append({"id": f"sevt_{self.dem}", **e})

    def phat_toi(self, moc):
        while moc in self.con:
            if self.phat() == moc:
                return

    def co_song_lai(self):
        if self.mat_song:
            self.mat_song = False
            self.phat_toi(MO_LAI)

    # phía client, giống client.beta.sessions.events
    def stream(self, session_id):
        self.co_song_lai()
        return Luong(self)

    def list(self, session_id):
        self.co_song_lai()
        self.phat_toi(TRUOC_LIST)
        truoc = list(self.lich_su)
        self.phat_toi(SAU_LIST)
        return truoc

    def send(self, session_id, *, events):
        for e in events:
            hop_le = {"user.custom_tool_result": "custom_tool_use_id",
                      "user.tool_confirmation": "tool_use_id"}
            if e["type"] == "user.message" and self.cho_ai():
                raise AssertionError("Lệnh gọi tool đang chờ. Trả lời nó bằng event dành cho "
                                     "kết quả tool, không phải bằng tin nhắn")
            if e["type"] in hop_le:
                ma = e.get(hop_le[e["type"]])
                dung(ma in [x["id"] for x in self.lich_su],
                     f"{e['type']} cần id của event gọi tool trong trường {hop_le[e['type']]}")
            self.da_gui.append(e)
            self.them(e)


class Luong:
    def __init__(self, may_chu):
        self.m, self.vi_tri = may_chu, len(may_chu.lich_su)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def __iter__(self):
        return self

    def __next__(self):
        while self.vi_tri >= len(self.m.lich_su):
            if self.m.phat() == MAT_SONG:
                self.m.mat_song = True
                raise ConnectionError("mất sóng")
        self.vi_tri += 1
        return self.m.lich_su[self.vi_tri - 1]


class App:
    """Chạy bài làm trên một session giả, ghi lại những gì nó đã làm."""

    def __init__(self, b, may_chu, dong_y=True):
        self.may_chu, self.hien, self.chay, self.hoi = may_chu, [], [], []

        def tool(ten):
            def ham(input):
                self.chay.append(ten)
                if input.get("hong"):
                    raise TimeoutError("kho không phản hồi")
                return "40 bó"
            return ham

        def hoi_nguoi(ten, input):
            self.hoi.append(ten)
            return dong_y
        self.td = b.TheoDoi(may_chu, "sesn_1", self.hien.append,
                            {t: tool(t) for t in ("xem_ton_hoa", "dat_xe")}, hoi_nguoi)

    def toi_khi_xong(self, so_lan=4):
        for _ in range(so_lan):
            try:
                if self.td.ket_noi():
                    return self
            except ConnectionError:
                pass
        raise AssertionError("App không nhận ra agent đã xong lượt, dù đã nối lại nhiều lần")

    def gui(self, loai):
        return [e for e in self.may_chu.da_gui if e["type"] == loai]


@ca("Sóng tốt, không có tool: hiện đủ tin rồi dừng", doc=MA, giu=True)
def _(b):
    bang(App(b, MayChu(tin("m1", "Chào"), tin("m2", "Xong 3 chuyến"), XONG)).toi_khi_xong().hien,
         ["Chào", "Xong 3 chuyến"])


@ca("Mất sóng: tin đến lúc không ai nghe vẫn được hiện, đúng thứ tự, không lặp", doc=MA)
def _(b):
    m = MayChu(tin("m1", "một"), MAT_SONG, tin("m2", "hai"), MO_LAI, tin("m3", "ba"), XONG)
    bang(App(b, m).toi_khi_xong().hien, ["một", "hai", "ba"], "Luồng mới không phát lại event cũ")


@ca("Tin đến đúng lúc app đang nối lại: không mất, không lặp", doc=MA)
def _(b):
    m = MayChu(tin("m1", "một"), MAT_SONG, tin("m2", "hai"), MO_LAI, tin("m3", "ba"), TRUOC_LIST,
               tin("m4", "bốn"), SAU_LIST, XONG)
    bang(App(b, m).toi_khi_xong().hien, ["một", "hai", "ba", "bốn"],
         "Để ý thứ tự giữa mở luồng và đọc lịch sử, và bỏ qua event đã thấy theo id")


@ca("Claude gọi tool: kết quả gửi về đúng loại event, session chạy tiếp tới hết", doc=MA)
def _(b):
    a = App(b, MayChu(goi("t1"), tin("m1", "Còn 40 bó"), XONG)).toi_khi_xong()
    bang(a.chay, ["xem_ton_hoa"])
    bang(a.hien, ["Còn 40 bó"], "requires_action là session đang chờ bạn, chưa phải là xong")
    kq = a.gui("user.custom_tool_result")
    bang([k["custom_tool_use_id"] for k in kq], ["t1"])
    dung("40 bó" in str(kq[0].get("content")), "Kết quả của tool nằm trong content")


@ca("Tool của bạn bị lỗi: vẫn trả lời, để session không đứng chờ", doc=MA)
def _(b):
    a = App(b, MayChu(goi("t1", hong=True), XONG)).toi_khi_xong()
    bang(len(a.gui("user.custom_tool_result")), 1, "Mỗi lệnh gọi cần đúng một câu trả lời")


@ca("Lệnh gọi tool đến lúc mất sóng: nối lại thì vẫn được trả lời", doc=MA)
def _(b):
    a = App(b, MayChu(tin("m1", "một"), MAT_SONG, goi("t1"), MO_LAI, XONG)).toi_khi_xong()
    bang(a.chay, ["xem_ton_hoa"], "Lệnh đang chờ nằm trong lịch sử event")


@ca("App khởi động lại: lệnh đã trả lời không chạy lần hai, lệnh đã duyệt không hỏi lại", doc=MA)
def _(b):
    cu = [goi("t1", "dat_xe"),
          {"id": "u1", "type": "user.custom_tool_result", "custom_tool_use_id": "t1",
           "content": []},
          goi("t2"), {"id": "i1", **dang_cho("t2")}]
    a = App(b, MayChu(XONG, lich_su=cu)).toi_khi_xong()
    bang(a.chay, ["xem_ton_hoa"],
         "Câu trả lời cũ cũng nằm trong lịch sử. dat_xe chạy lại là đặt hai xe")
    cu = [goi("t3", "dat_xe", "ask"),
          {"id": "u3", "type": "user.tool_confirmation", "tool_use_id": "t3", "result": "allow"},
          {"id": "i1", **dang_cho("t3")}]
    c = App(b, MayChu(XONG, lich_su=cu)).toi_khi_xong()
    bang((c.hoi, c.chay), ([], ["dat_xe"]), "Người đã bấm đồng ý rồi thì đừng hỏi lại")


@ca("Lệnh cần duyệt: hỏi người trước. Đồng ý thì chạy, từ chối thì không", doc=MA)
def _(b):
    a = App(b, MayChu(goi("t1", "dat_xe", "ask"), XONG)).toi_khi_xong()
    bang((a.hoi, a.chay), (["dat_xe"], ["dat_xe"]), "evaluated_permission là 'ask' thì phải hỏi")
    bang([(k["tool_use_id"], k["result"]) for k in a.gui("user.tool_confirmation")],
         [("t1", "allow")])
    c = App(b, MayChu(goi("t1", "dat_xe", "ask"), XONG), dong_y=False).toi_khi_xong()
    bang((c.chay, [k["result"] for k in c.gui("user.tool_confirmation")]), ([], ["deny"]))


@ca("Agent xong lượt đúng lúc mất sóng: nối lại thì biết là đã xong", doc=MA)
def _(b):
    m = MayChu(tin("m1", "một"), MAT_SONG, tin("m2", "hai"), XONG, MO_LAI)
    bang(App(b, m).toi_khi_xong().hien, ["một", "hai"])


@ca("Kho quy định: agent bị đánh giá độc lừa cũng không sửa được", doc=MA)
def _(b):
    r = b.gan_quy_dinh("memstore_1")
    bang(r.get("memory_store_id"), "memstore_1")
    bang(r.get("access"), "read_only", "Không ghi quyền thì mặc định là đọc và ghi")
