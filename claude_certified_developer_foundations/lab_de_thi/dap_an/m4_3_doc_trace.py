"""Lời giải lab 4.3: Đọc trace, tìm lớp hỏng"""

TRA_LOI = {
    "H1": ("request", "tang_max_tokens"),       # thinking cũng tính vào max_tokens
    "H2": ("an_toan", "goi_model_du_phong"),    # gửi lại y nguyên thì kết quả như cũ
    "H3": ("tool", "bao_loi_that"),             # "[]" nghĩa là đã tra và không có gì
    "H4": ("tim_tai_lieu", "pha_hoa"),          # bằng điểm nên mỗi lần ra một bộ khác
    "H5": ("code_sau_model", "mot_nguon_nhan"),     # model đúng, bước lưu còn danh sách cũ
    "H6": ("tai_khoan", "nang_tran"),
    "H7": ("request", "bo_chu_thua"),           # chữ sau tool_result làm model tưởng hết lượt
    "H8": ("chi_dan", "viet_ro_viec"),          # xin đề xuất thì nhận đề xuất
}

THEO_STOP = {
    "end_turn": "dung_cau_tra_loi",
    "tool_use": "chay_tool",
    "pause_turn": "gui_lai_content_de_chay_tiep",
    "max_tokens": "tang_max_tokens",
    "stop_sequence": "xem_chuoi_dung",
    "model_context_window_exceeded": "don_context",
    "schema_enforcement_failed": "bo_va_gui_lai",
}


def phan_loai(r):
    if r["http"] == 200:
        if r["stop_reason"] == "refusal":
            loai = (r.get("stop_details") or {}).get("category")
            # Bắt model chép suy luận ra: đổi model không giúp, phải bỏ yêu cầu đó
            return "sua_prompt" if loai == "reasoning_extraction" else "goi_model_du_phong"
        return THEO_STOP.get(r["stop_reason"], "dua_cho_nguoi")

    ma = ((r.get("error") or {}).get("details") or {}).get("error_code")
    if r["http"] in (401, 402, 403) or ma == "enforced_spend_limit_reached":
        return "dua_cho_nguoi"          # hết trần tháng cũng là 429, nhưng thử lại vô ích
    if r["http"] in (429, 500, 504, 529):
        return "thu_lai_co_backoff"
    if r["http"] in (400, 404, 413):
        return "sua_request"
    return "dua_cho_nguoi"
