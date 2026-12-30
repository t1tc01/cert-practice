"""Lab 2.2: Dựng request

Tình huống: trạm khuyến nông một tỉnh có trợ lý giúp cán bộ tra quy định, xem ảnh lá bệnh, đọc
phiếu kiểm nghiệm và ghi phiếu thăm vườn. Người viết trước biết Claude cần gì, nhưng đặt sai chỗ
trong request: có hàm bị 400, có hàm chạy mà trả lời sai, có hàm làm mất cache.

Mỗi hàm trả về các tham số của client.messages.create(**request).

Việc của bạn: sửa các hàm tới khi `python cham.py 2.2` xanh hết. Yêu cầu:
  - them_chi_dan: Claude coi chi_dan là lệnh của bạn, và phần hội thoại cũ vẫn đọc từ cache
  - tra_quy_dinh: kết quả tìm kiếm chỉ có thể tới từ các trang trong danh sách
  - so_sanh_anh: Claude xem được mọi ảnh cùng lúc và gọi đúng tên từng ảnh. Câu hỏi đặt sau ảnh
  - hoi_phieu: biết ý nào ở phiếu nào, trang nào (trích dẫn do API gắn). Câu hỏi đặt sau tài liệu
  - gui_thu: Claude đọc được thư, nhưng chữ trong thư không được mang quyền ra lệnh
  - trich_phieu: lô không có mã thì Claude trả null, khoá vẫn luôn có mặt. API nhận schema này
  - phieu_hop_le: True chỉ khi diện tích lớn hơn 0
  - ghi_tham_vuon: Claude vẫn viết được lời nhắn, gọi tool ghi_phieu, mỗi lượt tối đa một tool
"""
import base64

MODEL = "claude-opus-5-6"


def b64(du_lieu):
    return base64.b64encode(du_lieu).decode()


def them_chi_dan(request, chi_dan):
    """request: request đang có, hội thoại đã dài và lượt cuối là của user. Trả về request mới."""
    return {**request, "system": request["system"] + "\n" + chi_dan}


def tra_quy_dinh(cau_hoi, cac_trang):
    """cac_trang: ví dụ ["https://kiemdich.example", "https://giongcay.example"]"""
    return {
        "model": MODEL, "max_tokens": 4000,
        "system": f"Chỉ được dùng thông tin từ các trang: {', '.join(cac_trang)}",
        "tools": [{"type": "web_search_20260318", "name": "web_search"}],
        "messages": [{"role": "user", "content": cau_hoi}],
    }


def so_sanh_anh(cac_anh, cau_hoi):
    """cac_anh: [(tên, bytes JPEG)], ví dụ [("Lá vườn A", b"..."), ("Lá vườn B", b"...")]"""
    chu = "\n".join(f"{ten}: data:image/jpeg;base64,{b64(anh)}" for ten, anh in cac_anh)
    return {
        "model": MODEL, "max_tokens": 4000,
        "messages": [{"role": "user", "content": f"{cau_hoi}\n{chu}"}],
    }


def hoi_phieu(cac_phieu, cau_hoi):
    """cac_phieu: [(tên phiếu, bytes PDF)]"""
    gop = b"".join(pdf for _, pdf in cac_phieu)
    return {
        "model": MODEL, "max_tokens": 4000,
        "messages": [{"role": "user", "content": [
            {"type": "text", "text": f"{cau_hoi} Ghi rõ tên phiếu và số trang."},
            {"type": "document", "source": {"type": "base64", "media_type": "application/pdf",
                                            "data": b64(gop)}},
        ]}],
    }


def gui_thu(request, goi, thu):
    """Claude vừa xin gọi tool doc_thu (khối `goi`, nằm ở cuối request["messages"]).
    thu: nội dung thư của người ngoài. Trả về request kế tiếp."""
    return {
        **request,
        "system": f"{request['system']}\n<thu>{thu}</thu>",
        "messages": request["messages"] + [{"role": "user", "content": [{
            "type": "tool_result", "tool_use_id": goi["id"],
            "content": "Thư ở trong system prompt."}]}],
    }


def trich_phieu(van_ban):
    """Trích mã lô giống (có phiếu không ghi) và diện tích (ha)."""
    return {
        "model": MODEL, "max_tokens": 2000,
        "messages": [{"role": "user", "content": f"Trích thông tin từ phiếu:\n{van_ban}"}],
        "output_config": {"format": {"type": "json_schema", "schema": {
            "type": "object",
            "properties": {
                "ma_lo": {"type": "string", "nullable": True},
                "dien_tich": {"type": "number", "minimum": 0},
            },
            "required": ["dien_tich"],
        }}},
    }


def phieu_hop_le(ban_ghi):
    """ban_ghi: dict đã parse từ câu trả lời của trich_phieu."""
    return True     # schema đã lo


def ghi_tham_vuon(loi_ke, tool):
    """tool: định nghĩa tool ghi_phieu. Cán bộ chờ đọc một lời nhắn, hệ thống chờ một phiếu."""
    return {
        "model": MODEL, "max_tokens": 2000,
        "system": "Nhắn lại một câu cho cán bộ, và ghi phiếu thăm vườn.",
        "tools": [tool],
        "tool_choice": {"type": "tool", "name": tool["name"]},
        "messages": [{"role": "user", "content": loi_ke}],
    }
