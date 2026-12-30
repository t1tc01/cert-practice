"""Lời giải lab 6.4: Đúng schema chưa phải là đúng"""
import json
from xml.sax.saxutils import escape

SCHEMA = {
    "type": "object",
    "properties": {
        "nha_cung_cap": {"type": "string"},
        # bắt buộc có mặt, nhưng được phép nói "không có"
        "ma_don": {"type": ["string", "null"]},
        "han_tra": {"type": ["string", "null"]},
        "dong": {"type": "array", "items": {
            "type": "object",
            "properties": {"ten": {"type": "string"}, "tien": {"type": "integer"}},
            "required": ["ten", "tien"], "additionalProperties": False}},
        "tong": {"type": "integer"},
    },
    "required": ["nha_cung_cap", "ma_don", "han_tra", "dong", "tong"],
    "additionalProperties": False,
}


class CanNguoiXem(Exception):
    """Hoá đơn này phải có người đọc"""


def doc_hoa_don(goi, max_tokens=1500):
    for _ in range(3):
        r = goi(max_tokens)
        ly_do = r["stop_reason"]
        if ly_do == "end_turn":
            chu = [k["text"] for k in r["content"] if k["type"] == "text"]
            try:
                return json.loads(chu[-1])
            except (IndexError, ValueError) as e:
                raise CanNguoiXem(f"không đọc được kết quả: {e}")
        if ly_do == "max_tokens":
            max_tokens *= 2
        elif ly_do != "schema_enforcement_failed":      # refusal và mọi giá trị lạ
            break
    raise CanNguoiXem(f"dừng vì {ly_do}")


def doi_chieu(hd, so_don):
    lech = []
    don = so_don.get(hd["ma_don"])
    if don is None:
        lech.append(f"mã đơn {hd['ma_don']!r} không có trong sổ")
    else:
        for truong in ("nha_cung_cap", "tong"):
            if hd[truong] != don[truong]:
                lech.append(f"{truong}: hoá đơn {hd[truong]!r}, sổ {don[truong]!r}")
    if sum(d["tien"] for d in hd["dong"]) != hd["tong"]:
        lech.append("tổng các dòng khác tổng hoá đơn")
    return lech


def quyet_dinh(ba_lan_doc, so_don, tu_cham, nguong=20_000_000):
    hd = ba_lan_doc[0]
    # khác nhau là đáng ngờ, giống nhau chưa chứng minh gì
    if any(x != hd for x in ba_lan_doc):
        return "nguoi_duyet"
    if doi_chieu(hd, so_don) or hd["tong"] > nguong:    # luật tiền bạc nằm trong code
        return "nguoi_duyet"
    return "ghi_so"


def yeu_cau_khong_schema(model, chu_hoa_don):
    mau = {"nha_cung_cap": "Trại Ví Dụ", "ma_don": None, "han_tra": "2027-01-31",
           "dong": [{"ten": "Phân bón", "tien": 100000}], "tong": 100000}
    return {
        "model": model, "max_tokens": 3000,
        "system": "Trích thông tin hoá đơn. Chỉ trả về một object JSON khớp schema dưới đây, "
                  "không có lời dẫn, không có hàng rào markdown. Hoá đơn không ghi ma_don hoặc "
                  "han_tra thì để null.\n"
                  f"<schema>{json.dumps(SCHEMA, ensure_ascii=False)}</schema>\n"
                  f"<example>{json.dumps(mau, ensure_ascii=False)}</example>",
        "messages": [{"role": "user", "content": f"<hoa_don>\n{escape(chu_hoa_don)}\n</hoa_don>"}],
    }
