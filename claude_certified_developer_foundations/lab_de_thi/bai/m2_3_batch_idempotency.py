"""Lab 2.3: Batch và chống làm trùng

Tình huống: một bảo tàng dùng Message Batches để tóm tắt hàng nghìn phiếu hiện vật mỗi đêm, và có
agent mua vật tư đóng gói. Sáng nay tóm tắt nằm nhầm phiếu, hoá đơn API gấp đôi, và nhà cung cấp
giao hai thùng giấy cho một lần mua.

Việc của bạn: sửa code tới khi `python cham.py 2.3` xanh hết. Yêu cầu:
  - chia_ket_qua: tóm tắt nằm đúng phiếu, và mỗi phiếu chưa có tóm tắt nằm đúng một nhóm
        gui_lai: gửi lại y nguyên có thể thành công
        can_sua: phải sửa request trước (kể cả câu trả lời bị cắt vì chạm max_tokens)
        da_huy:  bị huỷ trước khi chạy, để người quyết định
  - lay_tom_tat: chỉ đọc kết quả khi batch đã kết thúc hẳn. Lấy được rồi thì lần sau, kể cả hai
    tháng sau, vẫn có mà không cần hỏi API
  - mua_vat_tu: một lần bấm xác nhận chỉ trừ tiền một lần, dù bị gọi lại bao nhiêu lần.
    Hai lần bấm là hai đơn, kể cả khi mua cùng một món
  - xin_duyet: chưa duyệt thì chưa đặt. Vẫn trả ngay tool_result có content là chuỗi JSON
    {"trang_thai": "cho_duyet", "ma_phieu": ...} để hội thoại đi tiếp
  - quan_ly_duyet: quản lý bấm Duyệt hai lần thì vẫn chỉ đặt một đơn
"""
import json
import uuid


def chia_ket_qua(ma_phieu, ket_qua):
    """ma_phieu: danh sách mã đã gửi, dùng làm custom_id.
    ket_qua: danh sách {"custom_id", "result": {"type", "message" hoặc "error"}}.
    Trả về {"xong": {mã: chữ}, "gui_lai": [mã], "can_sua": [mã], "da_huy": [mã]}"""
    ra = {"xong": {}, "gui_lai": [], "can_sua": [], "da_huy": []}
    for ma, kq in zip(ma_phieu, ket_qua):
        r = kq["result"]
        if r["type"] == "succeeded":
            ra["xong"][ma] = r["message"]["content"][0]["text"]
        else:
            ra["gui_lai"].append(ma)
    return ra


def lay_tom_tat(batches, batch_id, ma_phieu, kho, ngu):
    """batches: retrieve(id) và results(id), giống client.messages.batches của SDK.
    kho: dict bền vững của bảo tàng {batch_id: kết quả của chia_ket_qua}. ngu(giây): chờ."""
    while batches.retrieve(batch_id)["processing_status"] == "in_progress":
        ngu(60)
    return chia_ket_qua(ma_phieu, list(batches.results(batch_id)))


def mua_vat_tu(cong, lan_bam, tham_so):
    """cong.tru_tien(mon, so_tien, key): cổng thanh toán, chỉ trừ một lần cho mỗi key.
    Cổng có thể ném TimeoutError SAU khi đã trừ tiền. App sẽ gọi lại cả hàm này.
    lan_bam: {"ma": ...} do backend tạo khi nhân viên bấm Xác nhận. tham_so: input Claude điền."""
    key = tham_so.get("idempotency_key") or str(uuid.uuid4())
    return cong.tru_tien(tham_so["mon"], tham_so["so_tien"], key)


def xin_duyet(khoi, so_phieu, dat_hang):
    """khoi: khối tool_use. so_phieu: dict bền vững {ma_phieu: {...}}, bạn tự chọn nội dung.
    dat_hang(input): đặt hàng thật. Trả về khối tool_result."""
    dat_hang(khoi["input"])
    ma_phieu = f"PD-{len(so_phieu) + 1}"
    so_phieu[ma_phieu] = {"input": khoi["input"]}
    return {"type": "tool_result", "tool_use_id": khoi["id"],
            "content": json.dumps({"trang_thai": "da_duyet", "ma_phieu": ma_phieu})}


def quan_ly_duyet(ma_phieu, so_phieu, dat_hang):
    """Chạy khi quản lý bấm Duyệt, có thể là sáng hôm sau."""
    dat_hang(so_phieu[ma_phieu]["input"])
