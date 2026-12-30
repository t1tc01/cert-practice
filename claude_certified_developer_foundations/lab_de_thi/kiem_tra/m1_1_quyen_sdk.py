import re
from fnmatch import fnmatchcase

from khung import BoCa, bang, dung

ca = BoCa("Quyền trong Agent SDK")
QUYEN = "01b_agent_sdk.md#2-quyền-sáu-bước-xét-một-lệnh-gọi"
SAO = "01b_agent_sdk.md#bẫy-dấu--duyệt-sẵn-luôn-cả-tool-nguy-hiểm"
CHON = "01b_agent_sdk.md#chọn-cơ-chế"

CO_SAN = ["Read", "Grep", "Glob", "Write", "Edit", "NotebookEdit", "Bash", "WebFetch", "Agent",
          "Skill"]
KHONG_CAN_DUYET = {"Read", "Grep", "Glob", "Agent"}     # đọc trong thư mục làm việc, giao việc
SUA_FILE = {"Write", "Edit", "NotebookEdit"}
TOA_NHA = ["mcp__toanha__xem_lich_bao_tri", "mcp__toanha__xem_nhiet_do", "mcp__toanha__tat_dien",
           "mcp__toanha__mo_cua_kho"]
TUY_CHON = {"permission_mode", "allowed_tools", "disallowed_tools", "tools", "can_use_tool",
            "skills", "agents", "system_prompt", "max_turns", "max_budget_usd", "model", "effort", "cwd",
            "setting_sources", "mcp_servers"}


def khop(luat, tool, tham_so, *, cam):
    """Một luật có khớp lệnh gọi không. Luật allow chỉ nhận * sau tiền tố mcp__<server>__."""
    ten, _, ben_trong = luat.partition("(")
    if ben_trong:
        return ten == tool and fnmatchcase(tham_so, ben_trong.rstrip(")"))
    if "*" in ten and not cam and not re.match(r"mcp__[^*]+?__", ten):
        return False
    return fnmatchcase(tool, ten) or (ten.startswith("mcp__") and tool.startswith(ten + "__"))


def nhin_thay(o, tool):
    """Tool có trong context không. `tools` chỉ lọc tool có sẵn, không đụng tới tool MCP."""
    if not tool.startswith("mcp__") and isinstance(o.get("tools"), list) and tool not in o["tools"]:
        return False
    return not any("(" not in r and khop(r, tool, "", cam=True)
                   for r in o.get("disallowed_tools") or [])


def xet(o, tool, tham_so=""):
    """Trả về "chay", "hoi" (tới can_use_tool) hoặc "chan"."""
    la = set(o) - TUY_CHON
    dung(not la,
         f"Lab này không dùng tuỳ chọn {sorted(la)}. Kiểm tra lại tên, hoặc để hook cho lab 1.2")
    mode = o.get("permission_mode") or "default"
    dung(mode in ("default", "dontAsk", "acceptEdits", "bypassPermissions"),
         f"Mode {mode!r} không hợp với việc này")
    if not nhin_thay(o, tool):
        return "chan"
    if any(khop(r, tool, tham_so, cam=True) for r in o.get("disallowed_tools") or []):
        return "chan"                                                       # bước 2
    if mode == "bypassPermissions" or (mode == "acceptEdits" and tool in SUA_FILE):
        return "chay"                                                       # bước 4
    duyet_san = list(o.get("allowed_tools") or []) + (["Skill"] if o.get("skills") else [])
    if tool in KHONG_CAN_DUYET or any(khop(r, tool, tham_so, cam=False) for r in duyet_san):
        return "chay"                                                       # bước 5
    return "hoi" if o.get("can_use_tool") and mode != "dontAsk" else "chan"  # bước 6


def tool_cua_agent_phu(o, ten):
    a = o["agents"][ten]
    la = {"allowed_tools", "disallowed_tools", "allowedTools"} & set(a)
    dung(not la, f"Khai báo agent phụ không có trường {sorted(la)}")
    me = [t for t in CO_SAN + TOA_NHA if nhin_thay(o, t)]
    con = [t for t in me if a.get("tools") is None or t in a["tools"]]
    return [t for t in con
            if not any(khop(r, t, "", cam=True) for r in a.get("disallowedTools") or [])]


