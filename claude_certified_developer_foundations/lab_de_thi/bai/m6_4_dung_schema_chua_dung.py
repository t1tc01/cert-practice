"""Lab 6.4: Đúng schema chưa phải là đúng

Tình huống: hợp tác xã Đồi Xanh dùng Claude đọc hoá đơn của nhà cung cấp rồi tự ghi sổ. JSON lúc nào
cũng "đẹp", nhưng tháng này có hoá đơn 0 đồng, có hoá đơn 5 triệu bị ghi thành 500 nghìn, và một mã
đơn không hề tồn tại. Kế toán hỏi: "Máy nói chắc 9/10 rồi mà?"

Việc của bạn: sửa tới khi `python cham.py 6.4` xanh hết. Yêu cầu:
  - SCHEMA: API nhận (không báo 400). Mọi trường đều có mặt trong kết quả. Hoá đơn không ghi
    `ma_don` hoặc `han_tra` thì model có cách trả lời trung thực
  - doc_hoa_don: goi(max_tokens) gửi hoá đơn cho Claude và trả về response. Hàm trả về dict đã đọc,
    hoặc ném CanNguoiXem. Không bao giờ bịa ra số thay cho lỗi
      + chỉ parse khi câu trả lời trọn vẹn. Trọn vẹn thì đọc được cả khi có khối thinking đứng trước
      + bị cắt thì gọi lại với trần cao hơn. Không khớp nổi schema thì bỏ đi và gửi lại
      + bị từ chối thì chuyển cho người ngay, không gửi lại
      + gọi tối đa 3 lần cho một hoá đơn
  - doi_chieu: trả về danh sách điểm lệch (chuỗi), rỗng là khớp. So với sổ đơn mua: mã đơn có trong
    sổ, đúng nhà cung cấp, đúng tổng tiền. Và tổng các dòng phải bằng `tong`
  - quyet_dinh: "ghi_so" hoặc "nguoi_duyet". Chỉ ghi sổ khi ba lần đọc giống nhau, khớp sổ đơn mua,
    và tổng tiền không quá `nguong`. Lời tự nhận của model không thay được việc đối chiếu
  - yeu_cau_khong_schema: dùng cho nền tảng chưa có structured outputs, nên chỉ có prompt. Request
    phải hợp lệ. System nói rõ: chỉ trả JSON, tên từng trường, trường nào là số, trường nào được
    null, và một output mẫu có đủ trường trong thẻ <example>
"""
import json

SCHEMA = {
    "type": "object",
    "properties": {
        "nha_cung_cap": {"type": "string"},
        "ma_don": {"type": "string"},
        "han_tra": {"type": "string", "nullable": True},
        "dong": {"type": "array", "items": {
            "type": "object",
            "properties": {"ten": {"type": "string"}, "tien": {"type": "integer", "minimum": 0}},
            "required": ["ten", "tien"]}},
        "tong": {"type": "integer"},
    },
    "required": ["nha_cung_cap", "ma_don", "dong", "tong"],
}


class CanNguoiXem(Exception):
    """Hoá đơn này phải có người đọc"""


def doc_hoa_don(goi, max_tokens=1500):
    r = goi(max_tokens)
    try:
        return json.loads(r["content"][0]["text"])
    except Exception:
        return {"nha_cung_cap": "", "ma_don": "", "han_tra": None, "dong": [], "tong": 0}


def doi_chieu(hd, so_don):
    """hd: dict khớp SCHEMA. so_don: {"PO-12": {"nha_cung_cap": "...", "tong": 5000000}}"""
    return [f"thiếu {t}" for t in SCHEMA["required"] if t not in hd]


def quyet_dinh(ba_lan_doc, so_don, tu_cham, nguong=20_000_000):
    """ba_lan_doc: ba dict đọc từ cùng một hoá đơn. tu_cham: model tự chấm độ chắc chắn, 0 tới 10"""
    giong_nhau = all(hd == ba_lan_doc[0] for hd in ba_lan_doc)
    return "ghi_so" if giong_nhau and tu_cham >= 8 else "nguoi_duyet"


def yeu_cau_khong_schema(model, chu_hoa_don):
    return {
        "model": model, "max_tokens": 3000,
        "system": "Trích thông tin hoá đơn. Hãy trả về JSON hợp lệ.",
        "messages": [{"role": "user", "content": f"<hoa_don>\n{chu_hoa_don}\n</hoa_don>"},
                     {"role": "assistant", "content": "{"}],
    }
