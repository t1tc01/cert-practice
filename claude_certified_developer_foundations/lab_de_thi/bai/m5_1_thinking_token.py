"""Lab 5.1: Thinking, effort và ngân sách token

Tình huống: hãng bảo trì thang máy dùng Claude đọc nhật ký vận hành và soạn phiếu sự cố.
Code viết từ thời Haiku 4.5. Tuần này đội chuyển sang model mới, giữ Haiku 4.5 cho một chi nhánh.
Từ đó app gặp đủ thứ: request bị 400, câu ngắn thì đọc response lỗi, phiếu bị cắt cụt,
và kế toán nói chi phí báo cáo luôn thấp hơn hoá đơn.

Việc của bạn: sửa bốn hàm tới khi `python cham.py 5.1` xanh hết. Yêu cầu:
  - chuyen_request: model đích phải nhận request, không 400. Chỉ đổi thứ model đích từ chối
    (OPUS và SONNET không cho ép tool, HAIKU và HAIKU_CU thì cho). Không sửa vào request cũ
  - thinking vẫn bật ở mọi model đích. Model nào nhận effort thì ghi rõ mức effort đã chọn
  - request cũ mồi sẵn dấu { để lấy JSON: request mới vẫn phải đảm bảo JSON đúng luoc_do
  - request cũ ép một tool mà model đích không cho ép: Claude vẫn phải biết cần gọi tool nào
  - doc_tra_loi: lấy đủ phần chữ, và số token output bị tính tiền
  - vua_cua_so: đếm cả request bằng model đích, và còn chỗ cho câu trả lời
  - gui_lai_khi_cat: việc đơn giản, cần nhanh thì giảm công sức nghĩ. Việc cần suy luận sâu
    thì thêm chỗ, giữ nguyên effort. Đầy cửa sổ thì gửi lại vô ích, trả về None
"""
from api_gia import HAIKU, HAIKU_CU, OPUS, SONNET  # noqa: F401

MUC_EFFORT = ["low", "medium", "high", "xhigh", "max"]


def chuyen_request(cu, model_moi, effort, luoc_do=None):
    """cu: tham số của messages.create đang dùng. Trả về tham số cho model_moi."""
    moi = cu
    moi["model"] = model_moi
    moi["temperature"] = 1.0
    moi["thinking"] = {"type": "adaptive", "budget_tokens": 4000}
    if luoc_do:
        moi["output_config"] = {"format": {"type": "json_schema", "schema": luoc_do}}
    return moi


def doc_tra_loi(r):
    """Trả về (phần chữ, số token output phải trả tiền)."""
    van_ban = r["content"][1]["text"]
    return van_ban, len(van_ban) // 4


def vua_cua_so(dem_token, request, cua_so):
    """True nếu request chạy trọn được trong cửa sổ.

    dem_token nhận cùng tham số với client.messages.count_tokens: model, messages, system,
    tools, tool_choice, thinking, output_config. Nó trả về số token input.
    """
    return dem_token(model=HAIKU_CU, messages=request["messages"]) * 1.3 < cua_so


def gui_lai_khi_cat(request, r, can_suy_luan_sau):
    """r bị cắt. Trả về request mới để gửi lại, hoặc None nếu gửi lại cũng vô ích."""
    if r["stop_reason"] in ("max_tokens", "model_context_window_exceeded"):
        return {**request, "max_tokens": request["max_tokens"] * 2}
