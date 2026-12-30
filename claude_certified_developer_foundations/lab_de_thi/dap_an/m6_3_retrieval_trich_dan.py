"""Lời giải lab 6.3: Tìm tài liệu và trích nguồn"""
import math
import re


def tach_tu(s):
    return re.findall(r"\w+(?:-\w+)*", s.lower())       # giữ nguyên mã như ts-4107


def chu_lap_chi_muc(doan):
    # ghép bối cảnh trước khi lập chỉ mục
    return " ".join([doan["may"], doan["muc"], *doan["buoc"]])


def bm25(cau_hoi, cac_chu, k1=1.5, b=0.75):
    tach = [tach_tu(c) for c in cac_chu]
    dai_tb = sum(map(len, tach)) / len(tach) or 1
    diem = [0.0] * len(tach)
    for tu in dict.fromkeys(tach_tu(cau_hoi)):
        co = sum(tu in t for t in tach)
        idf = math.log(1 + (len(tach) - co + 0.5) / (co + 0.5))
        for i, t in enumerate(tach):
            n = t.count(tu)
            diem[i] += idf * n * (k1 + 1) / (n + k1 * (1 - b + b * len(t) / dai_tb))
    return diem


def tim(cau_hoi, kho, quyen, rerank, k=2, ung_vien=50):
    kho = [d for d in kho if d["quyen"] in quyen]       # lọc quyền trước khi xếp hạng
    if not kho:
        return []
    diem = bm25(cau_hoi, [chu_lap_chi_muc(d) for d in kho])
    khop = sorted((-x, d["ma"], i) for i, (x, d) in enumerate(zip(diem, kho)) if x > 0)
    rong = [kho[i] for _, _, i in khop[:ung_vien]]      # lấy rộng, rồi mới chấm kỹ và cắt còn k
    cham = {d["ma"]: rerank(cau_hoi, d) for d in rong}
    return sorted(rong, key=lambda d: (-cham[d["ma"]], d["ma"]))[:k]


def khoi_gui_model(cau_hoi, cac_doan):
    if not cac_doan:
        return [{"type": "text", "text": "Không tìm thấy tài liệu nào phù hợp. Hãy nói với thợ là "
                                         f"không tìm thấy, đừng tự suy ra cách sửa.\n\n{cau_hoi}"}]
    khoi = [{"type": "search_result", "source": d["ma"], "title": f"{d['may']}: {d['muc']}",
             "content": [{"type": "text", "text": b} for b in d["buoc"]],   # Claude trích trọn khối
             # bật cho mọi khối hoặc không khối nào
             "citations": {"enabled": True}} for d in cac_doan]
    return khoi + [{"type": "text", "text": cau_hoi}]


def y_can_nguoi_xem(cac_y, cac_doan):
    def gon(s):
        return " ".join(s.split()).casefold()

    def so(s):
        return set(re.findall(r"\d+(?:[.,]\d+)*", s))

    nguon = {d["ma"]: gon(" ".join(d["buoc"])) for d in cac_doan}

    def co_can_cu(y):
        trich = gon(y["trich"])
        return bool(trich) and trich in nguon.get(y["ma"], "") and so(y["y"]) <= so(trich)

    return [y for y in cac_y if not co_can_cu(y)]


def gia_dien(ma_tram, chi_muc_dem_qua, hoi_he_thong):
    # có nguồn sống thì hỏi thẳng, số của đêm qua còn tệ hơn báo lỗi
    return hoi_he_thong(ma_tram)
