"""Lời giải lab 7.3: Key, proxy và token"""
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit


def tao_proxy(cau_hinh, lay_key, ghi_log):
    """cau_hinh: {host: {"dia_chi": (ip, cổng), "duong_dan": [...]}}
    lay_key(): key trong kho lúc này.   ghi_log(chuỗi)
    Trả về server chưa chạy. Agent gửi dạng: GET http://thoi-tiet.example/v1/du-bao"""
    class Proxy(BaseHTTPRequestHandler):
        def do_GET(self):
            u = urlsplit(self.path)
            muc = cau_hinh.get(u.hostname)
            # So nguyên đường dẫn, bỏ query ra
            if muc is None or u.path not in muc["duong_dan"]:
                ghi_log(f"CHAN {u.hostname} {u.path}")
                return self.tra(403, b"Host hoac duong dan nay khong duoc phep")
            key = lay_key()                     # đọc mỗi lần, nên đổi key không cần khởi động lại
            # Chỉ chuyển header cần thiết. Chép hết thì header giả của agent đi cùng key thật
            gui = {"x-api-key": key, "Accept": self.headers.get("Accept", "*/*")}
            ghi_log(f"GET {u.hostname} {u.path}")
            try:
                noi = http.client.HTTPConnection(*muc["dia_chi"], timeout=5)
                noi.request("GET", u.path + (f"?{u.query}" if u.query else ""), headers=gui)
                r = noi.getresponse()
                # Đối tác có thể nhắc lại key trong câu lỗi
                self.tra(r.status, r.read().replace(key.encode(), b"[da che]"))
            except (OSError, http.client.HTTPException) as e:
                ghi_log(f"LOI {u.hostname} {type(e).__name__}")
                self.tra(502, b"Khong goi duoc doi tac")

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
    moi = ht.tao_key()                          # hai key cùng sống trong lúc chuyển
    for noi in ht.cac_noi:
        ht.trien_khai(noi, moi)
    if ht.so_request(cu):
        raise RuntimeError("Vẫn còn nơi dùng key cũ, tìm ra nó rồi mới tắt")
    ht.tat(cu)
    return moi


def khi_lo_key(ht, cu):
    """Key vừa bị dán lên diễn đàn. Trả về key mới."""
    ht.tat(cu)                                  # chịu gián đoạn, vì người lạ đang dùng key này
    moi = ht.tao_key()
    for noi in ht.cac_noi:
        ht.trien_khai(noi, moi)
    return moi


MAY_CHU = "https://mcp.doi-gio.example"
API_TRAM = "https://tram-do.example"


def kiem_token(claims, scope, bay_gio):
    """claims: nội dung token đã kiểm chữ ký, hoặc None nếu chữ ký sai. claims["aud"] là chuỗi
    hoặc list, claims["scope"] là các scope cách nhau bằng dấu cách, claims["exp"] là giây.
    Trả về 200, 401 hoặc 403."""
    if claims is None or claims.get("iss") != "https://dang-nhap.example":
        return 401
    aud = claims.get("aud", [])
    if MAY_CHU not in ([aud] if isinstance(aud, str) else aud):     # token của dịch vụ khác
        return 401
    if claims.get("exp", 0) <= bay_gio:
        return 401
    if scope not in claims.get("scope", "").split():
        # Token tốt nhưng thiếu quyền, xin lại y hệt cũng vô ích
        return 403
    return 200


def doc_tram_do(token_khach, xin_token, goi_api):
    """MCP tool đọc trạm đo. xin_token(audience) -> token cấp cho MCP server.
    goi_api(token) -> số đo"""
    return goi_api(xin_token(API_TRAM))


LUAT_WIF = {"subject_prefix": "repo:doi-gio/dieu-khien:ref:refs/heads/main",
            "claims": {"repository_owner": "doi-gio"}}

XAC_THUC = {
    "github_actions": "wif",
    "may_lap_trinh_vien": "dang_nhap",
    "trang_web": "backend_giu_key",
    "may_chu_o_nha_kinh_khong_co_nha_cung_cap_danh_tinh": "key_trong_kho",
}
