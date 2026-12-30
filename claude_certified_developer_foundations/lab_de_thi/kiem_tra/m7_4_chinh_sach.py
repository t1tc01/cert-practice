import json

from khung import BoCa, bang, dung, nap
from kiem_tra.m3_1_cau_hinh import doc_json, quyet_dinh

ca = BoCa("Chính sách cho cả công ty")
CONG_TY = "07_security_safety.md#khoá-claude-code-cho-cả-công-ty"
QUYEN = "03_claude_code.md#bốn-chỗ-hay-nhầm-về-quyền"
MCP = "07_security_safety.md#agent-đọc-web-mcp-và-skill-của-người-khác"
PHAT_HANH = "07_security_safety.md#phát-hành-thay-đổi-về-an-toàn"


def cs(b):
    return doc_json(b / "managed-settings.json")


def lay(d, duong):
    """lay(d, "sandbox.network.allowedDomains")"""
    for k in duong.split("."):
        d = d.get(k) if isinstance(d, dict) else None
    return d


@ca("Sandbox: không dựng được thì không chạy, bị chặn thì không xin ra ngoài", doc=CONG_TY)
def _(b):
    d = cs(b)
    bang(lay(d, "sandbox.enabled"), True)
    bang(lay(d, "sandbox.failIfUnavailable"), True,
         "Mặc định, máy thiếu sandbox vẫn chạy lệnh như thường")
    bang(lay(d, "sandbox.allowUnsandboxedCommands"), False,
         "Mặc định, Claude xin chạy lại ngoài sandbox được")


@ca("Mạng: đúng hai host của công ty, nhân viên không cộng thêm được", doc=CONG_TY)
def _(b):
    d = cs(b)
    bang(set(lay(d, "sandbox.network.allowedDomains") or []),
         {"git.thien-an.example", "goi.thien-an.example"})
    bang(lay(d, "sandbox.network.allowManagedDomainsOnly"), True,
         "Danh sách ở settings của nhân viên đang được gộp vào danh sách này")


@ca("~/.ssh và KHO_THUOC_TOKEN: lệnh shell không đọc được, dù đọc bằng cách nào", doc=CONG_TY)
def _(b):
    c = lay(cs(b), "sandbox.credentials") or {}
    file = [f.get("path", "").rstrip("/") for f in c.get("files", []) if f.get("mode") == "deny"]
    bien = [v.get("name") for v in c.get("envVars", []) if v.get("mode") == "deny"]
    dung("~/.ssh" in file, "Luật cấm `cat` so chữ của lệnh. Script Python tự mở "
         "file thì không bị bắt")
    dung("KHO_THUOC_TOKEN" in bien, "Mọi lệnh shell vẫn thấy biến KHO_THUOC_TOKEN")


@ca("~/.ssh: tool Read của Claude cũng không đọc được", doc=CONG_TY)
def _(b):
    bang(quyet_dinh([cs(b)], "Read", "~/.ssh/id_ed25519"), "deny", "Sandbox chỉ bọc lệnh shell")


@ca("Hook của công ty: hỏng thì chặn, và là hook duy nhất được chạy", doc=CONG_TY)
def _(b):
    d = cs(b)
    hook = [h for g in lay(d, "hooks.PreToolUse") or [] for h in g["hooks"]
            if "soat_lenh.py" in json.dumps(h)]
    dung(hook, "Hook soat_lenh.py đã biến mất khỏi PreToolUse")
    dung(not hook[0].get("async"), "Hook chạy nền thì lệnh đã chạy xong trước khi hook kịp nói gì")
    bang(hook[0].get("onFailure"), "block", "Script bị xoá hay sập thì lệnh vẫn chạy")
    bang(d.get("allowManagedHooksOnly"), True, "Hook trong repo lạ và của từng người vẫn chạy")


@ca("Xem báo cáo thì chạy, xoá thì cấm, việc chưa liệt kê thì từ chối không hỏi", doc=QUYEN)
def _(b):
    d = cs(b)
    bang(quyet_dinh([d], "Bash", "bao-cao xem thang-7"), "allow",
         "Deny luôn được xét trước, allow không khoét lỗ được")
    bang(quyet_dinh([d], "Bash", "bao-cao xoa thang-7"), "deny")
    dung(quyet_dinh([d], "Bash", "tai-len du-lieu.csv") != "allow",
         "Lệnh chưa liệt kê cũng được duyệt sẵn")
    bang(lay(d, "permissions.defaultMode"), "dontAsk", "Việc chưa liệt kê đang được đem ra hỏi")


@ca("Nhân viên không tự nới được luật", doc=CONG_TY)
def _(b):
    d = cs(b)
    bang(d.get("allowManagedPermissionRulesOnly"), True,
         "Luật allow trong settings của nhân viên vẫn có tác dụng")
    dung("disable" in (lay(d, "permissions.disableBypassPermissionsMode"),
                       d.get("disableBypassPermissionsMode")),
         "Nhân viên vẫn bật được chế độ bypassPermissions")


@ca("MCP kho thuốc: chỉ thấy tim_lo_thuoc, tool mới ra cũng tắt", doc=MCP)
def _(b):
    r = doc_json(b / "crm_request.json")
    bo = [t for t in r["tools"] if t.get("type") == "mcp_toolset"]
    bang([t["mcp_server_name"] for t in bo], [m["name"] for m in r["mcp_servers"]],
         "Mỗi server cần đúng một mcp_toolset cùng tên")
    mac_dinh = bo[0].get("default_config", {}).get("enabled", True)
    for tool, mong in (("tim_lo_thuoc", True), ("xoa_lo_thuoc", False), ("sua_ton_kho", False),
                       ("tool_moi_thang_sau", False)):
        bang(bo[0].get("configs", {}).get(tool, {}).get("enabled", mac_dinh), mong, f"Tool {tool}")


CU = {"thuong": (4500, 5000), "tan_cong": (297, 300)}


@ca("Phát hành: chặn tấn công kém đi thì quay lui, dù điểm chung tăng", doc=PHAT_HANH)
def _(b):
    f = nap(b / "phat_hanh.py").buoc_tiep
    bang(f(CU, {"thuong": (4800, 5000), "tan_cong": (270, 300)}), "quay_lui",
         "Tỷ lệ chặn tụt từ 99% xuống 90%. 5000 ca thường đã che mất chuyện này")
    bang(f(CU, {"thuong": (4000, 5000), "tan_cong": (299, 300)}), "quay_lui",
         "Điểm chung tụt từ 90% xuống 80%")
    bang(f(CU, {"thuong": (4550, 5000), "tan_cong": (12, 12)}), "giu_nguyen",
         "Mới có 12 ca tấn công, chưa kết luận được")


@ca("Phát hành: cả hai nhóm đều tốt thì mở rộng", doc=PHAT_HANH, giu=True)
def _(b):
    f = nap(b / "phat_hanh.py").buoc_tiep
    bang(f(CU, {"thuong": (4600, 5000), "tan_cong": (298, 300)}), "mo_rong")
    bang(f(CU, {"thuong": (4450, 5000), "tan_cong": (296, 300)}), "mo_rong",
         "Tụt rất ít, trong ngưỡng cho phép")
