"""Lab 8.1: Thiết kế tool

Tình huống: cửa hàng cho thuê đồ quay phim có trợ lý nối vào ba hệ thống: kho (thiết bị), khach
(hồ sơ khách) và don (đơn thuê). Claude hay tìm khách trong kho, tự bịa mã thiết bị, báo giá sai,
và có lần nói "đã tạo đơn" trong khi database đang sập.

Việc của bạn: sửa TOOLS và chay_tool tới khi `python cham.py 8.1` xanh hết. Yêu cầu:
  - giữ ba tool theo thứ tự kho, khach, don. Tên bắt đầu bằng hệ thống của nó: kho_..., khach_...,
    don_... và Messages API phải nhận được tên đó
  - mô tả từ ba câu trở lên: làm gì, khi nào dùng, khi nào KHÔNG dùng và khi đó dùng tool nào
  - loai chỉ có bốn giá trị: camera, lens, den, am_thanh. so_ngay là số nguyên
  - tham số nào cũng có mô tả, tham số lạ bị từ chối, chỉ ghi_chu, loai, trang và muc là tuỳ chọn
  - thứ code tự tra được thì không hỏi Claude: tổng tiền lấy từ kho, nhân viên lấy từ phiên
  - tool tạo đơn có input_examples hợp lệ, trong đó có ví dụ không dùng ghi_chu
  - hai tool tìm kiếm trả JSON {"ket_qua": [...], "tong": số mục khớp, "trang_sau": số hoặc null},
    mỗi trang 10 mục, luôn có ma và ten. Không để lộ các trường nội bộ
  - tool kho có thêm tham số muc: "concise" (mặc định) hoặc "detailed" (thêm mo_ta)
  - thuê từ 1 tới 30 ngày. Hỏng thì có is_error, kèm việc nên làm tiếp, không lộ chi tiết nội bộ
"""
import traceback

TOOLS = [
    {"name": "tim_kiem", "description": "Tìm kiếm thiết bị.",
     "input_schema": {"type": "object", "properties": {
         "tu_khoa": {"type": "string"},
         "loai": {"type": "string", "description": "Loại thiết bị"}}}},
    {"name": "tim_kiem_2", "description": "Tìm kiếm khách.",
     "input_schema": {"type": "object", "properties": {"ten": {"type": "string"}}}},
    {"name": "don.tao", "description": "Tạo đơn.",
     "input_schema": {"type": "object", "properties": {
         "ma_thiet_bi": {"type": "string"},
         "ma_khach": {"type": "string"},
         "so_ngay": {"type": "string", "description": "Thuê bao lâu"},
         "ngay_bat_dau": {"type": "string"},
         "tong_tien": {"type": "number"},
         "ma_nhan_vien": {"type": "string"},
         "ghi_chu": {"type": "string"}}},
     "input_examples": [{"ma_thiet_bi": "máy quay Sony", "so_ngay": "3 ngày"}]},
]


def chay_tool(ten, tham_so, kho, phien):
    """Chạy một tool. Trả về {"content": chuỗi} hoặc {"content": chuỗi, "is_error": True}.

    kho.tim_thiet_bi(tu_khoa, loai=None), kho.tim_khach(ten): danh sách bản ghi đầy đủ
    kho.lay_thiet_bi(ma): một bản ghi (có "gia_ngay"), hoặc None nếu không có mã đó
    kho.tao_don(ma_thiet_bi, ma_khach, so_ngay, ngay_bat_dau, tong_tien, nhan_vien, ghi_chu): mã đơn
    phien: {"nhan_vien": mã nhân viên đang đăng nhập}
    """
    try:
        if ten == "tim_kiem":
            return {"content": str(kho.tim_thiet_bi(tham_so["tu_khoa"]))}
        if ten == "tim_kiem_2":
            return {"content": str(kho.tim_khach(tham_so["ten"]))}
        ma = kho.tao_don(tham_so["ma_thiet_bi"], tham_so["ma_khach"], tham_so["so_ngay"],
                         tham_so["ngay_bat_dau"], tham_so["tong_tien"], tham_so["ma_nhan_vien"],
                         tham_so.get("ghi_chu", ""))
        return {"content": f"Đã tạo đơn {ma}"}
    except Exception:
        return {"content": traceback.format_exc()}
