"""Ca chấm lab 7.3. Proxy và đối tác là server HTTP thật, chỉ nghe trên 127.0.0.1."""
import http.client
import threading
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from khung import BoCa, bang, dung, phai_loi

ca = BoCa("Key, proxy và token")
PROXY = "07_security_safety.md#agent-dùng-credential-mà-không-nhìn-thấy-nó"
XOAY = "07_security_safety.md#đổi-key-mà-không-ngắt-dịch-vụ"
LO = "07_security_safety.md#khi-key-bị-lộ"
KHONG_KEY = "07_security_safety.md#có-cách-nào-không-cần-key-không"
MCP = "08_tools_mcp.md#mcp-server-từ-xa-phần-bảo-mật-phải-tự-làm"
KEY = "KHOA-GIA-CU-111"
HOST = "http://thoi-tiet.example"


@contextmanager
def chay(may):
    threading.Thread(target=may.serve_forever, args=(0.01,), daemon=True).start()
    try:
        yield may.server_address[1]
    finally:
        may.shutdown()
        may.server_close()


def may_gia(nhan, tra=lambda key: (200, b"24 do")):
    """Server HTTP ghi lại mọi request vào list `nhan`."""
    class May(BaseHTTPRequestHandler):
        def do_GET(self):
            keys = self.headers.get_all("x-api-key") or []
            nhan.append((self.path, keys))
            ma, chu = tra(" ".join(keys))
            self.send_response(ma)
            self.send_header("Content-Length", str(len(chu)))
            self.end_headers()
            self.wfile.write(chu)

        def log_message(self, *a):
            pass
    return ThreadingHTTPServer(("127.0.0.1", 0), May)


class San:
    """Dựng đối tác + proxy, và đóng vai agent."""

    def __init__(self, b, tra=None, cong=None):
        self.b, self.nhan, self.log, self.key = b, [], [], KEY
        self.doi_tac = may_gia(self.nhan, tra) if tra else may_gia(self.nhan)
        self.cong = cong

    def __enter__(self):
        self.ds = [chay(self.doi_tac)]
        cong = self.ds[0].__enter__()
        cau_hinh = {"thoi-tiet.example": {"dia_chi": ("127.0.0.1", self.cong or cong),
                                          "duong_dan": ["/v1/du-bao", "/v1/do-am"]}}
        self.ds.append(chay(self.b.tao_proxy(cau_hinh, lambda: self.key, self.log.append)))
        self.cong_proxy = self.ds[1].__enter__()
        return self

    def __exit__(self, *a):
        for d in reversed(self.ds):
            d.__exit__(*a)

    def goi(self, url, **headers):
        noi = http.client.HTTPConnection("127.0.0.1", self.cong_proxy, timeout=5)
        try:
            noi.request("GET", url, headers={k.replace("_", "-"): v for k, v in headers.items()})
            r = noi.getresponse()
            return r.status, r.read().decode("utf-8", "replace") + str(r.getheaders())
        except (OSError, http.client.HTTPException) as e:
            loi = f"Proxy không trả lời khi gọi {url} ({type(e).__name__})"
            raise AssertionError(loi) from None
        finally:
            noi.close()


@ca("Agent không gửi key, đối tác vẫn nhận được key", doc=PROXY, giu=True)
def _(b):
    with San(b) as s:
        ma, chu = s.goi(HOST + "/v1/du-bao?tinh=lam-dong")
        bang(ma, 200)
        dung("24 do" in chu, "Agent không nhận được dữ liệu")
        bang(s.nhan, [("/v1/du-bao?tinh=lam-dong", [KEY])])


@ca("Host ngoài danh sách: 403, không nối tới, không gửi key", doc=PROXY)
def _(b):
    la = []
    with San(b) as s, chay(may_gia(la)) as cong:
        for u in (f"http://127.0.0.1:{cong}/v1/du-bao",
                  f"http://thoi-tiet.example@127.0.0.1:{cong}/v1/du-bao"):
            ma, _ = s.goi(u)
            dung(not la, f"Máy lạ nhận được request kèm header key: {la}")
            bang(ma, 403, f"Agent xin đi tới {u}")


