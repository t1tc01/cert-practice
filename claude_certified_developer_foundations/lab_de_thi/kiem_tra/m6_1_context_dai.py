import copy

from api_gia import OPUS, ApiGia, chu, goi_tool, nghi, tra_loi
from khung import BoCa, bang, dung

ca = BoCa("Giữ một phiên dài khoẻ mạnh")
BAI = "06_prompt_context_engineering.md"
TIM = f"{BAI}#tìm-đúng-thứ-gây-lỗi-trước-khi-dọn"
XOA = f"{BAI}#xoá-output-tool-cũ-bằng-api"
DAI = f"{BAI}#2-quản-lý-context-cho-phiên-dài"
LUAT = "Mọi số đo phải kèm mã hồ sơ. Không có mã thì không nêu số."
TOOLS = [{"name": "doc_ho_so", "description": "Đọc hồ sơ cầu", "input_schema": {"type": "object"}}]


def ho_so(i):
    return f"Hồ sơ cầu số {i}. Độ võng {i} mm. " * 50


def phien(so_tool):
    """Lượt 1 gọi hai tool một lúc, các lượt sau mỗi lượt một tool."""
    ms = [{"role": "user", "content": "Cầu nào võng quá mức?"}]
    nhom = [[1, 2]] + [[i] for i in range(3, so_tool + 1)] if so_tool > 1 else [[1]]
    for ds in nhom:
        ms.append({"role": "assistant", "content": [
            goi_tool(f"t{i}", "doc_ho_so", {"cau": i}) for i in ds]})
        ms.append({"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": f"t{i}", "content": ho_so(i)} for i in ds]})
    return ms


def ket_qua(messages):
    return {k["tool_use_id"]: str(k["content"]) for m in messages if isinstance(m["content"], list)
            for k in m["content"] if k["type"] == "tool_result"}


def gui(messages):
    api = ApiGia([tra_loi(chu("ok"))])
    api.messages.create(model=OPUS, max_tokens=2000, tools=TOOLS, messages=messages)


def soat_kho(kho, so, goi_y):
    """Kho phải có đủ hồ sơ 1..so, còn nguyên văn."""
    bang(sorted(kho), [f"t{i}" for i in range(1, so + 1)], goi_y)
    for i in range(1, so + 1):
        dung(kho[f"t{i}"] == ho_so(i),
             f"Bản cất của t{i} chỉ còn {str(kho[f't{i}'])[:60]!r}. {goi_y}")


@ca("Tìm thứ chiếm nhiều chữ nhất, không phải thứ có nhiều khối nhất", doc=TIM)
def _(b):
    ngan = [{"role": "user", "content": [chu("Tiếp đi")]},
            {"role": "assistant", "content": [chu("Vâng")]}]
    bang(b.thu_chiem_nhieu_nhat(phien(3) + ngan * 8), "tool_result",
         "16 khối chữ ngắn vẫn nhỏ hơn 3 hồ sơ dài")
    nghi_dai = [{"role": "assistant", "content": [nghi("cân nhắc " * 900)]}]
    bang(b.thu_chiem_nhieu_nhat(ngan * 5 + nghi_dai), "thinking",
         "Một khối thinking dài cũng có thể là thứ lớn nhất")


@ca("Dọn xong request vẫn hợp lệ, câu hỏi đầu vẫn còn", doc=DAI)
def _(b):
    goc = phien(6)
    truoc = copy.deepcopy(goc)
    moi = b.don_tool_cu(goc, lambda ma, nd: None, giu=2)
    gui(moi)
    dung("Cầu nào võng quá mức?" in str(moi), "Agent mất luôn câu hỏi thì dọn để làm gì")
    dung(goc == truoc, "Danh sách gốc đã bị sửa tại chỗ")


@ca("Kết quả cũ bị thay bằng dòng ngắn có mã, hai kết quả mới nhất còn nguyên", doc=XOA)
def _(b):
    kq = ket_qua(b.don_tool_cu(phien(6), lambda ma, nd: None, giu=2))
    bang(sorted(kq), [f"t{i}" for i in range(1, 7)], "Mỗi tool_use vẫn cần tool_result của nó")
    for i in (1, 2, 3, 4):
        dung(len(kq[f"t{i}"]) < 200, f"t{i} đã đọc xong từ lâu mà vẫn chiếm chỗ")
        dung(f"t{i}" in kq[f"t{i}"], "Agent phải biết dùng mã nào để đọc lại")
    dung((kq["t5"], kq["t6"]) == (ho_so(5), ho_so(6)), "Agent còn đang dùng hai kết quả mới nhất")


