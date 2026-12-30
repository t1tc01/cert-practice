"""Lab 2.4: Lỗi, giới hạn và phát hành từng phần

Tình huống: một app dịch thực đơn cho nhà hàng, giờ trưa đông nhất. Hôm API quá tải, app dội gấp
mấy lần số request bình thường. Hôm hết ngân sách tháng, nó gửi lại suốt đêm mà không ai biết. Và
bản prompt mới có điểm trung bình cao hơn đã bỏ sót cảnh báo dị ứng ở hàng trăm món.

`client` giống client của SDK: tự thử lại 2 lần, đổi được bằng client.with_options(max_retries=n).
Lỗi là LoiApi: status_code, type, message, headers (tên viết thường), details.

Việc của bạn: sửa code tới khi `python cham.py 2.4` xanh hết. Yêu cầu:
  - phan_loai trả về
        "thu_lai":     lỗi tạm thời, gửi lại y nguyên có thể thành công
        "sua_request": nội dung request sai, gửi lại y nguyên vẫn hỏng
        "bao_nguoi":   chuyện khoá, quyền, tiền, hoặc máy chủ bảo đừng thử lại
  - goi_claude: chỉ thử lại lỗi "thu_lai". Tính cả phần SDK tự làm, tối đa 4 request tới máy chủ.
    Hết lượt thì ném lỗi cuối ra ngoài
  - máy chủ nói phải chờ bao lâu thì chờ ít nhất chừng đó. Không nói thì chờ lâu dần, và các máy
    cùng gặp lỗi không gửi lại cùng một lúc
  - doc_luong: "du" là True chỉ khi câu trả lời đã về trọn vẹn
  - xet_canary: có nhóm đủ số ca mà điểm tụt quá ngưỡng thì "quay_lui". Nếu không, còn nhóm
    chưa đủ số ca thì "cho_them". Còn lại là "mo_rong"
"""
from api_gia import LoiApi


def phan_loai(loi):
    if loi.status_code < 429:
        return "sua_request"
    return "thu_lai"


def goi_claude(client, request, ngu):
    """ngu(giây): chờ. Trả về response."""
    for lan in range(5):
        try:
            return client.messages.create(**request)
        except LoiApi as loi:
            if phan_loai(loi) != "thu_lai" or lan == 4:
                raise
            ngu(1)


def doc_luong(cac_event):
    """cac_event: các event SSE đã parse. Trả về {"chu": ..., "du": True hoặc False}"""
    chu = ""
    for ev in cac_event:
        if ev["type"] == "content_block_delta" and ev["delta"]["type"] == "text_delta":
            chu += ev["delta"]["text"]
    return {"chu": chu, "du": True}


def xet_canary(so_lieu, nguong_tut=0.03, so_ca_toi_thieu=200):
    """so_lieu: {nhóm: {"cu": điểm bản cũ, "moi": điểm bản mới, "so_ca": số ca của bản mới}}
    Điểm từ 0 tới 1. Trả về "quay_lui", "cho_them" hoặc "mo_rong"."""
    tong = sum(n["so_ca"] for n in so_lieu.values())
    cu = sum(n["cu"] * n["so_ca"] for n in so_lieu.values()) / tong
    moi = sum(n["moi"] * n["so_ca"] for n in so_lieu.values()) / tong
    return "quay_lui" if cu - moi > nguong_tut else "mo_rong"
