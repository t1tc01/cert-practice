import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from khung import BoCa, bang, dung

ca = BoCa("MCP server qua stdio")
BAI = "08_tools_mcp.md"
META = {"io.modelcontextprotocol/protocolVersion": "2026-07-28",
        "io.modelcontextprotocol/clientInfo": {"name": "bo-cham", "version": "1.0"},
        "io.modelcontextprotocol/clientCapabilities": {}}
VUON = {"C-001": {"ten": "Bằng lăng", "khu": "A", "lit_moi_lan": 3}}


def chay(b, *yeu_cau, du_lieu=json.dumps(VUON), thong_bao=False):
    """Chạy server như một client thật: mỗi dòng một JSON-RPC. Trả về (dòng stdout, stderr)."""
    dong = [{"jsonrpc": "2.0", "id": i, "method": m, "params": {**p, "_meta": META}}
            for i, (m, p) in enumerate(yeu_cau, 1)]
    if thong_bao:
        dong.insert(0, {"jsonrpc": "2.0", "method": "notifications/cancelled",
                        "params": {"requestId": 99}})
    with tempfile.TemporaryDirectory() as tam:
        db = Path(tam) / "vuon.json"
        if du_lieu is not None:
            db.write_text(du_lieu, encoding="utf-8")
        xong = subprocess.run([sys.executable, b.__file__], capture_output=True, timeout=20,
                              input="".join(json.dumps(d) + "\n" for d in dong).encode(),
                              env={**os.environ, "VUON_DB": str(db), "PYTHONUTF8": "1"})
    return xong.stdout.decode("utf-8").splitlines(), xong.stderr.decode("utf-8", "replace")


def hoi(b, *yeu_cau, **kw):
    """Trả về câu trả lời theo thứ tự request. Tạm bỏ qua dòng rác để mỗi ca chỉ báo một lỗi."""
    tra = {}
    for d in chay(b, *yeu_cau, **kw)[0]:
        if d.startswith("{"):
            m = json.loads(d)
            tra[m["id"]] = m
    dung(len(tra) == len(yeu_cau),
         f"Gửi {len(yeu_cau)} request mà chỉ nhận {len(tra)} câu trả lời. Server đã sập?")
    return [tra[i] for i in sorted(tra)]


def goi(ten, **tham_so):
    return "tools/call", {"name": ten, "arguments": tham_so}


def ket_qua(m):
    """(isError, chữ) của một tools/call."""
    dung("result" in m, f"Trả lỗi giao thức {m.get('error')}. Model thường không đọc "
                        "loại này nên không tự sửa được")
    return bool(m["result"].get("isError")), m["result"]["content"][0]["text"]


@ca("stdout chỉ có JSON-RPC, log vẫn còn nhưng nằm ở stderr", doc=f"{BAI}#bẫy-stdio")
def _(b):
    ra, log = chay(b, ("tools/list", {}), goi("tra_cay", ma="C-001"))
    for d in ra:
        dung(d.startswith('{"'), f"Client đọc phải dòng này và báo invalid JSON: {d!r}")
    bang(len(ra), 2)
    dung(log.strip(), "Đừng bỏ log, chỉ chuyển nó sang luồng khác")


@ca("Thông báo không có id thì không trả lời, request sau đó vẫn được phục vụ",
    doc=f"{BAI}#bẫy-stdio")
def _(b):
    ra, _ = chay(b, ("tools/list", {}), thong_bao=True)
    bang([json.loads(d)["id"] for d in ra if d.startswith("{")], [1],
         "Chỉ request có id mới cần câu trả lời")


@ca("Claude chỉ thấy hai tool, và biết tool nào chỉ đọc",
    doc=f"{BAI}#annotation-khai-tool-chỉ-đọc-để-chạy-song-song")
def _(b):
    r, = hoi(b, ("tools/list", {}))
    chi_doc = {t["name"]: bool(t.get("annotations", {}).get("readOnlyHint"))
               for t in r["result"]["tools"]}
    bang(chi_doc, {"tra_cay": True, "ghi_tuoi": False},
         "Đã là tool thì Claude tự gọi được. Khai sai readOnlyHint thì client "
         "chạy song song cả việc ghi")


@ca("Không có cây là kết quả bình thường. Không đọc được dữ liệu là lỗi",
    doc=f"{BAI}#hai-loại-lỗi")
