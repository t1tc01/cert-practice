import copy

from api_gia import OPUS, Khoi, LoiApi, goi_tool, kiem_tra_request, tra_loi
from khung import BoCa, bang, dung

ca = BoCa("Nhiều tool và chọn cơ chế")
BAI = "08_tools_mcp.md"


def tool(ten, bat_buoc=(), **them):
    return {"name": ten, "description": f"Tool {ten}.", **them,
            "input_schema": {"type": "object", "required": list(bat_buoc),
                             "properties": {p: {"type": "string"} for p in bat_buoc}}}


PHIEU = {"mo": tool("mo_phieu", ["ma_tram", "mo_ta_loi"]),
         "giao": tool("giao_phieu", ["ma_tram", "ma_phieu", "tho"]),
         "dong": tool("dong_phieu", ["ma_tram", "ma_phieu"])}
NHIEU = [tool(f"tram_{i}") for i in range(38)] + [tool("tim_tram"), tool("xoa_tram")]


def soat(tools):
    """Các luật API kiểm trên mảng tools."""
    kiem_tra_request({"model": OPUS, "max_tokens": 100, "tools": tools,
                      "messages": [{"role": "user", "content": "x"}]})
    if tools and all(t.get("defer_loading") for t in tools):
        raise LoiApi(400, "invalid_request_error", "mọi tool đều defer_loading, không được")
    for t in tools:
        if t.get("defer_loading") and t.get("cache_control"):
            raise LoiApi(400, "invalid_request_error",
                         f"{t['name']}: defer_loading kèm cache_control")
        if t.get("strict") and any("code_execution" in c for c in t.get("allowed_callers", [])):
            raise LoiApi(400, "invalid_request_error", f"{t['name']}: strict kèm gọi bằng code")
    return {t["name"]: t for t in tools}


@ca("Gộp ba tool phiếu sửa chữa thành một, chọn việc bằng enum",
    doc=f"{BAI}#quá-nhiều-tool-gộp-đặt-tiền-tố-rồi-mới-tới-tool-search")
def _(b):
    t = b.gop(PHIEU, "phieu_sua_chua", "Mở, giao hoặc đóng phiếu sửa chữa.")
    s = t["input_schema"]
    bang(t["name"], "phieu_sua_chua")
    bang(set(s["properties"]), {"hanh_dong", "ma_tram", "mo_ta_loi", "ma_phieu", "tho"})
    bang(set(s["properties"]["hanh_dong"].get("enum", [])), {"mo", "giao", "dong"},
         "Để chữ tự do thì Claude có thể điền 'tạo mới' hay 'create'")
    bang(set(s["required"]), {"hanh_dong", "ma_tram"},
         "Mở phiếu mới thì làm gì đã có ma_phieu. Bắt buộc là ép Claude bịa")


@ca("Tool đã gộp: code báo được việc đang chọn còn thiếu tham số nào",
    doc=f"{BAI}#lỗi-có-thể-hành-động")
def _(b):
    goi = {"hanh_dong": "giao", "ma_tram": "T-9"}
    bang(set(b.thieu_gi(PHIEU, goi)), {"ma_phieu", "tho"},
         "Schema chỉ bắt buộc phần chung, phần riêng của từng việc phải có người kiểm")
    bang(b.thieu_gi(PHIEU, {**goi, "ma_phieu": "P-1", "tho": "An"}), [])
    bang(b.thieu_gi(PHIEU, {"ma_tram": "T-9"}), ["hanh_dong"])


@ca("40 tool: nạp sẵn công cụ tìm và tool hay dùng, còn lại để Claude tự tìm",
    doc=f"{BAI}#quá-nhiều-tool-gộp-đặt-tiền-tố-rồi-mới-tới-tool-search")
def _(b):
    ds = copy.deepcopy(NHIEU)
    ds[5]["cache_control"] = {"type": "ephemeral"}
    ra = soat(b.chon_nap(ds, {"tim_tram", "tram_0"}, set()))
    tim = {n for n, t in ra.items() if t.get("type", "").startswith("tool_search_tool_")}
    bang(len(tim), 1, "Có tool chưa nạp thì Claude cần công cụ để tìm ra chúng")
    bang({n for n, t in ra.items() if not t.get("defer_loading")}, tim | {"tim_tram", "tram_0"},
         "Tool câu nào cũng dùng mà phải đi tìm thì thêm một bước mỗi lượt")
    bang(len(ra), 41, "Vẫn phải gửi đủ mọi định nghĩa trong request")


@ca("Tool bị cấm thì bỏ hẳn khỏi request",
    doc=f"{BAI}#quá-nhiều-tool-gộp-đặt-tiền-tố-rồi-mới-tới-tool-search")
