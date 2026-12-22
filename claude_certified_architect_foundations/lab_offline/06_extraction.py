"""Bài 6: Schema cho dữ liệu lộn xộn, kiểm tra ngữ nghĩa, và khi nào retry vô ích.

Chạy:  python 06_extraction.py
"""
from common import banner

DOCS = {
    "HD-1": {"text": "HD-1, ngày 5/3/2026. Bút 30, vở 50. Tổng 80.", "due": None},
    "HD-2": {"text": "HD-2. Bút 30, vở 50. Tổng 90.", "due": None},
    "HD-3": {"text": "HD-3, hạn 20/03/2026. Ghế 100. Tổng 100. Loại: cho thuê", "due": "2026-03-20"},
}


def fake_model(doc_id, *, nullable, feedback=""):
    """Model giả. Trường bắt buộc mà nguồn không có thì nó BỊA cho đủ schema."""
    doc = DOCS[doc_id]
    items = {"HD-1": [30, 50], "HD-2": [30, 50], "HD-3": [100]}[doc_id]
    stated = {"HD-1": 80, "HD-2": 90, "HD-3": 100}[doc_id]
    due = doc["due"] or (None if nullable else "2026-04-01")
    date_ok = "YYYY-MM-DD" in feedback or doc["due"] is None
    if doc["due"] and not date_ok:
        due = "20/03/2026"
    return {"items": items, "stated_total": stated, "calculated_total": sum(items), "due_date": due,
            "category": "other" if "cho thuê" in doc["text"] else "sale",
            "category_detail": "cho thuê" if "cho thuê" in doc["text"] else None}


def validate(rec, *, need_due=False):
    """Trả về [(loại, thông báo)]. Schema đúng rồi vẫn có thể sai nghĩa."""
    out = []
    if rec["due_date"] and rec["due_date"][4] != "-":
        out.append(("định dạng", f"due_date={rec['due_date']!r}, cần YYYY-MM-DD"))
    if rec["due_date"] is None and need_due:
        out.append(("thiếu", "due_date không có trong tài liệu"))
    if rec["stated_total"] != rec["calculated_total"]:
        out.append(("mâu thuẫn", f"ghi {rec['stated_total']}, cộng lại {rec['calculated_total']}"))
    return out


def extract(doc_id, *, need_due=False, max_tries=3):
    feedback = ""
    for tries in range(1, max_tries + 1):
        rec = fake_model(doc_id, nullable=True, feedback=feedback)
        problems = validate(rec, need_due=need_due)
        fixable = [m for kind, m in problems if kind == "định dạng"]
        if not fixable:
            break  # chỉ lỗi định dạng mới đáng retry
        feedback = "; ".join(fixable)
    return rec, problems, tries


def main():
    banner("Trường bắt buộc khiến model bịa")
    for nullable in (False, True):
        rec = fake_model("HD-1", nullable=nullable)
        print(f"   due_date {'được null' if nullable else 'bắt buộc '} -> {rec['due_date']}")

    banner("Kiểm tra, retry có phản hồi, hoặc chuyển cho người")
    for doc_id in DOCS:
        rec, problems, tries = extract(doc_id, need_due=doc_id == "HD-1")
        print(f"   {doc_id}: {tries} lần gọi, loại={rec['category']}/{rec['category_detail']}, "
              f"hạn={rec['due_date']}")
        print("        ", "-> người xem: " + "; ".join(m for _, m in problems) if problems else "-> nhận")


if __name__ == "__main__":
    main()
