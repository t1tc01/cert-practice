from khung import BoCa, bang, dung

ca = BoCa("Đọc trace, tìm lớp hỏng")
BAI = "04_eval_testing_debugging.md"
BANG = f"{BAI}#bảng-tra-triệu-chứng--chỗ-hỏng"
THOI_QUEN = f"{BAI}#bốn-thói-quen-khi-điều-tra"
STOP = "02_applications_integration.md#bảng-stop_reason-đầy-đủ"
LOI = "02_applications_integration.md#rate-limit-và-trần-chi-tiêu"


def soat(b, ma, lop, viec, bang_chung, ve_viec):
    dap = b.TRA_LOI.get(ma) or ("", "")
    dung(dap[0] == lop, f"{ma}: lớp {dap[0]!r} chưa khớp bằng chứng. {bang_chung}")
    dung(dap[1] == viec, f"{ma}: đúng lớp rồi, nhưng {dap[1]!r} chưa chữa được. {ve_viec}")


@ca("H1: JSON hợp đồng bị cụt", doc=BANG)
def _(b):
    soat(b, "H1", "request", "tang_max_tokens",
         "Chữ nhìn thấy chừng 40 token, mà output_tokens là 1500, bằng đúng trần. "
         "Phần còn lại đã tiêu vào đâu?", "stop_reason đã nói thẳng vì sao câu bị cắt")


@ca("H2: báo cáo camera hiện ô trống", doc=BANG)
def _(b):
    soat(b, "H2", "an_toan", "goi_model_du_phong", "Đọc stop_reason, đừng nhìn mã HTTP",
         "Ba lần gửi y nguyên cho ba kết quả như nhau. Lần thứ tư sẽ khác ở điểm nào?")


@ca("H3: bot nói không nợ phí", doc=THOI_QUEN)
def _(b):
    soat(b, "H3", "tool", "bao_loi_that",
         "So dòng log app với dòng tool_result. Model có biết là đã timeout không?",
         "Câu trả lời của model khớp với thứ nó nhận được. Phải đổi thứ nó nhận được")


@ca("H4: sáng một giá, chiều một giá", doc=THOI_QUEN)
def _(b):
    soat(b, "H4", "tim_tai_lieu", "pha_hoa",
         "Hai lần chạy khác nhau ở đúng một thứ. Thứ đó sinh ra trước hay sau khi gọi model?",
         "Nhìn con số cạnh mỗi mã tài liệu. Máy chọn hai trong ba bằng cách nào?")


@ca("H5: phiếu thang máy lạc vào hộp khac", doc=BANG)
def _(b):
    soat(b, "H5", "code_sau_model", "mot_nguon_nhan",
         "Nhãn trong response đã đúng. Nó đổi thành 'khac' ở dòng nào?",
         "Ba ngày trước nhãn mới được thêm ở hai nơi. Còn nơi thứ ba")


@ca("H6: mọi request đều 400 từ 08:05", doc=f"{BAI}#mã-lỗi-hay-đánh-lừa")
def _(b):
    soat(b, "H6", "tai_khoan", "nang_tran",
         "Payload giống từng byte với lúc còn chạy, nên payload không có lỗi. Đọc câu message",
         "Gửi lại thì con số đã tiêu có giảm đi không?")


@ca("H7: tra lịch rác xong thì im lặng", doc=BANG)
def _(b):
    soat(b, "H7", "request", "bo_chu_thua",
         "Tool đã trả đủ lịch thu gom. Trong messages[3] còn một khối nữa, ai viết ra nó?",
         "Gửi lại y nguyên thì messages[3] vẫn như cũ")


@ca("H8: agent không sửa file thông báo", doc=BANG)
def _(b):
    soat(b, "H8", "chi_dan", "viet_ro_viec",
         "Tool có đủ và có quyền. Đọc lại đúng câu được giao trong prompt",
         "Agent đã làm đúng câu chữ nó nhận được")


@ca("HTTP 200: rẽ nhánh theo stop_reason", doc=STOP)
def _(b):
    mong = {
        "end_turn": "dung_cau_tra_loi", "tool_use": "chay_tool", "max_tokens": "tang_max_tokens",
        "pause_turn": "gui_lai_content_de_chay_tiep", "stop_sequence": "xem_chuoi_dung",
        "refusal": "goi_model_du_phong", "model_context_window_exceeded": "don_context",
        "schema_enforcement_failed": "bo_va_gui_lai", "gia_tri_moi_2030": "dua_cho_nguoi",
    }
    for stop, nhanh in mong.items():
        ct = {"type": "refusal", "category": "cyber"} if stop == "refusal" else None
        bang(b.phan_loai({"http": 200, "stop_reason": stop, "stop_details": ct}), nhanh,
             f"stop_reason là {stop!r}")
    bang(b.phan_loai({"http": 200, "stop_reason": "refusal",
                      "stop_details": {"type": "refusal", "category": "reasoning_extraction"}}),
         "sua_prompt", "Prompt đang bắt model chép suy luận ra. Đổi model thì prompt vẫn vậy")


@ca("Lỗi HTTP: chỉ thử lại thứ có thể tự hết", doc=LOI)
def _(b):
    def loi(ma, kieu, code=None):
        return {"http": ma,
                "error": {"type": kieu, "details": {"error_code": code} if code else None}}
    for ma, kieu in ((429, "rate_limit_error"), (500, "api_error"), (504, "timeout_error"),
                     (529, "overloaded_error")):
        bang(b.phan_loai(loi(ma, kieu)), "thu_lai_co_backoff", f"HTTP {ma} là lỗi tạm thời")
    for ma, kieu in ((400, "invalid_request_error"), (413, "request_too_large")):
        bang(b.phan_loai(loi(ma, kieu)), "sua_request",
             f"HTTP {ma}: gửi lại y nguyên vẫn sai như cũ")
    for ma, kieu in ((401, "authentication_error"), (403, "permission_error")):
        bang(b.phan_loai(loi(ma, kieu)), "dua_cho_nguoi",
             f"HTTP {ma}: code không tự cấp quyền được")
    bang(b.phan_loai(loi(429, "rate_limit_error", "enforced_spend_limit_reached")), "dua_cho_nguoi",
         "Cũng là 429, nhưng đã hết trần chi tiêu tháng. Đọc error_code trong details")
