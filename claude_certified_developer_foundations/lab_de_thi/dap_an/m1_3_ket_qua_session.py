"""Lời giải lab 1.3: Kết quả lần chạy và session"""
import json

GIOI_HAN = {"max_turns": 30}
CHAM_TRAN = ("error_max_turns", "error_max_budget_usd")


def chay(query, prompt, options, luu_phien=lambda ma: None):
    kq = ("loi", None)                  # không thấy tin result nào thì cũng là lỗi
    try:
        for tin in query(prompt, {**GIOI_HAN, **options}):
            if tin["type"] != "result":
                continue                # chữ giữa đường chưa phải câu trả lời
            luu_phien(tin["session_id"])        # có ở mọi subtype, kể cả khi lỗi
            if tin["subtype"] == "success" and not tin["is_error"]:
                kq = "xong", tin["result"]
            elif tin["subtype"] in CHAM_TRAN:
                kq = "do_dang", None
    except Exception:
        pass                            # query ném lỗi SAU khi đã đưa ra kết quả, giữ nguyên kq
    return kq


def tra_loi_khach(query, phien, ma_khach, tin_nhan):
    options = {"resume": phien[ma_khach]} if ma_khach in phien else {}
    return chay(query, tin_nhan, options, lambda ma: phien.update({ma_khach: ma}))


def dich_ho_so(query, ds_ho_so, thu_muc, quy_uoc):
    so = thu_muc / "tien_do.json"       # tiến độ nằm trên đĩa, không nằm trong hội thoại
    da_xong = json.loads(so.read_text(encoding="utf-8")) if so.exists() else []
    for ho_so in ds_ho_so:
        if ho_so in da_xong:
            continue
        # Không resume: hồ sơ trước không lây sang hồ sơ sau. system_prompt có mặt ở mọi request
        trang_thai, _ = chay(query, f"Dịch hồ sơ {ho_so}",
                             {"cwd": str(thu_muc), "system_prompt": quy_uoc})
        if trang_thai == "xong":
            da_xong.append(ho_so)
            so.write_text(json.dumps(da_xong), encoding="utf-8")    # ghi ngay sau mỗi hồ sơ
    return [h for h in ds_ho_so if h in da_xong]
