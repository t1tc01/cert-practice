"""Bài 5: Phiên dài thì xử lý context thế nào? So số token và việc còn nhớ dữ kiện quan trọng.

Chạy:  python 05_context_lifecycle.py
"""
from common import banner

TURNS = 40
WINDOW = 100_000
SYSTEM = 3_000
CHAT, TOOL = 300, 4_000        # token thêm vào mỗi lượt: hội thoại, kết quả tool
FACT_TURN = 2                  # khách nói mã hợp đồng ở lượt này
CATALOG_ALL, CATALOG_LIGHT, DETAIL = 45_000, 1_500, 2_000


def run(*, clear_tools=False, compact_at=None, memory=False, base=SYSTEM):
    chat = tools = 0
    billed = peak = compactions = 0
    fact_in_context = False
    for turn in range(1, TURNS + 1):
        chat += CHAT
        tools += TOOL
        fact_in_context |= turn == FACT_TURN
        if clear_tools:
            tools = min(tools, 3 * TOOL)       # chỉ giữ 3 kết quả tool gần nhất
        if compact_at and base + chat + tools > compact_at:
            chat, tools = 1_500, 0             # tóm tắt làm rơi chi tiết nhỏ
            compactions += 1
            fact_in_context = False
        size = base + chat + tools
        if size > WINDOW:
            return f"HỎNG ở lượt {turn}: {size:,} token vượt cửa sổ"
        billed += size
        peak = max(peak, size)
    fact = "còn" if fact_in_context or memory else "MẤT"
    return f"đỉnh {peak:7,}  tổng input {billed:10,}  tóm tắt {compactions} lần  mã hợp đồng: {fact}"


def main():
    banner(f"Phiên {TURNS} lượt, cửa sổ {WINDOW:,} token")
    print("   không làm gì                  ", run())
    print("   compaction ở 80.000           ", run(compact_at=80_000))
    print("   compaction + memory           ", run(compact_at=80_000, memory=True))
    print("   xoá kết quả tool cũ           ", run(clear_tools=True))

    banner("Nạp hết từ đầu hay khám phá dần? (tài liệu tham khảo 45.000 token)")
    for used in (1, 5, 22):
        up_front = CATALOG_ALL
        progressive = CATALOG_LIGHT + used * DETAIL
        better = "nạp dần" if progressive < up_front else "nạp hết"
        print(f"   cần {used:2} mục: nạp hết {up_front:,}, nạp dần {progressive:6,} + {used} lượt tra -> {better}")


if __name__ == "__main__":
    main()
