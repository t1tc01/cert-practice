"""Lời giải lab 2.2: Dựng request"""
import base64

MODEL = "claude-opus-5-6"


def b64(du_lieu):
    return base64.b64encode(du_lieu).decode()


def them_chi_dan(request, chi_dan):
    # Thêm vào cuối nên mọi thứ phía trước giữ nguyên, cache vẫn khớp
    return {**request, "messages": request["messages"] + [{"role": "system", "content": chi_dan}]}


def tra_quy_dinh(cau_hoi, cac_trang):
    return {
        "model": MODEL, "max_tokens": 4000,
        "tools": [{"type": "web_search_20260318", "name": "web_search",
                   # chỉ ghi tên miền, không ghi https://
                   "allowed_domains": [t.split("://")[-1] for t in cac_trang]}],
        "messages": [{"role": "user", "content": cau_hoi}],
    }


def so_sanh_anh(cac_anh, cau_hoi):
    noi_dung = []
    for ten, anh in cac_anh:            # nhãn đứng ngay trước ảnh của nó
        noi_dung += [
            {"type": "text", "text": f"{ten}:"},
            {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                         "data": b64(anh)}},
        ]
    noi_dung.append({"type": "text", "text": cau_hoi})
    return {"model": MODEL, "max_tokens": 4000, "messages": [{"role": "user", "content": noi_dung}]}


def hoi_phieu(cac_phieu, cau_hoi):
    noi_dung = [{                       # mỗi phiếu một khối, có tên riêng
        "type": "document", "title": ten, "citations": {"enabled": True},
        "source": {"type": "base64", "media_type": "application/pdf", "data": b64(pdf)},
    } for ten, pdf in cac_phieu]
    noi_dung.append({"type": "text", "text": cau_hoi})
    return {"model": MODEL, "max_tokens": 4000, "messages": [{"role": "user", "content": noi_dung}]}


def gui_thu(request, goi, thu):
    # Claude được huấn luyện để dè chừng chỉ dẫn nằm trong tool_result
    return {**request, "messages": request["messages"] + [{"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": goi["id"], "content": thu}]}]}


def trich_phieu(van_ban):
    return {
        "model": MODEL, "max_tokens": 2000,
        "messages": [{"role": "user", "content": "Trích thông tin từ phiếu. Phiếu không ghi mã lô "
                                                 f"thì trả null, đừng đoán.\n{van_ban}"}],
        "output_config": {"format": {"type": "json_schema", "schema": {
            "type": "object",
            "properties": {
                "ma_lo": {"type": ["string", "null"]},      # nullable: true là của OpenAPI
                "dien_tich": {"type": "number"},            # API không nhận minimum
            },
            "required": ["ma_lo", "dien_tich"],             # bắt buộc có mặt, được phép null
            "additionalProperties": False,
        }}},
    }


def phieu_hop_le(ban_ghi):
    return ban_ghi["dien_tich"] > 0


def ghi_tham_vuon(loi_ke, tool):
    return {
        "model": MODEL, "max_tokens": 2000,
        "system": f"Viết một câu nhắn cho cán bộ trước, rồi dùng tool {tool['name']} để ghi phiếu.",
        "tools": [tool],
        # Opus 5.6 không cho ép tool. Ép được thì cũng mất phần lời nhắn
        "tool_choice": {"type": "auto", "disable_parallel_tool_use": True},
        "messages": [{"role": "user", "content": loi_ke}],
    }
