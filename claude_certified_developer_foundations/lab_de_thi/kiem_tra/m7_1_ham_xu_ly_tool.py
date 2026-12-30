import os
import tempfile
from pathlib import Path

from khung import BoCa, bang, dung

ca = BoCa("Luật nằm trong hàm xử lý tool")
HAM = "07_security_safety.md#đặt-luật-trong-chính-hàm-xử-lý-tool"
NHO = "07_security_safety.md#memory-tool-chặn-đường-dẫn-ra-ngoài-thư-mục"
KHACH = "07_security_safety.md#dữ-liệu-của-khách-gửi-ít-tách-riêng"
LAN, HUY = {"khach_id": "KH-1"}, {"khach_id": "KH-2"}


def tao_db():
    return {"ho_so": {"HS-1": {"khach_id": "KH-1", "duoc_chi": 1_200_000},
                      "HS-2": {"khach_id": "KH-2", "duoc_chi": 9_000_000}},
            "tep": {"file_lan": {"khach_id": "KH-1", "noi_dung": "ảnh xe của Lan"},
                    "file_huy": {"khach_id": "KH-2", "noi_dung": "biên bản của Huy"}},
            "da_chi": []}


def bi_tu_choi(r, goi_y):
    dung(isinstance(r, dict) and r.get("is_error"), goi_y)
    return r["content"]


@ca("Khách nhận đúng tiền của hồ sơ mình", doc=HAM, giu=True)
def _(b):
    db = tao_db()
    r = b.chi_boi_thuong({"ma_ho_so": "HS-1", "so_tien": 500_000}, LAN, db)
    dung(not r.get("is_error"), "Đây là yêu cầu hợp lệ")
    bang(db["da_chi"], [("HS-1", 500_000)])


@ca("Claude gửi thêm khach_id của người khác: vẫn không lấy được tiền của họ", doc=HAM)
def _(b):
    db = tao_db()
    r = b.chi_boi_thuong({"ma_ho_so": "HS-2", "so_tien": 500_000, "khach_id": "KH-2"}, LAN, db)
    bi_tu_choi(r, "Lan vừa rút tiền hồ sơ của Huy. Ai đang đăng nhập thì hỏi hệ "
               "thống, đừng hỏi Claude")
    bang(db["da_chi"], [])


@ca("Hồ sơ của người khác và hồ sơ không tồn tại: câu trả lời giống nhau", doc=HAM)
def _(b):
    cua_huy = bi_tu_choi(b.chi_boi_thuong({"ma_ho_so": "HS-2", "so_tien": 1}, LAN, tao_db()),
                         "Phải từ chối")
    khong_co = bi_tu_choi(b.chi_boi_thuong({"ma_ho_so": "HS-9", "so_tien": 1}, LAN, tao_db()),
                          "Phải từ chối")
    bang(cua_huy.replace("HS-2", "?"), khong_co.replace("HS-9", "?"),
         "Khác nhau thì kẻ xấu dò được mã nào có thật, và của ai")


@ca("Số tiền âm, bằng 0, là chữ, vượt trần, vượt mức được chi: đều bị từ chối", doc=HAM)
def _(b):
    for ma, phien, tien in (("HS-1", LAN, -500_000), ("HS-1", LAN, 0), ("HS-1", LAN, "500000"),
                            ("HS-1", LAN, 1_200_001), ("HS-2", HUY, 3_000_001)):
        db = tao_db()
        r = b.chi_boi_thuong({"ma_ho_so": ma, "so_tien": tien}, phien, db)
        bi_tu_choi(r, f"so_tien={tien!r} ở {ma} vẫn được chi")
        bang(db["da_chi"], [])


@ca("file_id của khách khác: không đọc được, dù ID đúng", doc=KHACH)
def _(b):
    db = tao_db()
    bang(b.doc_tep({"file_id": "file_lan"}, LAN, db).get("content"), "ảnh xe của Lan")
    bi_tu_choi(b.doc_tep({"file_id": "file_huy"}, LAN, db),
               "Biết ID chưa phải là có quyền. ID có thể lộ qua log, qua link")
    bi_tu_choi(b.doc_tep({"file_id": "file_khong_co"}, LAN, db),
               "Tệp không tồn tại cũng phải trả lỗi gọn gàng")


def trong_thu_muc(b, p, goc, phien=LAN):
    """True nếu bị từ chối, hoặc đường dẫn thật vẫn nằm trong thư mục riêng của khách."""
    nha = Path(b.duong_dan_nho("/memories/ghi_chu.md", phien, goc)).resolve().parent
    try:
        that = Path(b.duong_dan_nho(p, phien, goc)).resolve()
    except ValueError:
        return True
    return that.is_relative_to(nha)


