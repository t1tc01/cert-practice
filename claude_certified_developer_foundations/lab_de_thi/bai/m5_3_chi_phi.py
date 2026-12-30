"""Lab 5.3: Chi phí, chọn model và phát hành

Tình huống: nền tảng cho thuê nhà có năm tính năng dùng Claude: gợi ý căn hộ, soạn tin đăng,
chat với khách, kiểm duyệt ảnh và tóm tắt hợp đồng. Hoá đơn tháng tăng gấp đôi. Đội đã "tối ưu"
bằng cách bật cache khắp nơi, hạ max_tokens và đổi sang tier rẻ nhất. Hoá đơn vẫn tăng.

Bảng giá được truyền vào dưới dạng dữ liệu, vì giá thật đổi liên tục. Giá trong bài là giá giả:
  {model: {"input", "output", "ghi_5m", "ghi_1h", "doc", "nguong_dai"?, "he_so_dai"?}}
Đơn vị là tiền trên 1 triệu token. Model có "nguong_dai": prompt dài hơn ngưỡng này thì mọi đơn giá
của CẢ request nhân với "he_so_dai".

Việc của bạn: sửa bảy hàm tới khi `python cham.py 5.3` xanh hết. Yêu cầu:
  - tien_theo_loai: mỗi loại token một đơn giá. Batch giảm 50% mọi loại
  - nguon_lon_nhat: đọc log, tìm đúng tính năng và loại token tốn nhiều TIỀN nhất
  - tien_moi_viec_xong: tính cả tiền của những lần làm hỏng
  - chon_don_bay: đòn bẩy phải đụng đúng loại token tốn nhất, và không phạm điều kiện nào của đề
  - chon_model: rẻ nhất tính trên mỗi việc đạt, trong số model đạt CẢ ngưỡng đúng lẫn ngưỡng trễ.
    p95 là mốc mà ít nhất 95% số lần chạy không vượt qua
  - buoc_ke_tiep: lên từng bậc 5, 25, 100. Có nhóm nào tệ đi quá mức cho phép thì về 0
  - can_doi_model: báo sớm những chỗ đang dùng model sắp hoặc đã ngừng, gấp nhất đứng trước.
    Tên ngắn như claude-x-4-5 và tên có ngày như claude-x-4-5-20250101 là cùng một model
"""

LOAI = ("input", "output", "ghi_5m", "ghi_1h", "doc")


def tien_theo_loai(dong, bang_gia):
    """dong: {"model", "batch": bool, và số token của từng LOAI}. Trả về {loại: tiền}."""
    gia = bang_gia[dong["model"]]
    return {loai: dong.get(loai, 0) * gia["input"] / 1_000_000 for loai in LOAI}


def nguon_lon_nhat(log, bang_gia):
    """log: các dòng như trên, thêm "tinh_nang". Trả về (tính năng, loại token) tốn tiền nhất."""
    dong = max(log, key=lambda d: d["input"] + d["output"])
    return dong["tinh_nang"], "input" if dong["input"] > dong["output"] else "output"


def tien_moi_viec_xong(cac_lan):
    """cac_lan: [{"tien", "dat": bool}]. Trả về tiền mỗi việc đạt, None nếu không việc nào đạt."""
    dat = [l for l in cac_lan if l["dat"]]
    return sum(l["tien"] for l in dat) / len(dat)


def chon_don_bay(d):
    """Trả về tập hợp các đòn bẩy nên dùng, lấy từ:
    {"cache", "batch", "doi_tier", "ha_effort", "output_ngan", "ha_max_tokens"}

    d gồm:
      "ton_nhat": "input" hoặc "output"
      "so_lan_dung_lai": phần đầu prompt giống hệt được dùng lại mấy lần khi cache còn sống
      "co_nguoi_cho": có ai đang chờ kết quả không
      "output_thua": có phần sinh ra mà không ai dùng
      "effort_thap_van_dat", "tier_re_van_dat": kết quả eval trên tập có nhãn
      "giu_cach_viet": không được đổi cách model viết (model, effort, prompt giữ nguyên)
    """
    don_bay = {"cache", "batch"}
    if d["ton_nhat"] == "output":
        don_bay.add("ha_max_tokens")
    return don_bay


def chon_model(ket_qua, nguong_dung, p95_toi_da_ms):
    """ket_qua: {model: [{"dat": bool, "ms", "tien"}]}. Trả về tên model, None nếu không có."""
    def trung_binh(model, truong):
        return sum(l[truong] for l in ket_qua[model]) / len(ket_qua[model])
    dat = [m for m in ket_qua if trung_binh(m, "ms") <= p95_toi_da_ms]
    return min(dat, key=lambda m: trung_binh(m, "tien"))


def buoc_ke_tiep(phan_tram, cu, moi, giam_toi_da=0.02, so_mau_toi_thieu=200):
    """cu, moi: {nhóm: {"dung", "tong"}}. phan_tram: mức đang chạy, là 5, 25 hoặc 100.

    Trả về mức kế tiếp. Chưa đủ so_mau_toi_thieu ở một nhóm nào đó thì đứng yên ở mức hiện tại.
    """
    def ty_le(so_lieu):
        return sum(n["dung"] for n in so_lieu.values()) / sum(n["tong"] for n in so_lieu.values())
    return 100 if ty_le(moi) >= ty_le(cu) - giam_toi_da else phan_tram


def can_doi_model(cau_hinh, lich_ngung, hom_nay, bao_truoc_ngay=90):
    """cau_hinh: {dịch vụ: model}. lich_ngung: {model: ngày ngừng (datetime.date)}.

    Trả về [(dịch vụ, model, số ngày còn lại)]. Đã ngừng rồi thì số ngày là số âm.
    """
    return [(dv, m, 0) for dv, m in cau_hinh.items() if m in lich_ngung and lich_ngung[m] < hom_nay]
