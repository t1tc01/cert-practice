import json
import re

from khung import BoCa, bang, dung

ca = BoCa("Thiết kế tool")
BAI = "08_tools_mcp.md"
PHIEN = {"nhan_vien": "NV-3"}
DON = {"ma_thiet_bi": "TB-002", "ma_khach": "KH-01", "so_ngay": 3, "ngay_bat_dau": "2027-01-15"}
KIEU = {"string": str, "integer": int, "number": (int, float), "boolean": bool, "object": dict,
        "array": list}


def loi_schema(gia_tri, schema):
    """Bộ soát JSON Schema rút gọn. Trả về danh sách lỗi."""
    kieu = schema.get("type")
    if kieu and (not isinstance(gia_tri, KIEU[kieu])
                 or isinstance(gia_tri, bool) and kieu != "boolean"):
        return [f"{gia_tri!r} không phải {kieu}"]
    loi = []
    if "enum" in schema and gia_tri not in schema["enum"]:
        loi.append(f"{gia_tri!r} không nằm trong enum")
    if isinstance(gia_tri, dict):
        thuoc_tinh = schema.get("properties", {})
        loi += [f"thiếu {t}" for t in schema.get("required", []) if t not in gia_tri]
        for t, v in gia_tri.items():
            if t in thuoc_tinh:
                loi += [f"{t}: {e}" for e in loi_schema(v, thuoc_tinh[t])]
            elif schema.get("additionalProperties") is False:
                loi.append(f"thừa {t}")
    return loi


class KhoGia:
    def __init__(self, so_thiet_bi=23, sap=False):
        self.sap, self.don = sap, []
        self.thiet_bi = [{"ma": f"TB-{i:03}", "ten": f"Sony bản {i}", "loai": "camera",
                          "gia_ngay": 100_000 + i * 50_000, "mo_ta": f"Mô tả dài số {i}. " * 20,
                          "gia_nhap": 777_000 + i, "ncc_id": "8f3a-11c9"}
                         for i in range(so_thiet_bi)]

    def _noi(self):
        if self.sap:
            raise ConnectionError("/srv/app/db.py: postgres://admin:matkhau@10.0.0.5 từ chối")

    def tim_thiet_bi(self, tu_khoa, loai=None):
        self._noi()
        return [t for t in self.thiet_bi
                if tu_khoa.lower() in t["ten"].lower() and loai in (None, t["loai"])]

    def tim_khach(self, ten):
        self._noi()
        return [{"ma": "KH-01", "ten": "Nguyễn An", "so_giay_to": "079200001234"}]

    def lay_thiet_bi(self, ma):
        self._noi()
        return next((t for t in self.thiet_bi if t["ma"] == ma), None)

    def tao_don(self, *a):
        self._noi()
        self.don.append(a)
        return "D-0001"


def tool(b, he_thong):
    bang(len(b.TOOLS), 3, "Giữ đúng ba tool, theo thứ tự kho, khach, don")
    return b.TOOLS[("kho", "khach", "don").index(he_thong)]


def goi(b, he_thong, tham_so, kho=None):
    return b.chay_tool(tool(b, he_thong)["name"], tham_so, kho or KhoGia(), PHIEN)


@ca("Tên tool cho biết nó thuộc hệ thống nào, và API chấp nhận tên đó",
    doc=f"{BAI}#quá-nhiều-tool-gộp-đặt-tiền-tố-rồi-mới-tới-tool-search")
