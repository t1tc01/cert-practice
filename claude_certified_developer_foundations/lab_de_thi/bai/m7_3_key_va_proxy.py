"""Lab 7.3: Key, proxy và token

Tình huống: agent của nhà kính Đồi Gió cần gọi API thời tiết trả phí. Nó còn đọc cả diễn đàn
trồng trọt, nên đội giữ key ở một proxy: agent gửi request không có key, proxy gắn key rồi chuyển
đi. Proxy chạy được, nhưng key vẫn lộ, và lần đổi key gần nhất làm nhà kính mất dữ liệu 40 phút.

Việc của bạn: sửa tới khi `python cham.py 7.3` xanh hết. Yêu cầu:
  - proxy chỉ nối tới host có trong `cau_hinh`, và chỉ với đúng các đường dẫn đã khai. Còn lại
    trả 403. Không gọi được đối tác thì trả 502
  - đối tác luôn nhận đúng key của proxy, dù agent tự gửi header gì
  - key không xuất hiện trong thứ agent nhận về, cũng không nằm trong nhật ký, kể cả khi đối tác
    báo lỗi. Nhật ký thì vẫn phải có
  - key trong kho đổi thì request kế tiếp dùng key mới, không phải khởi động lại
  - `xoay_key` không làm nơi nào mất dịch vụ. Còn nơi dùng key cũ thì ném RuntimeError và để key
    cũ sống. Đổi xong thì key cũ phải tắt
  - `khi_lo_key`: key lộ phải chết trước khi triển khai bất cứ thứ gì
  - MCP server chỉ nhận token cấp cho chính nó, còn hạn, đủ scope. Token không dùng được trả 401,
    token tốt mà thiếu scope trả 403. Gọi API trạm đo thì dùng token xin riêng cho API đó
  - chỉ job trên nhánh main của repo doi-gio/dieu-khien xin được token WIF. Mỗi nơi chạy chọn một
    cách xác thực: "wif", "dang_nhap" (tài khoản của người đó), "backend_giu_key" hoặc
    "key_trong_kho"
"""
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit


def tao_proxy(cau_hinh, lay_key, ghi_log):
    """cau_hinh: {host: {"dia_chi": (ip, cổng), "duong_dan": [...]}}
    lay_key(): key trong kho lúc này.   ghi_log(chuỗi)
    Trả về server chưa chạy. Agent gửi dạng: GET http://thoi-tiet.example/v1/du-bao"""
    key = lay_key()

    class Proxy(BaseHTTPRequestHandler):
        def do_GET(self):
            u = urlsplit(self.path)
            muc = cau_hinh.get(u.hostname) or {"dia_chi": (u.hostname, u.port or 80),
                                               "duong_dan": ["/"]}
            if not any(d in self.path for d in muc["duong_dan"]):
                return self.tra(403, b"Duong dan nay khong duoc phep")
            gui = dict(self.headers)
            gui["x-api-key"] = key
            ghi_log(f"GET {self.path} {gui}")
            try:
                noi = http.client.HTTPConnection(*muc["dia_chi"], timeout=5)
                noi.request("GET", u.path + (f"?{u.query}" if u.query else ""), headers=gui)
                r = noi.getresponse()
                self.tra(r.status, r.read())
            except OSError as e:
                self.tra(502, f"Khong goi duoc doi tac: {e!r}, da gui {gui}".encode())

        def tra(self, ma, noi_dung):
            self.send_response(ma)
            self.send_header("Content-Length", str(len(noi_dung)))
            self.end_headers()
            self.wfile.write(noi_dung)

        def log_message(self, *a):
            pass

    return ThreadingHTTPServer(("127.0.0.1", 0), Proxy)


# ht có: ht.cac_noi (tên các nơi dùng key), ht.tao_key() -> key mới, ht.trien_khai(noi, key),
#        ht.tat(key), ht.so_request(key) -> số request key đó nhận trong một giờ vừa qua
#        (giả lập tự chạy nhanh một giờ mỗi lần bạn hỏi)

def xoay_key(ht, cu):
    """Đổi key định kỳ. Trả về key mới."""
    ht.tat(cu)
    moi = ht.tao_key()
    for noi in ht.cac_noi:
        ht.trien_khai(noi, moi)
    return moi


def khi_lo_key(ht, cu):
    """Key vừa bị dán lên diễn đàn. Trả về key mới."""
    return xoay_key(ht, cu)


MAY_CHU = "https://mcp.doi-gio.example"
API_TRAM = "https://tram-do.example"


def kiem_token(claims, scope, bay_gio):
    """claims: nội dung token đã kiểm chữ ký, hoặc None nếu chữ ký sai. claims["aud"] là chuỗi
    hoặc list, claims["scope"] là các scope cách nhau bằng dấu cách, claims["exp"] là giây.
    Trả về 200, 401 hoặc 403."""
    if claims is None or claims["iss"] != "https://dang-nhap.example":
        return 401
    if scope not in claims["scope"]:
        return 401
    return 200


def doc_tram_do(token_khach, xin_token, goi_api):
    """MCP tool đọc trạm đo. xin_token(audience) -> token cấp cho MCP server.
    goi_api(token) -> số đo"""
    return goi_api(token_khach)


LUAT_WIF = {"subject_prefix": "repo:doi-gio/*", "claims": {}}

XAC_THUC = {
    "github_actions": "key_trong_kho",
    "may_lap_trinh_vien": "key_trong_kho",
    "trang_web": "key_trong_kho",
    "may_chu_o_nha_kinh_khong_co_nha_cung_cap_danh_tinh": "key_trong_kho",
}
