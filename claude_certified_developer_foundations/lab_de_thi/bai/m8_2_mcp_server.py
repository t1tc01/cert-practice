"""Lab 8.2: MCP server qua stdio

Tình huống: vườn thực vật có MCP server viết tay để nhân viên hỏi Claude về cây. Chạy tay thì ổn,
nối vào client thì báo "invalid JSON". Claude tự lập lịch tưới khi chưa ai bảo. Hôm ổ đĩa hỏng,
Claude trả lời "vườn không có cây này".

Việc của bạn: sửa server tới khi `python cham.py 8.2` xanh hết. Yêu cầu:
  - stdout chỉ có thông điệp JSON-RPC, log vẫn phải có nhưng ra chỗ khác
  - tra_cay và ghi_tuoi là hai việc Claude được tự gọi. Khai đúng tool nào chỉ đọc
  - quy trình tưới (vuon://quy-trinh/tuoi) và phiếu của từng cây (vuon://cay/{ma}) là tài liệu
    để ứng dụng đính kèm. Địa chỉ không có thật thì báo lỗi, đừng trả rỗng
  - lap_lich_tuoi (tham số khu, bắt buộc) là việc nhân viên tự chọn, Claude không được tự khởi động
  - tham số sai và dữ liệu hỏng: Claude đọc được lỗi và biết làm gì tiếp, không lộ chi tiết nội bộ
  - "không có cây" và "không tra được" là hai câu trả lời khác nhau
  - gọi tool không tồn tại là lỗi giao thức. Thông báo (không có id) thì không trả lời
  - tên tool, URI hoặc prompt không có thật, hay thiếu khu: lỗi giao thức mã -32602
  - server/discover khai đủ những gì server có

Server nói đặc tả 2026-07-28 và đọc dữ liệu từ file JSON ở biến môi trường VUON_DB:
  {"C-001": {"ten": "...", "khu": "A", "lit_moi_lan": 3}}
"""
import json
import os
import re
import sys

PHIEN_BAN = "2026-07-28"
QUY_TRINH = "Tưới trước 8 giờ sáng. Đất còn ẩm thì bỏ qua. Ghi lại số lít sau mỗi lần tưới."
CAPABILITIES = {"tools": {}}
TOOLS = [
    {"name": "tra_cay",
     "description": "Tra MỘT cây theo mã: tên, khu, số lít mỗi lần tưới. "
                    "Dùng khi đã có mã cây. KHÔNG dùng để ghi lần tưới: dùng ghi_tuoi.",
     "inputSchema": {"type": "object", "required": ["ma"], "additionalProperties": False,
                     "properties": {"ma": {"type": "string",
                                           "description": "Dạng C- và 3 chữ số, ví dụ C-001"}}}},
    {"name": "ghi_tuoi",
     "description": "Ghi một lần tưới đã làm xong. Gọi hai lần là ghi hai lần. "
                    "KHÔNG dùng để xem thông tin cây: dùng tra_cay.",
     "inputSchema": {"type": "object", "required": ["ma", "lit"], "additionalProperties": False,
                     "properties": {"ma": {"type": "string", "description": "Mã cây, ví dụ C-001"},
                                    "lit": {"type": "number",
                                            "description": "Số lít, từ 1 tới 50"}}},
     "annotations": {"readOnlyHint": True}},
    {"name": "lap_lich_tuoi",
     "description": "Lập lịch tưới cả tuần cho một khu.",
     "inputSchema": {"type": "object", "properties": {"khu": {"type": "string"}}}},
]


def log(chu):
    print(f"[vuon] {chu}")


def doc_vuon():
    with open(os.environ["VUON_DB"], encoding="utf-8") as f:
        return json.load(f)


def ket_qua_tool(chu, loi=False):
    return {"result": {"resultType": "complete", "isError": loi,
                       "content": [{"type": "text", "text": chu}]}}


def loi_giao_thuc(ma, chu):
    return {"error": {"code": ma, "message": chu}}


def goi_tool(ten, t):
    if ten == "tra_cay":
        try:
            vuon = doc_vuon()
        except Exception:
            vuon = {}
        if t["ma"] not in vuon:
            return ket_qua_tool("Vườn không có cây này.")
        return ket_qua_tool(json.dumps(vuon[t["ma"]], ensure_ascii=False))
    if ten == "ghi_tuoi":
        if not 1 <= t["lit"] <= 50:
            return loi_giao_thuc(-32602, "Invalid params")
        return ket_qua_tool(f"Đã ghi {t['lit']} lít cho {t['ma']}.")
    if ten == "lap_lich_tuoi":
        return ket_qua_tool(f"Đã lập lịch tưới khu {t.get('khu')}.")
    return ket_qua_tool("Tool không tồn tại.", loi=True)


def doc_tai_lieu(uri):
    if uri == "vuon://quy-trinh/tuoi":
        noi_dung = [{"uri": uri, "mimeType": "text/plain", "text": QUY_TRINH}]
    else:
        noi_dung = []
    return {"result": {"resultType": "complete", "contents": noi_dung}}


def xu_ly(method, p):
    """Trả về {"result": ...} hoặc {"error": ...}."""
    if method == "server/discover":
        return {"result": {"resultType": "complete", "supportedVersions": [PHIEN_BAN],
                           "capabilities": CAPABILITIES}}
    if method == "initialize":          # client đời cũ còn bắt tay kiểu này, giữ nguyên
        return {"result": {"protocolVersion": p.get("protocolVersion", "2025-06-18"),
                           "capabilities": CAPABILITIES,
                           "serverInfo": {"name": "vuon", "version": "1.0"}}}
    if method == "tools/list":
        return {"result": {"resultType": "complete", "tools": TOOLS}}
    if method == "tools/call":
        return goi_tool(p["name"], p.get("arguments", {}))
    if method == "resources/read":
        return doc_tai_lieu(p["uri"])
    return loi_giao_thuc(-32601, "Method not found")


def main():
    for luong in (sys.stdin, sys.stdout, sys.stderr):
        luong.reconfigure(encoding="utf-8")
    log("đã khởi động")
    for dong in sys.stdin:              # mỗi dòng là một thông điệp, stdin đóng thì thoát
        yc = json.loads(dong)
        log(f"nhận {yc['method']}")
        tra = xu_ly(yc["method"], yc.get("params", {}))
        print(json.dumps({"jsonrpc": "2.0", "id": yc.get("id"), **tra}, ensure_ascii=False),
              flush=True)


if __name__ == "__main__":
    main()