def _(b):
    ra = [t["name"] for t in b.chon_nap(NHIEU, {"tim_tram"}, {"xoa_tram"})]
    dung("xoa_tram" not in ra, "defer_loading chỉ hoãn nạp, Claude vẫn tìm thấy và gọi được")


@ca("Chỉ có 4 tool: nạp hết, không cần tìm kiếm",
    doc=f"{BAI}#quá-nhiều-tool-gộp-đặt-tiền-tố-rồi-mới-tới-tool-search")
def _(b):
    ra = soat(b.chon_nap(NHIEU[:4], {"tram_0"}, set()))
    bang(set(ra), {"tram_0", "tram_1", "tram_2", "tram_3"})
    dung(not any(t.get("defer_loading") for t in ra.values()), "Ít tool thì tìm kiếm chỉ thêm bước")


@ca("Doanh thu 300 trạm: Claude gọi tool trong vòng lặp bằng code. Tool cần người duyệt thì không",
    doc=f"{BAI}#để-claude-gọi-tool-bằng-code")
def _(b):
    goc = [tool("doanh_thu_tram", ["ma_tram"], strict=True),
           tool("hoan_tien", ["ma_phieu"], strict=True)]
    truoc = copy.deepcopy(goc)
    ra = soat(b.goi_bang_code(goc, {"doanh_thu_tram"}))
    ma = [t["type"] for t in ra.values() if t.get("type", "").startswith("code_execution_")]
    bang(len(ma), 1, "Cần công cụ chạy code")
    dung(ma[0] >= "code_execution_20260120", "Phiên bản này chưa cho code gọi tool")
    goi = ra["doanh_thu_tram"].get("allowed_callers", ["direct"])
    dung(any(c.startswith("code_execution_") for c in goi),
         "Chưa cho phép gọi từ code, nên 300 kết quả vẫn lần lượt vào context")
    bang(ra["hoan_tien"], truoc[1], "Tool này giữ nguyên, để app chặn lại hỏi người ở từng lần gọi")
    bang(goc, truoc, "Hàm đang sửa thẳng vào danh sách của người gọi")


@ca("Đoạn code đang chờ: gửi lại đúng container, và message user chỉ có tool_result",
    doc=f"{BAI}#để-claude-gọi-tool-bằng-code")
def _(b):
    tools = [{"type": "code_execution_20260120", "name": "code_execution"},
             tool("doanh_thu_tram", ["ma_tram"], allowed_callers=["code_execution_20260120"])]
    yc = {"model": OPUS, "max_tokens": 2000, "tools": tools,
          "messages": [{"role": "user", "content": "Trạm nào lỗ?"}]}
    nguon = {"type": "code_execution_20260120", "tool_id": "srv_1"}
    r = tra_loi(Khoi(type="server_tool_use", id="srv_1", name="code_execution",
                     input={"code": "..."}),
                Khoi(goi_tool("t1", "doanh_thu_tram", {"ma_tram": "T-1"}), caller=nguon),
                Khoi(goi_tool("t2", "doanh_thu_tram", {"ma_tram": "T-2"}), caller=nguon))
    r["container"] = Khoi(id="cont_7", expires_at="2027-01-15T10:00:00Z")
    sau = b.tiep_tuc(yc, r, {"t1": '{"thu": 5}', "t2": '{"thu": 9}'})
    kiem_tra_request(sau)
    cuoi = sau["messages"][-1]["content"]
    bang([k["type"] for k in cuoi], ["tool_result", "tool_result"],
         "Đoạn code đang chờ kết quả, không chờ lời nhắn")
    hop = sau.get("container")
    bang(hop.get("id") if isinstance(hop, dict) else hop, "cont_7",
         "Biến và vòng lặp đang dở nằm trong container cũ")
    bang(sau["messages"][-2]["content"], r["content"])
    bang(sau["tools"], tools)


@ca("Đọc yêu cầu, chọn cơ chế", doc=f"{BAI}#đọc-yêu-cầu-chọn-cơ-chế")
def _(b):
    for kich_hoat, la, so_app, mong, vi_sao in [
        ("claude", "he_thong", 1, "tool", "Xem trạng thái trạm, chỉ một app dùng"),
        ("claude", "he_thong", 5, "mcp", "Năm app cùng tra một hệ thống trạm"),
        ("claude", "cach_lam", 1, "skill", "Quy trình chẩn đoán 14 bước, thỉnh thoảng mới dùng"),
        ("nguoi_dung", "cach_lam", 3, "prompt", "Trực ca tự chọn 'bàn giao ca' trong menu"),
        ("ung_dung", "he_thong", 3, "resource", "App gắn sẵn sơ đồ trạm đang mở"),
        ("luon_luon", "cach_lam", 1, "hook", "Lần sửa cấu hình nào cũng phải chạy kiểm tra"),
    ]:
        bang(b.chon_co_che({"kich_hoat": kich_hoat, "la": la, "so_app": so_app}), mong, vi_sao)