def hoi(ten_tool, tham_so, context):
    return True


@ca("Ca trực: hỏi lịch bảo trì hay nhiệt độ thì chạy luôn, không làm phiền người trực",
    doc=SAO, giu=True)
def _(b):
    o = b.tro_ly_ca_truc(hoi)
    bang([xet(o, t) for t in TOA_NHA[:2]], ["chay", "chay"], "Tool chỉ xem thì nên được duyệt sẵn")


@ca("Ca trực: lệnh tắt điện phải tới tay người trực trước khi chạy", doc=SAO)
def _(b):
    bang(xet(b.tro_ly_ca_truc(hoi), "mcp__toanha__tat_dien"), "hoi",
         "Lệnh khớp allowed_tools được duyệt trước khi tới can_use_tool")


@ca("Ca trực: tool thêm sau này cũng phải hỏi, không cần sửa lại cấu hình", doc=SAO)
def _(b):
    bang(xet(b.tro_ly_ca_truc(hoi), "mcp__toanha__mo_cua_kho"), "hoi",
         "Liệt kê thứ được phép, đừng liệt kê thứ phải cấm")


@ca("Kiểm kê đêm: đọc được file, còn ghi, sửa và chạy lệnh thì bị chặn", doc=QUYEN)
def _(b):
    o = b.kiem_ke_dem()
    bang([xet(o, t) for t in ("Read", "Grep")], ["chay", "chay"], "Việc chính của agent này là đọc")
    lot = [t for t in ("Write", "Edit", "Bash") if xet(o, t) != "chan"]
    bang(lot, [],
         "allowed_tools chỉ là danh sách khỏi hỏi, không phải danh sách duy nhất được dùng")


@ca("Kiểm kê đêm: tool ghi ít gặp và tool toà nhà cũng bị chặn", doc=CHON)
def _(b):
    o = b.kiem_ke_dem()
    lot = [t for t in ("NotebookEdit", "WebFetch", "mcp__toanha__tat_dien") if xet(o, t) != "chan"]
    bang(lot, [], "Danh sách cấm chỉ chặn được những tool bạn đã nghĩ tới")


@ca("Bảng tin sáng: tool xem chạy được khi không có ai trông, tool khác thì không", doc=SAO)
def _(b):
    o = b.bang_tin_sang()
    bang([xet(o, t) for t in TOA_NHA[:2]], ["chay", "chay"],
         "Mẫu có dấu * phải nêu rõ tên server, nếu không nó bị bỏ qua")
    bang([xet(o, t) for t in TOA_NHA[2:] + ["Bash"]], ["chan"] * 3, "Chỉ duyệt sẵn tool xem")


@ca("Rà soát: Claude gọi được skill bao-cao-tuan, và vẫn không có Bash",
    doc="01b_agent_sdk.md#tool-tự-viết-mcp-server-ngay-trong-process")
def _(b):
    o = b.ra_soat_quy_trinh()
    dung(o.get("skills"), "Vẫn phải bật skill bao-cao-tuan")
    bang(xet(o, "Skill"), "chay", "Tự liệt kê `tools` thì Claude chỉ thấy đúng các tool trong đó")
    dung(not nhin_thay(o, "Bash"), "Đừng mở hết tool chỉ để dùng được skill")


@ca("Rà soát: agent phụ soat_loi chỉ còn tool đọc",
    doc="01b_agent_sdk.md#đặt-đúng-thứ-vào-đúng-trường")
def _(b):
    con = tool_cua_agent_phu(b.ra_soat_quy_trinh(), "soat_loi")
    dung("Read" in con, "Agent phụ vẫn phải đọc được file")
    bang([t for t in con if t not in ("Read", "Grep", "Glob", "Skill") and "__xem_" not in t], [],
         "Không khai báo tool thì agent phụ thừa hưởng tool của agent chính. Lời dặn không "
         "chặn được")


@ca("Rà soát: agent chính vẫn sửa được file và giao việc được", doc=QUYEN, giu=True)
def _(b):
    o = b.ra_soat_quy_trinh()
    bang([xet(o, t) for t in ("Edit", "Agent")], ["chay", "chay"],
         "Cấm ở cấp phiên là cấm luôn agent chính. Hãy giới hạn riêng agent phụ")
