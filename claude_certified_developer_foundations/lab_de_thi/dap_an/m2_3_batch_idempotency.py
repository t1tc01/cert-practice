"""Lời giải lab 2.3: Batch và chống làm trùng"""
import json


def chia_ket_qua(ma_phieu, ket_qua):
    ra = {"xong": {}, "gui_lai": [], "can_sua": [], "da_huy": []}
    for kq in ket_qua:
        ma, r = kq["custom_id"], kq["result"]       # thứ tự trả về không theo thứ tự gửi
        if r["type"] == "succeeded" and r["message"]["stop_reason"] == "max_tokens":
            ra["can_sua"].append(ma)                # câu cụt, gửi y nguyên thì lại cụt
        elif r["type"] == "succeeded":
            ra["xong"][ma] = "".join(
                k["text"] for k in r["message"]["content"] if k["type"] == "text")
        elif r["type"] == "canceled":
            ra["da_huy"].append(ma)
        elif r["type"] == "errored" and r["error"]["error"]["type"] == "invalid_request_error":
            ra["can_sua"].append(ma)
        else:                                       # lỗi máy chủ, hoặc expired sau 24 giờ
            ra["gui_lai"].append(ma)
    return ra


def lay_tom_tat(batches, batch_id, ma_phieu, kho, ngu):
    if batch_id not in kho:                         # API chỉ giữ kết quả 29 ngày
        # "canceling" chưa phải là kết thúc, vẫn còn kết quả đang về
        while batches.retrieve(batch_id)["processing_status"] != "ended":
            ngu(60)
        kho[batch_id] = chia_ket_qua(ma_phieu, list(batches.results(batch_id)))
    return kho[batch_id]


def mua_vat_tu(cong, lan_bam, tham_so):
    # Key gắn với lần bấm, nên gọi lại vẫn là key đó. Key do Claude điền thì mỗi lần một khác
    return cong.tru_tien(tham_so["mon"], tham_so["so_tien"], f"mua-{lan_bam['ma']}")


def xin_duyet(khoi, so_phieu, dat_hang):
    ma_phieu = f"PD-{len(so_phieu) + 1}"
    so_phieu[ma_phieu] = {"input": khoi["input"], "da_dat": False}
    # Mọi tool_use cần tool_result ở message ngay sau, nên trả luôn trạng thái chờ
    return {"type": "tool_result", "tool_use_id": khoi["id"],
            "content": json.dumps({"trang_thai": "cho_duyet", "ma_phieu": ma_phieu,
                                   "ghi_chu": "CHƯA đặt. Đừng nói với khách là đã xong."},
                                  ensure_ascii=False)}


def quan_ly_duyet(ma_phieu, so_phieu, dat_hang):
    phieu = so_phieu[ma_phieu]
    if not phieu["da_dat"]:
        dat_hang(phieu["input"])
        phieu["da_dat"] = True
