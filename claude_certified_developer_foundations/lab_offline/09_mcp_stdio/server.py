"""MCP server TỐI GIẢN qua stdio, viết tay để nhìn thấy thông điệp thật.

Bản rút gọn để học, KHÔNG phải server đạt chuẩn đầy đủ (thiếu server/discover, huỷ request,
kiểm tra phiên bản...). Làm sản phẩm thì dùng SDK MCP chính thức.

  python server.py           chạy đúng: log ra stderr
  python server.py --noisy   cố tình SAI: print log ra stdout
"""
import json
import os
import re
import sys

sys.stdin.reconfigure(encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

NOISY = "--noisy" in sys.argv
ORDERS = {"DH-004213": "đang giao", "DH-004214": "đã giao"}
TOOLS = [{
    "name": "get_order_status",
    "description": "Lấy trạng thái giao hàng của MỘT đơn khi đã có mã đơn. "
                   "KHÔNG dùng để tìm đơn theo tên khách.",
    "inputSchema": {
        "type": "object",
        "properties": {"order_id": {"type": "string",
                                    "description": "Dạng DH- và 6 chữ số, ví dụ DH-004213"}},
        "required": ["order_id"], "additionalProperties": False,
    },
}]


def log(msg):
    print(f"[server] {msg}", file=sys.stdout if NOISY else sys.stderr, flush=True)


def tool_result(text, is_error=False):
    return {"resultType": "complete", "content": [{"type": "text", "text": text}], "isError": is_error}


def get_order_status(args):
    order_id = args.get("order_id")
    # Không tin đối số do model sinh ra, kể cả khi đã công bố schema.
    if not isinstance(order_id, str) or not re.fullmatch(r"DH-[0-9]{6}", order_id):
        return tool_result(f"Mã {order_id!r} sai định dạng. Cần DH- và 6 chữ số, ví dụ DH-004213.", True)
    if order_id not in ORDERS:
        return tool_result(f"Không có đơn {order_id}. Hỏi lại khách mã đơn.", True)
    return tool_result(f"{order_id}: {ORDERS[order_id]}")


def handle(req):
    if req["method"] == "tools/list":
        return {"result": {"resultType": "complete", "tools": TOOLS}}
    if req["method"] == "tools/call":
        if req["params"]["name"] != "get_order_status":
            return {"error": {"code": -32602, "message": f"Unknown tool: {req['params']['name']}"}}
        return {"result": get_order_status(req["params"].get("arguments", {}))}
    return {"error": {"code": -32601, "message": "Method not found"}}


# Credential đến từ biến môi trường do cấu hình client đặt. Chỉ log CÓ hay KHÔNG, không log giá trị.
log(f"khởi động, có token: {bool(os.environ.get('ORDERS_API_TOKEN'))}")
for line in sys.stdin:  # mỗi dòng là một thông điệp JSON-RPC; stdin đóng thì thoát
    request = json.loads(line)
    log(f"nhận {request['method']}")
    if "id" in request:  # notification không có id và không được trả lời
        print(json.dumps({"jsonrpc": "2.0", "id": request["id"], **handle(request)}, ensure_ascii=False),
              flush=True)
