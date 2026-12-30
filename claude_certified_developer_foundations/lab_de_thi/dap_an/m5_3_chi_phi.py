"""Lời giải lab 5.3: Chi phí, chọn model và phát hành"""
import math
import re
from collections import Counter

LOAI = ("input", "output", "ghi_5m", "ghi_1h", "doc")


def tien_theo_loai(dong, bang_gia):
    gia = bang_gia[dong["model"]]
    # Độ dài prompt gồm cả token đọc và ghi cache, không chỉ input_tokens
    dai = sum(dong.get(loai, 0) for loai in LOAI if loai != "output")
    he_so = gia["he_so_dai"] if dai > gia.get("nguong_dai", math.inf) else 1
    if dong.get("batch"):
        he_so *= 0.5
    return {loai: dong.get(loai, 0) * gia[loai] * he_so / 1_000_000 for loai in LOAI}


def nguon_lon_nhat(log, bang_gia):
    tong = Counter()                    # cộng TIỀN qua mọi request, không nhìn từng request
    for dong in log:
        for loai, tien in tien_theo_loai(dong, bang_gia).items():
            tong[dong["tinh_nang"]] += tien
            tong[dong["tinh_nang"], loai] += tien
    tinh_nang = max({d["tinh_nang"] for d in log}, key=lambda t: tong[t])
    return tinh_nang, max(LOAI, key=lambda loai: tong[tinh_nang, loai])


def tien_moi_viec_xong(cac_lan):
    so_dat = sum(l["dat"] for l in cac_lan)
    return sum(l["tien"] for l in cac_lan) / so_dat if so_dat else None


def chon_don_bay(d):
    don_bay = set()
    if d["ton_nhat"] == "input" and d["so_lan_dung_lai"] >= 1:
        don_bay.add("cache")            # chỉ giảm input, và chỉ khi có lần đọc lại
    if not d["co_nguoi_cho"]:
        don_bay.add("batch")            # giảm cả input lẫn output, không đổi câu chữ
    if not d["giu_cach_viet"]:
        if d["tier_re_van_dat"]:
            don_bay.add("doi_tier")
        if d["ton_nhat"] == "output" and d["output_thua"]:
            don_bay.add("output_ngan")
        if d["ton_nhat"] == "output" and d["effort_thap_van_dat"]:
            don_bay.add("ha_effort")
    return don_bay                      # hạ max_tokens chỉ cắt ngang câu trả lời, không tiết kiệm


def _p95(so):
    return sorted(so)[math.ceil(0.95 * len(so)) - 1]


def chon_model(ket_qua, nguong_dung, p95_toi_da_ms):
    dat = {}
    for model, lan in ket_qua.items():
        ty_le = sum(l["dat"] for l in lan) / len(lan)
        if ty_le >= nguong_dung and _p95([l["ms"] for l in lan]) <= p95_toi_da_ms:
            dat[model] = tien_moi_viec_xong(lan)
    return min(dat, key=dat.get) if dat else None


def buoc_ke_tiep(phan_tram, cu, moi, giam_toi_da=0.02, so_mau_toi_thieu=200):
    du_mau = True
    for nhom, n in cu.items():          # so TỪNG nhóm: trung bình chung giấu mất nhóm nhỏ
        m = moi.get(nhom, {"dung": 0, "tong": 0})
        if m["tong"] < so_mau_toi_thieu:
            du_mau = False
        elif m["dung"] / m["tong"] < n["dung"] / n["tong"] - giam_toi_da:
            return 0
    return {5: 25, 25: 100, 100: 100}[phan_tram] if du_mau else phan_tram


def can_doi_model(cau_hinh, lich_ngung, hom_nay, bao_truoc_ngay=90):
    def ten_ngan(model):
        return re.sub(r"-\d{8}$", "", model)

    ngay_ngung = {ten_ngan(m): ngay for m, ngay in lich_ngung.items()}
    ds = [(dv, m, (ngay_ngung[ten_ngan(m)] - hom_nay).days)
          for dv, m in cau_hinh.items() if ten_ngan(m) in ngay_ngung]
    return sorted((x for x in ds if x[2] <= bao_truoc_ngay), key=lambda x: x[2])
