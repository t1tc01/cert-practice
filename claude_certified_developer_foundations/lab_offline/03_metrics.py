"""Bài 3: Accuracy đánh lừa thế nào, và vì sao phải so theo category.

Chạy:  python 03_metrics.py
"""
from collections import defaultdict

from common import banner


def confusion(pairs):
    """pairs: danh sách (thực_tế, dự_đoán) kiểu bool. Trả về tp, fp, fn, tn."""
    tp = sum(t and p for t, p in pairs)
    fp = sum(not t and p for t, p in pairs)
    fn = sum(t and not p for t, p in pairs)
    return tp, fp, fn, len(pairs) - tp - fp - fn


def scores(pairs):
    tp, fp, fn, tn = confusion(pairs)
    precision = tp / (tp + fp) if tp + fp else None  # chưa báo ca nào: không xác định
    recall = tp / (tp + fn) if tp + fn else None
    return {"accuracy": (tp + tn) / len(pairs), "precision": precision, "recall": recall}


def fmt(v):
    return "không xác định" if v is None else f"{v:.1%}"


def by_category(rows):
    """rows: danh sách (category, đúng?). Trả về {category: tỷ lệ đúng}, kèm 'TỔNG'."""
    groups = defaultdict(list)
    for cat, ok in rows:
        groups[cat].append(ok)
        groups["TỔNG"].append(ok)
    return {c: sum(v) / len(v) for c, v in groups.items()}


def main():
    # 1.000 giao dịch, 10 gian lận.
    lazy = [(True, False)] * 10 + [(False, False)] * 990
    real = [(True, True)] * 8 + [(True, False)] * 2 + [(False, True)] * 12 + [(False, False)] * 978
    banner("Gian lận: 10 ca trong 1.000")
    for name, pairs in (("Luôn nói 'bình thường'", lazy), ("Bộ phát hiện thật", real)):
        print(f"   {name:24}", "  ".join(f"{k}={fmt(v)}" for k, v in scores(pairs).items()))
    print("   Accuracy xếp bộ vô dụng cao hơn. Recall mới lộ ra sự thật.")

    banner("Prompt mới: tổng tăng, nhưng ...")
    before = [("hoá đơn", i < 64) for i in range(80)] + [("khiếu nại", i < 18) for i in range(20)]
    after = [("hoá đơn", i < 72) for i in range(80)] + [("khiếu nại", i < 12) for i in range(20)]
    b, a = by_category(before), by_category(after)
    for cat in ("TỔNG", "hoá đơn", "khiếu nại"):
        flag = "  <-- HỎNG" if a[cat] < b[cat] else ""
        print(f"   {cat:10} {b[cat]:.0%} -> {a[cat]:.0%}{flag}")


if __name__ == "__main__":
    main()
