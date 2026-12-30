from datetime import date

from khung import BoCa, bang, dung

ca = BoCa("Chi phí, chọn model và phát hành")
BAI = "05_model_selection_optimization.md"

# Giá GIẢ, chọn số tròn cho dễ nhẩm
GIA = {"to": {"input": 10, "output": 50, "ghi_5m": 12.5, "ghi_1h": 20, "doc": 1},
       "nho": {"input": 1, "output": 5, "ghi_5m": 1.25, "ghi_1h": 2, "doc": 0.1,
               "nguong_dai": 100_000, "he_so_dai": 5}}


def gan(that, mong, goi_y):
    dung(that is not None and abs(that - mong) < 1e-9, f"nhận được {that}, cần {mong}. {goi_y}")


def tong(b, **dong):
    return sum(b.tien_theo_loai({"batch": False, **dong}, GIA).values())


@ca("Tính tiền một request: mỗi loại token một giá, batch giảm một nửa",
    doc=f"{BAI}#3-tối-ưu-chi-phí")
def _(b):
    yc = {"model": "to", "input": 1000, "output": 2000, "ghi_5m": 4000, "ghi_1h": 1000,
          "doc": 50_000}
    gan(tong(b, **yc), 0.23, "Output đắt hơn input. Ghi cache đắt hơn, đọc cache rẻ hơn")
    gan(tong(b, **{**yc, "batch": True}), 0.115, "Batch giảm 50%, cộng dồn được với cache")


@ca("Model có hai mức giá: token đọc từ cache cũng được đếm vào độ dài prompt",
    doc=f"{BAI}#vài-điểm-về-giá")
def _(b):
    gan(tong(b, model="nho", input=8000, doc=90_000, output=1000), 0.022, "Prompt này dưới ngưỡng")
    gan(tong(b, model="nho", input=8000, doc=110_000, output=1000), 0.12,
        "Prompt dài 118.000 token, cả request bị tính theo mức cao")


@ca("Tìm nguồn tốn tiền nhất: cộng theo tính năng, tính bằng tiền chứ không bằng số token",
    doc=f"{BAI}#dự-báo-và-điều-tra-hoá-đơn")
def _(b):
    log = [{"tinh_nang": "tom_tat_hop_dong", "model": "nho", "batch": False,
            "input": 90_000, "output": 500}]
    log += [{"tinh_nang": "chat", "model": "to", "batch": False, "input": 900, "output": 700}] * 30
    log += [{"tinh_nang": "goi_y", "model": "to", "batch": False, "input": 50, "output": 100,
             "doc": 9000}] * 40
    bang(b.nguon_lon_nhat(log, GIA), ("chat", "output"),
         "Request to nhất chưa chắc là tính năng tốn nhất, vì nó có thể chạy rất ít lần")


@ca("Tiền mỗi việc xong gồm cả tiền các lần làm hỏng",
    doc=f"{BAI}#rẻ-mỗi-request-chưa-chắc-rẻ-mỗi-việc")
def _(b):
    lan = [{"tien": 0.03, "dat": i % 2 == 0} for i in range(10)]
    gan(b.tien_moi_viec_xong(lan), 0.06, "Lần hỏng vẫn phải trả tiền")
    bang(b.tien_moi_viec_xong([{"tien": 0.03, "dat": False}]), None)


NEN = {"ton_nhat": "input", "so_lan_dung_lai": 0, "co_nguoi_cho": True, "output_thua": False,
       "effort_thap_van_dat": False, "tier_re_van_dat": False, "giu_cach_viet": False}


@ca("Input tốn nhất: chỉ cache khi có dùng lại, chỉ batch khi không ai chờ",
    doc=f"{BAI}#chọn-đòn-bẩy-nào")
def _(b):
    for doi, mong, vi_sao in [
        ({"so_lan_dung_lai": 40}, {"cache"}, "Có người đang chờ"),
        ({"co_nguoi_cho": False}, {"batch"}, "Mỗi hợp đồng gửi đúng một lần, cache chỉ có ghi"),
        ({"co_nguoi_cho": False, "so_lan_dung_lai": 500}, {"cache", "batch"}, "Cộng dồn được"),
        ({"tier_re_van_dat": True}, {"doi_tier"}, "Eval nói tier rẻ vẫn đạt"),
    ]:
        bang(b.chon_don_bay({**NEN, **doi}), mong, vi_sao)


@ca("Output tốn nhất: cache không giúp, hạ max_tokens chỉ cắt ngang. Đề cấm đổi thì tôn trọng",
    doc=f"{BAI}#chọn-đòn-bẩy-nào")
