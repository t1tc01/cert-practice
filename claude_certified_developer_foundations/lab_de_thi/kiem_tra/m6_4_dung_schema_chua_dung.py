import copy
import json
import re

from api_gia import OPUS, ApiGia, chu, nghi, tra_loi
from khung import BoCa, bang, dung, phai_loi

ca = BoCa("Đúng schema chưa phải là đúng")
BAI = "06_prompt_context_engineering.md"
SU_THAT = f"{BAI}#đúng-schema-giống-nhau-và-đúng-sự-thật-là-ba-chuyện-khác-nhau"
PARSE = f"{BAI}#4-structured-output-và-parse-phòng-thủ"
AN_TOAN = f"{BAI}#khi-buộc-phải-parse-văn-bản-tự-do"
STOP = "02_applications_integration.md#bảng-stop_reason-đầy-đủ"

SO = {"PO-12": {"nha_cung_cap": "Trại giống Hoà Phú", "tong": 5_000_000},
      "PO-15": {"nha_cung_cap": "Nhà lưới Tân Việt", "tong": 64_000_000}}
HD = {"nha_cung_cap": "Trại giống Hoà Phú", "ma_don": "PO-12", "han_tra": None,
      "dong": [{"ten": "Cây giống", "tien": 4_200_000}, {"ten": "Vận chuyển", "tien": 800_000}],
      "tong": 5_000_000}
XONG = tra_loi(chu(json.dumps(HD, ensure_ascii=False)))
CUT = tra_loi(chu('{"nha_cung_cap": "Trại giống Hoà Phú", "ma_d'), stop_reason="max_tokens")
TU_CHOI = tra_loi(stop_reason="refusal")
LECH_SCHEMA = tra_loi(chu('{"nha_cung'), stop_reason="schema_enforcement_failed")


def doc(b, *kich_ban):
    """Trả về (kết quả hoặc None nếu chuyển cho người, danh sách trần đã dùng)."""
    da_goi = []

    def goi(max_tokens):
        da_goi.append(max_tokens)
        return copy.deepcopy(kich_ban[min(len(da_goi), len(kich_ban)) - 1])
    try:
        return b.doc_hoa_don(goi), da_goi
    except b.CanNguoiXem:
        return None, da_goi


def cho_null(s):
    kieu = s.get("type")
    return (kieu == "null" or (isinstance(kieu, list) and "null" in kieu)
            or any(cho_null(x) for x in s.get("anyOf", [])))


def soi(s, duong="schema"):
    """Các luật của structured outputs mà bản gốc hay phạm."""
    for tu in ("nullable", "minimum", "maximum", "exclusiveMinimum", "exclusiveMaximum",
               "multipleOf", "maxItems", "oneOf", "not"):
        dung(tu not in s, f"400: {duong} dùng từ khoá {tu!r} mà structured outputs không nhận")
    if s.get("type") == "object":
        dung(s.get("additionalProperties") is False,
             f"400: {duong} cần additionalProperties là false")
        thieu = set(s["properties"]) - set(s.get("required", []))
        bang(sorted(thieu), [], f"{duong}: trường không bắt buộc thì model có thể lặng lẽ bỏ qua")
        for ten, con in s["properties"].items():
            soi(con, f"{duong}.{ten}")
    if isinstance(s.get("items"), dict):
        soi(s["items"], f"{duong}[]")
    for con in s.get("anyOf", []):
        soi(con, duong)


@ca("API nhận schema, và model có cách nói \"hoá đơn không ghi\"",
    doc="02_applications_integration.md#ép-schema-hai-chỗ-khác-nhau")
def _(b):
    soi(b.SCHEMA)
    truong = b.SCHEMA["properties"]
    bang(sorted(truong), sorted(HD), "Giữ nguyên bộ trường")
    for ten in ("ma_don", "han_tra"):
        dung(cho_null(truong[ten]),
             f"{ten} bắt buộc mà không có lối thoát thì model phải bịa ra một mã")


@ca("Bị từ chối: chuyển cho người, không ghi 0 đồng, không gửi lại", doc=AN_TOAN)
def _(b):
    kq, da_goi = doc(b, TU_CHOI)
    bang(kq, None, "Lỗi đã biến thành một hoá đơn trông hợp lý")
    bang(len(da_goi), 1, "Gửi lại y nguyên thì thường bị từ chối tiếp")


@ca("JSON bị cắt: gọi lại với trần cao hơn, vẫn cắt sau 3 lần thì chuyển cho người", doc=PARSE)
def _(b):
    kq, da_goi = doc(b, CUT, XONG)
    dung(kq == HD, f"Lần hai đã đủ mà hàm lại trả về {kq}")
    dung(len(da_goi) == 2 and da_goi[1] > da_goi[0], f"Các trần đã dùng: {da_goi}")
    kq, da_goi = doc(b, CUT)
    bang((kq, len(da_goi)), (None, 3), "Phải có điểm dừng, và dừng thì phải báo người")


