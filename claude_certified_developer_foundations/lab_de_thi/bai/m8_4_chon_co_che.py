"""Lab 8.4: Nhiều tool và chọn cơ chế

Tình huống: hãng vận hành 300 trạm sạc xe điện có trợ lý với 40 tool. Riêng phiếu sửa chữa đã có ba
tool gần giống nhau. Claude chọn nhầm tool, tiền input tăng, và câu hỏi "trạm nào lỗ" làm 300 bảng
doanh thu tràn vào context.

Việc của bạn: sửa sáu hàm tới khi `python cham.py 8.4` xanh hết. Yêu cầu:
  - gop: các tool cùng làm trên một thứ thành MỘT tool, chọn việc bằng tham số bắt buộc hanh_dong.
    Chỉ tham số việc nào cũng cần mới được nằm trong required
  - thieu_gi: tham số bắt buộc của việc đang chọn mà Claude chưa điền
  - chon_nap: từ 10 tool trở lên thì chỉ nạp sẵn tool hay dùng, còn lại để Claude tự tìm.
    Dưới 10 tool thì nạp hết. Tool bị cấm thì Claude không được có cách nào gọi tới
  - goi_bang_code: tool lặp trên nhiều trạm được gọi từ code do Claude viết. Tool khác giữ nguyên
  - tiep_tuc: gửi kết quả về đúng chỗ đoạn code đang chờ
  - chon_co_che: đọc yêu cầu, chọn cơ chế
"""
import copy

VIEC = "hanh_dong"


def gop(cac_tool, ten, mo_ta):
    """cac_tool: {tên việc: định nghĩa tool cũ}. Trả về định nghĩa một tool mới."""
    thuoc_tinh, bat_buoc = {VIEC: {"type": "string", "description": "Việc cần làm"}}, []
    for t in cac_tool.values():
        thuoc_tinh.update(t["input_schema"]["properties"])
        bat_buoc += t["input_schema"]["required"]
    return {"name": ten, "description": mo_ta,
            "input_schema": {"type": "object", "properties": thuoc_tinh, "required": bat_buoc}}


def thieu_gi(cac_tool, tham_so):
    """Danh sách tham số còn thiếu cho lần gọi tool đã gộp. Đủ thì trả []."""
    return []


def chon_nap(tools, hay_dung, bi_cam):
    """hay_dung, bi_cam: tập tên tool. Trả về danh sách tools cho request."""
    return [{**t, "defer_loading": True} for t in tools]


def goi_bang_code(tools, lap_nhieu):
    """lap_nhieu: tập tên tool cần gọi trong vòng lặp. Trả về danh sách tools mới."""
    return [{"type": "code_execution_20260120", "name": "code_execution"}] + copy.deepcopy(tools)


def tiep_tuc(request, r, ket_qua):
    """r: response đang dừng vì đoạn code chờ tool. ket_qua: {id của tool_use: chuỗi kết quả}."""
    tra = [{"type": "tool_result", "tool_use_id": i, "content": kq} for i, kq in ket_qua.items()]
    return {**request, "messages": request["messages"] + [
        {"role": "assistant", "content": r["content"]},
        {"role": "user", "content": tra + [{"type": "text", "text": "Tiếp tục đi."}]}]}


def chon_co_che(yc):
    """Trả về "tool", "mcp", "skill", "prompt", "resource" hoặc "hook".

    yc = {"kich_hoat": "claude": Claude tự quyết lúc nào cần
                       "nguoi_dung": người dùng chủ động chọn từ menu
                       "ung_dung": ứng dụng tự gắn dữ liệu vào, chỉ để đọc
                       "luon_luon": lần nào cũng phải chạy, không được sót
          "la": "cach_lam" (quy trình, kinh nghiệm) hoặc "he_thong" (dữ liệu, thao tác sống)
          "so_app": bao nhiêu ứng dụng cùng dùng}
    """
    return "mcp" if yc["la"] == "he_thong" else "prompt"