@ca("Bản đầy đủ được cất ra ngoài, chưa cất được thì chưa xoá", doc=XOA)
def _(b):
    kho = {}
    b.don_tool_cu(phien(5), kho.__setitem__, giu=2)
    soat_kho(kho, 3, "Xoá mà không cất thì mất luôn số liệu và nguồn")

    def dia_day(ma, nd):
        raise OSError("đĩa đầy")
    goc = phien(5)
    try:
        con = b.don_tool_cu(goc, dia_day, giu=2)
    except OSError:
        con = goc
    dung(ket_qua(con) == ket_qua(phien(5)), "Đĩa đầy, chưa cất được gì, mà nội dung đã biến mất")


@ca("Dọn lại ở lượt sau không ghi đè bản đã cất", doc=XOA)
def _(b):
    kho, ms = {}, phien(4)
    ms = b.don_tool_cu(ms, kho.__setitem__, giu=2)
    ms = ms + phien(7)[-6:]         # phiên chạy tiếp, thêm t5, t6 và t7
    ms = b.don_tool_cu(ms, kho.__setitem__, giu=2)
    gui(ms)
    soat_kho(kho, 5, "Lần dọn sau không được đè lên hồ sơ thật")


@ca("Phiên còn ngắn thì để nguyên", doc=DAI, giu=True)
def _(b):
    dung(b.don_tool_cu(phien(1), lambda ma, nd: None, giu=2) == phien(1), "Mới có một kết quả")


def req(b):
    return b.tao_request(OPUS, LUAT,
                         [{"role": "user", "content": "Tóm tắt phiên trước. Làm tiếp."}],
                         TOOLS, ["ghi_ket_luan"])


def sua(kw, loai):
    ds = [e for e in kw["context_management"]["edits"] if e["type"] == loai]
    bang(len(ds), 1, f"Cần đúng một mục {loai}")
    return ds[0]


def luong(e, truong, loai):
    x = e.get(truong)
    dung(isinstance(x, dict) and x.get("type") in loai
         and type(x.get("value")) is int and x["value"] > 0,
         f"{e['type']}.{truong} cần dict có type là {' hoặc '.join(loai)} và value lớn hơn 0, "
         f"đang là {x!r}")
    return x["value"]


@ca("Luật nằm ở chỗ không bị tóm tắt", doc=TIM)
def _(b):
    kw = req(b)
    ApiGia([tra_loi(chu("ok"))]).messages.create(**kw)
    dung(LUAT in str(kw.get("system")),
         "Compaction chỉ viết lại messages. Chỗ nào thì nó không đụng tới?")
    dung(LUAT not in str(kw["messages"]),
         "Để thêm một bản trong chat thì bản đó sẽ bị tóm tắt lệch đi")


@ca("Dọn kết quả tool: đúng cú pháp, xoá đủ nhiều, chừa tool quan trọng", doc=XOA)
def _(b):
    e = sua(req(b), "clear_tool_uses_20250919")
    if "trigger" in e:
        luong(e, "trigger", ("input_tokens", "tool_uses"))
    if "keep" in e:
        luong(e, "keep", ("tool_uses",))
    dung(luong(e, "clear_at_least", ("input_tokens",)) >= 10_000,
         "Mỗi lần xoá là mất cache từ chỗ đó. Xoá lắt nhắt thì tốn hơn được")
    bang(list(e.get("exclude_tools") or []), ["ghi_ket_luan"],
         "Kết luận đã ghi mà bị dọn thì agent làm lại")


@ca("Dọn thinking cũ: đúng thứ tự trong edits, và giữ vài lượt gần nhất", doc=XOA)
def _(b):
    kw = req(b)
    luong(sua(kw, "clear_thinking_20251015"), "keep", ("thinking_turns",))
    bang(kw["context_management"]["edits"][0]["type"], "clear_thinking_20251015",
         "Dùng cả hai kiểu dọn thì API bắt một kiểu phải đứng đầu danh sách")


@ca("Tính năng còn beta thì phải bật bằng beta header", doc=XOA)
def _(b):
    dung("context-management-2025-06-27" in (req(b).get("betas") or []),
         "API chưa được bảo là bạn muốn dùng tính năng beta này")
