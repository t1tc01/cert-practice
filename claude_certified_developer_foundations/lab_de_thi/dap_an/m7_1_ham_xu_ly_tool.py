"""Lời giải lab 7.1: Luật nằm trong hàm xử lý tool"""
import copy
from pathlib import Path

TRAN = 3_000_000


def loi(ly_do):
    return {"is_error": True, "content": ly_do}


def chi_boi_thuong(tham_so, phien, db):
    ho_so = db["ho_so"].get(tham_so.get("ma_ho_so"))
    # Cả hai vế đều do hệ thống cấp. tham_so["khach_id"] có gửi lên cũng bỏ qua
    if ho_so is None or ho_so["khach_id"] != phien["khach_id"]:
        return loi("Không tìm thấy hồ sơ này trong tài khoản của bạn.")
    tien = tham_so.get("so_tien")
    if type(tien) is not int or tien <= 0:          # số âm nhỏ hơn mọi trần
        return loi("Số tiền phải là số nguyên dương.")
    if tien > min(TRAN, ho_so["duoc_chi"]):
        return loi("Vượt hạn mức, cần nhân viên duyệt.")
    db["da_chi"].append((tham_so["ma_ho_so"], tien))
    return {"content": f"Đã chi {tien}đ."}


def doc_tep(tham_so, phien, db):
    tep = db["tep"].get(tham_so.get("file_id"))
    if tep is None or tep["khach_id"] != phien["khach_id"]:     # ID khó đoán không phải là quyền
        return loi("Không tìm thấy tệp này trong tài khoản của bạn.")
    return {"content": tep["noi_dung"]}


def duong_dan_nho(p, phien, goc):
    if not p.startswith("/memories"):
        raise ValueError("Đường dẫn phải bắt đầu bằng /memories")
    rieng = Path(goc).resolve() / phien["khach_id"]
    that = (rieng / p.removeprefix("/memories").lstrip("/\\")).resolve()    # xử lý .. và symlink
    if not that.is_relative_to(rieng):              # so đường dẫn THẬT, không so chuỗi
        raise ValueError("Đường dẫn ra ngoài thư mục cho phép")
    return that


class BanDuyet:
    def __init__(self):
        self.cho, self.da_duyet = {}, set()

    def xin(self, ten_tool, tham_so):
        ma = f"phieu-{len(self.cho) + 1}"
        # Giữ bản sao: danh sách gốc có đổi về sau cũng không ảnh hưởng
        self.cho[ma] = (ten_tool, copy.deepcopy(tham_so))
        return ma

    def dong_y(self, ma):
        self.da_duyet.add(ma)                       # duyệt một phiếu, không duyệt cả tool

    def chay(self, ma, tham_so, kho_tool):
        if ma not in self.da_duyet:
            raise PermissionError("Phiếu chưa được duyệt hoặc đã dùng")
        ten_tool, da_xem = self.cho[ma]
        if tham_so != da_xem:
            raise PermissionError("Tham số khác với thứ người duyệt đã xem, hãy xin duyệt lại")
        self.da_duyet.discard(ma)                   # dùng một lần
        return kho_tool[ten_tool](copy.deepcopy(da_xem))
