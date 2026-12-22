"""Bài 2: Cổng tiên quyết, hook chặn, và hook chuẩn hoá dữ liệu.

Chạy:  python 02_gates_and_hooks.py
"""
import random
from datetime import datetime, timezone

from common import banner

random.seed(1)
LIMIT = 500


class Session:
    def __init__(self):
        self.verified_customer = None


def pre_tool_use(session, tool, args):
    """Chạy trước tool, NGOÀI model. Trả về (quyết định, lý do cho model đọc)."""
    if tool in ("lookup_order", "process_refund") and not session.verified_customer:
        return "deny", "Chưa xác minh khách. Gọi get_customer trước."
    if tool == "process_refund" and args["amount"] > LIMIT:
        return "deny", f"Vượt {LIMIT} USD. Dùng escalate_to_human kèm tóm tắt."
    return "allow", ""


def post_tool_use(result):
    """Chuẩn hoá trước khi model đọc: ba hệ thống, ba kiểu ngày và trạng thái."""
    out = dict(result)
    d = out["date"]
    if isinstance(d, (int, float)):
        out["date"] = datetime.fromtimestamp(d, timezone.utc).date().isoformat()
    elif "/" in d:
        out["date"] = datetime.strptime(d, "%d/%m/%Y").date().isoformat()
    else:
        out["date"] = d[:10]
    out["status"] = {1: "shipped", 2: "delivered"}.get(out["status"], out["status"])
    return out


def sloppy_model(prompt_strength):
    """Model bỏ qua bước xác minh với xác suất nhỏ, dù prompt mạnh tới đâu."""
    return random.random() < {"prompt thường": 0.12, "prompt viết HOA, có ví dụ": 0.02}[prompt_strength]


def main():
    banner("10.000 lần hoàn tiền: bao nhiêu lần chạy mà chưa xác minh khách?")
    for prompt in ("prompt thường", "prompt viết HOA, có ví dụ"):
        skipped = sum(sloppy_model(prompt) for _ in range(10_000))
        blocked = sum(pre_tool_use(Session(), "process_refund", {"amount": 10})[0] == "deny"
                      for _ in range(skipped))
        print(f"   {prompt:27} không cổng: {skipped:5}   có cổng: {skipped - blocked}")

    banner("Hook chặn và chỉ đường")
    s = Session()
    steps = [("process_refund", {"amount": 90}), ("get_customer", {}),
             ("process_refund", {"amount": 90}), ("process_refund", {"amount": 800})]
    for tool, args in steps:
        decision, why = pre_tool_use(s, tool, args)
        if decision == "allow" and tool == "get_customer":
            s.verified_customer = "KH-1"
        print(f"   {tool}{args or ''}: {decision} {why}")

    banner("Chuẩn hoá kết quả của ba MCP server")
    for raw in ({"date": 1765324800, "status": 2}, {"date": "10/12/2025", "status": "delivered"},
                {"date": "2025-12-10T09:30:00Z", "status": 1}):
        print(f"   {str(raw):58} -> {post_tool_use(raw)}")


if __name__ == "__main__":
    main()
