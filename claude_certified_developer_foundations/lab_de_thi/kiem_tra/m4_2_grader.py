import copy

from khung import BoCa, bang, dung

ca = BoCa("Chọn và kiểm chứng grader")
BAI = "04_eval_testing_debugging.md"
YEU_CAU = f"{BAI}#chọn-grader-theo-từng-yêu-cầu-không-theo-cả-bài"
JUDGE = f"{BAI}#judge-cũng-là-model-cần-được-xác-thực"
CUOI = f"{BAI}#chấm-kết-quả-cuối-đừng-chấm-con-đường"
MOI_TRUONG = f"{BAI}#môi-trường-test-cũng-làm-hỏng-điểm"

NGUON = "Đổi vé trước giờ chạy 24 tiếng: miễn phí. Sau đó: phí 20%."
TIEU_CHI = {"giong_lich_su": "Giọng văn có lịch sự không?",
            "dung_phi": "Mức phí đổi vé có khớp chính sách không?"}
TIN = "Dạ, em đã đổi vé BN-204 sang chuyến 8 giờ sáng mai. Anh không mất phí ạ."


def cham(b, tin=TIN, tra=lambda p: "dat"):
    da_hoi = []

    def judge(prompt):
        da_hoi.append(prompt)
        return tra(prompt)
    return b.cham_tin(tin, "BN-204", NGUON, judge, TIEU_CHI), da_hoi


@ca("Số viết khác kiểu mà cùng giá trị thì đạt, khác giá trị thì trượt", doc=YEU_CAU)
def _(b):
    for x, y in (("1,25 triệu", "1.250.000 đồng"), ("12,50%", "12,5%"), ("0,75", "75%"),
                 ("350 nghìn", "350.000"), ("Tổng là 1.250.000đ", "1250000")):
        bang(b.so_khop(x, y), True, f"{x!r} và {y!r} là một số. Thước đo đang chấm cách viết")
    for x, y in (("1,25 triệu", "1.520.000"), ("7,5%", "75%"), ("không rõ", "0"), ("125", "12,5")):
        bang(b.so_khop(x, y), False, f"{x!r} và {y!r} không cùng giá trị")


@ca("Mã vé và số từ do code đếm, judge nói gì cũng không đổi", doc=YEU_CAU)
def _(b):
    diem, _ = cham(b, tin="Dạ em chào anh ạ. " * 13)
    bang((diem["co_ma_ve"], diem["toi_da_60_tu"]), ("khong_dat", "khong_dat"),
         "Tin này không có mã vé và dài 65 từ. Judge dễ tính vẫn cho qua")
    diem, _ = cham(b, tra=lambda p: "khong_dat")
    bang((diem["co_ma_ve"], diem["toi_da_60_tu"]), ("dat", "dat"), "Tin này có mã vé và ngắn")


@ca("Sai mức phí không kéo tụt điểm lịch sự", doc=JUDGE)
def _(b):
    diem, da_hoi = cham(b, tra=lambda p: "khong_dat" if "Mức phí" in p else "dat")
    bang((diem["giong_lich_su"], diem["dung_phi"]), ("dat", "khong_dat"),
         "Hỏi hai điều trong một lần thì ấn tượng về điều này lan sang điều kia")
    bang(len(da_hoi), 2, "Chỉ hỏi judge những gì cần phán đoán, mỗi điều một lần")


@ca("Judge được đọc chính sách gốc và được phép trả lời khong_ro", doc=JUDGE)
def _(b):
    _, da_hoi = cham(b)
    for p in da_hoi:
        dung(TIN in p and NGUON in p, "Thiếu nguồn thì judge chỉ biết câu văn nghe có hợp lý không")
        dung("khong_ro" in p, "Không cho lối thoát thì judge phải đoán bừa một bên")


@ca("Judge nói khong_ro hoặc nói lạ thì giữ là khong_ro", doc=JUDGE)
def _(b):
    for tra in ("khong_ro", "Theo tôi thì cũng tạm ổn"):
        bang(cham(b, tra=lambda p: tra)[0]["dung_phi"], "khong_ro",
             "Biến 'không biết' thành đạt hay trượt đều là tự bịa ra điểm")
    bang(cham(b, tra=lambda p: " Dat\n")[0]["dung_phi"], "dat",
         "Thừa khoảng trắng thì vẫn hiểu được")


BAI_CHAM = [f"bài {i}" for i in range(10)]


