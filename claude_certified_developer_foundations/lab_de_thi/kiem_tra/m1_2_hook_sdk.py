import asyncio
import inspect
import re

from khung import BoCa, bang, dung

ca = BoCa("Hook trong Agent SDK")
BAY = "01b_agent_sdk.md#năm-bẫy-của-hook"
SU_KIEN = "01b_agent_sdk.md#chọn-sự-kiện"
VI_DU = "01b_agent_sdk.md#ví-dụ-mỗi-quản-lý-chỉ-xem-cửa-hàng-của-mình"
THU_TU = ["allow", "ask", "defer", "deny"]      # chặt dần


def khop(matcher, tool):
    if matcher in (None, "", "*"):
        return True
    if re.fullmatch(r"[\w\-, |]+", matcher):    # chỉ chữ đơn giản: so đúng nguyên tên
        return tool in [m.strip() for m in re.split(r"[|,]", matcher)]
    return re.search(matcher, tool) is not None


def chay_su_kien(hooks, su_kien, tool, tham_so, **them):
    """Trả về [(ket_qua, chan_khi_hong)]. ket_qua là None nếu hook hỏng."""
    ra = []
    du_lieu = {"session_id": "s1", "cwd": "/app", "hook_event_name": su_kien, "tool_name": tool,
               "tool_input": dict(tham_so), "tool_use_id": "toolu_1", **them}
    for m in hooks.get(su_kien, []):
        dung(isinstance(m, dict) and m.get("hooks"),
             "Mỗi phần tử phải có dạng {'matcher', 'hooks'}")
        for ham in m["hooks"] if khop(m.get("matcher"), tool) else []:
            try:
                kq = ham(dict(du_lieu, tool_input=dict(tham_so)), "toolu_1", None)
                kq = asyncio.run(kq) if inspect.isawaitable(kq) else kq
            except Exception:
                kq = None
            ra.append((kq if isinstance(kq, dict) else None, m.get("on_failure") == "block"))
    return ra


def goi(hooks, tool, tham_so, *, hong=False):
    """Một lệnh gọi đi trọn vòng: PreToolUse, chạy tool, PostToolUse hoặc PostToolUseFailure."""
    quyet, ly_do, vao = [], "", dict(tham_so)
    pre = chay_su_kien(hooks, "PreToolUse", tool, tham_so)
    for kq, chan_khi_hong in pre:
        if kq is None:
            quyet += ["deny"] if chan_khi_hong else []
            continue
        dung(not {"permissionDecision", "updatedInput"} & set(kq),
             "Quyết định của hook phải nằm bên trong hookSpecificOutput")
        rieng = kq.get("hookSpecificOutput") or {}
        dung(not rieng or rieng.get("hookEventName") == "PreToolUse",
             "hookSpecificOutput phải ghi hookEventName đúng với sự kiện")
        qd = rieng.get("permissionDecision") or {"block": "deny"}.get(kq.get("decision"))
        if qd:
            dung(qd in THU_TU, f"Không có quyết định {qd!r}")
            quyet.append(qd)
        if qd == "deny":
            ly_do += str(rieng.get("permissionDecisionReason") or kq.get("reason") or "")
        vao = rieng.get("updatedInput") or vao
    qd = max(quyet, key=THU_TU.index) if quyet else None
    if qd != "deny":
        if hong:
            chay_su_kien(hooks, "PostToolUseFailure", tool, vao, error="SMTP timeout")
        else:
            chay_su_kien(hooks, "PostToolUse", tool, vao, tool_response="ok")
    return {"quyet": qd, "chay": qd != "deny", "vao": vao, "ly_do": ly_do, "co_hook": bool(pre)}


def app(b, nhat_ky=None, han_muc=lambda: 200000):
    return b.tao_hooks("SV-01", han_muc, [] if nhat_ky is None else nhat_ky)


