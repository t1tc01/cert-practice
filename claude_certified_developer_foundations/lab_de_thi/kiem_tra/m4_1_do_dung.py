from khung import BoCa, bang, dung

ca = BoCa("Đo đúng điều bạn sợ")
BAI = "04_eval_testing_debugging.md"
SO = f"{BAI}#số-đo-phải-đúng-điều-bạn-sợ"
RO_RI = f"{BAI}#rò-rỉ-dữ-liệu-có-hai-đường"
HAI_BO = f"{BAI}#capability-và-regression-hai-bộ-hai-việc"


def gan(that, mong, goi_y):
    dung(that is not None and abs(that - mong) < 1e-6, f"nhận được {that!r}, cần {mong}. {goi_y}")


def tin(*cap):
    return [{"diem": d, "gia": g} for d, g in cap]


@ca("Đội soát xem được 3 tin: đếm số tin giả nằm trong 3 tin đó", doc=SO)
def _(b):
    ds = tin((0.95, False), (0.9, True), (0.8, False), (0.7, True), (0.6, True), (0.55, True),
             (0.2, False), (0.1, False))
    gan(b.recall_trong_suc(ds, 3), 0.25, "Tin giả nằm ngoài sức soát thì vẫn tới tay khách")
    bang(b.recall_trong_suc(tin((0.9, False), (0.1, False)), 1), None,
         "Không có tin giả nào thì không có gì để tính")


@ca("Đo gỡ oan trên các tin bị gỡ, không phải trên mọi tin", doc=SO)
def _(b):
    ds = ([{"bot": "go", "nguoi": "go"}] * 6 + [{"bot": "go", "nguoi": "giu"}] * 3
          + [{"bot": "go", "nguoi": "xem_lai"}] + [{"bot": "giu", "nguoi": "go"}] * 5
          + [{"bot": "giu", "nguoi": "giu"}] * 85)
    gan(b.ty_le_go_oan(ds), 0.4, "Người bán kêu về tin bị gỡ. Mẫu số phải là những tin nào?")
    bang(b.ty_le_go_oan([{"bot": "giu", "nguoi": "go"}]), None, "Chưa gỡ tin nào")


@ca("Một nhóm trượt thì chưa phát hành, dù điểm chung vẫn cao", doc=SO)
def _(b):
    ket_qua = ([{"nhom": "hang_that", "dat": True}] * 280 + [{"nhom": "hang_gia", "dat": True}] * 6
               + [{"nhom": "hang_gia", "dat": False}] * 14)
    bang(b.duoc_phat_hanh(ket_qua, {"hang_gia": 0.9, "hang_that": 0.9}), False,
         "14 ca trượt đang chìm trong 280 ca đạt")
    bang(b.duoc_phat_hanh(ket_qua[:-14], {"hang_gia": 0.9, "hang_that": 0.9}), True,
         "Mọi nhóm đều đạt thì phải cho phát hành")


@ca("Bộ test chỉ có một phía thì chưa kết luận được gì",
    doc=f"{BAI}#bộ-câu-hỏi-giống-việc-thật-đủ-hai-phía")
def _(b):
    mot_phia = [{"nhom": "hang_gia", "dat": True}] * 100
    bang(b.duoc_phat_hanh(mot_phia, {"hang_gia": 0.9, "hang_that": 0.95}), False,
         "Bot gỡ sạch mọi tin cũng đạt 100% trên bộ này")


def bo_tin():
    return [{"goc": f"tin-{i // 2:02}", "chu": f"Tin số {i // 2}, cách viết {i % 2}"}
            for i in range(30)]


@ca("Ví dụ đã nằm trong prompt không được có mặt trong bộ giữ riêng", doc=RO_RI)
def _(b):
    for i in (0, 9, 17, 29):
        vi_du = "  " + bo_tin()[i]["chu"].upper().replace(" ", "  ")
        sua, giu = b.chia_bo(bo_tin(), [vi_du])
        dung(sua and giu, "Cả hai bộ đều phải có ca")
        dung(bo_tin()[i] not in giu, "Model đã thấy đáp án của ca này. Điểm sẽ cao giả")


@ca("Hai cách viết của cùng một tin gốc nằm cùng một bên, và lần nào cũng chia như nhau", doc=RO_RI)
def _(b):
    ds = bo_tin()
    sua, giu = b.chia_bo(ds, [])
    bang(len(sua) + len(giu), len(ds), "Không có ví dụ nào bị lộ thì không được làm rơi ca")
    chung = {c["goc"] for c in sua} & {c["goc"] for c in giu}
    bang(chung, set(), "Sửa prompt theo bản này thì bản kia cũng không còn là ca lạ")
    giu_2 = b.chia_bo(ds[::-1], [])[1]
    bang({c["goc"] for c in giu_2}, {c["goc"] for c in giu},
         "Chia lại mỗi lần một kiểu thì bộ giữ riêng dần dần bị nhìn thấy hết")


@ca("Câu lúc đúng lúc sai không được tính là đạt", doc=f"{BAI}#một-ca-chạy-mấy-lần")
def _(b):
    cac_lan = {"phí đăng tin": [True] * 3, "đổi địa chỉ": [True, False, True],
               "gỡ tin": [False, False, True], "báo hàng giả": [True] * 3}
    gan(b.do_on_dinh(cac_lan), 0.5, "Khách gặp lần sai thì không được thử lại lần khác")


def ds_ca(bo, dat, truot, tu=0):
    return [{"bo": bo, "id": f"{bo}-{i + tu}", "dat": i < dat} for i in range(dat + truot)]


@ca("Tổng điểm tăng nhưng bộ hồi quy tụt: chặn merge. Chỉ bộ khó tụt: cho qua", doc=HAI_BO)
def _(b):
    truoc = ds_ca("hoi_quy", 40, 0) + ds_ca("nang_luc", 20, 40)
    sau = ds_ca("hoi_quy", 34, 6) + ds_ca("nang_luc", 36, 24)
    bang(b.cong_ci(truoc, sau), 1, "Tổng tăng 10 ca, nhưng 6 việc cũ khách đang dùng đã hỏng")
    kho_tut = ds_ca("hoi_quy", 40, 0) + ds_ca("nang_luc", 12, 48)
    bang(b.cong_ci(truoc, kho_tut), 0, "Bộ bài khó dùng để định hướng, không dùng để chặn")


@ca("Ca hồi quy biến mất khỏi lần chạy mới: chặn merge",
    doc=f"{BAI}#đưa-eval-vào-ci-rồi-vẫn-đọc-hội-thoại-thật")
def _(b):
    truoc = ds_ca("hoi_quy", 38, 2)
    sau = [c for c in truoc if c["dat"]]
    bang(b.cong_ci(truoc, sau), 1, "Bỏ hai ca đang trượt thì điểm thành 100%, mà không ai sửa gì")


@ca("Không có gì tụt thì cho qua", doc=HAI_BO, giu=True)
def _(b):
    ds = ds_ca("hoi_quy", 39, 1) + ds_ca("nang_luc", 10, 10)
    bang(b.cong_ci(ds, ds), 0)
