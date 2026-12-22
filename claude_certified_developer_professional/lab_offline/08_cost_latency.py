"""Bài 8: Cost per success, cascade, và đường găng của độ trễ.

Chạy:  python 08_cost_latency.py      (giá và tỷ lệ là ví dụ)
"""
from common import banner

SMALL, LARGE = 0.002, 0.020          # USD mỗi lần gọi
HUMAN = 0.50                         # chi phí khi trả lời sai, người phải xử lý lại


def report(name, cost, success):
    total = cost + (1 - success) * HUMAN
    print(f"   {name:34} mỗi request ${cost:.4f}  đúng {success:.0%}  "
          f"mỗi lần đúng ${cost / success:.4f}  gồm sửa lỗi ${total:.4f}")


def cascade(p_small_ok, catch, p_large_ok=0.96, false_alarm=0.05):
    """catch: tỷ lệ câu sai của model nhỏ mà bộ kiểm tra phát hiện được để leo thang."""
    escalate = (1 - p_small_ok) * catch + p_small_ok * false_alarm
    success = p_small_ok * (1 - false_alarm) + escalate * p_large_ok
    return SMALL + escalate * LARGE, success


def main():
    banner("Chi phí")
    report("chỉ model nhỏ", SMALL, 0.80)
    report("chỉ model lớn", LARGE, 0.96)
    report("cascade, bộ kiểm tra tốt (90%)", *cascade(0.80, 0.90))
    report("cascade, bộ kiểm tra kém (20%)", *cascade(0.80, 0.20))

    banner("Độ trễ một lượt agent (ms)")
    ttft, generate, tools = 800, 4_000, {"crm": 1_500, "kho": 1_200, "giá": 300}
    base = ttft + sum(tools.values()) + generate
    rows = {
        "gốc: tool tuần tự, không stream": (base, base),
        "+ streaming": (base - generate, base),
        "+ tool song song": (ttft + max(tools.values()), ttft + max(tools.values()) + generate),
        "+ cache prefix (TTFT 800 -> 300)": (300 + 1_500, 300 + 1_500 + generate),
        "+ rút output còn một nửa": (300 + 1_500, 300 + 1_500 + generate // 2),
    }
    print(f"   {'':36}{'chữ đầu tiên':>14}{'tổng':>8}")
    for name, (first, total) in rows.items():
        print(f"   {name:36}{first:>14}{total:>8}")


if __name__ == "__main__":
    main()