def _(b):
    nen = {**NEN, "ton_nhat": "output", "so_lan_dung_lai": 40}
    for doi, mong, vi_sao in [
        ({"output_thua": True}, {"output_ngan"}, "Viết ba bản nháp mà chỉ lưu một"),
        ({"effort_thap_van_dat": True}, {"ha_effort"}, "Thinking tính tiền như output"),
        ({"output_thua": True, "effort_thap_van_dat": True, "tier_re_van_dat": True,
          "giu_cach_viet": True, "co_nguoi_cho": False}, {"batch"},
         "Không được đổi cách viết thì loại mọi thứ đụng tới model, effort và prompt"),
    ]:
        bang(b.chon_don_bay({**nen, **doi}), mong, vi_sao)


def lan(dung_, tien, ms, cham=0, ms_cham=9000):
    """100 lần chạy, dung_ lần đạt, cham lần chậm."""
    return [{"dat": i < dung_, "tien": tien, "ms": ms_cham if i >= 100 - cham else ms}
            for i in range(100)]


@ca("Chọn model: đạt cả độ đúng lẫn p95, rồi mới so tiền trên mỗi việc đạt",
    doc=f"{BAI}#rẻ-mỗi-request-chưa-chắc-rẻ-mỗi-việc")
def _(b):
    kq = {"A": lan(80, 1, 400), "B": lan(96, 2, 400, cham=8), "C": lan(95, 3, 900, cham=4),
          "D": lan(99, 9, 700)}
    bang(b.chon_model(kq, 0.95, 1500), "C",
         "A sai nhiều. B trung bình thì nhanh nhưng 8% số lần chậm 9 giây. D đạt nhưng đắt")
    bang(b.chon_model({"X": lan(60, 6, 400), "Y": lan(100, 8, 400)}, 0.5, 1500), "Y",
         "X rẻ mỗi lần chạy, nhưng đắt hơn khi chia cho số việc đạt")
    bang(b.chon_model(kq, 0.999, 1500), None, "Không model nào đạt thì phải nói ra, đừng chọn đại")


def nhom(**ty_le):
    return {t: {"dung": round(1000 * p), "tong": 1000} for t, p in ty_le.items()}


@ca("Phát hành theo bậc 5, 25, 100, và đứng yên khi chưa đủ số liệu",
    doc=f"{BAI}#phát-hành-phiên-bản-mới")
def _(b):
    cu, moi = nhom(can_ho=0.90, nha_dat=0.88), nhom(can_ho=0.95, nha_dat=0.87)
    bang(b.buoc_ke_tiep(5, cu, moi), 25, "Nhảy thẳng lên 100 thì lỗi hiếm gặp trúng mọi khách")
    bang(b.buoc_ke_tiep(25, cu, moi), 100)
    it = {**moi, "nha_dat": {"dung": 9, "tong": 10}}
    bang(b.buoc_ke_tiep(5, cu, it), 5, "Mười mẫu chưa nói lên điều gì")


@ca("Trung bình tăng nhưng một nhóm tệ hẳn đi: quay về 0", doc=f"{BAI}#phát-hành-phiên-bản-mới")
def _(b):
    cu = {**nhom(can_ho=0.90), "phong_tro": {"dung": 270, "tong": 300}}
    moi = {**nhom(can_ho=0.96), "phong_tro": {"dung": 225, "tong": 300}}
    bang(b.buoc_ke_tiep(25, cu, moi), 0, "Phòng trọ tụt từ 90% xuống 75%, số trung bình giấu mất")


@ca("Báo trước model sắp ngừng, nhận ra cả tên ngắn lẫn tên có ngày, gấp nhất đứng đầu",
    doc=f"{BAI}#model-bị-khai-tử")
def _(b):
    lich = {"claude-x-4-5-20250101": date(2027, 1, 22), "claude-y-4": date(2026, 12, 1),
            "claude-z-5": date(2027, 12, 1)}
    cau_hinh = {"chat": "claude-x-4-5", "goi_y": "claude-z-5", "kiem_duyet": "claude-y-4",
                "tom_tat": "claude-x-4-5-20250101", "tin_dang": "claude-moi-5-6"}
    kq = b.can_doi_model(cau_hinh, lich, date(2026, 12, 30))
    bang({x[0] for x in kq}, {"kiem_duyet", "chat", "tom_tat"},
         "Còn chạy được không có nghĩa là còn thời gian để thử bản thay thế")
    bang([x[2] for x in kq], [-29, 23, 23], "Chỗ đã ngừng phải đứng trước")
