"""Bài 8: Tóm tắt làm rơi con số. Khối "case facts" giữ chúng lại. Kèm việc tỉa output tool.

Chạy:  python 08_case_facts.py
"""
import json
import re

from common import banner

TURNS = [
    "Khách: đơn DH-771 bị vỡ, tôi trả 1.250.000đ ngày 03/11.",
    "Agent: đã xác nhận, hoàn 15% vì chỉ hỏng một phần.",
    "Khách: nhân viên trước hứa hoàn trước 20/11.",
    "Khách: còn đơn DH-802 giao trễ 6 ngày thì sao?",
]


def summarize(turns):
    """Bản tóm tắt điển hình: đúng ý, mất số."""
    return "Khách có một đơn hỏng, đã đồng ý hoàn một phần, được hứa sớm có tiền; hỏi thêm một đơn giao trễ."


def case_facts(turns):
    text = " ".join(turns)
    return {"đơn": re.findall(r"DH-\d+", text), "số tiền": re.findall(r"[\d.]+đ", text),
            "tỷ lệ": re.findall(r"\d+%", text), "ngày": re.findall(r"\d{2}/\d{2}", text),
            "trễ": re.findall(r"\d+ ngày", text)}


def answerable(context):
    needed = {"mã đơn": "DH-771", "số tiền": "1.250.000", "tỷ lệ": "15%", "hạn đã hứa": "20/11"}
    return {k: v in context for k, v in needed.items()}


ORDER = {f"internal_{i}": f"giá trị nội bộ {i}" for i in range(36)} | {
    "order_id": "DH-771", "status": "delivered", "total": 1250000, "delivered_at": "2026-11-05",
    "return_window_days": 30}
KEEP = ("order_id", "status", "total", "delivered_at", "return_window_days")


def main():
    summary = summarize(TURNS)
    for name, ctx in (("Chỉ tóm tắt", summary),
                      ("Tóm tắt + case facts", summary + json.dumps(case_facts(TURNS), ensure_ascii=False))):
        banner(name)
        for k, ok in answerable(ctx).items():
            print(f"   {k:11} {'còn' if ok else 'MẤT'}")

    banner("Tỉa output của tool (ước lượng bằng số ký tự)")
    full, slim = json.dumps(ORDER, ensure_ascii=False), json.dumps({k: ORDER[k] for k in KEEP})
    print(f"   {len(ORDER)} trường: {len(full)} ký tự   ->   {len(KEEP)} trường: {len(slim)} ký tự")
    print(f"   sau 10 lần tra đơn, context mang theo {10 * len(full)} so với {10 * len(slim)} ký tự")


if __name__ == "__main__":
    main()