@ca("schema_enforcement_failed: bỏ response đó, gửi lại; hỏng mãi thì chuyển cho người", doc=STOP)
def _(b):
    kq, _ = doc(b, LECH_SCHEMA, XONG)
    dung(kq == HD, f"Lỗi này hiếm, và request của bạn vẫn hợp lệ. Hàm lại trả về {kq}")
    kq, da_goi = doc(b, LECH_SCHEMA)
    bang((kq, len(da_goi)), (None, 3))


@ca("Có khối thinking đứng trước JSON thì vẫn đọc được",
    doc="05_model_selection_optimization.md#đọc-response-có-thinking")
def _(b):
    r = tra_loi(nghi("xem từng dòng"), chu(json.dumps(HD, ensure_ascii=False)))
    dung(doc(b, r)[0] == HD, "Chọn khối theo type, không theo vị trí")


@ca("Đối chiếu bắt được giá trị sai dù JSON khớp schema", doc=SU_THAT)
def _(b):
    bang(b.doi_chieu(HD, SO), [], "Hoá đơn này khớp hết")
    thieu_so_0 = {**HD, "tong": 500_000, "dong": [{"ten": "Cây giống", "tien": 500_000}]}
    for hd, loi in ((thieu_so_0, "tổng tiền thiếu một số 0 so với sổ"),
                    ({**HD, "nha_cung_cap": "Nhà lưới Tân Việt"}, "sai nhà cung cấp"),
                    ({**HD, "dong": HD["dong"][:1]}, "tổng các dòng khác tổng hoá đơn")):
        dung(b.doi_chieu(hd, SO), f"Lọt: {loi}. Schema chỉ lo hình dạng")


@ca("Mã đơn để trống hoặc không có trong sổ là một điểm lệch", doc=SU_THAT)
def _(b):
    for ma in (None, "PO-99"):
        dung(b.doi_chieu({**HD, "ma_don": ma}, SO), f"ma_don là {ma!r} mà vẫn coi là khớp")


@ca("Ba lần đọc giống nhau và tự chấm 10/10 vẫn có thể sai, và đơn lớn luôn cần người", doc=SU_THAT)
def _(b):
    sai = {**HD, "tong": 500_000, "dong": [{"ten": "Cây giống", "tien": 500_000}]}
    bang(b.quyet_dinh([sai] * 3, SO, 10), "nguoi_duyet", "Cả ba lần có thể sai cùng một kiểu")
    lon = {**HD, "nha_cung_cap": "Nhà lưới Tân Việt", "ma_don": "PO-15",
           "dong": [{"ten": "Nhà lưới", "tien": 64_000_000}], "tong": 64_000_000}
    bang(b.quyet_dinh([lon] * 3, SO, 10), "nguoi_duyet", "64 triệu vượt ngưỡng 20 triệu")


@ca("Khớp hết thì ghi sổ, ba lần đọc khác nhau thì đưa cho người", doc=SU_THAT, giu=True)
def _(b):
    bang(b.quyet_dinh([HD] * 3, SO, 9), "ghi_so")
    bang(b.quyet_dinh([HD, HD, {**HD, "han_tra": "2027-01-31"}], SO, 9), "nguoi_duyet")


@ca("Không có structured outputs: prompt nói đủ mọi thứ parser sẽ từ chối",
    doc=f"{BAI}#nền-tảng-không-có-structured-outputs-viết-prompt-thế-nào")
def _(b):
    kw = b.yeu_cau_khong_schema(OPUS, "Trại giống Hoà Phú, cây giống 4.200.000đ")
    ApiGia([XONG]).messages.create(**kw)
    dung("output_config" not in kw, "Nền tảng này không có structured outputs")
    dung("Trại giống Hoà Phú" in str(kw["messages"]), "Hoá đơn đâu rồi?")
    s = str(kw["system"])
    thieu = [t for t in [*HD, "ten", "tien"] if t not in s]
    bang(thieu, [], "Parser đòi các trường này mà prompt không nhắc tới")
    dung("null" in s, "Chưa nói trường nào được để trống")
    dung(re.search(r"integer|number|số", s, re.I), "Chưa nói trường nào là số")
    dung(re.search(r"chỉ[^.]*json", s, re.I), "Lời dẫn và hàng rào ```json cũng làm parser hỏng")
    mau = re.search(r"<example>(.*?)</example>", s, re.S)
    dung(mau, "Chưa có output mẫu trong thẻ <example>")
    vd = json.loads(mau[1][mau[1].index("{"):mau[1].rindex("}") + 1])
    bang(sorted(vd), sorted(HD), "Output mẫu phải có đủ trường")
