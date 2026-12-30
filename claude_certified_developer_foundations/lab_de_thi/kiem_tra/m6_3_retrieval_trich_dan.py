from api_gia import OPUS, ApiGia, chu, tra_loi
from khung import BoCa, bang, dung, phai_loi

ca = BoCa("Tìm tài liệu và trích nguồn")
BAI = "06_prompt_context_engineering.md"
SOT = f"{BAI}#retrieval-tìm-sót-bốn-cách-sửa-cho-bốn-nguyên-nhân"
TRICH = f"{BAI}#trích-dẫn-rộng-hay-hẹp-là-do-cách-chia-khối"


def doan(ma, may, muc, *buoc, quyen="cong_khai"):
    return {"ma": ma, "may": may, "muc": muc, "buoc": list(buoc), "quyen": quyen}


KHO = [
    doan("D1", "Trụ Volta 60", "Khởi động lại", "Giữ nút bên phải trong 10 giây.", "Chờ đèn xanh."),
    doan("D2", "Trụ Kiri 120", "Khởi động lại", "Giữ nút bên phải trong 10 giây.", "Nhập mã thợ."),
    doan("D3", "Trụ Volta 60", "Bảng lỗi", "TS-4170: mất tín hiệu mạng.", "Kiểm tra dây."),
    doan("D4", "Trụ Volta 60", "Bảng lỗi", "TS-4107: quạt làm mát đứng.",
         "Thay quạt, siết 2,5 Nm."),
    doan("D5", "Mọi loại trụ", "Lỗi nói chung",
         "Màn hình báo lỗi thì ghi lại mã rồi gọi tổng đài."),
]
TAT_CA = {"cong_khai", "noi_bo"}


def ma(ds):
    return [d["ma"] for d in ds]


def nhu_nhau(cau_hoi, d):
    return 0.5


@ca("Đoạn không nhắc tên máy vẫn tìm đúng máy", doc=SOT)
def _(b):
    for may, mong in (("Kiri 120", "D2"), ("Volta 60", "D1")):
        kq = b.tim(f"Khởi động lại trụ {may}", KHO, TAT_CA, nhu_nhau, k=1, ung_vien=1)
        bang(ma(kq), [mong], "Hai đoạn cùng viết 'giữ nút 10 giây'. Chỉ mục lấy gì để phân biệt?")


@ca("Hỏi mã lỗi nào ra đúng mã đó", doc=SOT)
def _(b):
    for hoi, mong in (("TS-4107 là lỗi gì?", "D4"), ("sửa lỗi ts-4170", "D3")):
        kq = b.tim(hoi, KHO, TAT_CA, nhu_nhau, k=1, ung_vien=1)
        bang(ma(kq), [mong], f"In thử tach_tu({hoi!r}) xem mã lỗi còn nguyên không")


@ca("Đoạn đúng bị bm25 xếp hạng thấp vẫn được rerank kéo lên", doc=SOT)
def _(b):
    kho = [doan(f"N{i:02}", "Trụ Volta 60", "Quạt", "Quạt quạt quạt kêu.") for i in range(30)]
    kho.append(doan("DUNG", "Trụ Volta 60", "Tiếng ồn",
                    "Bôi mỡ trục, sau đó lắp lại nắp che và quạt."))
    kho += [doan(f"X{i}", "Trụ Volta 60", "Vệ sinh", "Lau cả cụm quạt gió ở mặt sau thân trụ, dùng "
                 "chổi mềm và khăn khô, tuyệt đối không xịt nước vào trong.") for i in range(30)]
    da_cham = []

    def rerank(cau_hoi, d):
        da_cham.append(d["ma"])
        return 0.9 if d["ma"] == "DUNG" else 0.1
    kq = b.tim("quạt kêu to", kho, TAT_CA, rerank, k=2, ung_vien=40)
    dung(len(kq) == 2 and kq[0]["ma"] == "DUNG",
         f"Trả về {ma(kq)}. Cắt còn k đoạn trước khi rerank thì rerank không còn gì để cứu")
    dung(len(set(da_cham)) <= 40, f"Đã chấm {len(set(da_cham))} đoạn, quá ung_vien nên rất chậm")


@ca("Đoạn không có quyền xem không chiếm chỗ và không tới tay rerank",
    doc="02_applications_integration.md#dữ-liệu-của-ai-thì-người-đó-thấy")
