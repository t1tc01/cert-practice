"""Bài 10: Chia việc cho agent song song, và khi nào AI review được quyền chặn merge.

Chạy:  python 10_fleet.py
"""
from collections import Counter
from itertools import combinations

from common import banner

BY_LAYER = {  # chia theo tầng: ai cũng đụng cùng vài file
    "thêm API": {"api/order.py", "api/user.py", "models.py"},
    "thêm validate": {"api/order.py", "api/user.py"},
    "thêm log": {"api/order.py", "api/user.py", "models.py"},
}
BY_MODULE = {  # chia theo module: mỗi agent trọn một phần
    "module order": {"api/order.py", "tests/test_order.py"},
    "module user": {"api/user.py", "tests/test_user.py"},
    "models (làm trước)": {"models.py"},
}


def conflicts(plan):
    return [(a, b, plan[a] & plan[b]) for a, b in combinations(plan, 2) if plan[a] & plan[b]]


# Shadow mode: (mức rủi ro, AI báo lỗi?, người xác nhận là lỗi thật?)
SHADOW = ([("thường", True, True)] * 45 + [("thường", True, False)] * 5
          + [("thường", False, True)] * 10 + [("thường", False, False)] * 140
          + [("auth", True, True)] * 4 + [("auth", True, False)] * 6
          + [("auth", False, True)] * 6 + [("auth", False, False)] * 14)


def precision_recall(rows):
    c = Counter((ai, human) for _, ai, human in rows)
    tp, fp, fn = c[True, True], c[True, False], c[False, True]
    return tp / (tp + fp), tp / (tp + fn)


def decide(p, r, min_p=0.85, min_r=0.75):
    return "được chặn merge" if p >= min_p and r >= min_r else "giữ shadow, người review"


def main():
    for name, plan in (("Chia theo tầng", BY_LAYER), ("Chia theo module", BY_MODULE)):
        banner(name)
        pairs = conflicts(plan)
        for a, b, files in pairs:
            print(f"   ĐỤNG  {a} / {b}: {', '.join(sorted(files))}")
        print(f"   {len(pairs)}/{len(list(combinations(plan, 2)))} cặp agent đụng file")

    banner("AI review ở shadow mode")
    groups = {"tất cả": SHADOW, **{g: [r for r in SHADOW if r[0] == g] for g in ("thường", "auth")}}
    for name, rows in groups.items():
        p, r = precision_recall(rows)
        print(f"   {name:8} n={len(rows):3}  precision {p:.0%}  recall {r:.0%}  -> {decide(p, r)}")


if __name__ == "__main__":
    main()