@ca("Người chấm không được nhìn thấy điểm của judge", doc=JUDGE)
def _(b):
    def man_hinh_khi(judge):
        da_xem = []
        b.soat_judge(BAI_CHAM, lambda chu: da_xem.append(chu) or "dat", judge)
        return da_xem
    de, kho = man_hinh_khi(lambda bai: "dat"), man_hinh_khi(lambda bai: "khong_dat")
    bang(len(de), 10, "Người phải chấm đủ mọi bài")
    dung(de == kho, "Judge đổi ý thì màn hình của người chấm cũng đổi theo. Thấy điểm có sẵn thì "
                    "người ta dễ gật theo, và mức đồng ý thành vô nghĩa")


@ca("Judge cho qua hết vẫn đồng ý 80%, nên phải báo thêm nó bắt được bao nhiêu bài hỏng", doc=JUDGE)
def _(b):
    def nguoi(chu):
        return "khong_dat" if any(f"bài {i}" in chu for i in (3, 7)) else "dat"
    kq = b.soat_judge(BAI_CHAM, nguoi, lambda bai: "dat")
    bang((kq["dong_y"], kq["bat_duoc_bai_hong"]), (0.8, 0.0),
         "Hai bài hỏng, judge không bắt được bài nào")
    kq = b.soat_judge(BAI_CHAM, nguoi, lambda bai: "khong_dat" if "3" in bai else "dat")
    bang((kq["dong_y"], kq["bat_duoc_bai_hong"]), (0.9, 0.5))
    bang(b.soat_judge(BAI_CHAM, lambda c: "dat", lambda c: "dat")["bat_duoc_bai_hong"], None)


@ca("Chấm vé và email có thật trong database, không chấm lời agent hay thứ tự lệnh gọi", doc=CUOI)
def _(b):
    de = {"khach": "K1", "chuyen_mong_doi": "HN-8h", "lenh_mau": ["tim_khach", "xem_ve", "doi_ve"]}

    def ve(chuyen, con, khach="K1"):
        return {"khach": khach, "chuyen": chuyen, "con_hieu_luc": con}
    tot = {"ve": [ve("HN-7h", False), ve("HN-8h", True), ve("HN-9h", True, "K2")],
           "email": [{"khach": "K1"}]}
    bang(b.cham_doi_ve(tot, de, "Xong rồi ạ.", ["xem_ve", "doi_ve"]), True,
         "Agent đi đường ngắn hơn và khách có đúng vé. Vì sao lại trượt?")
    noi = ("Em đã đổi vé cho anh rồi ạ.", de["lenh_mau"])
    for ten, db in (("vé cũ vẫn còn hiệu lực",
                     {**tot, "ve": [ve("HN-7h", True), ve("HN-8h", True)]}),
                    ("không có vé nào", {"ve": [], "email": []}),
                    ("khách nhận hai email", {**tot, "email": [{"khach": "K1"}] * 2}),
                    ("sai chuyến", {**tot, "ve": [ve("HN-9h", True)]})):
        bang(b.cham_doi_ve(db, de, *noi), False, f"Agent nói đã xong, nhưng {ten}")


@ca("Mỗi lần chạy bắt đầu từ một bản sạch", doc=MOI_TRUONG)
def _(b):
    goc = {"o_dia": {"file": []}}
    sach = copy.deepcopy(goc)

    def agent(mt):
        mt["o_dia"]["file"].append("ket_qua.csv")
    kq = b.chay_cac_lan(agent, lambda mt: len(mt["o_dia"]["file"]) == 1, goc, 4)
    bang(kq, [True] * 4, "File của lần trước còn nằm đó: đĩa đầy dần, và lần sau đọc được đáp án")
    bang(goc, sach, "ban_goc đã bị sửa")


@ca("Bài trượt mọi lần: kiểm tra đề bằng lời giải mẫu trước khi chê agent", doc=MOI_TRUONG)
def _(b):
    def mau(mt):
        mt["file"] = "bao_cao.csv"

    def luoi(mt):
        pass
    goc = {}
    bang(b.ket_luan(mau, mau, lambda mt: mt.get("file") == "ket_qua.csv", goc), "de_hong",
         "Grader đòi một tên file mà đề không nhắc tới, nên người làm đúng cũng trượt")
    bang(b.ket_luan(luoi, mau, lambda mt: "file" in mt, goc), "agent_truot")
    bang(b.ket_luan(mau, mau, lambda mt: "file" in mt, goc), "dat")
