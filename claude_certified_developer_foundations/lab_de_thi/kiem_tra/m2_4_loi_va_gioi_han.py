from api_gia import OPUS, LoiApi, chu, tra_loi
from khung import BoCa, bang, dung

ca = BoCa("Lỗi, giới hạn và phát hành từng phần")
BAI = "02_applications_integration.md#"
BANG = BAI + "bảng-lỗi"
NHAN = BAI + "bẫy-nhân-số-lần-thử"
TRAN = BAI + "rate-limit-và-trần-chi-tiêu"
LUONG = BAI + "streaming-200-chưa-phải-là-thành-công"
CANARY = BAI + "phát-hành-và-theo-dõi-prompt"

REQUEST = {"model": OPUS, "max_tokens": 1000,
           "messages": [{"role": "user", "content": "Dịch: phở bò"}]}
QUA_TAI = LoiApi(529, "overloaded_error", "Overloaded")
HET_TIEN = LoiApi(429, "rate_limit_error", "...",
                  details={"error_code": "enforced_spend_limit_reached"})
TRAN_TU_DAT = LoiApi(400, "invalid_request_error",
                     "You have reached your specified workspace API usage limits. ...")


class MayChu:
    """Trả lần lượt các kết quả, hết thì lặp lại kết quả cuối. Đếm số request thật sự nhận được."""

    def __init__(self, *kich_ban):
        self.kich_ban, self.so_request = kich_ban, 0

    def nhan(self):
        r = self.kich_ban[min(self.so_request, len(self.kich_ban) - 1)]
        self.so_request += 1
        if isinstance(r, Exception):
            raise r
        return r


class Client:
    """Giống SDK: mặc định tự thử lại 2 lần, theo x-should-retry nếu có."""

    def __init__(self, may_chu, max_retries=2):
        self.may_chu, self.max_retries, self.messages = may_chu, max_retries, self

    def with_options(self, max_retries=None, **_):
        return Client(self.may_chu, self.max_retries if max_retries is None else max_retries)

    def create(self, **request):
        for con in range(self.max_retries, -1, -1):
            try:
                return self.may_chu.nhan()
            except LoiApi as e:
                noi = e.headers.get("x-should-retry")
                tam_thoi = e.status_code in (408, 409, 429) or e.status_code >= 500
                nen = noi == "true" if noi else tam_thoi
                if not con or not nen:
                    raise


def goi(b, *kich_ban):
    """Trả về (số request máy chủ nhận, các lần chờ, lỗi cuối hoặc None)."""
    may, cho = MayChu(*kich_ban), []
    try:
        b.goi_claude(Client(may), REQUEST, cho.append)
    except LoiApi as e:
        return may.so_request, cho, e
    return may.so_request, cho, None


@ca("Quá tải một lúc rồi hết: vẫn có câu trả lời", doc=BANG, giu=True)
def _(b):
    r = b.goi_claude(Client(MayChu(QUA_TAI, tra_loi(chu("beef pho")))), REQUEST, lambda s: None)
    bang(r["content"][0]["text"], "beef pho")


@ca("API quá tải kéo dài: tối đa 4 request rồi báo lỗi ra ngoài", doc=NHAN)
def _(b):
    so, _, loi = goi(b, QUA_TAI)
    dung(so <= 4,
         f"Máy chủ nhận {so} request. SDK cũng đang thử lại ở bên trong, hai lớp nhân với nhau")
    dung(so > 1, "529 là lỗi tạm thời, nên thử lại vài lần")
    bang(loi, QUA_TAI)


@ca("Không có retry-after: chờ lâu dần, và mỗi máy chờ một khác", doc=BANG)
def _(b):
    cac_lan = [goi(b, QUA_TAI)[1] for _ in range(40)]
    dung(all(len(c) >= 2 for c in cac_lan), "Phải tự chờ giữa các lần thử bằng hàm ngu")
    dung(len({round(c[0], 6) for c in cac_lan}) > 10,
         "Mọi máy cùng chờ một số giây thì lại cùng dội vào một lúc")
    dung(sum(c[-1] for c in cac_lan) > sum(c[0] for c in cac_lan),
         "Lần sau phải chờ lâu hơn lần trước")


@ca("Có retry-after: chờ ít nhất chừng đó", doc=TRAN)
def _(b):
    gioi_han = LoiApi(429, "rate_limit_error", "...", headers={"retry-after": "17"})
    for _ in range(20):
        so, cho, loi = goi(b, gioi_han, tra_loi(chu("ok")))
        bang((so, loi), (2, None), "Hết hạn mức phút này thì chờ rồi gửi lại")
        dung(cho and cho[0] >= 17, f"Máy chủ bảo chờ 17 giây mà chỉ chờ {cho}")


