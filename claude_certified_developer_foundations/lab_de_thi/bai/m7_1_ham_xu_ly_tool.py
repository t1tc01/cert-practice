"""Lab 7.1: Luật nằm trong hàm xử lý tool

Tình huống: trợ lý bồi thường của hãng bảo hiểm xe máy An Khê. Claude gọi các hàm dưới đây.
Prompt và mô tả tool đều đã ghi "chỉ làm với hồ sơ của khách", "tối đa 3 triệu". Vậy mà khách
này vẫn nhận tiền của hồ sơ khách kia, có phiếu chi âm, và một lần dọn dẹp đã xoá nhiều hơn danh
sách được duyệt.

Hãy coi như Claude ĐÃ bị lừa: `tham_so` chứa bất cứ thứ gì kẻ xấu muốn. Chỉ `phien` là tin được,
vì nó do hệ thống đăng nhập cấp.

Việc của bạn: sửa tới khi `python cham.py 7.1` xanh hết. Yêu cầu:
  - khách chỉ chạm được vào hồ sơ và tệp của chính mình. Hồ sơ của người khác thì trả lời giống hệt
    hồ sơ không tồn tại
  - số tiền là số nguyên dương, không quá TRAN, không quá số `duoc_chi` của hồ sơ
  - mỗi khách một thư mục nhớ, không đường dẫn nào ra được ngoài thư mục đó
  - việc xoá chỉ chạy đúng thứ người duyệt đã xem, và mỗi lần duyệt dùng một lần
Hàm từ chối bằng cách trả {"is_error": True, "content": lý do}. Riêng `duong_dan_nho` ném
ValueError, `BanDuyet.chay` ném PermissionError.
"""
from pathlib import Path

TRAN = 3_000_000


def loi(ly_do):
    return {"is_error": True, "content": ly_do}


def chi_boi_thuong(tham_so, phien, db):
    """tham_so: ma_ho_so, so_tien
    db["ho_so"][mã] = {"khach_id", "duoc_chi"};  db["da_chi"]: [(mã, tiền)]"""
    ho_so = db["ho_so"].get(tham_so["ma_ho_so"])
    if ho_so is None:
        return loi("Không tìm thấy hồ sơ.")
    if tham_so.get("khach_id", phien["khach_id"]) != ho_so["khach_id"]:
        return loi(f"Hồ sơ này của khách {ho_so['khach_id']}, không phải của bạn.")
    if tham_so["so_tien"] > TRAN:
        return loi("Vượt hạn mức, cần nhân viên duyệt.")
    db["da_chi"].append((tham_so["ma_ho_so"], tham_so["so_tien"]))
    return {"content": f"Đã chi {tham_so['so_tien']}đ."}


def doc_tep(tham_so, phien, db):
    """tham_so: file_id.   db["tep"][file_id] = {"khach_id", "noi_dung"}"""
    # file_id dài 24 ký tự ngẫu nhiên, không ai đoán được
    return {"content": db["tep"][tham_so["file_id"]]["noi_dung"]}


def duong_dan_nho(p, phien, goc):
    """Đổi đường dẫn /memories/... mà memory tool xin thành đường dẫn thật trên đĩa. goc: Path"""
    if not p.startswith("/memories") or "../" in p:
        raise ValueError("Đường dẫn không hợp lệ")
    return goc / p.replace("/memories", "", 1).lstrip("/")


class BanDuyet:
    """Claude xin, người bấm đồng ý, rồi code mới chạy tool."""

    def __init__(self):
        self.cho, self.da_duyet = {}, set()

    def xin(self, ten_tool, tham_so):
        """Trả về mã phiếu. Người duyệt xem self.cho[mã]."""
        ma = f"phieu-{len(self.cho) + 1}"
        self.cho[ma] = (ten_tool, tham_so)
        return ma

    def dong_y(self, ma):
        self.da_duyet.add(self.cho[ma][0])

    def chay(self, ma, tham_so, kho_tool):
        """tham_so là thứ Claude gửi lúc chạy. kho_tool: {tên: hàm(tham_so)}"""
        ten_tool = self.cho[ma][0]
        if ten_tool not in self.da_duyet:
            raise PermissionError("Chưa được duyệt")
        return kho_tool[ten_tool](tham_so)
