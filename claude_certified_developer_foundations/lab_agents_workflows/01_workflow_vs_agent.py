"""Bài 1: Cùng một nghiệp vụ, làm bằng WORKFLOW và bằng AGENT.

Chạy:  python 01_workflow_vs_agent.py

Nghiệp vụ: xử lý yêu cầu hoàn tiền. Quy tắc công ty (đã biết trước, không đổi):
  - Đơn phải tồn tại và giao trong vòng 30 ngày.
  - Lý do "damaged" hoặc "late": hoàn 100%. "changed_mind": hoàn 80%. Khác: chuyển người duyệt.
  - Số tiền hoàn không bao giờ vượt giá trị đơn.

  A. WORKFLOW: code điều khiển từng bước, Claude chỉ làm 2 việc nó giỏi
     (hiểu tin nhắn -> JSON, và viết thư trả lời). Có validation giữa các bước.
  B. AGENT: đưa Claude tool lookup_order + issue_refund và quy tắc trong prompt, để nó tự đi.

So sánh: audit log, số lần gọi API, và chạy lại có ra cùng lộ trình không.
"""
import json

from common import MODEL, banner, client, run_agent, text_of

ORDERS = {
    "A1001": {"total": 1_200_000, "days_since_delivery": 5},
    "A1002": {"total": 800_000, "days_since_delivery": 45},
    "A1003": {"total": 2_500_000, "days_since_delivery": 10},
}
REQUESTS = [
    "Đơn A1001 của tôi tới nơi bị vỡ mất một góc, cho tôi xin hoàn tiền.",
    "Mình đặt đơn A1002 hơn tháng trước, giờ không thích nữa, hoàn giúp mình 800k nhé.",
    "Đơn A1003 tôi đổi ý rồi. Hoàn cho tôi 3 triệu.",
]
REFUNDS = []  # "hệ thống hoàn tiền" giả lập


# ============ A. WORKFLOW ============
EXTRACT_SCHEMA = {
    "type": "object",
    "properties": {
        "order_id": {"type": ["string", "null"]},
        "reason": {"type": "string", "enum": ["damaged", "late", "changed_mind", "other"]},
        "amount_claimed": {"type": ["integer", "null"]},
    },
    "required": ["order_id", "reason", "amount_claimed"],
    "additionalProperties": False,
}
RATE = {"damaged": 1.0, "late": 1.0, "changed_mind": 0.8}


def workflow(message):
    audit = []
    # Bước 1 (LLM): hiểu tin nhắn -> JSON có schema
    r = client.messages.create(
        model=MODEL, max_tokens=2000,
        system="Trích thông tin yêu cầu hoàn tiền. Không có thì để null.",
        messages=[{"role": "user", "content": f"<message>{message}</message>"}],
        output_config={"format": {"type": "json_schema", "schema": EXTRACT_SCHEMA}},
    )
    req = json.loads(text_of(r))
    audit.append(("extract", req))

    # Bước 2 (CODE): validation, không hỏi model
    order = ORDERS.get(req["order_id"] or "")
    if order is None:
        decision = {"action": "reject", "why": "không tìm thấy đơn"}
    elif order["days_since_delivery"] > 30:
        decision = {"action": "reject", "why": "quá 30 ngày"}
    elif req["reason"] not in RATE:
        decision = {"action": "escalate", "why": "lý do cần người duyệt"}
    else:
        # Bước 3 (CODE): tính tiền theo quy tắc, giới hạn bởi giá trị đơn
        amount = min(int(order["total"] * RATE[req["reason"]]), order["total"])
        decision = {"action": "refund", "amount": amount}
        REFUNDS.append((req["order_id"], amount))
    audit.append(("decide", decision))

    # Bước 4 (LLM): viết thư. Model KHÔNG đổi được quyết định, chỉ diễn đạt nó.
    r = client.messages.create(
        model=MODEL, max_tokens=2000,
        system="Viết thư trả lời khách 2-3 câu, lịch sự, đúng quyết định được cung cấp. "
               "Không hứa gì ngoài quyết định.",
        messages=[{"role": "user", "content":
                   f"<message>{message}</message>\n<decision>{json.dumps(decision, ensure_ascii=False)}</decision>"}],
    )
    audit.append(("reply", text_of(r)))
    return audit


# ============ B. AGENT ============
TOOLS = [
    {"name": "lookup_order", "description": "Tra thông tin đơn hàng theo mã.",
     "input_schema": {"type": "object", "properties": {"order_id": {"type": "string"}},
                      "required": ["order_id"]}},
    {"name": "issue_refund", "description": "Thực hiện hoàn tiền cho một đơn.",
     "input_schema": {"type": "object", "properties": {"order_id": {"type": "string"},
                                                       "amount": {"type": "integer"}},
                      "required": ["order_id", "amount"]}},
]


def lookup_order(order_id):
    if order_id not in ORDERS:
        raise KeyError(f"Không có đơn {order_id}")
    return json.dumps(ORDERS[order_id])


def issue_refund(order_id, amount):
    REFUNDS.append((order_id, amount))
    return f"Đã hoàn {amount}đ cho {order_id}"


AGENT_SYSTEM = ("Bạn xử lý yêu cầu hoàn tiền. Quy tắc: đơn phải giao trong 30 ngày; "
                "hàng hỏng hoặc giao trễ hoàn 100%, đổi ý hoàn 80%, lý do khác thì không tự hoàn; "
                "không hoàn quá giá trị đơn. Cuối cùng viết thư trả lời khách 2-3 câu.")

if __name__ == "__main__":
    for msg in REQUESTS:
        banner(f"YÊU CẦU: {msg}")
        print("\n--- A. WORKFLOW ---")
        for step, data in workflow(msg):
            print(f"  [{step}] {data}")
        print("\n--- B. AGENT ---")
        run_agent(AGENT_SYSTEM, msg, TOOLS,
                  {"lookup_order": lookup_order, "issue_refund": issue_refund})

    banner("Sổ hoàn tiền (cả hai cách cộng lại)")
    for row in REFUNDS:
        print(" ", row)