@ca("Hết ngân sách: dừng sau đúng một request và báo người, dù mã lỗi là 429 hay 400", doc=TRAN)
def _(b):
    for loi in (HET_TIEN, TRAN_TU_DAT):
        bang(b.phan_loai(loi), "bao_nguoi",
             f"{loi.status_code} này không có retry-after, chờ cũng không hết")
        bang(goi(b, loi)[0], 1, "Lớp retry của SDK cũng không được chạy")


@ca("Request sai thì sửa request, khoá hay quyền sai thì báo người, không gửi lại", doc=BANG)
def _(b):
    for ma, loai, mong in ((400, "invalid_request_error", "sua_request"),
                           (404, "not_found_error", "sua_request"),
                           (413, "request_too_large", "sua_request"),
                           (401, "authentication_error", "bao_nguoi"),
                           (403, "permission_error", "bao_nguoi")):
        bang((ma, b.phan_loai(LoiApi(ma, loai, "..."))), (ma, mong))
        bang(goi(b, LoiApi(ma, loai, "..."))[0], 1, "Lỗi vĩnh viễn, gửi lại y nguyên thì vẫn hỏng")


@ca("Lỗi 500 nhưng máy chủ ghi x-should-retry: false: không thử lại", doc=BANG)
def _(b):
    loi = LoiApi(500, "api_error", "...", headers={"x-should-retry": "false"})
    bang(b.phan_loai(loi), "bao_nguoi", "Header này được ưu tiên hơn mã lỗi")
    bang(goi(b, loi)[0], 1)
    bang(b.phan_loai(LoiApi(500, "api_error", "...")), "thu_lai",
         "Không có header thì 500 vẫn đáng thử lại")


def luong(*duoi, stop_reason="end_turn"):
    dau = [{"type": "message_start", "message": {}}, {"type": "ping"},
           {"type": "content_block_start", "index": 0,
            "content_block": {"type": "text", "text": ""}},
           {"type": "content_block_delta", "index": 0,
            "delta": {"type": "text_delta", "text": "Phở bò"}}]
    cuoi = {"dong": {"type": "content_block_stop", "index": 0}, "stop": {"type": "message_stop"},
            "delta": {"type": "message_delta", "delta": {"stop_reason": stop_reason},
                      "usage": {"output_tokens": 4}},
            "la": {"type": "event_moi_sau_nay"},
            "error": {"type": "error",
                      "error": {"type": "overloaded_error", "message": "Overloaded"}}}
    return iter(dau + [cuoi[d] for d in duoi])


@ca("Luồng đứt, có event error, hoặc chạm max_tokens: câu trả lời chưa đủ", doc=LUONG)
def _(b):
    bang(b.doc_luong(luong("dong", "la", "delta", "stop")), {"chu": "Phở bò", "du": True},
         "Event lạ và ping thì bỏ qua")
    bang(b.doc_luong(luong("dong"))["du"], False,
         "Luồng hết mà chưa có dấu hiệu kết thúc là kết nối đứt")
    bang(b.doc_luong(luong("error"))["du"], False, "HTTP 200 chỉ nói luồng đã mở")
    bang(b.doc_luong(luong("dong", "delta", "stop", stop_reason="max_tokens"))["du"], False)


@ca("Canary: trung bình đẹp nhưng nhóm dị ứng tụt mạnh thì quay lui", doc=CANARY)
def _(b):
    so_lieu = {"mon_chinh": {"cu": 0.90, "moi": 0.95, "so_ca": 9000},
               "di_ung": {"cu": 0.98, "moi": 0.81, "so_ca": 300}}
    bang(b.xet_canary(so_lieu), "quay_lui", "Nhóm đông che mất nhóm nhỏ. Xét từng nhóm")
    so_lieu["mon_moi"] = {"cu": 0.9, "moi": 0.9, "so_ca": 5}
    bang(b.xet_canary(so_lieu), "quay_lui", "Đã thấy hỏng thì không chờ thêm số liệu nữa")


@ca("Canary: nhóm mới có vài ca thì chưa kết luận, đủ ca và không tụt thì mở rộng", doc=CANARY)
def _(b):
    so_lieu = {"mon_chinh": {"cu": 0.90, "moi": 0.95, "so_ca": 9000},
               "di_ung": {"cu": 0.98, "moi": 0.75, "so_ca": 4}}
    bang(b.xet_canary(so_lieu), "cho_them", "Bốn ca chưa nói lên điều gì, cả tốt lẫn xấu")
    so_lieu["di_ung"] = {"cu": 0.98, "moi": 0.97, "so_ca": 400}
    bang(b.xet_canary(so_lieu), "mo_rong")