def _(b):
    mat = [doan(f"M{i}", "Trụ Kiri 120", "Mở khoá", "Mở khoá trụ Kiri bằng mã gốc.", quyen="noi_bo")
           for i in range(5)]
    da_cham = []

    def rerank(cau_hoi, d):
        da_cham.append(d["ma"])
        return 0.9 if "Kiri" in d["may"] else 0.1
    kq = b.tim("mở khoá trụ Kiri", mat + KHO, {"cong_khai"}, rerank, k=1)
    bang(ma(kq), ["D2"], "Lọc sau khi đã cắt thì thợ thuê ngoài nhận về danh sách trống")
    dung(not any(m.startswith("M") for m in da_cham), "Đoạn mật đã đi vào bước rerank")


@ca("Bằng điểm thì kho xếp thế nào cũng ra cùng một kết quả",
    doc="04_eval_testing_debugging.md#bốn-thói-quen-khi-điều-tra")
def _(b):
    kho = [doan(f"Q{i}", "Trụ Volta 60", "Quạt", "Thay quạt.") for i in range(6)]
    lan = {tuple(ma(b.tim("thay quạt", ds, TAT_CA, nhu_nhau, k=2)))
           for ds in (kho, kho[::-1], kho[3:] + kho[:3])}
    bang(len(lan), 1, f"Cùng câu hỏi mà ra {sorted(lan)}. Cần thêm một khoá để phá hoà")


@ca("Không khớp gì thì trả về rỗng, và nói thẳng với model là không tìm thấy", doc=SOT)
def _(b):
    bang(ma(b.tim("Zalo Wifi miễn phí?", KHO, TAT_CA, nhu_nhau)), [],
         "Đoạn 0 điểm vẫn được đưa vào prompt như thể nó liên quan")
    khoi = b.khoi_gui_model("Zalo Wifi miễn phí?", [])
    bang([k["type"] for k in khoi if k["type"] != "text"], [])
    dung("không tìm thấy" in " ".join(k["text"] for k in khoi).lower(),
         "Ô trống không nói gì, nên model tự điền vào đó")


@ca("Mỗi bước một khối chữ, mọi đoạn đều bật citations, câu hỏi ở cuối", doc=TRICH)
def _(b):
    khoi = b.khoi_gui_model("Quạt đứng thì làm gì?", [KHO[3], KHO[2]])
    ApiGia([tra_loi(chu("ok"))]).messages.create(
        model=OPUS, max_tokens=1000, messages=[{"role": "user", "content": khoi}])
    kq = [k for k in khoi if k["type"] == "search_result"]
    bang([k["source"] for k in kq], ["D4", "D3"])
    for k, d in zip(kq, (KHO[3], KHO[2])):
        dung(k.get("title"), "search_result bắt buộc có title")
        bang([x["text"] for x in k["content"]], d["buoc"],
             "Claude trích trọn một khối. Khối dài bằng cả chương thì trích dẫn cũng dài như vậy")
    bang([k.get("citations") for k in kq], [{"enabled": True}] * 2,
         "Trong một request, citations phải bật cho mọi khối hoặc không khối nào")
    dung(khoi[-1]["type"] == "text" and "Quạt đứng" in khoi[-1]["text"], "Câu hỏi đặt sau tài liệu")


@ca("Mã nguồn có thật chưa đủ: câu trích phải có thật và chứa đúng con số",
    doc=f"{BAI}#5-grounding-và-trích-nguồn")
def _(b):
    def y(noi_dung, ma_, trich):
        return {"y": noi_dung, "ma": ma_, "trich": trich}
    tot = [y("Siết 2,5 Nm", "D4", "thay quạt,  siết 2,5 Nm."),
           y("Phải thay quạt", "D4", "Thay quạt")]
    xau = [y("Siết 5 Nm", "D4", "siết 5 Nm"), y("Siết 25 Nm", "D4", "Thay quạt, siết 2,5 Nm."),
           y("Thay quạt", "D3", "Thay quạt"), y("Thay quạt", "D4", ""),
           y("Thay quạt", "D9", "Thay quạt")]
    bang(b.y_can_nguoi_xem(tot, KHO), [],
         "Các ý này có căn cứ, chỉ khác hoa thường và khoảng trắng")
    for x in xau:
        bang(b.y_can_nguoi_xem([x], KHO), [x], "Ý này chưa có căn cứ mà vẫn lọt")


@ca("Giá điện hỏi thẳng hệ thống, hệ thống hỏng thì báo lỗi", doc=SOT)
def _(b):
    bang(b.gia_dien("T7", {"T7": 3200}, lambda t: 3850), 3850, "3.200 là giá của đêm qua")

    def hong(_):
        raise ConnectionError("hệ thống giá không phản hồi")
    phai_loi(ConnectionError, b.gia_dien, "T7", {"T7": 3200}, hong,
             goi_y="Đưa giá cũ ra mà không nói gì thì thợ tưởng đó là giá đang áp dụng")
