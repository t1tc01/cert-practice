"""Lời giải lab 4.1: Đo đúng điều bạn sợ"""


def recall_trong_suc(ca, suc_soat):
    tong_gia = sum(c["gia"] for c in ca)
    if not tong_gia:
        return None
    duoc_xem = sorted(ca, key=lambda c: -c["diem"])[:suc_soat]      # tin ngoài sức soát coi như lọt
    return sum(c["gia"] for c in duoc_xem) / tong_gia


def ty_le_go_oan(ca):
    bi_go = [c for c in ca if c["bot"] == "go"]     # lời than là về tin bị gỡ, nên đó là mẫu số
    if not bi_go:
        return None
    return sum(c["nguoi"] != "go" for c in bi_go) / len(bi_go)


def duoc_phat_hanh(ket_qua, nguong):
    for nhom, can in nguong.items():
        dat = [k["dat"] for k in ket_qua if k["nhom"] == nhom]
        if not dat or sum(dat) / len(dat) < can:    # bộ một phía không nói gì về phía còn lại
            return False
    return True


def chia_bo(ca, vi_du_trong_prompt, ty_le_giu_rieng=0.3):
    def gon(s):
        return " ".join(s.split()).casefold()

    da_lo = {gon(v) for v in vi_du_trong_prompt}
    goc_lo = {c["goc"] for c in ca if gon(c["chu"]) in da_lo}
    goc_sach = sorted({c["goc"] for c in ca} - goc_lo)      # chia theo tin gốc, thứ tự cố định
    so_giu = max(1, round(len(goc_sach) * ty_le_giu_rieng))
    giu = set(goc_sach[:so_giu])
    return [c for c in ca if c["goc"] not in giu], [c for c in ca if c["goc"] in giu]


def do_on_dinh(cac_lan):
    return sum(all(lan) for lan in cac_lan.values()) / len(cac_lan)


def cong_ci(truoc, sau, max_tut=0.02):
    cu = {c["id"]: c["dat"] for c in truoc if c["bo"] == "hoi_quy"}
    moi = {c["id"]: c["dat"] for c in sau if c["bo"] == "hoi_quy"}
    if set(cu) - set(moi):          # bớt ca hỏng khỏi bộ cũng làm điểm đẹp lên
        return 1
    if not cu:
        return 0
    tut = sum(cu.values()) / len(cu) - sum(moi[i] for i in cu) / len(cu)
    return 1 if tut > max_tut else 0
