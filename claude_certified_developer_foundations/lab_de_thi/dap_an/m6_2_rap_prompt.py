"""Lời giải lab 6.2: Ráp prompt"""
from xml.sax.saxutils import escape


def mau_thuan(luat):
    def cung_luc(a, b):
        return a["khi"] == b["khi"] or "luon" in (a["khi"], b["khi"])

    return [(a["id"], b["id"]) for i, a in enumerate(luat) for b in luat[i + 1:]
            if a["ve"] == b["ve"] and a["lam"] != b["lam"] and cung_luc(a, b)]


def viet_luat(l):
    khi = "" if l["khi"] == "luon" else f"Khi {l['khi']}: "
    return f"{khi}{l['lam']}, vì {l['vi_sao']}."       # biết lý do thì model tự suy ra phần còn lại


def chon_vi_du(kho, cac_nhan, moi_nhan=2):
    theo_nhan = []
    for nhan in cac_nhan:
        chon = {}
        for v in kho:
            if v["nhan"] == nhan and not v["that"]:
                chon.setdefault(v["loai_hang"], v)      # mỗi loại hàng một ví dụ
        if len(chon) < moi_nhan:
            raise ValueError(f"Nhãn {nhan!r} chưa đủ {moi_nhan} ví dụ khác loại hàng")
        theo_nhan.append(list(chon.values())[:moi_nhan])
    return [v for vong in zip(*theo_nhan) for v in vong]    # xen kẽ các nhãn


def rap(luat, vi_du, tai_lieu, cau_hoi, hom_nay):
    if mau_thuan(luat):
        raise ValueError(f"Sửa các luật chọi nhau trước: {mau_thuan(luat)}")
    cac_luat = "\n".join(viet_luat(l) for l in luat)
    mau = "\n".join(f"<example>\n{escape(v['chu'])}\nNhãn: {v['nhan']}\n</example>" for v in vi_du)
    so_tay = "\n".join(
        f"<document>\n<source>{escape(t['ten'])}</source>\n"
        f"<document_content>\n{escape(t['chu'])}\n</document_content>\n</document>"
        for t in tai_lieu)
    return {
        # Không có gì thay đổi theo request ở đây, kể cả ngày
        "system": f"Bạn là trợ lý kỹ thuật sân khấu.\n{cac_luat}\n<examples>\n{mau}\n</examples>",
        "messages": [{"role": "user", "content":
                      f"<documents>\n{so_tay}\n</documents>\n\nHôm nay là {hom_nay}.\n"
                      f"<cau_hoi>{escape(cau_hoi)}</cau_hoi>"}],
    }
