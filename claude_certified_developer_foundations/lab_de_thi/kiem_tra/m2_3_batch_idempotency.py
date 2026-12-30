import json

from api_gia import OPUS, ApiGia, chu, goi_tool, tra_loi
from khung import BoCa, bang, dung

ca = BoCa("Batch và chống làm trùng")
BAI = "02_applications_integration.md#"
BATCH = BAI + "batch-huỷ-hết-hạn-và-lưu-kết-quả"
KEY = BAI + "tool-có-tác-dụng-phụ-idempotency-key"
DUYET = BAI + "việc-cần-người-bấm-duyệt"


def ok(ma, text, **kw):
    return {"custom_id": ma, "result": {"type": "succeeded", "message": tra_loi(chu(text), **kw)}}


def loi(ma, type):
    return {"custom_id": ma, "result": {"type": "errored", "error": {
        "type": "error", "error": {"type": type, "message": "..."}}}}


def khac(ma, type):
    return {"custom_id": ma, "result": {"type": type}}


def chia(b, *kq, gui=None):
    ra = b.chia_ket_qua(gui or sorted(k["custom_id"] for k in kq), list(kq))
    return {k: v if k == "xong" else sorted(v) for k, v in ra.items()}


class Batches:
    """trang_thai: các processing_status lần lượt. Hết danh sách thì giữ giá trị cuối."""

    def __init__(self, trang_thai, ket_qua):
        self.trang_thai, self.ket_qua = list(trang_thai), ket_qua
        self.so_lan_goi, self.het_han = 0, False

    def retrieve(self, id):
        self.so_lan_goi += 1
        tt = self.trang_thai.pop(0) if len(self.trang_thai) > 1 else self.trang_thai[0]
        self.hien_tai = tt
        return {"id": id, "processing_status": tt}

    def results(self, id):
        self.so_lan_goi += 1
        dung(not self.het_han, "Đã quá 29 ngày, API không còn kết quả này. Hãy đọc từ kho của mình")
        dung(self.hien_tai == "ended", f"Batch còn {self.hien_tai!r}, kết quả chưa đủ")
        return iter(self.ket_qua)


class Cong:
    """Cổng thanh toán: trừ một lần cho mỗi key. Lần đầu bị mất phản hồi nếu mat_mang."""

    def __init__(self, mat_mang=0):
        self.don, self.mat_mang = {}, mat_mang

    def tru_tien(self, mon, so_tien, key):
        self.don.setdefault(key, f"DON-{len(self.don) + 1}")
        if self.mat_mang:
            self.mat_mang -= 1
            raise TimeoutError("cổng không phản hồi")
        return self.don[key]


def mua(b, cong, ma_lan_bam, **tham_so):
    """App gọi, gặp timeout thì gọi lại. Mỗi lần Claude tự điền một key khác."""
    for lan in range(3):
        try:
            return b.mua_vat_tu(cong, {"ma": ma_lan_bam}, {
                "mon": "giấy bọc", "so_tien": 900000,
                "idempotency_key": f"claude-{lan}", **tham_so})
        except TimeoutError:
            pass


@ca("Kết quả về lộn thứ tự: tóm tắt vẫn nằm đúng phiếu", doc=BATCH)
def _(b):
    r = chia(b, ok("P3", "bình gốm"), ok("P1", "trống đồng"), ok("P2", "áo dài"),
             gui=["P2", "P3", "P1"])
    bang(r["xong"], {"P1": "trống đồng", "P2": "áo dài", "P3": "bình gốm"},
         "Mỗi kết quả có mang theo mã của nó, hãy ghép theo mã")


@ca("Lỗi máy chủ và hết hạn thì gửi lại, request sai thì phải sửa trước", doc=BATCH)
def _(b):
    r = chia(b, loi("P1", "invalid_request_error"), loi("P2", "api_error"), khac("P3", "expired"))
    bang((r["gui_lai"], r["can_sua"]), (["P2", "P3"], ["P1"]),
         "Gửi lại y nguyên một request sai thì vẫn sai")


@ca("Request bị huỷ không tự động gửi lại", doc=BATCH)
def _(b):
    r = chia(b, ok("P1", "a"), khac("P2", "canceled"))
    bang((sorted(r["xong"]), r["gui_lai"], r["da_huy"]), (["P1"], [], ["P2"]),
         "Có người đã chủ động huỷ. Phần xong trước lúc huỷ thì vẫn dùng được")


