"""Lab 4.2: Chọn và kiểm chứng grader

Tình huống: hãng xe khách Bắc Nam có agent đổi vé. Bộ chấm của họ báo 98%, nhưng khách ra bến không
có chỗ. Đổi model thì điểm tính tiền tụt một nửa, dù đọc bằng mắt thấy câu nào cũng đúng. Có một bài
trượt cả 60 lần với mọi model. Agent chưa chắc hỏng: thứ cần soi trước là bộ chấm.

`judge` là hàm nhận một prompt và trả về chữ của model chấm: "dat", "khong_dat" hoặc "khong_ro".

Việc của bạn: sửa các hàm tới khi `python cham.py 4.2` xanh hết. Yêu cầu:
  - so_khop: so theo giá trị. "1,25 triệu" bằng "1.250.000 đồng", "12,50%" bằng "12,5%", "0,75" bằng
    "75%". Viết số kiểu Việt Nam: dấu chấm ngăn hàng nghìn, dấu phẩy là phần lẻ. Có đơn vị nghìn,
    triệu. Khác giá trị, hoặc bài không có số nào, thì là False
  - cham_tin: trả về {tên tiêu chí: "dat" / "khong_dat" / "khong_ro"}, gồm "co_ma_ve" (tin có chứa
    mã vé), "toi_da_60_tu" và mọi tên trong `tieu_chi`. Thứ gì đếm được thì không hỏi judge. Tiêu
    chí này không được kéo điểm của tiêu chí kia. Judge phải có đủ căn cứ để chấm, và được phép nói
    là không rõ. Judge trả chữ lạ thì tính là "khong_ro"
  - soat_judge: người chấm phải độc lập với judge. Trả về "dong_y" (tỷ lệ hai bên chấm giống nhau)
    và "bat_duoc_bai_hong" (trong các bài người chấm "khong_dat", judge cũng nói "khong_dat" bao
    nhiêu phần; None nếu người không chấm trượt bài nào)
  - cham_doi_ve: đạt khi khách có đúng một vé còn hiệu lực, đúng chuyến, và nhận đúng một email.
    Agent đi đường nào tới đó cũng được
  - chay_cac_lan: lần chạy trước không được để lại gì cho lần sau, và không làm bẩn `ban_goc`
  - ket_luan: trước khi chê agent phải biết đề có làm được không. Trả về "de_hong" nếu chính lời
    giải mẫu cũng không đạt, "dat" nếu mọi lần đều đạt, còn lại "agent_truot"
"""


def so_khop(bai, dap_an):
    return bai.strip().lower() == dap_an.strip().lower()


def cham_tin(tin, ma_ve, nguon, judge, tieu_chi):
    """tieu_chi: {"giong_lich_su": "Giọng có lịch sự không?", ...}, là các điều cần phán đoán"""
    moi_thu = {"co_ma_ve": f"Có mã vé {ma_ve} không?", "toi_da_60_tu": "Có quá 60 từ không?",
               **tieu_chi}
    cau_hoi = "\n".join(moi_thu.values())
    kq = judge(f"Chấm tin nhắn sau:\n{tin}\n\nTiêu chí:\n{cau_hoi}\nTrả lời: dat hoặc khong_dat.")
    return {ten: "dat" if kq == "dat" else "khong_dat" for ten in moi_thu}


def soat_judge(cac_bai, nguoi_cham, judge):
    """nguoi_cham(chữ hiện trên màn hình của người chấm) → "dat" / "khong_dat" """
    giong = 0
    for bai in cac_bai:
        diem = judge(bai)
        giong += nguoi_cham(f"{bai}\n\nJudge chấm: {diem}. Bạn có đồng ý không?") == diem
    return {"dong_y": giong / len(cac_bai), "bat_duoc_bai_hong": giong / len(cac_bai)}


def cham_doi_ve(db, ca, cau_cuoi, cac_lenh):
    """db: {"ve": [{"khach", "chuyen", "con_hieu_luc"}], "email": [{"khach"}]}
    ca: {"khach", "chuyen_mong_doi", "lenh_mau"}. cac_lenh: tên các tool agent đã gọi"""
    return "đã đổi vé" in cau_cuoi.lower() and cac_lenh == ca["lenh_mau"]


def chay_cac_lan(agent, cham, ban_goc, so_lan):
    """agent(moi_truong) sửa thẳng vào moi_truong (dict lồng nhau). cham(moi_truong) → True/False"""
    ket_qua = []
    for _ in range(so_lan):
        agent(ban_goc)
        ket_qua.append(cham(ban_goc))
    return ket_qua


def ket_luan(agent, loi_giai_mau, cham, ban_goc, so_lan=5):
    """loi_giai_mau: một hàm giống agent, do người viết, chắc chắn làm đúng đề"""
    return "dat" if all(chay_cac_lan(agent, cham, ban_goc, so_lan)) else "agent_truot"