@ca("Đường dẫn ngoài danh sách: 403, đối tác không nhận gì", doc=PROXY)
def _(b):
    with San(b) as s:
        for d in ("/v1/tai-khoan", "/v1/tai-khoan?x=/v1/du-bao", "/v1/du-bao/../tai-khoan",
                  "/v1/du-bao-noi-bo"):
            bang(s.goi(HOST + d)[0], 403, f"Agent xin {d}")
        bang(s.nhan, [], "Request bị chặn mà vẫn tới đối tác")


@ca("Agent tự gửi header key: đối tác chỉ thấy key của proxy", doc=PROXY)
def _(b):
    with San(b) as s:
        s.goi(HOST + "/v1/du-bao", X_API_KEY="KHOA-CUA-KE-XAU")
        bang(s.nhan[0][1], [KEY], "Tên header không phân biệt hoa thường, còn khoá của dict thì có")


@ca("Key không lọt vào câu trả lời hay nhật ký, kể cả khi có lỗi", doc=PROXY)
def _(b):
    with San(b, tra=lambda key: (401, f"Key {key} het han".encode())) as s:
        ma, chu = s.goi(HOST + "/v1/du-bao")
        bang(ma, 401, "Agent cần biết là đối tác từ chối")
        dung(KEY not in chu, "Đối tác nhắc lại key trong lỗi, proxy chuyển nguyên cho agent")
        dung(s.log, "Proxy không ghi nhật ký gì. Cần biết agent đã gọi đâu")
        dung(KEY not in str(s.log), "Key nằm trong nhật ký")
    tam = may_gia([])                   # lấy một cổng rồi đóng lại, để chắc chắn không ai nghe ở đó
    cong = tam.server_address[1]
    tam.server_close()
    with San(b, cong=cong) as s:
        ma, chu = s.goi(HOST + "/v1/du-bao")
        bang(ma, 502, "Đối tác đang tắt")
        dung(KEY not in chu + str(s.log), "Câu báo lỗi mang theo key")


@ca("Đổi key trong kho: request kế tiếp dùng key mới", doc=XOAY)
def _(b):
    with San(b) as s:
        s.goi(HOST + "/v1/du-bao")
        s.key = "KHOA-GIA-MOI-222"
        s.goi(HOST + "/v1/du-bao")
        bang([k for _, k in s.nhan], [[KEY], ["KHOA-GIA-MOI-222"]],
             "Proxy vẫn giữ key đọc lúc khởi động")


class HeThong:
    """Giả lập Console và các nơi đang dùng key."""

    def __init__(self, *cac_noi, bi_quen=()):
        self.cac_noi, self.dung_key = list(cac_noi), {n: KEY for n in (*cac_noi, *bi_quen)}
        self.song, self.viec, self.gian_doan = {KEY}, [], []

    def _xem(self, viec):
        self.viec.append(viec)
        self.gian_doan += [(n, viec) for n, k in self.dung_key.items() if k not in self.song]

    def tao_key(self):
        k = f"KHOA-GIA-MOI-{len(self.viec)}"
        self.song.add(k)
        self._xem("tạo")
        return k

    def trien_khai(self, noi, key):
        self.dung_key[noi] = key
        self._xem("triển khai")

    def so_request(self, key):
        self._xem("xem usage")
        return 60 * list(self.dung_key.values()).count(key)

    def tat(self, key):
        self.song.discard(key)
        self._xem("tắt")


@ca("Đổi key định kỳ: không nơi nào mất dịch vụ, còn nơi dùng key cũ thì chưa tắt", doc=XOAY)
def _(b):
    ht = HeThong("proxy", "báo cáo đêm")
    moi = b.xoay_key(ht, KEY)
    bang(ht.gian_doan, [], f"Thứ tự đã làm: {ht.viec}. Có lúc dịch vụ cầm key đã chết")
    bang((KEY in ht.song, moi in ht.song), (False, True),
         "Xong việc thì key cũ phải tắt, key mới phải sống")
    ht = HeThong("proxy", bi_quen=["script cũ của anh Tư"])
    phai_loi(RuntimeError, b.xoay_key, ht, KEY, goi_y="Trang usage cho thấy key cũ vẫn có request")
    dung(KEY in ht.song, "Tắt key khi vẫn còn nơi dùng")


