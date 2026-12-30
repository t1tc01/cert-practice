"""Lời giải lab 4.2: Chọn và kiểm chứng grader"""
import copy
import re


def _gia_tri(s):
    m = re.search(r"-?\d[\d.]*(?:,\d+)?", s)
    if not m:
        return None
    so = float(m.group().rstrip(".").replace(".", "").replace(",", "."))
    duoi = s[m.end():].lower().lstrip()
    for don_vi, he_so in (("%", 0.01), ("triệu", 1e6), ("nghìn", 1e3)):
        if duoi.startswith(don_vi):
            so *= he_so
    return so


def so_khop(bai, dap_an):
    a, b = _gia_tri(bai), _gia_tri(dap_an)
    return a is not None and b is not None and abs(a - b) <= 1e-9 * max(1, abs(b))


def cham_tin(tin, ma_ve, nguon, judge, tieu_chi):
    # Đếm được thì code đếm: nhanh, miễn phí, không bao giờ nhầm
    diem = {"co_ma_ve": "dat" if ma_ve in tin else "khong_dat",
            "toi_da_60_tu": "dat" if len(tin.split()) <= 60 else "khong_dat"}
    for ten, cau_hoi in tieu_chi.items():       # mỗi tiêu chí một lần gọi, nên không lây sang nhau
        kq = judge(f"<nguon>{nguon}</nguon>\n<bai>{tin}</bai>\nTiêu chí: {cau_hoi}\n"
                   "Trả lời đúng một từ: dat, khong_dat, hoặc khong_ro nếu thiếu thông tin.")
        kq = kq.strip().lower()
        diem[ten] = kq if kq in ("dat", "khong_dat") else "khong_ro"
    return diem


def soat_judge(cac_bai, nguoi_cham, judge):
    # người chỉ thấy bài, không thấy điểm của judge
    nguoi = [nguoi_cham(bai) for bai in cac_bai]
    may = [judge(bai) for bai in cac_bai]
    hong = [m for n, m in zip(nguoi, may) if n == "khong_dat"]
    return {"dong_y": sum(n == m for n, m in zip(nguoi, may)) / len(cac_bai),
            "bat_duoc_bai_hong": hong.count("khong_dat") / len(hong) if hong else None}


def cham_doi_ve(db, ca, cau_cuoi, cac_lenh):
    # Hỏi database, không hỏi agent
    ve = [v for v in db["ve"] if v["khach"] == ca["khach"] and v["con_hieu_luc"]]
    email = [e for e in db["email"] if e["khach"] == ca["khach"]]
    return len(ve) == 1 and ve[0]["chuyen"] == ca["chuyen_mong_doi"] and len(email) == 1


def chay_cac_lan(agent, cham, ban_goc, so_lan):
    ket_qua = []
    for _ in range(so_lan):
        moi_truong = copy.deepcopy(ban_goc)     # copy nông vẫn dùng chung các dict bên trong
        agent(moi_truong)
        ket_qua.append(cham(moi_truong))
    return ket_qua


def ket_luan(agent, loi_giai_mau, cham, ban_goc, so_lan=5):
    if not all(chay_cac_lan(loi_giai_mau, cham, ban_goc, 1)):
        return "de_hong"        # lời giải đúng mà còn trượt thì lỗi ở đề hoặc grader
    return "dat" if all(chay_cac_lan(agent, cham, ban_goc, so_lan)) else "agent_truot"
