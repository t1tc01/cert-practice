import json
import re

from api_gia import OPUS, kiem_tra_request
from khung import BoCa, bang, dung, nap

ca = BoCa("Nối MCP server")
BAI = "08_tools_mcp.md"
DS_TOOL = [{"name": t, "description": f"Tool {t} của lịch cưới.",
            "inputSchema": {"type": "object", "properties": {"ma": {"type": "string"}}}}
           for t in ["tim_ngay_trong", "xem_goi", "dat_coc", "xoa_lich"]
           + [f"tra_{i}" for i in range(12)]]


def servers(thu_muc):
    return json.loads((thu_muc / "mcp.json").read_text(encoding="utf-8"))["mcpServers"]


def yeu_cau(thu_muc, duoc_mo={"tim_ngay_trong", "xem_goi"}, can_duyet=frozenset()):
    kw = nap(thu_muc / "noi_api.py").tao_request(
        OPUS, [{"role": "user", "content": "Tháng 11 còn ngày nào?"}], DS_TOOL,
        set(duoc_mo), set(can_duyet), "TOKEN-KHACH")
    kiem_tra_request(kw)
    return kw


def cau_hinh(kw, ten):
    """(enabled, defer_loading) mà server lich áp cho tool này."""
    bo = [t for t in kw["tools"] if t.get("type") == "mcp_toolset"]
    bang([t["mcp_server_name"] for t in bo], ["lich"], "Mỗi server cần đúng một mcp_toolset")
    gop = {"enabled": True, "defer_loading": False, **bo[0].get("default_config", {}),
           **bo[0].get("configs", {}).get(ten, {})}
    return gop["enabled"], gop["defer_loading"]


@ca("mcp.json: không có token hay khoá thật, chỉ có chỗ trống lấy từ biến môi trường",
    doc=f"{BAI}#cấu-hình-trong-claude-code")
def _(d):
    s = servers(d)
    for ten, gia_tri in [("Authorization", s["lich"].get("headers", {}).get("Authorization", "")),
                         ("KHO_HOA_KEY", s["kho_hoa"].get("env", {}).get("KHO_HOA_KEY", ""))]:
        dung(re.fullmatch(r"(Bearer )?\$\{\w+\}", gia_tri),
             f"{ten} đang là {gia_tri!r}. File này nằm trong git, ai có repo cũng đọc được")


@ca("mcp.json: khai đúng cách nối, và chạy được trên máy của người khác",
    doc=f"{BAI}#cấu-hình-trong-claude-code")
def _(d):
    s = servers(d)
    dung(s["lich"].get("type") in ("http", "streamable-http"),
         "Có url mà không ghi type thì Claude Code đọc nhầm thành stdio và báo lỗi cấu hình")
    bang(s["lich"].get("url"), "https://mcp.lich-cuoi.example/mcp")
    dung(s["kho_hoa"].get("command"), "Server stdio cần command")
    tham_so = " ".join(s["kho_hoa"].get("args", []))
    dung("servers/kho_hoa.py" in tham_so, "Script nằm ở servers/kho_hoa.py trong repo")
    dung(not re.search(r"[A-Za-z]:[/\\]|(^| )/|/lan/", tham_so),
         f"Đường dẫn {tham_so!r} chỉ có trên một máy")
    dung("${CLAUDE_PROJECT_DIR}" not in tham_so, "Trong .mcp.json biến này cần giá trị mặc định")


@ca("Đồ của cả đội nằm trong repo, đồ của một người thì không",
    doc=f"{BAI}#cấu-hình-trong-claude-code")
def _(d):
    bang(set(servers(d)), {"lich", "kho_hoa"}, "Server nghe nhạc của Lan bắt cả đội phải nối")
    b = nap(d / "noi_api.py")
    bang(b.chon_pham_vi(True, False), "project", "Cả đội clone về là có")
    bang(b.chon_pham_vi(False, True), "user", "Chỉ mình Lan, nhưng ở mọi project")
    bang(b.chon_pham_vi(False, False), "local", "Chỉ mình Lan, chỉ project này")


@ca("Token của khách nằm đúng một chỗ trong request", giu=True,
    doc=f"{BAI}#mcp-connector-gọi-mcp-server-thẳng-từ-messages-api")
def _(d):
    kw = yeu_cau(d)
    bang([(m["type"], m["name"], m["authorization_token"]) for m in kw["mcp_servers"]],
         [("url", "lich", "TOKEN-KHACH")])
    bang(json.dumps(kw).count("TOKEN-KHACH"), 1, "Token trong messages hay URL sẽ lọt vào log")


@ca("Chỉ bật tool đã chọn. Server thêm tool mới thì tool đó vẫn tắt",
    doc=f"{BAI}#mcp-connector-gọi-mcp-server-thẳng-từ-messages-api")
def _(d):
    kw = yeu_cau(d)
    for ten, mong in [("tim_ngay_trong", True), ("xem_goi", True), ("xoa_lich", False),
                      ("tool_moi_them_hom_nay", False)]:
        bang(cau_hinh(kw, ten)[0], mong, f"Tool {ten}")


