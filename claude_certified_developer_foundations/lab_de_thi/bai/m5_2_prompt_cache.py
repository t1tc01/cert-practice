"""Lab 5.2: Prompt cache

Tình huống: công ty khai hải quan có trợ lý tra thủ tục. Mỗi request gồm bộ tool, hướng dẫn chung,
sổ tay thủ tục rất dài (cập nhật mỗi sáng) và hội thoại của từng nhân viên. Đội đã "bật cache",
nhưng hoá đơn còn cao hơn trước: lần nào cũng ghi cache, gần như không lần nào đọc.

Bộ chấm có một cache giả theo các luật chính: so từng ký tự từ đầu prompt, có TTL, có độ dài
tối thiểu, tối đa 4 breakpoint, dò ngược 20 khối.

Việc của bạn: sửa bốn hàm tới khi `python cham.py 5.2` xanh hết. Yêu cầu:
  - nhân viên khác nhau, hỏi khác nhau, vẫn đọc chung cache của tool, hướng dẫn và sổ tay
  - kho dữ liệu trả tool và sổ tay theo thứ tự ngẫu nhiên: điều đó không được làm mất cache
  - Claude vẫn phải biết giờ hiện tại và tên nhân viên
  - sáng mai sổ tay đổi thì phần tool và hướng dẫn vẫn đọc được từ cache
  - lượt sau đọc lại cả phần hội thoại cũ, kể cả khi lượt đó thêm hơn 20 khối
  - TTL chọn theo khoảng cách giữa hai request. Cache chết trước khi dùng lại thì đừng ghi cache
  - chỉ dẫn mới giữa chừng là lời của người vận hành, và không được làm mất cache
  - chan_doan trả về một trong các chuỗi BENH, đọc từ chuỗi usage của các request liên tiếp
"""
import json

BENH = {
    "tot": "phần lớn input được đọc từ cache",
    "luon_ghi": "request nào cũng ghi, không request nào đọc: prefix đổi hoặc quá TTL",
    "khong_cache": "không ghi, không đọc: prefix ngắn hơn ngưỡng hoặc breakpoint đặt quá sớm",
    "lich_su_chua_cache": "phần đọc đứng yên còn input giá đầy đủ tăng dần theo từng lượt",
}


def chon_ttl(cach_nhau_phut):
    """Trả về "5m", "1h", hoặc None nếu không nên cache."""
    return "5m"


def tao_request(model, tools, huong_dan, so_tay, cau_hoi, bay_gio, nhan_vien, cach_nhau_phut):
    """Request đầu tiên của một hội thoại. so_tay: {mã thủ tục: nội dung}."""
    dau = f"Bây giờ là {bay_gio}. Nhân viên: {nhan_vien}.\n"
    return {
        "model": model, "max_tokens": 2000, "tools": tools,
        "system": [
            {"type": "text", "text": dau + huong_dan, "cache_control": {"type": "ephemeral"}},
            {"type": "text", "text": json.dumps(so_tay, ensure_ascii=False)},
        ],
        "messages": [{"role": "user", "content": cau_hoi}],
    }


def tiep_tuc(request_truoc, message_moi, chi_dan_moi=None):
    """Request kế tiếp của hội thoại.

    message_moi: các message phát sinh từ lần gọi trước (assistant, user...), kết thúc bằng user.
    chi_dan_moi: chỉ dẫn mới của người vận hành, có hiệu lực từ lượt này.
    """
    system = [dict(k) for k in request_truoc["system"]]
    if chi_dan_moi:
        system[0]["text"] += "\n" + chi_dan_moi
    return {**request_truoc, "system": system,
            "messages": request_truoc["messages"] + message_moi}


def chan_doan(cac_usage):
    """cac_usage: danh sách usage của các request liên tiếp trong cùng một hội thoại."""
    dau = cac_usage[0]
    return "tot" if dau["cache_creation_input_tokens"] > dau["input_tokens"] else "khong_cache"
