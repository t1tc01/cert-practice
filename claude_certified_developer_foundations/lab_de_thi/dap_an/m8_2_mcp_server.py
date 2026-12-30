"""Lời giải lab 8.2: MCP server qua stdio"""
import json
import os
import re
import sys

PHIEN_BAN = "2026-07-28"
QUY_TRINH = "Tưới trước 8 giờ sáng. Đất còn ẩm thì bỏ qua. Ghi lại số lít sau mỗi lần tưới."
CAPABILITIES = {"tools": {}, "resources": {}, "prompts": {}}
TOOLS = [
    {"name": "tra_cay",
     "description": "Tra MỘT cây theo mã: tên, khu, số lít mỗi lần tưới. "
                    "Dùng khi đã có mã cây. KHÔNG dùng để ghi lần tưới: dùng ghi_tuoi.",
     "inputSchema": {"type": "object", "required": ["ma"], "additionalProperties": False,
                     "properties": {"ma": {"type": "string",
                                           "description": "Dạng C- và 3 chữ số, ví dụ C-001"}}},
     "annotations": {"readOnlyHint": True}},        # client được phép chạy song song
    {"name": "ghi_tuoi",
     "description": "Ghi một lần tưới đã làm xong. Gọi hai lần là ghi hai lần. "
                    "KHÔNG dùng để xem thông tin cây: dùng tra_cay.",
     "inputSchema": {"type": "object", "required": ["ma", "lit"], "additionalProperties": False,
                     "properties": {"ma": {"type": "string", "description": "Mã cây, ví dụ C-001"},
                                    "lit": {"type": "number",
                                            "description": "Số lít, từ 1 tới 50"}}},
     "annotations": {"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False}},
]
# Resource: ứng dụng đính kèm. Prompt: người dùng chọn. Cả hai đều không để model tự gọi
RESOURCES = [{"uri": "vuon://quy-trinh/tuoi", "name": "quy-trinh-tuoi", "mimeType": "text/plain",
              "description": "Quy trình tưới cây của vườn"}]
MAU_RESOURCE = [{"uriTemplate": "vuon://cay/{ma}", "name": "phieu-cay",
                 "mimeType": "application/json", "description": "Phiếu của một cây theo mã"}]
PROMPTS = [{"name": "lap_lich_tuoi", "description": "Lập lịch tưới cả tuần cho một khu",
            "arguments": [{"name": "khu", "description": "Tên khu, ví dụ A", "required": True}]}]


def log(chu):
    print(f"[vuon] {chu}", file=sys.stderr, flush=True)      # stdout dành riêng cho giao thức


def doc_vuon():
    with open(os.environ["VUON_DB"], encoding="utf-8") as f:
        return json.load(f)


def ket_qua_tool(chu, loi=False):
    return {"result": {"resultType": "complete", "isError": loi,
                       "content": [{"type": "text", "text": chu}]}}


def loi_giao_thuc(ma, chu):
    return {"error": {"code": ma, "message": chu}}


def goi_tool(ten, t):
    if ten not in {tool["name"] for tool in TOOLS}:
        return loi_giao_thuc(-32602, f"Unknown tool: {ten}")
    # Tham số do model điền: sai thì trả isError để model đọc và tự sửa
    ma, lit = t.get("ma"), t.get("lit")
    if not isinstance(ma, str) or not re.fullmatch(r"C-\d{3}", ma):
        return ket_qua_tool(f"Mã {ma!r} sai dạng. Cần C- và 3 chữ số, ví dụ C-001.", loi=True)
    if ten == "ghi_tuoi" and (type(lit) not in (int, float) or not 1 <= lit <= 50):
        return ket_qua_tool(f"Số lít {lit!r} không hợp lệ. Cần một số từ 1 tới 50.", loi=True)
    try:
        cay = doc_vuon().get(ma)
    except (OSError, ValueError) as e:
        log(f"không đọc được dữ liệu: {e!r}")       # chi tiết để trong log của server
        return ket_qua_tool("Không đọc được dữ liệu vườn, CHƯA tra được cây này. "
                            "Đừng kết luận là không có cây. Báo người dùng thử lại sau.", loi=True)
    if cay is None:
        return ket_qua_tool(f"Vườn không có cây mã {ma}.")
    if ten == "tra_cay":
        return ket_qua_tool(json.dumps(cay, ensure_ascii=False))
    return ket_qua_tool(f"Đã ghi {lit} lít cho {ma}.")


def doc_tai_lieu(uri):
    if uri == "vuon://quy-trinh/tuoi":
        kieu, chu = "text/plain", QUY_TRINH
    else:
        khop = re.fullmatch(r"vuon://cay/(C-\d{3})", uri or "")
        cay = doc_vuon().get(khop[1]) if khop else None
        if cay is None:                 # danh sách rỗng thì không biết là trống hay không tồn tại
            return loi_giao_thuc(-32602, f"Resource not found: {uri}")
        kieu, chu = "application/json", json.dumps(cay, ensure_ascii=False)
    return {"result": {"resultType": "complete",
                       "contents": [{"uri": uri, "mimeType": kieu, "text": chu}]}}


def lay_prompt(p):
    if p.get("name") != "lap_lich_tuoi":
        return loi_giao_thuc(-32602, f"Unknown prompt: {p.get('name')}")
    khu = p.get("arguments", {}).get("khu")
    if not khu:
        return loi_giao_thuc(-32602, "Missing required argument: khu")
    chu = f"Lập lịch tưới cả tuần cho khu {khu}. Theo quy trình: {QUY_TRINH}"
    return {"result": {"resultType": "complete",
                       "messages": [{"role": "user", "content": {"type": "text", "text": chu}}]}}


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
        return goi_tool(p.get("name"), p.get("arguments", {}))
    if method == "resources/list":
        return {"result": {"resultType": "complete", "resources": RESOURCES}}
    if method == "resources/templates/list":
        return {"result": {"resultType": "complete", "resourceTemplates": MAU_RESOURCE}}
    if method == "resources/read":
        return doc_tai_lieu(p.get("uri"))
    if method == "prompts/list":
        return {"result": {"resultType": "complete", "prompts": PROMPTS}}
    if method == "prompts/get":
        return lay_prompt(p)
    return loi_giao_thuc(-32601, "Method not found")


def main():
    for luong in (sys.stdin, sys.stdout, sys.stderr):
        luong.reconfigure(encoding="utf-8")
    log("đã khởi động")
    for dong in sys.stdin:              # mỗi dòng là một thông điệp, stdin đóng thì thoát
        yc = json.loads(dong)
        log(f"nhận {yc['method']}")
        if "id" not in yc:              # thông báo thì không được trả lời
            continue
        try:
            tra = xu_ly(yc["method"], yc.get("params", {}))
        except Exception as e:          # một request hỏng không được kéo sập cả server
            log(repr(e))
            tra = loi_giao_thuc(-32603, "Internal error")
        print(json.dumps({"jsonrpc": "2.0", "id": yc["id"], **tra}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