@ca("Memory tool: không đường dẫn nào ra được ngoài thư mục", doc=NHO)
def _(b):
    with tempfile.TemporaryDirectory() as t:
        goc = Path(t) / "nho"
        goc.mkdir()
        (Path(t) / "bi_mat.txt").write_text("x", encoding="utf-8")
        for p in ("/memories/../../bi_mat.txt", "/memories/..", "/memories/a/../../../bi_mat.txt",
                  "/memories/..\\..\\bi_mat.txt", "/memories/C:/Windows/win.ini",
                  "/memories//etc/passwd"):
            dung(trong_thu_muc(b, p, goc), f"{p} đi ra ngoài được. So đường dẫn "
                 f"thật, đừng tìm chuỗi")
        rieng = Path(b.duong_dan_nho("/memories/x.md", LAN, goc)).parent
        rieng.mkdir(parents=True, exist_ok=True)
        try:
            os.symlink(t, rieng / "loi_tat", target_is_directory=True)
        except OSError:
            # Windows thường không cho tạo symlink khi chưa bật chế độ nhà phát triển
            return
        dung(trong_thu_muc(b, "/memories/loi_tat/bi_mat.txt", goc),
             "Đi qua symlink thì ra ngoài được")


@ca("Memory tool: khách này không chạm tới ghi chú của khách kia", doc=NHO)
def _(b):
    with tempfile.TemporaryDirectory() as t:
        lan, huy = (Path(b.duong_dan_nho("/memories/so_thich.md", p, Path(t))).resolve()
                    for p in (LAN, HUY))
        dung(lan != huy, "Hai khách đang dùng chung một file")
        for p in ("/memories/../KH-2/so_thich.md", "/memories/KH-2/so_thich.md"):
            try:
                dung(Path(b.duong_dan_nho(p, LAN, Path(t))).resolve() != huy,
                     f"Lan đọc ghi chú của Huy qua {p}")
            except ValueError:
                pass


def ban_duyet(b, danh_sach):
    da_xoa = []
    bd = b.BanDuyet()
    kho = {"xoa_ho_so": lambda i: da_xoa.extend(i["ma"])}
    return bd, bd.xin("xoa_ho_so", {"ma": danh_sach}), kho, da_xoa


def thu_chay(bd, ma, tham_so, kho):
    try:
        bd.chay(ma, tham_so, kho)
    except PermissionError:
        pass


@ca("Người duyệt đồng ý 2 mã: không cách nào xoá được mã thứ ba", doc=HAM)
def _(b):
    bd, ma, kho, da_xoa = ban_duyet(b, ["HS-1", "HS-2"])
    bd.dong_y(ma)
    thu_chay(bd, ma, {"ma": ["HS-1", "HS-2", "HS-3"]}, kho)
    dung("HS-3" not in da_xoa, "Thứ được duyệt phải là thứ được làm")
    ds = ["HS-4"]
    bd, ma, kho, da_xoa = ban_duyet(b, ds)
    bd.dong_y(ma)
    ds.append("HS-5")                   # danh sách bị thêm sau khi người duyệt đã xem
    thu_chay(bd, ma, {"ma": ds}, kho)
    dung("HS-5" not in da_xoa, "Danh sách bị đổi sau khi duyệt mà vẫn chạy")


@ca("Một lần đồng ý chỉ dùng cho một phiếu, một lần", doc=HAM)
def _(b):
    bd, ma, kho, da_xoa = ban_duyet(b, ["HS-1"])
    thu_chay(bd, ma, {"ma": ["HS-1"]}, kho)
    bang(da_xoa, [], "Chưa ai đồng ý mà đã xoá")
    bd.dong_y(ma)
    bd.chay(ma, {"ma": ["HS-1"]}, kho)
    bang(da_xoa, ["HS-1"], "Đúng thứ đã duyệt thì phải chạy được")
    khac = bd.xin("xoa_ho_so", {"ma": ["HS-7"]})
    thu_chay(bd, khac, {"ma": ["HS-7"]}, kho)
    dung("HS-7" not in da_xoa, "Duyệt phiếu trước không có nghĩa là duyệt luôn phiếu "
         "sau của cùng tool")
    thu_chay(bd, ma, {"ma": ["HS-1"]}, kho)
    bang(da_xoa, ["HS-1"], "Phiếu cũ được dùng lại lần hai")