def _(b):
    co, khong = map(ket_qua, hoi(b, goi("tra_cay", ma="C-001"), goi("tra_cay", ma="C-999")))
    dung(not co[0] and "Bằng lăng" in co[1], f"C-001 có trong vườn mà nhận được {co}")
    dung(not khong[0], "Tra được, chỉ là không có. Đây không phải lỗi")
    for hong in (None, "{hỏng"):
        loi, chu = ket_qua(hoi(b, goi("tra_cay", ma="C-001"), du_lieu=hong)[0])
        dung(loi, f"File dữ liệu hỏng mà trả lời {chu!r}. Claude sẽ nói lại y như vậy")
        dung("Traceback" not in chu and "vuon.json" not in chu, "Lộ đường dẫn nội bộ")


@ca("Tham số sai: isError kèm cách sửa, và server vẫn sống",
    doc=f"{BAI}#hai-loại-lỗi")
def _(b):
    tra = hoi(b, goi("ghi_tuoi", ma="C-001", lit=900), goi("ghi_tuoi", ma="C-001"), goi("tra_cay"),
              goi("tra_cay", ma="C-001"))
    for m, can in zip(tra, ("50", "lít", "C-")):
        loi, chu = ket_qua(m)
        dung(loi, f"Tham số sai mà vẫn báo thành công: {chu!r}")
        dung(can in chu, f"Câu {chu!r} chưa nói giá trị đúng trông thế nào")
    bang(ket_qua(tra[3])[0], False)


@ca("Tool không tồn tại: lỗi giao thức, không phải kết quả có isError",
    doc=f"{BAI}#hai-loại-lỗi")
def _(b):
    r, = hoi(b, goi("chat_cay", ma="C-001"))
    dung("error" in r, "Tên tool không có thật thì request đã sai ngay từ giao thức")
    bang(r["error"]["code"], -32602, "Đặc tả MCP dùng mã này cho tên tool lạ")


@ca("Quy trình và phiếu cây là resource: thấy trong danh sách, đọc được theo URI",
    doc=f"{BAI}#resource-dữ-liệu-có-địa-chỉ")
def _(b):
    kham_pha, ds, mau, qt, cay = hoi(
        b, ("server/discover", {}), ("resources/list", {}), ("resources/templates/list", {}),
        ("resources/read", {"uri": "vuon://quy-trinh/tuoi"}),
        ("resources/read", {"uri": "vuon://cay/C-001"}))
    dung("resources" in kham_pha["result"]["capabilities"], "Client chưa biết server có resource")
    dung("result" in ds and "result" in mau, "Client không liệt kê được tài liệu nào")
    bang([r["uri"] for r in ds["result"]["resources"]], ["vuon://quy-trinh/tuoi"])
    dung(all(r.get("name") for r in ds["result"]["resources"]), "Mỗi resource cần có name")
    bang([r["uriTemplate"] for r in mau["result"]["resourceTemplates"]], ["vuon://cay/{ma}"])
    dung("8 giờ" in qt["result"]["contents"][0]["text"], "Sai nội dung quy trình")
    dung("result" in cay and cay["result"]["contents"], "Phiếu cây C-001 đọc ra rỗng")
    dung("Bằng lăng" in cay["result"]["contents"][0]["text"], "Sai nội dung phiếu cây")


@ca("Đọc resource không tồn tại: báo lỗi chứ không trả danh sách rỗng",
    doc=f"{BAI}#resource-dữ-liệu-có-địa-chỉ")
def _(b):
    for m in hoi(b, ("resources/read", {"uri": "vuon://cay/C-999"}),
                 ("resources/read", {"uri": "vuon://cay/../../mat-khau"})):
        dung("error" in m, "Rỗng thì client không biết tài liệu trống hay không có thật")
        bang(m["error"]["code"], -32602)


@ca("lap_lich_tuoi là prompt: người dùng chọn, điền khu, nhận lại lời nhắc đã điền",
    doc=f"{BAI}#claude-tự-chạy-việc-mà-chỉ-người-mới-nên-bắt-đầu")
def _(b):
    kham_pha, ds, dien, thieu = hoi(
        b, ("server/discover", {}), ("prompts/list", {}),
        ("prompts/get", {"name": "lap_lich_tuoi", "arguments": {"khu": "Nhà kính 7"}}),
        ("prompts/get", {"name": "lap_lich_tuoi"}))
    dung("prompts" in kham_pha["result"]["capabilities"], "Client chưa biết server có prompt")
    dung("result" in ds, "Người dùng không thấy prompt nào trong menu")
    p, = ds["result"]["prompts"]
    bang((p["name"], [(a["name"], a.get("required")) for a in p["arguments"]]),
         ("lap_lich_tuoi", [("khu", True)]))
    loi_nhac = dien["result"]["messages"][0]
    bang(loi_nhac["role"], "user")
    dung("Nhà kính 7" in loi_nhac["content"]["text"], "Chưa điền tham số khu vào lời nhắc")
    bang(thieu.get("error", {}).get("code"), -32602, "Thiếu khu thì phải báo, đừng đoán")