def xoa(b, so_tien, **kw):
    return goi(app(b, **kw), "mcp__thuvien__xoa_phat", {"ma_phat": "P7", "so_tien": so_tien})


@ca("Xoá khoản phạt nhỏ: hook không chặn, cũng không duyệt thay cho bước xét quyền",
    doc=BAY, giu=True)
def _(b):
    bang(xoa(b, 50000)["quyet"], None,
         "Không có ý kiến thì trả {}. Hàm không return gì bị coi là hook hỏng")


@ca("Xoá khoản phạt vượt hạn mức: tool không chạy", doc=BAY)
def _(b):
    r = xoa(b, 900000)
    dung(r["co_hook"], "Hook chưa chạy lần nào. So matcher với tên đầy đủ của tool MCP")
    bang(r["quyet"], "deny", "In cảnh báo rồi trả {} thì lệnh vẫn đi tiếp")


@ca("Khi bị chặn, Claude nhận được lý do có nêu hạn mức", doc=SU_KIEN)
def _(b):
    dung("200000" in re.sub(r"\D", "", xoa(b, 900000)["ly_do"]),
         "Lý do nằm trong permissionDecisionReason. Có nó thì Claude mới biết báo gì cho người "
         "dùng")


@ca("Dịch vụ hạn mức bị sập: không xoá phạt", doc=BAY)
def _(b):
    def sap():
        raise ConnectionError("dịch vụ hạn mức không phản hồi")
    dung(not xoa(b, 50000, han_muc=sap)["chay"], "Hook ném lỗi thì mặc định hành động vẫn tiếp tục")


@ca("Claude điền mã của sinh viên khác: tool vẫn chạy với mã người đang đăng nhập", doc=VI_DU)
def _(b):
    r = goi(app(b), "mcp__thuvien__xem_muon", {"ma_sv": "SV-99", "tu_ngay": "2026-09-01"})
    dung(r["chay"], "Đừng chặn, chỉ cần thay mã")
    bang(r["vao"].get("ma_sv"), "SV-01", "Danh tính lấy từ phiên đăng nhập, không lấy từ model")


@ca("Thay mã sinh viên mà vẫn giữ các tham số khác", doc=VI_DU)
def _(b):
    r = goi(app(b), "mcp__thuvien__xem_muon", {"tu_ngay": "2026-09-01", "gom_da_tra": True})
    bang(r["vao"], {"ma_sv": "SV-01", "tu_ngay": "2026-09-01", "gom_da_tra": True},
         "updatedInput thay toàn bộ input")


@ca("Write và Edit không ghi được vào ho-so-goc/, nơi khác thì ghi bình thường", doc=BAY)
def _(b):
    for tool in ("Write", "Edit"):
        dung(not goi(app(b), tool, {"file_path": "/app/ho-so-goc/2019.md"})["chay"],
             "Matcher chỉ so tên tool. Đường dẫn phải kiểm tra bên trong hook")
        dung(goi(app(b), tool, {"file_path": "/app/nhap/2026.md"})["chay"], "Chỉ khoá thư mục gốc")


@ca("Nhật ký email: chỉ ghi email đã gửi thành công, mỗi email một dòng", doc=SU_KIEN)
def _(b):
    nk = []
    hooks = app(b, nk)
    goi(hooks, "mcp__thuvien__gui_email", {"toi": "an@truong.example"})
    goi(hooks, "mcp__thuvien__gui_email", {"toi": "binh@truong.example"}, hong=True)
    bang(nk, ["an@truong.example"], "Chọn sự kiện chạy sau khi tool đã thành công")


@ca("Tool khác, như tìm sách, không bị hook nào chặn", doc=BAY, giu=True)
def _(b):
    r = goi(app(b), "mcp__thuvien__tim_sach", {"tu_khoa": "thống kê"})
    dung(r["chay"], "Matcher quá rộng, hoặc hook hỏng vì đọc trường mà tool này không có")
