"""Bài 6: Sửa pattern bằng cấu trúc, không bằng prompt.

Chạy:  python 06_fix_patterns.py          (chạy cả 3 phần)
       python 06_fix_patterns.py A        (chỉ phần A; tương tự B, C)

  A. Lặp lại cùng lệnh gọi  -> lỗi có thể hành động + phát hiện lặp + giới hạn vòng
  B. Context đầy output thô -> subagent (chỉ có đúng tool cần) đọc log, trả tóm tắt ngắn
  C. Quên phát hiện cũ      -> memory: ghi chú bền vững, phiên sau nạp lại
"""
import json
import random
import sys

from common import banner, run_agent, text_of

PART = sys.argv[1].upper() if len(sys.argv) > 1 else "ABC"

# ===================== A. Lặp lại cùng lệnh gọi =====================
CUSTOMERS = {"Nguyễn Văn An": "0912 111 222", "Nguyễn Văn Anh": "0988 333 444", "Trần Thị Bình": "0903 555 666"}
FIND_TOOL = [{"name": "find_customer", "description": "Tìm số điện thoại theo họ tên khách.",
              "input_schema": {"type": "object", "properties": {"name": {"type": "string"}},
                               "required": ["name"]}}]
TASK_A = "Tìm số điện thoại của khách tên Nguyen Van An."


def find_vague(name):
    if name not in CUSTOMERS:
        raise LookupError("Error")
    return CUSTOMERS[name]


def find_actionable(name):
    if name not in CUSTOMERS:
        raise LookupError(
            f"Không có khách tên chính xác '{name}'. Tên phải viết đúng dấu tiếng Việt. "
            f"Các tên gần nhất: {', '.join(CUSTOMERS)}. Nếu có nhiều khả năng, hỏi lại người dùng.")
    return CUSTOMERS[name]


def make_repeat_guard():
    seen = {}

    def guard(name, args):
        key = (name, json.dumps(args, sort_keys=True, ensure_ascii=False))
        seen[key] = seen.get(key, 0) + 1
        if seen[key] > 1:
            return "Bạn đã gọi y hệt lệnh này rồi, kết quả sẽ không đổi. Đổi cách tiếp cận hoặc dừng lại."
        return None
    return guard


if "A" in PART:
    banner("A1. Lỗi mơ hồ 'Error', không phát hiện lặp")
    run_agent("Bạn là trợ lý CSKH.", TASK_A, FIND_TOOL, {"find_customer": find_vague}, max_turns=6)
    banner("A2. Lỗi có thể hành động + chặn lệnh trùng + giới hạn vòng")
    run_agent("Bạn là trợ lý CSKH.", TASK_A, FIND_TOOL, {"find_customer": find_actionable},
              max_turns=6, pre_tool_use=make_repeat_guard())

# ===================== B. Context đầy output thô =====================
random.seed(7)
LOG_LINES = []
for i in range(1, 501):
    if i % 37 == 0:
        LOG_LINES.append(f"2026-12-21 10:{i % 60:02d}:00 ERROR payment-gateway timeout after 30s order=A{i}")
    elif i == 420:
        LOG_LINES.append("2026-12-21 11:20:00 ERROR db pool exhausted (max=20) service=checkout")
    else:
        LOG_LINES.append(f"2026-12-21 10:{i % 60:02d}:00 INFO request ok path=/api/items/{random.randint(1, 999)}")
READ_LOG_TOOL = {"name": "read_log", "description": "Đọc toàn bộ log của dịch vụ checkout hôm nay.",
                 "input_schema": {"type": "object", "properties": {}}}
TASK_B = "Hôm nay checkout có những lỗi gì? Lỗi nào nghiêm trọng nhất? Trả lời ngắn."


def read_log():
    return "\n".join(LOG_LINES)


def investigate_logs(question):
    """Subagent: context riêng, CHỈ có tool read_log (least privilege), trả về tóm tắt ngắn."""
    r, _, used = run_agent(
        "Bạn là subagent phân tích log. Chỉ trả về tóm tắt tối đa 5 dòng: loại lỗi, số lần, thời điểm.",
        question, [READ_LOG_TOOL], {"read_log": read_log}, max_turns=4, quiet=True)
    print(f"   (subagent tự dùng {used} token trong context RIÊNG của nó)")
    return text_of(r)


INVESTIGATE_TOOL = {"name": "investigate_logs",
                    "description": "Giao cho subagent đọc log và trả về tóm tắt ngắn.",
                    "input_schema": {"type": "object", "properties": {"question": {"type": "string"}},
                                     "required": ["question"]}}

if "B" in PART:
    banner("B1. Agent chính tự đọc log thô")
    _, msgs1, used1 = run_agent("Bạn là kỹ sư trực sự cố.", TASK_B, [READ_LOG_TOOL], {"read_log": read_log})
    banner("B2. Agent chính giao cho subagent, chỉ nhận tóm tắt")
    _, msgs2, used2 = run_agent("Bạn là kỹ sư trực sự cố.", TASK_B, [INVESTIGATE_TOOL],
                                {"investigate_logs": investigate_logs})
    print(f"\nContext của agent CHÍNH: B1 ≈ {len(str(msgs1)):,} ký tự / {used1} token "
          f"| B2 ≈ {len(str(msgs2)):,} ký tự / {used2} token")

# ===================== C. Memory =====================
NOTES = []  # thực tế: file notes.md, database, memory store...
MEMORY_TOOLS = [
    {"name": "read_notes", "description": "Đọc ghi chú các phát hiện từ những phiên trước.",
     "input_schema": {"type": "object", "properties": {}}},
    {"name": "save_note", "description": "Lưu một phát hiện quan trọng để các phiên sau dùng lại.",
     "input_schema": {"type": "object", "properties": {"note": {"type": "string"}}, "required": ["note"]}},
]
MEM_HANDLERS = {"read_notes": lambda: "\n".join(NOTES) or "(chưa có ghi chú)",
                "save_note": lambda note: NOTES.append(note) or "Đã lưu."}
MEM_SYSTEM = ("Bạn là kỹ sư điều tra sự cố. Đầu mỗi phiên, đọc ghi chú cũ. "
              "Khi có phát hiện quan trọng, lưu lại bằng save_note.")

if "C" in PART:
    banner("C1. Phiên 1: điều tra và ghi chú")
    run_agent(MEM_SYSTEM, "Đọc log checkout hôm nay, tìm lỗi nghiêm trọng nhất.",
              MEMORY_TOOLS + [READ_LOG_TOOL], {**MEM_HANDLERS, "read_log": read_log})
    print("\nGhi chú đã lưu:", NOTES)
    banner("C2. Phiên 2: messages MỚI HOÀN TOÀN, không có lịch sử phiên 1")
    run_agent(MEM_SYSTEM, "Hôm qua ta phát hiện lỗi gì nghiêm trọng nhất? Đề xuất bước tiếp theo.",
              MEMORY_TOOLS, MEM_HANDLERS)  # cố ý KHÔNG đưa read_log: chỉ có thể nhớ nhờ ghi chú