@ca("Tóm tắt bị cắt vì max_tokens không được tính là xong",
    doc=BAI + "bảng-stop_reason-đầy-đủ")
def _(b):
    r = chia(b, ok("P1", "Chiếc bình này có", stop_reason="max_tokens"), ok("P2", "áo dài"))
    bang((r["xong"], r["can_sua"]), ({"P2": "áo dài"}, ["P1"]),
         "succeeded chỉ nói request đã chạy. Đọc cả stop_reason của message")


@ca("Batch đang huỷ dở: đợi tới khi kết thúc hẳn rồi mới đọc", doc=BATCH)
def _(b):
    may, da_ngu = Batches(["in_progress", "canceling", "canceling", "ended"], [ok("P1", "a")]), []
    r = b.lay_tom_tat(may, "msgbatch_1", ["P1"], {}, da_ngu.append)
    bang(r["xong"], {"P1": "a"})
    dung(sum(da_ngu) > 0, "Giữa hai lần hỏi phải chờ một lúc")


@ca("Hai tháng sau cần xem lại: có ngay từ kho của mình, không gọi API", doc=BATCH)
def _(b):
    may, kho = Batches(["ended"], [ok("P1", "trống đồng")]), {}
    b.lay_tom_tat(may, "msgbatch_1", ["P1"], kho, lambda s: None)
    may.het_han, may.so_lan_goi = True, 0
    r = b.lay_tom_tat(may, "msgbatch_1", ["P1"], kho, lambda s: None)
    bang(r["xong"], {"P1": "trống đồng"})
    bang(may.so_lan_goi, 0, "Lưu kết quả ngay lần đầu lấy được")


@ca("Mất phản hồi sau khi đã trừ tiền, app gọi lại: vẫn chỉ trừ một lần", doc=KEY)
def _(b):
    cong = Cong(mat_mang=2)
    bang(mua(b, cong, "LB-1"), "DON-1")
    bang(len(cong.don), 1,
         "Mọi lần gọi lại phải dùng cùng một key, và Claude không giữ được điều đó")


@ca("Nhân viên bấm mua hai lần cùng một món: hai đơn", doc=KEY)
def _(b):
    cong = Cong()
    bang([mua(b, cong, "LB-1"), mua(b, cong, "LB-2")], ["DON-1", "DON-2"],
         "Key đại diện cho một ý định mua, không đại diện cho món hàng")


@ca("Chờ quản lý duyệt: chưa đặt hàng, nhưng tool_use đã có câu trả lời", doc=DUYET)
def _(b):
    da_dat, so_phieu, g = [], {}, goi_tool("t1", "mua", {"mon": "giấy bọc"})
    tl = b.xin_duyet(g, so_phieu, da_dat.append)
    bang(da_dat, [], "Chưa ai duyệt mà đã đặt")
    dung(tl, "Không trả tool_result thì request kế tiếp bị 400")
    nd = json.loads(tl["content"])
    dung(nd["trang_thai"] == "cho_duyet" and nd["ma_phieu"] in so_phieu,
         "Nói đúng sự thật: đang chờ, phiếu số mấy")
    ApiGia([tra_loi(chu("Đang chờ duyệt"))]).messages.create(model=OPUS, max_tokens=1000, messages=[
        {"role": "user", "content": "Mua giấy bọc"}, {"role": "assistant", "content": [g]},
        {"role": "user", "content": [tl, {"type": "text", "text": "Trong lúc chờ, kho còn gì?"}]}])


@ca("Quản lý bấm Duyệt hai lần: đặt đúng một đơn", doc=DUYET)
def _(b):
    da_dat, so_phieu = [], {}
    tl = b.xin_duyet(goi_tool("t1", "mua", {"mon": "giấy bọc"}), so_phieu, da_dat.append)
    ma = json.loads(tl["content"])["ma_phieu"]
    b.quan_ly_duyet(ma, so_phieu, da_dat.append)
    b.quan_ly_duyet(ma, so_phieu, da_dat.append)
    bang(da_dat, [{"mon": "giấy bọc"}], "Phiếu phải nhớ là nó đã được thực hiện")
