import json
import random

from api_gia import OPUS, LoiApi, kiem_tra_request
from khung import BoCa, bang, dung

ca = BoCa("Prompt cache")
BAI = "05_model_selection_optimization.md"
TOI_THIEU = 512         # token, ngưỡng của Opus 5.6
THOI_HAN = {"5m": 5, "1h": 60}      # phút


class CacheGia:
    """Cache theo prefix. Một token ở đây là 4 ký tự, đủ để so sánh."""

    def __init__(self):
        self.kho = {}       # prefix -> (hết hạn lúc, ttl)

    @staticmethod
    def _cac_khoi(kw):
        """[(nội dung để so, loại, cache_control)] theo thứ tự tools, system, messages."""
        def tach(dau, k):
            than = {a: v for a, v in k.items() if a != "cache_control"}
            return dau + json.dumps(than, ensure_ascii=False), k.get("type"), k.get("cache_control")

        def ds(noi_dung):
            return [{"type": "text", "text": noi_dung}] if isinstance(noi_dung, str) else noi_dung

        khoi = [tach("tool:", t) for t in kw.get("tools", [])]
        khoi += [tach("system:", k) for k in ds(kw.get("system", []))]
        cau_hinh = json.dumps([kw.get(t) for t in ("tool_choice", "thinking", "output_config")])
        khoi += [tach(f"{cau_hinh}{m['role']}:", k) 
                 for m in kw["messages"] for k in ds(m["content"])]
        if kw.get("cache_control"):
            nd, loai, cc = khoi[-1]
            if cc and cc.get("ttl", "5m") != kw["cache_control"].get("ttl", "5m"):
                raise LoiApi(400, "invalid_request_error", "cache_control: hai ttl ở cùng một khối")
            khoi[-1] = nd, loai, kw["cache_control"]
        return khoi

    def goi(self, kw, phut):
        """Trả về usage. phut: thời điểm gọi."""
        kiem_tra_request(kw)
        khoi = self._cac_khoi(kw)
        diem = [i for i, k in enumerate(khoi) if k[2]]
        ttl = [khoi[i][2].get("ttl", "5m") for i in diem]
        if len(diem) > 4:
            raise LoiApi(400, "invalid_request_error", f"tối đa 4 breakpoint, đang có {len(diem)}")
        if ttl != sorted(ttl):          # "1h" đứng trước "5m"
            raise LoiApi(400, "invalid_request_error", "breakpoint 1h phải đứng trước 5m")

        prefix, token = [""], [0]
        for nd, _, _ in khoi:
            prefix.append(prefix[-1] + "\n" + nd)
            token.append(token[-1] + len(nd) // 4)

        doc = 0
        for i in reversed(diem):
            vi_tri, da_xet = i, 0
            while vi_tri >= 0 and da_xet < 20:
                muc = self.kho.get(prefix[vi_tri + 1])
                if muc and muc[0] > phut:
                    doc = max(doc, vi_tri + 1)
                    self.kho[prefix[vi_tri + 1]] = phut + THOI_HAN[muc[1]], muc[1]
                    break
                loai = khoi[vi_tri][1]
                vi_tri -= 1
                while (loai in ("tool_use", "tool_result") and vi_tri >= 0
                       and khoi[vi_tri][1] == loai):
                    vi_tri -= 1         # một dãy cùng loại chỉ tính một vị trí
                da_xet += 1
        cuoi, ghi_1h = doc, 0
        for i, t in zip(diem, ttl):
            if i + 1 > doc and token[i + 1] >= TOI_THIEU:
                self.kho[prefix[i + 1]] = phut + THOI_HAN[t], t
                ghi_1h += (token[i + 1] - token[cuoi]) if t == "1h" else 0
                cuoi = i + 1
        return {"cache_read_input_tokens": token[doc],
                "cache_creation_input_tokens": token[cuoi] - token[doc],
                "input_tokens": token[-1] - token[cuoi], "ghi_1h": ghi_1h}


HUONG_DAN = "Bạn tra thủ tục hải quan. " + "Trả lời kèm mã thủ tục và căn cứ. " * 90    # ~770 token
SO_TAY = {f"TT-{i:03}": f"Hồ sơ loại {i} gồm tờ khai, hoá đơn, vận đơn. " * 6 for i in range(40)}
TOOLS = [{"name": t, "description": f"Tra {t}. " * 10, "input_schema": {"type": "object"}}
         for t in ("tra_thue_suat", "tra_ma_hs", "tra_to_khai", "tra_kho", "tra_ty_gia")]


def dau(b, so=0, so_tay=None, cach_nhau=2):
    """Request đầu của nhân viên thứ `so`. Tool và sổ tay ra khỏi kho theo thứ tự khác nhau."""
    ngau = random.Random(so)
    muc = list((so_tay or SO_TAY).items())
    tools = list(TOOLS)
    ngau.shuffle(muc)
    ngau.shuffle(tools)
    return b.tao_request(OPUS, tools, HUONG_DAN, dict(muc), f"Câu hỏi số {so}?",
                         f"14:0{so}:22", f"nhân viên {so}", cach_nhau)


def tong(u):
    return u["cache_read_input_tokens"] + u["cache_creation_input_tokens"] + u["input_tokens"]


def luot(i, dai=1):
    """Assistant trả lời rồi người dùng hỏi tiếp. dai: số cặp chữ + gọi tool xen kẽ."""
    ds = []
    for j in range(dai - 1):
        ds += [{"role": "assistant", "content": [
                    {"type": "text", "text": f"Tra mục {i}.{j}"},
                    {"type": "tool_use", "id": f"t{i}_{j}", "name": "tra_kho", "input": {"n": j}}]},
               {"role": "user", "content": [
                   {"type": "tool_result", "tool_use_id": f"t{i}_{j}",
                    "content": "Còn chỗ. " * 20}]}]
    return ds + [{"role": "assistant", "content": f"Trả lời {i}. " + "Cần tờ khai. " * 40},
                 {"role": "user", "content": f"Hỏi tiếp {i}?"}]


@ca("Hai nhân viên hỏi cách nhau 2 phút: người sau đọc cache của cả hướng dẫn lẫn sổ tay",
    doc=f"{BAI}#kẻ-phá-cache-thầm-lặng")
def _(b):
    c = CacheGia()
    c.goi(dau(b, 0), 0)
    for so in (1, 2, 3):
        u = c.goi(dau(b, so), so * 2)
        dung(u["cache_read_input_tokens"] > 0,
             "Không đọc được gì. Có thứ gì ở phần đầu prompt đang khác nhau giữa hai request?")
        dung(u["cache_read_input_tokens"] > 0.9 * tong(u),
             f"Chỉ đọc được {u['cache_read_input_tokens']}/{tong(u)} token. Breakpoint đã tới cuối "
             "phần dùng chung chưa, và thứ tự các mục có cố định không?")


@ca("Claude vẫn biết giờ hiện tại, tên nhân viên, và đủ nội dung sổ tay", giu=True,
    doc=f"{BAI}#đặt-breakpoint")
def _(b):
    chu = json.dumps(dau(b, 1), ensure_ascii=False)
    for can in ("14:01:22", "nhân viên 1", "Câu hỏi số 1?", "TT-000", "TT-039"):
        dung(can in chu, f"Request không còn {can!r}")


@ca("Sáng mai sổ tay đổi: phần tool và hướng dẫn vẫn đọc từ cache",
    doc=f"{BAI}#đặt-breakpoint")
def _(b):
    c = CacheGia()
    c.goi(dau(b, 0), 0)
    u = c.goi(dau(b, 1, {**SO_TAY, "TT-000": "Bỏ thủ tục này từ hôm nay."}), 2)
    dung(u["cache_read_input_tokens"] >= TOI_THIEU,
         "Hai phần đổi theo hai nhịp khác nhau thì mỗi phần cần một điểm lưu riêng")


@ca("Hội thoại 8 lượt: mỗi lượt chỉ trả giá đầy đủ cho phần mới, không quá 4 breakpoint",
    doc=f"{BAI}#đọc-bệnh-từ-usage")
def _(b):
    c, yc = CacheGia(), dau(b)
    truoc = tong(c.goi(yc, 0))
    for i in range(1, 9):
        yc = b.tiep_tuc(yc, luot(i))
        u = c.goi(yc, i * 2)
        dung(u["cache_read_input_tokens"] >= 0.98 * truoc,
             f"Lượt {i}: đọc {u['cache_read_input_tokens']} token, còn lượt trước dài {truoc}")
        truoc = tong(u)


@ca("Một lượt thêm hơn 20 khối: vẫn tìm lại được cache của lượt trước",
    doc=f"{BAI}#kẻ-phá-cache-thầm-lặng")
def _(b):
    c, yc = CacheGia(), b.tiep_tuc(dau(b), luot(1, dai=4))
    truoc = tong(c.goi(yc, 0))
    u = c.goi(b.tiep_tuc(yc, luot(2, dai=14)), 2)
    dung(u["cache_read_input_tokens"] >= 0.98 * truoc,
         "Từ mỗi breakpoint chỉ dò ngược 20 vị trí. Lượt này dài hơn thế, cần thêm một mốc")


@ca("Request cách nhau 20 phút: vẫn đọc được cache",
    doc=f"{BAI}#chọn-ttl-theo-khoảng-cách-giữa-hai-request")
def _(b):
    c = CacheGia()
    c.goi(dau(b, cach_nhau=20), 0)
    u = c.goi(dau(b, cach_nhau=20), 20)     # y hệt nhau, chỉ khác giờ gửi
    dung(u["cache_read_input_tokens"] > 0.9 * tong(u), "Cache đã hết hạn trước khi có request sau")


@ca("Cách nhau 2 phút thì ghi loại 5 phút cho rẻ. Cách nhau 3 giờ thì không trả phí ghi",
    doc=f"{BAI}#chọn-ttl-theo-khoảng-cách-giữa-hai-request")
def _(b):
    u = CacheGia().goi(dau(b, cach_nhau=2), 0)
    dung(u["cache_creation_input_tokens"] > 0, "Dày như vậy thì rất đáng cache")
    bang(u["ghi_1h"], 0, "Ghi loại 1 giờ tốn gấp 2 lần input, loại 5 phút chỉ 1,25 lần")
    u = CacheGia().goi(b.tiep_tuc(dau(b, cach_nhau=180), luot(1)), 0)
    bang(u["cache_creation_input_tokens"], 0, "Cache chết trước khi dùng lại, ghi là phí tiền")


@ca("Thêm chỉ dẫn mới giữa hội thoại: có uy của người vận hành mà vẫn giữ nguyên cache",
    doc=f"{BAI}#kẻ-phá-cache-thầm-lặng")
def _(b):
    c, yc = CacheGia(), dau(b)
    truoc = tong(c.goi(yc, 0))
    moi = b.tiep_tuc(yc, luot(1), "Từ giờ không tư vấn hàng đông lạnh.")
    u = c.goi(moi, 2)
    dung(u["cache_read_input_tokens"] >= 0.98 * truoc,
         "Sửa chữ ở đầu prompt là mất cache từ đó trở đi")
    o_system = json.dumps([moi["system"], [m for m in moi["messages"] if m["role"] == "system"]],
                          ensure_ascii=False)
    dung("đông lạnh" in o_system, "Đặt trong message user thì Claude coi là lời của người dùng")


@ca("Đọc usage ra bệnh", doc=f"{BAI}#đọc-bệnh-từ-usage")
def _(b):
    def day(*bo):
        return [{"cache_creation_input_tokens": g, "cache_read_input_tokens": d, "input_tokens": i}
                for g, d, i in bo]
    bang(b.chan_doan(day((9000, 0, 60), (9000, 0, 70), (9000, 0, 55))), "luon_ghi")
    bang(b.chan_doan(day((0, 0, 9100), (0, 0, 9300), (0, 0, 9600))), "khong_cache")
    bang(b.chan_doan(day((8000, 0, 60), (0, 8000, 900), (0, 8000, 2400))), "lich_su_chua_cache")
    bang(b.chan_doan(day((9000, 0, 60), (400, 9000, 60), (500, 9400, 70))), "tot",
         "Request đầu luôn phải ghi, hãy nhìn từ request thứ hai")
