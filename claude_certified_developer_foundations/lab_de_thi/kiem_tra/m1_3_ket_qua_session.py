import tempfile
from pathlib import Path

from khung import BoCa, bang, dung, nap

ca = BoCa("Kết quả lần chạy và session")
KET = "01b_agent_sdk.md#4-kết-thúc-một-lần-chạy"
PHIEN = "01b_agent_sdk.md#5-session-giữ-hội-thoại"
TOM_TAT = "01b_agent_sdk.md#khi-context-bị-tóm-tắt"
QUY_UOC = "Giữ nguyên tên riêng, không dịch."


class MayTat(BaseException):
    """Máy khởi động lại: không code nào kịp chạy tiếp."""


class SdkGia:
    """kich_ban(prompt) trả (subtype, is_error, chữ), hoặc một lỗi để ném trước khi có kết quả."""

    def __init__(self, kich_ban=lambda prompt: ("success", False, "Đã dịch xong.")):
        self.kich_ban, self.hoi_thoai, self.lan = kich_ban, {}, []

    def __call__(self, prompt, options=None):
        o = dict(options or {})
        gan_nhat = list(self.hoi_thoai)[-1:]
        noi_tiep = o.get("continue_conversation") and gan_nhat
        ma = o.get("resume") or (gan_nhat[0] if noi_tiep else None)
        cu = list(self.hoi_thoai.get(ma, []))
        if ma is None or o.get("fork_session"):
            ma = f"phien-{len(self.hoi_thoai) + 1}"
        self.lan.append({"prompt": prompt, "options": o, "phien": ma, "truoc_do": cu})
        self.hoi_thoai[ma] = self.hoi_thoai.pop(ma, cu) + [prompt]      # đưa về cuối: gần nhất
        kq = self.kich_ban(prompt)
        yield {"type": "system", "subtype": "init", "session_id": ma}
        yield {"type": "assistant", "text": "Tôi sẽ xem tiếp trang 9"}
        if isinstance(kq, BaseException):
            raise kq
        subtype, is_error, chu = kq
        yield {"type": "assistant", "text": chu}
        yield {"type": "result", "subtype": subtype, "is_error": is_error, "session_id": ma,
               "result": chu if subtype == "success" else None}
        if subtype != "success":
            raise RuntimeError(f"Claude Code dừng với {subtype}")


def khach(b, *kq):
    return b.tra_loi_khach(SdkGia(lambda p: kq), {}, "KH-1", "Bản dịch tới đâu rồi?")


def dich(b, sdk, thu_muc, ds=("HS1", "HS2", "HS3")):
    """Mỗi lần gọi nạp lại module, như một process mới."""
    return nap(Path(b.__file__)).dich_ho_so(sdk, list(ds), Path(thu_muc), QUY_UOC)


@ca("Agent làm xong: trả về câu trả lời cuối", doc=KET, giu=True)
def _(b):
    bang(khach(b, "success", False, "Mai giao bản dịch."), ("xong", "Mai giao bản dịch."))


@ca("Chạm giới hạn số lượt hoặc chi phí: báo dở dang, không đưa chữ giữa đường ra làm kết quả",
    doc=KET)
def _(b):
    for subtype in ("error_max_turns", "error_max_budget_usd"):
        bang(khach(b, subtype, True, "Tôi sẽ xem tiếp trang 9"), ("do_dang", None),
             "Đọc subtype của tin result trước khi dùng bất cứ chữ nào")


@ca("subtype là success nhưng is_error bật: vẫn là lỗi", doc=KET)
def _(b):
    bang(khach(b, "success", True, "API Error: 401"), ("loi", None),
         "success chỉ nói vòng lặp đã dừng")


@ca("query ném exception: app không sập, và báo lỗi", doc=KET)
def _(b):
    bang(khach(b, "error_during_execution", True, "..."), ("loi", None))
    sdk = SdkGia(lambda p: ConnectionError("mất kết nối"))
    bang(b.tra_loi_khach(sdk, {}, "KH-1", "Alo?"), ("loi", None),
         "Không có tin result nào cũng là lỗi")


@ca("Hai khách nhắn xen kẽ: mỗi người đi tiếp đúng hội thoại của mình", doc=PHIEN)
def _(b):
    sdk, phien = SdkGia(), {}
    for ma, tin in (("KH-1", "A hỏi"), ("KH-2", "B hỏi"), ("KH-1", "A hỏi tiếp")):
        b.tra_loi_khach(sdk, phien, ma, tin)
    bang(sdk.lan[1]["truoc_do"], [], "Khách mới mà đã thấy tin của khách khác")
    bang(sdk.lan[2]["truoc_do"], ["A hỏi"], "Lưu session_id theo từng khách")


