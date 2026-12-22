"""Bài 10: Giữ nguồn qua bước tổng hợp, và phân biệt "mâu thuẫn" với "khác thời điểm".

Chạy:  python 10_provenance.py
"""
from collections import defaultdict

from common import banner

FINDINGS = [
    {"metric": "số xe điện", "value": 120, "date": "2024", "source": "Cục Thống kê", "method": "đăng ký"},
    {"metric": "số xe điện", "value": 180, "date": "2025", "source": "Cục Thống kê", "method": "đăng ký"},
    {"metric": "thị phần", "value": 30, "date": "2025", "source": "Viện A", "method": "khảo sát"},
    {"metric": "thị phần", "value": 41, "date": "2025", "source": "Hiệp hội B", "method": "doanh số"},
    {"metric": "số trạm sạc", "value": 900, "date": "2025", "source": "Bộ C", "method": "kiểm đếm"},
    {"metric": "số trạm sạc", "value": 900, "date": "2025", "source": "Viện A", "method": "khảo sát"},
]


def naive(findings):
    """Cách SAI: bỏ nguồn, lấy trung bình."""
    groups = defaultdict(list)
    for f in findings:
        groups[f["metric"]].append(f["value"])
    return {m: sum(v) / len(v) for m, v in groups.items()}


def classify(items):
    same_time = defaultdict(set)
    for f in items:
        same_time[f["date"]].add(f["value"])
    if any(len(v) > 1 for v in same_time.values()):
        return "CÒN TRANH CÃI"
    return "XU HƯỚNG" if len(same_time) > 1 else "ĐÃ XÁC LẬP"


def main():
    banner("Bỏ nguồn, lấy trung bình")
    for m, v in naive(FINDINGS).items():
        print(f"   {m}: {v:g}   <-- không nguồn nào nói con số này" if v not in
              [f["value"] for f in FINDINGS] else f"   {m}: {v:g}")

    banner("Giữ ánh xạ khẳng định -> nguồn")
    groups = defaultdict(list)
    for f in FINDINGS:
        groups[f["metric"]].append(f)
    for m, items in groups.items():
        print(f"   [{classify(items)}] {m}")
        for f in items:
            print(f"        {f['value']:>4}  {f['date']}  {f['source']} ({f['method']})")

    banner("Bỏ trường ngày thì sao?")
    items = [{**f, "date": "?"} for f in groups["số xe điện"]]
    print("   số xe điện:", classify(items), "(sai: thật ra là tăng theo năm)")


if __name__ == "__main__":
    main()