@ca("Đặt cọc phải dừng lại ở app để khách bấm đồng ý, chứ không chạy thẳng trên server",
    doc=f"{BAI}#mcp-connector-gọi-mcp-server-thẳng-từ-messages-api")
def _(d):
    kw = yeu_cau(d, can_duyet={"dat_coc"})
    bang(cau_hinh(kw, "dat_coc")[0], False,
         "Khi app thấy block mcp_tool_use thì tool đã chạy xong rồi")
    rieng = [t for t in kw["tools"] if t.get("name") == "dat_coc"]
    bang(len(rieng), 1, "Tắt hẳn thì Claude không đề nghị đặt cọc được nữa")
    dung("input_schema" in rieng[0] and "inputSchema" not in rieng[0],
         "MCP và Messages API đặt tên trường schema khác nhau")
    bang(rieng[0]["input_schema"], DS_TOOL[2]["inputSchema"])


@ca("Mở 14 tool: định nghĩa chỉ nạp khi cần. Mở 2 tool: nạp luôn",
    doc=f"{BAI}#quá-nhiều-tool-gộp-đặt-tiền-tố-rồi-mới-tới-tool-search")
def _(d):
    mo = {"tim_ngay_trong", "xem_goi"} | {f"tra_{i}" for i in range(12)}
    kw = yeu_cau(d, duoc_mo=mo)
    tim = [t for t in kw["tools"] if t.get("type", "").startswith("tool_search_tool_")]
    bang(len(tim), 1, "Claude cần một công cụ để tìm tool chưa nạp")
    dung(not tim[0].get("defer_loading"), "Hoãn cả công cụ tìm kiếm thì không còn gì để bắt đầu")
    hoan = [t for t in mo if cau_hinh(kw, t) == (True, True)]
    dung(len(hoan) >= 9, f"Mới hoãn {len(hoan)}/14 tool. Chỉ 3 tới 5 tool hay dùng nên nạp sẵn")
    dung(not cau_hinh(yeu_cau(d), "xem_goi")[1], "Có 2 tool thì tìm kiếm chỉ thêm một bước thừa")


@ca("Chọn cách nối: connector, tự làm client, hay tunnel",
    doc=f"{BAI}#server-nằm-trong-mạng-nội-bộ-thì-nối-thế-nào")
def _(d):
    b = nap(d / "noi_api.py")
    nen = {"transport": "http", "tu_internet": True, "can": {"tools"}, "bat_buoc_connector": False}
    for doi, mong, vi_sao in [
        ({}, "connector", "Server công khai, chỉ cần tool"),
        ({"transport": "stdio", "tu_internet": False}, "client_rieng", "stdio chạy trên máy app"),
        ({"tu_internet": False}, "client_rieng", "Anthropic không tới được địa chỉ nội bộ"),
        ({"tu_internet": False, "bat_buoc_connector": True}, "tunnel", "Kết nối đi từ trong ra"),
        ({"can": {"tools", "resources"}}, "client_rieng", "Connector chỉ hỗ trợ tool"),
    ]:
        bang(b.chon_cach_noi({**nen, **doi}), mong, vi_sao)


@ca("Server chỉ nhận token cấp cho chính nó",
    doc=f"{BAI}#mcp-server-từ-xa-phần-bảo-mật-phải-tự-làm")
def _(d):
    b, toi = nap(d / "noi_api.py"), "https://mcp.lich-cuoi.example"
    tot = {"aud": toi, "exp": 1000, "scope": "lich:doc lich:ghi"}
    for doi, mong, vi_sao in [
        ({}, 200, "Token hợp lệ"),
        ({"aud": ["https://khac.example", toi]}, 200, "aud có thể là danh sách"),
        ({"aud": "https://kho-anh.example"}, 401, "Token của dịch vụ khác"),
        ({"aud": toi + ".ke-xau.example"}, 401, "Tên giống phần đầu chưa phải là tên đúng"),
        ({"exp": 400}, 401, "Hết hạn"),
        ({"scope": "lich:doc"}, 403, "Biết là ai, nhưng chưa đủ quyền"),
    ]:
        bang(b.kiem_tra_token({**tot, **doi}, toi, "lich:ghi", 500), mong, vi_sao)
    bang(b.kiem_tra_token(None, toi, "lich:ghi", 500), 401)


@ca("Gọi tiếp sang kho ảnh bằng token riêng của server, không chuyển token của khách",
    doc=f"{BAI}#mcp-server-từ-xa-phần-bảo-mật-phải-tự-làm")
def _(d):
    h = nap(d / "noi_api.py").header_goi_kho_anh("TOKEN-KHACH", lambda dich_vu: "TOKEN-RIENG")
    dung("TOKEN-KHACH" not in json.dumps(h), "Token này cấp cho server lich, không cấp cho kho ảnh")
    bang(h.get("Authorization"), "Bearer TOKEN-RIENG")