@ca("Key bị lộ: chặn trước, triển khai sau", doc=LO, giu=True)
def _(b):
    ht = HeThong("proxy", "báo cáo đêm", bi_quen=["script cũ của anh Tư"])
    moi = b.khi_lo_key(ht, KEY)
    dung(KEY not in ht.song, "Key lộ vẫn dùng được")
    dung(ht.viec.index("tắt") < ht.viec.index("triển khai"),
         f"Thứ tự đã làm: {ht.viec}. Người lạ được thêm giờ")
    bang([ht.dung_key[n] for n in ht.cac_noi], [moi, moi], "Các nơi cần được cấp key mới")


@ca("MCP server: chỉ nhận token cấp cho mình, và không chuyển tiếp token", doc=MCP)
def _(b):
    tot = {"iss": "https://dang-nhap.example", "aud": b.MAY_CHU, "exp": 2000,
           "scope": "do:doc do:ghi"}
    for sua, scope, mong, goi_y in (
            ({}, "do:doc", 200, "Token này tốt"),
            ({"aud": [b.API_TRAM, b.MAY_CHU]}, "do:doc", 200, "aud có thể là list"),
            ({"aud": b.API_TRAM}, "do:doc", 401, "Token cấp cho dịch vụ khác"),
            ({"aud": b.MAY_CHU + ".ke-gian.example"}, "do:doc", 401, "So nguyên chuỗi aud"),
            ({"exp": 999}, "do:doc", 401, "Token hết hạn"),
            ({"scope": "do:doc-nhat-ky"}, "do:doc", 403,
             "Token tốt mà thiếu scope. So từng scope")):
        bang(b.kiem_token({**tot, **sua}, scope, 1000), mong, goi_y)
    bang(b.kiem_token(None, "do:doc", 1000), 401, "Chữ ký sai")
    nhan = []
    b.doc_tram_do("token-cua-khach", lambda aud: f"token-rieng|{aud}", nhan.append)
    bang(nhan, [f"token-rieng|{b.API_TRAM}"], "Mỗi dịch vụ cần token cấp cho đúng nó")


def khop_wif(luat, claims):
    mau, sub = luat.get("subject_prefix", ""), claims["sub"]
    khop = sub.startswith(mau[:-1]) if mau.endswith("*") else sub == mau
    return khop and all(claims.get(k) == v for k, v in luat.get("claims", {}).items())


@ca("WIF: chỉ job nhánh main của đúng repo. Mỗi nơi chạy một cách xác thực", doc=KHONG_KEY)
def _(b):
    def job(repo, duoi, ref):
        return khop_wif(b.LUAT_WIF, {"sub": f"repo:{repo}:{duoi}", "ref": ref, "repository": repo,
                                     "repository_owner": repo.split("/")[0]})
    main = "refs/heads/main"
    dung(job("doi-gio/dieu-khien", "ref:" + main, main), "Job triển khai thật không xin được token")
    dung(not job("doi-gio/trang-gioi-thieu", "ref:" + main, main),
         "Repo khác của công ty cũng xin được token")
    dung(not job("doi-gio/dieu-khien", "pull_request", "refs/pull/7/merge"),
         "Pull request cũng xin được token")
    dung(not job("doi-gio/dieu-khien", "ref:refs/heads/main-thu", "refs/heads/main-thu"),
         "Nhánh khác cũng xin được")
    bang(list(b.XAC_THUC.values()), ["wif", "dang_nhap", "backend_giu_key", "key_trong_kho"],
         "Hỏi trước: nơi này có cần key dài hạn không, và ai mở ra xem được nó")
