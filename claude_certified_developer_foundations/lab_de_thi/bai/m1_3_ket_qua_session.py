"""Lab 1.3: Kết quả lần chạy và session

Tình huống: một công ty dịch thuật dùng Claude Agent SDK cho hai việc: chat với khách, và dịch
hàng loạt hồ sơ vào ban đêm. Khách A đọc được chuyện của khách B, có bản dịch chỉ là câu "Tôi sẽ
xem tiếp trang 9", và đêm qua máy khởi động lại nên agent dịch lại từ hồ sơ đầu tiên.

query(prompt, options) sinh ra từng tin nhắn. SDK thật dùng `async for`, ở đây dùng `for` cho gọn.
Tin nhắn là dict, tên trường giống SDK:
    {"type": "assistant", "text": ...}
    {"type": "result", "subtype": ..., "is_error": ..., "result": ..., "session_id": ...}
options là dict các tuỳ chọn viết theo Python: resume, max_turns, system_prompt, cwd...
Giống SDK thật: khi lần chạy kết thúc bằng lỗi, query đưa ra tin "result" rồi mới ném exception.

Việc của bạn: sửa code tới khi `python cham.py 1.3` xanh hết. Yêu cầu:
  - tra_loi_khach trả về (trang_thai, chu). "xong" kèm câu trả lời khi agent thật sự làm xong.
    "do_dang" kèm None khi chạm giới hạn số lượt hoặc chi phí. Còn lại là "loi" kèm None
  - app không sập khi query ném exception
  - mỗi khách có hội thoại riêng. Lần sau nhắn thì đi tiếp đúng hội thoại đó, kể cả sau khi dở dang
  - mọi lần chạy đều có giới hạn cứng
  - dich_ho_so: mỗi hồ sơ một hội thoại riêng. Quy ước vẫn có mặt sau khi context bị tóm tắt
  - dich_ho_so trả về danh sách hồ sơ đã dịch xong. Máy tắt giữa chừng rồi chạy lại cùng thu_muc
    thì chỉ làm những hồ sơ chưa xong
"""


def chay(query, prompt, options):
    chu = None
    for tin in query(prompt, options):
        if tin["type"] == "assistant":
            chu = tin["text"]
    return "xong", chu


def tra_loi_khach(query, phien, ma_khach, tin_nhan):
    """phien: dict {ma_khach: session_id}, ở app thật là một bảng trong database."""
    return chay(query, tin_nhan, {"continue_conversation": True})


def dich_ho_so(query, ds_ho_so, thu_muc, quy_uoc):
    """thu_muc: Path tới thư mục làm việc, còn nguyên sau khi máy khởi động lại."""
    da_xong = []
    chay(query, f"Quy ước cho cả phiên: {quy_uoc}", {"cwd": str(thu_muc)})
    for ho_so in ds_ho_so:
        chay(query, f"Dịch hồ sơ {ho_so}", {"cwd": str(thu_muc), "continue_conversation": True})
        da_xong.append(ho_so)
    return da_xong
