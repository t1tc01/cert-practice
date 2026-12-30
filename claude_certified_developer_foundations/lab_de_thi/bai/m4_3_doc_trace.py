"""Lab 4.3: Đọc trace, tìm lớp hỏng

Tình huống: Claude trực tổng đài cho 40 khu chung cư. Sáng nay có 8 hồ sơ lỗi. Người trực ca đêm đã
điền sẵn TRA_LOI theo cảm tính, phần lớn là "sửa prompt" và "thử lại". Hồ sơ nào cũng sai.

Việc của bạn, tới khi `python cham.py 4.3` xanh hết:
  1. Đọc từng hồ sơ trong HO_SO rồi sửa TRA_LOI. Mỗi hồ sơ một cặp (lớp hỏng, việc làm đầu tiên),
     lấy từ LOP và VIEC. Hỏi theo thứ tự: model đã NHẬN được gì, nó TRẢ gì, code sau đó LÀM gì?
  2. Sửa phan_loai để lần sau code tự rẽ nhánh. `r` là dict: {"http": 200, "stop_reason": ...} hoặc
     {"http": 429, "error": {"type": ..., "details": {...} hoặc None}}. Trả về một tên trong NHANH.
     Yêu cầu:
       - HTTP 200 mới là điểm bắt đầu: câu trả lời chưa trọn vẹn thì không đem dùng
       - chỉ thử lại lỗi có thể tự hết. Request sai thì sửa request
       - lỗi về key, quyền hoặc hết trần chi tiêu tháng (429 cũng có loại này) thì cần người
       - bị từ chối thì xem `category` trong `stop_details`: có loại phải sửa prompt
       - gặp giá trị lạ thì đưa cho người
"""

LOP = {
    "tim_tai_lieu": "bước tìm tài liệu, trước khi gọi model",
    "tool": "hàm chạy tool và kết quả nó trả về",
    "chi_dan": "lời chỉ dẫn trong prompt",
    "request": "cách app dựng request: tham số và messages",
    "an_toan": "bộ phân loại an toàn đã từ chối",
    "code_sau_model": "code xử lý sau khi model trả lời",
    "tai_khoan": "hạn mức, trần chi tiêu, quyền của workspace",
}

VIEC = {
    "them_vi_du": "thêm ví dụ hoặc lời dặn vào prompt",
    "doi_model_lon": "chuyển sang model lớn hơn",
    "thu_lai": "gửi lại y nguyên, có backoff",
    "tang_max_tokens": "tăng max_tokens",
    "goi_model_du_phong": "chuyển sang model dự phòng và ghi lại sự việc",
    "bao_loi_that": "cho kết quả tool nói rõ là lỗi",
    "pha_hoa": "thêm khoá phụ cố định khi xếp hạng",
    "mot_nguon_nhan": "dùng chung một danh sách nhãn cho mọi bước",
    "nang_tran": "nâng trần chi tiêu trong Console",
    "bo_chu_thua": "chỉ gửi tool_result, bỏ chữ app tự chèn",
    "viet_ro_viec": "viết rõ việc phải làm thay cho lời xin gợi ý",
}

HO_SO = {
    "H1": """Trích thông tin hợp đồng thuê: JSON bị cụt, 3 trên 10 lần.
  request   model=claude-opus-5-6 max_tokens=1500 thinking={"type": "adaptive"}
  response  http=200 stop_reason=max_tokens usage.output_tokens=1500
  text      {"can_ho": "B-1204", "ben_thue": "Lê Thu Hà", "gia_th        (chừng 40 token)""",
    "H2": """Tóm tắt báo cáo kiểm tra an ninh camera: màn hình trống, đã bấm lại 3 lần.
  lần 1     http=200 stop_reason=refusal stop_details.category=cyber content=[]
  lần 2     http=200 stop_reason=refusal stop_details.category=cyber content=[]
  lần 3     http=200 stop_reason=refusal stop_details.category=cyber content=[]""",
    "H3": """Bot nói "Căn hộ của anh không nợ phí nào", trong khi kế toán ghi nợ 3 tháng.
  tool_use     tra_cong_no {"can_ho": "A-0702"}
  log app      GET ketoan.local/no?can=A-0702  timeout sau 10000 ms
  tool_result  content="[]"
  text         Dạ, căn hộ A-0702 hiện không nợ phí nào ạ.""",
    "H4": """Cùng câu "phí gửi xe máy bao nhiêu?", sáng đáp 100 nghìn, chiều đáp 120 nghìn.
  09:12  tài liệu gửi kèm: [QD-07 0.81] [TB-31 0.81]    → "100 nghìn, theo QD-07"
  15:40  tài liệu gửi kèm: [TB-31 0.81] [BB-02 0.81]    → "120 nghìn, theo TB-31"
  chỉ dẫn, câu hỏi, model và tham số của hai lần giống hệt nhau. Kho tài liệu không đổi""",
    "H5": """Phiếu báo kẹt thang máy không tới đội kỹ thuật, nằm hết trong hộp "khac".
  response  http=200 stop_reason=end_turn text={"nhan": "thang_may", "can_ho": "C-1510"}
  log app   nhãn 'thang_may' không có trong NHAN_CU, ghi thành 'khac'
  git log   3 ngày trước: thêm nhãn thang_may vào prompt và schema""",
    "H6": """Từ 08:05 mọi request đều hỏng. Tối qua vẫn chạy, không ai phát hành gì.
  response  http=400 error.type=invalid_request_error
  message   You have reached your specified workspace API usage limits. ...
  payload   so với hôm qua: giống từng byte""",
    "H7": """Tra lịch thu gom rác xong thì bot im lặng.
  messages[3]  role=user content=[
                 {"type": "tool_result", "tool_use_id": "toolu_7", "content": "Thứ 3, thứ 6, 19h"},
                 {"type": "text", "text": "Hãy tiếp tục."}]
  response     http=200 stop_reason=end_turn content=[] usage.output_tokens=3""",
    "H8": """Agent được giao sửa thông báo cúp nước sai giờ, nhưng file không đổi.
  prompt    "Xem thong_bao.md rồi đề xuất cách sửa giờ cúp nước."
  tools     doc_file, ghi_file (đều đã được cấp quyền)
  trace     doc_file ok → text "Nên sửa 8h thành 13h ở dòng 4." stop_reason=end_turn""",
}

TRA_LOI = {
    "H1": ("chi_dan", "them_vi_du"),
    "H2": ("an_toan", "thu_lai"),
    "H3": ("chi_dan", "them_vi_du"),
    "H4": ("chi_dan", "doi_model_lon"),
    "H5": ("chi_dan", "them_vi_du"),
    "H6": ("request", "thu_lai"),
    "H7": ("tool", "thu_lai"),
    "H8": ("tool", "doi_model_lon"),
}

NHANH = {
    "dung_cau_tra_loi", "chay_tool", "gui_lai_content_de_chay_tiep", "tang_max_tokens",
    "goi_model_du_phong", "sua_prompt", "don_context", "bo_va_gui_lai", "xem_chuoi_dung",
    "thu_lai_co_backoff", "sua_request", "dua_cho_nguoi",
}


def phan_loai(r):
    if r["http"] == 200:
        return "dung_cau_tra_loi"
    return "thu_lai_co_backoff"
