"""Lời giải lab 8.1: Thiết kế tool"""
import json
from datetime import date


def _schema(bat_buoc, **thuoc_tinh):
    return {"type": "object", "properties": thuoc_tinh, "required": bat_buoc,
            "additionalProperties": False}


_TRANG = {"type": "integer", "description": "Trang cần xem, bắt đầu từ 1. Lấy từ trang_sau"}

TOOLS = [
    {"name": "kho_tim_thiet_bi",
     "description": "Tìm thiết bị cho thuê theo từ khoá, trả về mã, tên và giá thuê một ngày. "
                    "Dùng khi khách hỏi có đồ gì, giá bao nhiêu, hoặc khi cần mã để tạo đơn. "
                    "KHÔNG dùng để tìm người thuê: dùng khach_tim. "
                    "Mỗi trang 10 mục, còn nữa thì có trang_sau.",
     "input_schema": _schema(
         ["tu_khoa"],
         tu_khoa={"type": "string", "description": "Tên hoặc hãng, ví dụ 'Sony A7'"},
         loai={"type": "string", "enum": ["camera", "lens", "den", "am_thanh"],
               "description": "Chỉ tìm trong một nhóm thiết bị"},
         trang=_TRANG,
         muc={"type": "string", "enum": ["concise", "detailed"],
              "description": "concise (mặc định): đủ để chọn và tạo đơn. detailed: thêm mo_ta"})},
    {"name": "khach_tim",
     "description": "Tìm hồ sơ khách thuê theo tên, trả về mã khách và tên. "
                    "Dùng khi cần mã khách để tạo đơn. "
                    "KHÔNG dùng để tìm máy móc: dùng kho_tim_thiet_bi. Không trả số giấy tờ.",
     "input_schema": _schema(
         ["ten"], ten={"type": "string", "description": "Tên khách, ví dụ 'Nguyễn An'"},
         trang=_TRANG)},
    {"name": "don_tao",
     "description": "Tạo MỘT đơn thuê và giữ thiết bị cho khách. "
                    "Chỉ dùng khi khách đã đồng ý thuê và đã có đủ hai mã. "
                    "KHÔNG dùng để hỏi giá hay xem còn hàng: dùng kho_tim_thiet_bi. "
                    "Tổng tiền do hệ thống tự tính và trả về.",
     "input_schema": _schema(           # không có tổng tiền, không có nhân viên: code tự biết
         ["ma_thiet_bi", "ma_khach", "so_ngay", "ngay_bat_dau"],
         ma_thiet_bi={"type": "string", "description": "Mã lấy từ kho_tim_thiet_bi, ví dụ TB-012"},
         ma_khach={"type": "string", "description": "Mã lấy từ khach_tim, ví dụ KH-07"},
         so_ngay={"type": "integer", "description": "Số ngày thuê, từ 1 tới 30"},
         ngay_bat_dau={"type": "string", "description": "Dạng YYYY-MM-DD, ví dụ 2027-01-15"},
         ghi_chu={"type": "string", "description": "Yêu cầu riêng của khách, nếu có"}),
     "input_examples": [
         {"ma_thiet_bi": "TB-012", "ma_khach": "KH-07", "so_ngay": 3, "ngay_bat_dau": "2027-01-15",
          "ghi_chu": "Giao trước 7 giờ sáng"},
         {"ma_thiet_bi": "TB-101", "ma_khach": "KH-11", "so_ngay": 1,
          "ngay_bat_dau": "2027-02-02"}]},
]


class LoiChoClaude(Exception):
    """Lỗi mà Claude đọc xong là biết phải làm gì tiếp."""


def _trang(ban_ghi, truong, trang):
    """Chỉ giữ các trường cần cho bước sau, và nói rõ còn bao nhiêu."""
    phan = ban_ghi[(trang - 1) * 10:trang * 10]
    return json.dumps({"ket_qua": [{t: r[t] for t in truong} for r in phan], "tong": len(ban_ghi),
                       "trang_sau": trang + 1 if trang * 10 < len(ban_ghi) else None},
                      ensure_ascii=False)


def _tao_don(t, kho, phien):
    so_ngay = t.get("so_ngay")
    if type(so_ngay) is not int or not 1 <= so_ngay <= 30:      # schema không chặn được khoảng số
        raise LoiChoClaude(f"so_ngay={so_ngay!r} không hợp lệ. Cần số nguyên từ 1 tới 30. "
                           "Hỏi lại khách, hoặc tách thành nhiều đơn.")
    try:
        date.fromisoformat(t["ngay_bat_dau"])
    except ValueError:
        raise LoiChoClaude(f"ngay_bat_dau={t['ngay_bat_dau']!r} sai dạng. Cần YYYY-MM-DD, "
                           "ví dụ 2027-01-15.") from None
    thiet_bi = kho.lay_thiet_bi(t["ma_thiet_bi"])
    if thiet_bi is None:
        raise LoiChoClaude(f"Không có thiết bị mã {t['ma_thiet_bi']!r}. "
                           "Dùng kho_tim_thiet_bi để lấy mã đúng, đừng đoán.")
    tong_tien = thiet_bi["gia_ngay"] * so_ngay
    ma = kho.tao_don(t["ma_thiet_bi"], t["ma_khach"], so_ngay, t["ngay_bat_dau"], tong_tien,
                     phien["nhan_vien"], t.get("ghi_chu", ""))
    return json.dumps({"ma_don": ma, "tong_tien": tong_tien}, ensure_ascii=False)


def chay_tool(ten, tham_so, kho, phien):
    try:
        trang = tham_so.get("trang", 1)
        if ten == "kho_tim_thiet_bi":
            truong = ["ma", "ten", "gia_ngay"]
            if tham_so.get("muc") == "detailed":
                truong.append("mo_ta")
            ban_ghi = kho.tim_thiet_bi(tham_so["tu_khoa"], tham_so.get("loai"))
            return {"content": _trang(ban_ghi, truong, trang)}
        if ten == "khach_tim":
            return {"content": _trang(kho.tim_khach(tham_so["ten"]), ["ma", "ten"], trang)}
        if ten == "don_tao":
            return {"content": _tao_don(tham_so, kho, phien)}
        raise LoiChoClaude(f"Không có tool {ten}.")
    except LoiChoClaude as e:
        return {"content": str(e), "is_error": True}
    except KeyError as e:
        return {"content": f"Thiếu tham số {e}. Bổ sung rồi gọi lại.", "is_error": True}
    except Exception:                   # chi tiết thì ghi vào log của app, đừng đưa cho Claude
        return {"content": "Hệ thống đang lỗi, CHƯA làm được việc này. Báo khách thử lại sau.",
                "is_error": True}
