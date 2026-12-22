"""Bài 7: Batch có kịp SLA không, và chỉ gửi lại phần hỏng.

Chạy:  python 07_batch_sla.py
"""
from common import banner

BATCH_MAX_H = 24


def worst_case(window_h):
    """Tài liệu tới ngay sau khi vừa gửi một batch: chờ trọn cửa sổ, rồi chờ batch xong."""
    return window_h + BATCH_MAX_H


def fake_batch(requests, limit=200):
    """Trả kết quả KHÔNG theo thứ tự. Tài liệu quá dài thì lỗi."""
    out = [{"custom_id": cid, "type": "errored" if size > limit else "succeeded"}
           for cid, size in requests.items()]
    return sorted(out, key=lambda r: hash(r["custom_id"]) % 97)


def chunk(cid, size, limit=200):
    n = -(-size // limit)
    return {f"{cid}_part{i + 1}of{n}": min(limit, size - i * limit) for i in range(n)}


def main():
    banner("SLA 30 giờ: gom bao lâu thì gửi một lần?")
    for window in (12, 8, 6, 4):
        w = worst_case(window)
        verdict = "TRỄ" if w > 30 else ("vừa khít, không có dự phòng" if w == 30 else f"kịp, dư {30 - w} giờ")
        print(f"   mỗi {window:2} giờ: tệ nhất {w} giờ -> {verdict}")

    banner("100 tài liệu, 3 cái quá dài")
    docs = {f"doc-{i:03}": 120 for i in range(100)}
    docs.update({"doc-007": 450, "doc-042": 380, "doc-077": 900})
    failed = [r["custom_id"] for r in fake_batch(docs) if r["type"] == "errored"]
    print("   lỗi:", sorted(failed))
    retry = {k: v for cid in failed for k, v in chunk(cid, docs[cid]).items()}
    again = fake_batch(retry)
    print(f"   gửi lại {len(retry)} mảnh thay vì {len(docs)} tài liệu,",
          f"còn lỗi: {sum(r['type'] == 'errored' for r in again)}")
    print("   ví dụ:", sorted(retry)[:3])

    banner("Có nên dùng batch?")
    for job, blocking in (("kiểm tra trước khi merge", True), ("báo cáo nợ kỹ thuật ban đêm", False)):
        print(f"   {job}: {'API thường, có người đang chờ' if blocking else 'batch, giảm 50%'}")


if __name__ == "__main__":
    main()