def _(b):
    for he_thong in ("kho", "khach", "don"):
        ten = tool(b, he_thong)["name"]
        dung(ten.startswith(he_thong + "_"), f"Đọc tên {ten!r} chưa biết nó thuộc hệ thống nào")
        dung(re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", ten), f"Messages API không nhận tên {ten!r}")


@ca("Mô tả nói rõ khi nào dùng, khi nào không, và lúc đó dùng tool nào",
    doc=f"{BAI}#đừng-cắt-mô-tả-để-tiết-kiệm-token")
def _(b):
    ten = [t["name"] for t in b.TOOLS]
    for t in b.TOOLS:
        mo_ta = t["description"]
        dung(len(re.findall(r"[.!?:](\s|$)", mo_ta)) >= 3, f"{t['name']}: mô tả còn quá ngắn")
        dung(re.search(r"không|đừng", mo_ta, re.I), f"{t['name']}: chưa nói khi nào KHÔNG dùng")
        dung(any(k in mo_ta for k in ten if k != t["name"]),
             f"{t['name']}: chưa chỉ ra tool nên dùng thay")


@ca("Schema chặn được giá trị sai: enum, số nguyên, trường bắt buộc, không nhận trường lạ",
    doc=f"{BAI}#2-thiết-kế-tool")
def _(b):
    bat_buoc = {"kho": {"tu_khoa"}, "khach": {"ten"},
                "don": {"ma_thiet_bi", "ma_khach", "so_ngay", "ngay_bat_dau"}}
    for he_thong, can in bat_buoc.items():
        s = tool(b, he_thong)["input_schema"]
        bang(set(s.get("required", [])), can, f"required của tool {he_thong}")
        bang(s.get("additionalProperties"), False, f"tool {he_thong}")
        for t, p in s["properties"].items():
            dung(p.get("description"), f"Tham số {t} chưa có mô tả, Claude phải đoán định dạng")
    s = tool(b, "kho")["input_schema"]
    bang(loi_schema({"tu_khoa": "Sony", "loai": "camera"}, s), [])
    dung(loi_schema({"tu_khoa": "Sony", "loai": "máy quay"}, s), "loai vẫn nhận chữ tự do")
    s = tool(b, "don")["input_schema"]
    dung(loi_schema({**DON, "so_ngay": "3 ngày"}, s), "so_ngay vẫn nhận chữ")


@ca("Claude không phải điền tổng tiền và nhân viên: code tự lấy đúng từ kho và phiên",
    doc=f"{BAI}#tham-số-chọn-kiểu-đúng-và-đừng-hỏi-thứ-code-đã-biết")
def _(b):
    bang(set(tool(b, "don")["input_schema"]["properties"]),
         {"ma_thiet_bi", "ma_khach", "so_ngay", "ngay_bat_dau", "ghi_chu"},
         "Claude không điền thì không điền sai được")
    kho = KhoGia()
    kq = goi(b, "don", DON, kho)
    dung(not kq.get("is_error"), kq["content"])
    dung("D-0001" in kq["content"], "Trả mã đơn để Claude báo cho khách")
    bang(kho.don[0][4:6], (600_000, "NV-3"), "3 ngày × 200.000, do NV-3 tạo")


@ca("input_examples hợp lệ theo schema, có ví dụ không dùng trường tuỳ chọn",
    doc=f"{BAI}#thêm-ví-dụ-tham-số-bằng-input_examples")
def _(b):
    t = tool(b, "don")
    vi_du = t.get("input_examples") or []
    dung(vi_du, "Chưa có ví dụ nào")
    for v in vi_du:
        bang(loi_schema(v, t["input_schema"]), [], "Ví dụ sai schema thường bị API trả 400")
        bang([k for k in DON if k not in v], [], "Ví dụ thiếu trường bắt buộc là dạy Claude bỏ sót")
    dung(any("ghi_chu" not in v for v in vi_du), "Cho Claude thấy ghi_chu có thể bỏ trống")


@ca("Kết quả tìm kiếm: có mã để làm bước sau, chia trang, nói rõ còn bao nhiêu, không lộ nội bộ",
    doc=f"{BAI}#định-hình-kết-quả")
def _(b):
    kq = [json.loads(goi(b, "kho", {"tu_khoa": "sony", "trang": i})["content"]) for i in (1, 2, 3)]
    bang([len(k["ket_qua"]) for k in kq], [10, 10, 3])
    bang([k["trang_sau"] for k in kq], [2, 3, None])
    bang(kq[0]["tong"], 23, "Không có tổng thì Claude tưởng 10 mục là hết")
    bang(len({m["ma"] for k in kq for m in k["ket_qua"]}), 23, "Các trang không được trùng nhau")
    het = json.dumps(kq) + goi(b, "khach", {"ten": "An"})["content"]
    for lo in ("gia_nhap", "ncc_id", "8f3a", "so_giay_to", "0792"):
        dung(lo not in het, f"Kết quả còn chứa trường nội bộ: {lo}")
    dung("KH-01" in het, "Thiếu mã khách thì Claude sẽ tự bịa mã cho bước tạo đơn")


@ca("Hai mức chi tiết: concise ngắn gọn, detailed mới có mo_ta",
    doc=f"{BAI}#tên-dễ-hiểu-và-hai-mức-chi-tiết")
def _(b):
    bang(set(tool(b, "kho")["input_schema"]["properties"].get("muc", {}).get("enum", [])),
         {"concise", "detailed"})
    ngan, dai = (goi(b, "kho", {"tu_khoa": "sony", **t})["content"]
                 for t in ({}, {"muc": "detailed"}))
    dung("Mô tả dài" not in ngan, "Câu hỏi đơn giản mà phải trả tiền cho cả phần mô tả")
    dung("Mô tả dài" in dai and "TB-000" in dai, "detailed cần mo_ta, và vẫn phải có mã")


@ca("Mã thiết bị không tồn tại: báo lỗi, nêu mã sai và chỉ tool để tìm mã đúng",
    doc=f"{BAI}#lỗi-có-thể-hành-động")
def _(b):
    kho = KhoGia()
    kq = goi(b, "don", {**DON, "ma_thiet_bi": "TB-999"}, kho)
    bang(kq.get("is_error"), True, "Không có cờ này thì Claude tưởng đã tạo xong")
    dung("TB-999" in kq["content"] and tool(b, "kho")["name"] in kq["content"],
         f"Claude đọc câu này chưa biết phải làm gì tiếp: {kq['content']!r}")
    bang(kho.don, [])


@ca("Số ngày ngoài khoảng 1 tới 30: code chặn lại và nói rõ giới hạn, không tạo đơn",
    doc=f"{BAI}#tham-số-chọn-kiểu-đúng-và-đừng-hỏi-thứ-code-đã-biết")
def _(b):
    for sai in (0, 400):
        kho = KhoGia()
        kq = goi(b, "don", {**DON, "so_ngay": sai}, kho)
        bang(kq.get("is_error"), True, f"so_ngay={sai} đúng kiểu nhưng không hợp lý")
        dung("30" in kq["content"], "Nói rõ giới hạn để Claude sửa được")
        bang(kho.don, [], "Đơn sai đã được tạo mất rồi")


@ca("Database sập khác với không tìm thấy: một cái là lỗi, một cái là kết quả rỗng",
    doc=f"{BAI}#lỗi-có-thể-hành-động")
def _(b):
    for he_thong, tham_so in (("kho", {"tu_khoa": "sony"}), ("don", DON)):
        kq = goi(b, he_thong, tham_so, KhoGia(sap=True))
        bang(kq.get("is_error"), True, "Database sập mà báo như bình thường")
        for lo in ("Traceback", "/srv", "postgres", "matkhau", ".py"):
            dung(lo not in kq["content"], f"Lộ chi tiết nội bộ cho Claude: {lo}")
    kq = goi(b, "kho", {"tu_khoa": "máy bay"})
    dung(not kq.get("is_error"), "Tìm được, chỉ là không có mục nào khớp")
    bang(json.loads(kq["content"])["tong"], 0)
