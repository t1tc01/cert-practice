from datetime import datetime, timezone

from khung import BoCa, bang, dung, phai_loi

ca = BoCa("Tìm gốc trong pipeline")
BAI = "04_eval_testing_debugging.md"
BANG = f"{BAI}#bảng-tra-triệu-chứng--chỗ-hỏng"
THOI_QUEN = f"{BAI}#bốn-thói-quen-khi-điều-tra"
CONG_BANG = f"{BAI}#so-sánh-hai-phiên-bản-cho-công-bằng"

KHO = [{"ma": ma, "thanh_pho": tp, "diem": d, "chu": chu} for ma, tp, d, chu in (
    ("HA-1", "Hội An", 0.93, "Cọc 3 triệu"), ("HA-2", "Hội An", 0.5, "Trả xe trước 20h"),
    ("H-1", "Huế", 0.82, "Cọc 1 triệu"), ("H-2", "Huế", 0.82, "Cọc 1,5 triệu với xe côn tay"),
    ("H-3", "Huế", 0.82, "Giữ căn cước thay cho cọc"), ("H-4", "Huế", 0.4, "Đổ xăng đầy khi trả"))]


def prompt_gui_di(b, kho):
    da_nhan = []
    b.tra_loi(lambda p: da_nhan.append(p) or "ok", kho, "Tiền cọc bao nhiêu?", "Huế")
    return da_nhan[0]


@ca("Lời than 1: hỏi hai lần thì model phải nhận cùng một prompt", doc=THOI_QUEN)
def _(b):
    lan = {prompt_gui_di(b, kho) for kho in (KHO, KHO[::-1], KHO[3:] + KHO[:3])}
    bang(len(lan), 1, "Model nhận input khác nhau thì trả lời khác nhau là phải. "
                      "Nhìn cột diem của các tài liệu Huế")


@ca("Lời than 2: khách ở Huế thì prompt không có tài liệu Hội An",
    doc=f"{BAI}#7-chẩn-đoán-failure-mode")
def _(b):
    p = prompt_gui_di(b, KHO)
    dung("HA-" not in p, "Thành phố là điều app đã biết chắc. Đừng để độ giống chữ quyết định")
    dung("H-1" in p or "H-2" in p or "H-3" in p, "Tài liệu đúng của Huế phải có mặt")


@ca("Lời than 3: bãi xe bị quá giờ thì Claude nhận is_error kèm lý do", doc=THOI_QUEN)
def _(b):
    def qua_gio(_):
        raise TimeoutError("bãi Huế không phản hồi sau 10 giây")
    r = b.chay_tool_bai_xe({"id": "t1", "input": {}}, qua_gio)
    bang((r["tool_use_id"], r.get("is_error")), ("t1", True),
         "Danh sách rỗng nghĩa là đã tra xong và không có xe")
    dung("bãi Huế" in str(r["content"]),
         "Nói rõ cái gì hỏng thì Claude mới giải thích được cho khách")


@ca("Bãi hết xe thật thì vẫn trả danh sách rỗng, không phải lỗi", doc=THOI_QUEN, giu=True)
def _(b):
    r = b.chay_tool_bai_xe({"id": "t1", "input": {}}, lambda _: [])
    bang((r["content"], bool(r.get("is_error"))), ("[]", False))


@ca("Lời than 4: nhãn nào model được phép trả thì bước lưu cũng phải nhận", doc=BANG)
def _(b):
    dung("mat_chia_khoa" in b.NHAN, "Đừng bớt nhãn trong NHAN")
    for nhan in b.NHAN:
        db = []
        b.luu_phieu({"nhan": nhan}, db)
        bang(db, [{"nhan": nhan}], "Model trả đúng nhãn, vậy nó đổi ở bước nào?")


@ca("Nhãn lạ thì báo lỗi, không âm thầm đổi thành khac", doc=BANG)
def _(b):
    db = []
    phai_loi(ValueError, b.luu_phieu, {"nhan": "doi_xe"}, db,
             goi_y="Đổi sang 'khac' là giấu lỗi. Tuần sau không ai biết vì sao thiếu phiếu")
    bang(db, [], "Không lưu phiếu có nhãn lạ")


@ca("Lời than 5: kết quả batch về lộn xộn, có dòng hỏng, vẫn đúng khách",
    doc="02_applications_integration.md#batch-huỷ-hết-hạn-và-lưu-kết-quả")
def _(b):
    yeu_cau = [{"custom_id": f"khach-{i}"} for i in (1, 2, 3)]
    ket_qua = [{"custom_id": "khach-3", "result": {"type": "succeeded", "chu": "Khen thái độ"}},
               {"custom_id": "khach-1", "result": {"type": "succeeded", "chu": "Chê phanh"}},
               {"custom_id": "khach-2", "result": {"type": "errored"}}]
    bang(b.ghep_batch(yeu_cau, ket_qua),
         {"khach-1": "Chê phanh", "khach-2": None, "khach-3": "Khen thái độ"},
         "Batch không hứa trả kết quả theo thứ tự gửi")


@ca("Lời than 6: 9 giờ sáng Việt Nam là 2 giờ UTC, thiếu múi giờ thì hỏi lại", doc=THOI_QUEN)
def _(b):
    bang(b.gio_utc("2027-03-02T09:00:00+07:00"), datetime(2027, 3, 2, 2, tzinfo=timezone.utc),
         "Dán nhãn UTC lên giờ Việt Nam thì lệch 7 tiếng")
    phai_loi(ValueError, b.gio_utc, "2027-03-02T09:00:00",
             goi_y="Không ai biết đây là 9 giờ ở đâu. Đoán thì sẽ có ngày đoán sai")


def do(nguyen_nhan, da_chay=None):
    """Lỗi 6% khi thay đổi gây lỗi đang bật, 1% khi đã tắt."""
    def chay(bat):
        if da_chay is not None:
            da_chay.append(set(bat))
        return 0.06 if nguyen_nhan in bat else 0.01
    return chay


@ca("Tìm thủ phạm: mỗi lần chỉ hoàn một thay đổi", doc=CONG_BANG)
def _(b):
    ds = ["prompt", "thu_vien_http", "rubric"]
    for that in ds:
        da_chay = []
        bang(b.tim_thu_pham(do(that, da_chay), ds), that, "Thay đổi mới nhất chưa chắc là thủ phạm")
        dung(all(len(bat) != 1 for bat in da_chay),
             "Có lần thử đã hoàn hai thay đổi cùng lúc, nên không biết cái nào có tác dụng")


@ca("Hoàn riêng cái nào cũng không đỡ thì trả về None, đừng đổ oan", doc=CONG_BANG)
def _(b):
    def hai_nguyen_nhan(bat):
        return 0.06 if bat else 0.01
    bang(b.tim_thu_pham(hai_nguyen_nhan, ["prompt", "thu_vien_http"]), None,
         "Mỗi thay đổi tự nó cũng đủ gây lỗi. Kết luận đúng là: chưa tách được")