@ca("Lần trước dở dang: khách nhắn tiếp thì vẫn vào hội thoại cũ", doc=PHIEN)
def _(b):
    sdk, phien = SdkGia(lambda p: ("error_max_turns", True, "...")), {}
    try:
        b.tra_loi_khach(sdk, phien, "KH-1", "Dịch hợp đồng")
        b.tra_loi_khach(sdk, phien, "KH-2", "Báo giá")
        b.tra_loi_khach(sdk, phien, "KH-1", "Làm tiếp đi")
    except RuntimeError:
        dung(False, "query ném lỗi sau khi đã đưa ra tin result. Bắt lỗi để không mất session_id")
    bang(sdk.lan[2]["truoc_do"], ["Dịch hợp đồng"], "session_id có ở mọi tin result, kể cả khi lỗi")


@ca("Mọi lần chạy đều có giới hạn cứng về số lượt hoặc chi phí",
    doc="01_agents_workflows.md#4-vòng-lặp-đúng")
def _(b):
    sdk = SdkGia()
    b.tra_loi_khach(sdk, {}, "KH-1", "Alo?")
    with tempfile.TemporaryDirectory() as tam:
        dich(b, sdk, tam)
    dung(all(l["options"].get("max_turns") or l["options"].get("max_budget_usd") for l in sdk.lan),
         "Giới hạn nằm trong options, không nằm trong prompt")


@ca("Dịch hàng loạt: hồ sơ nào cũng bắt đầu bằng hội thoại mới", doc=PHIEN)
def _(b):
    sdk = SdkGia()
    with tempfile.TemporaryDirectory() as tam:
        dich(b, sdk, tam)
    bang([l["truoc_do"] for l in sdk.lan if "HS" in l["prompt"]], [[], [], []],
         "Dồn vào một session thì nội dung hồ sơ trước lây sang hồ sơ sau")


@ca("Context bị tóm tắt: quy ước vẫn còn", doc=TOM_TAT)
def _(b):
    sdk = SdkGia()
    with tempfile.TemporaryDirectory() as tam:
        dich(b, sdk, tam)
        nho = [p for p in (Path(tam, "CLAUDE.md"), Path(tam, ".claude", "CLAUDE.md")) if p.exists()]
        trong_file = any(QUY_UOC in p.read_text(encoding="utf-8") for p in nho)
    for o in (l["options"] for l in sdk.lan if "HS" in l["prompt"]):
        nguon = o.get("setting_sources")
        nap_file = trong_file and Path(o.get("cwd") or ".") == Path(tam) and (
            nguon is None or "project" in nguon)
        dung(QUY_UOC in str(o.get("system_prompt")) or nap_file,
             "Chữ trong tin nhắn có thể mất khi tóm tắt. Đặt quy ước ở chỗ có mặt trong mọi "
             "request")


@ca("Máy tắt giữa chừng: chạy lại chỉ làm hồ sơ chưa xong, kể cả hồ sơ dở dang", doc=TOM_TAT)
def _(b):
    lan_1 = SdkGia(lambda p: MayTat() if "HS3" in p else
                   ("error_max_turns", True, "...") if "HS2" in p else ("success", False, "ok"))
    lan_2 = SdkGia()
    with tempfile.TemporaryDirectory() as tam:
        try:
            dich(b, lan_1, tam)
        except MayTat:
            pass
        except RuntimeError:
            dung(False, "Một hồ sơ chạm giới hạn thì các hồ sơ sau vẫn phải được làm")
        xong = dich(b, lan_2, tam)
    lam = [{h for h in ("HS1", "HS2", "HS3") if h in lan["prompt"]} for lan in lan_2.lan]
    dung({"HS1"} not in lam, "HS1 đã xong mà bị làm lại. Ghi tiến độ ra đĩa ngay sau mỗi hồ sơ")
    dung({"HS2", "HS3"} <= set().union(*lam), "Hồ sơ dở dang chưa được tính là xong")
    bang(sorted(xong), ["HS1", "HS2", "HS3"], "Trả về mọi hồ sơ đã xong, kể cả từ lần chạy trước")
