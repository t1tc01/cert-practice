"""Lời giải lab 4.4: Tìm gốc trong pipeline"""
from datetime import datetime, timezone

NHAN = ["dat_xe", "hong_xe", "mat_chia_khoa", "khac"]


def tim_tai_lieu(kho, thanh_pho, k=2):
    # app đã biết, đừng để model đoán
    dung_noi = [d for d in kho if d["thanh_pho"] == thanh_pho]
    return sorted(dung_noi, key=lambda d: (-d["diem"], d["ma"]))[:k]    # bằng điểm thì xếp theo mã


def tra_loi(model, kho, cau_hoi, thanh_pho):
    tai_lieu = "\n".join(f"[{d['ma']}] {d['chu']}" for d in tim_tai_lieu(kho, thanh_pho))
    return model(f"{tai_lieu}\n\nKhách ở {thanh_pho} hỏi: {cau_hoi}")


def chay_tool_bai_xe(khoi, hoi_bai_xe):
    kq = {"type": "tool_result", "tool_use_id": khoi["id"]}
    try:
        return {**kq, "content": str(hoi_bai_xe(khoi["input"]))}
    except Exception as e:      # "[]" có nghĩa là đã tra và hết xe, nên không được dùng cho lỗi
        return {**kq, "is_error": True,
                "content": f"Không tra được bãi xe. {type(e).__name__}: {e}"}


def luu_phieu(kq_model, db):
    if kq_model["nhan"] not in NHAN:        # cùng một danh sách với prompt
        raise ValueError(f"Nhãn lạ: {kq_model['nhan']!r}")
    db.append({"nhan": kq_model["nhan"]})


def ghep_batch(yeu_cau, ket_qua):
    theo_id = {k["custom_id"]: k["result"] for k in ket_qua}        # batch không hứa giữ thứ tự
    return {y["custom_id"]: theo_id.get(y["custom_id"], {}).get("chu") for y in yeu_cau}


def gio_utc(chuoi):
    gio = datetime.fromisoformat(chuoi)
    if gio.tzinfo is None:
        raise ValueError(f"{chuoi!r} thiếu múi giờ. Gửi lại dạng 2027-01-05T09:00:00+07:00")
    return gio.astimezone(timezone.utc)


def tim_thu_pham(chay, thay_doi):
    tat_ca = set(thay_doi)
    hien_tai = chay(tat_ca)
    khi_hoan = {t: chay(tat_ca - {t}) for t in thay_doi}        # mỗi lần chỉ đổi một thứ
    ten = min(khi_hoan, key=khi_hoan.get)
    return ten if khi_hoan[ten] < hien_tai else None
