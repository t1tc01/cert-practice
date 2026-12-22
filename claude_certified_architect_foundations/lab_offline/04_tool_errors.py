"""Bài 4: Lỗi có cấu trúc giúp agent phục hồi. Lỗi chung chung thì không.

Chạy:  python 04_tool_errors.py
"""
from common import banner


def err(category, retryable, message, **extra):
    return {"isError": True, "errorCategory": category, "isRetryable": retryable,
            "message": message, **extra}


CASES = {  # tên ca -> các kết quả lần lượt mà tool trả về
    "timeout rồi được": [err("transient", True, "CRM quá thời gian"), {"isError": False, "rows": ["DH-7"]}],
    "mã đơn sai dạng": [err("validation", False, "order_id phải dạng DH-<số>")] * 5,
    "quá hạn đổi trả": [err("business", False, "Đơn quá 30 ngày, không hoàn tự động")] * 5,
    "không có quyền": [err("permission", False, "Agent không được xem đơn VIP")] * 5,
    "không có đơn nào": [{"isError": False, "rows": []}],
}


def flatten(result):
    """Cách SAI: mọi lỗi thành một câu, mất phân loại."""
    return {"isError": True, "message": "Operation failed"} if result["isError"] else result


def hide(result):
    """Cách SAI hơn: nuốt lỗi, trả rỗng như thành công."""
    return {"isError": False, "rows": []} if result["isError"] else result


def agent(results, transform, max_tries=4):
    for tries, raw in enumerate(results[:max_tries], 1):
        r = transform(raw)
        if not r["isError"]:
            return tries, f"tìm thấy {r['rows']}" if r["rows"] else "nói với khách: bạn không có đơn nào"
        if "errorCategory" not in r:
            continue  # không biết gì nên chỉ còn cách thử lại
        if r["isRetryable"]:
            continue
        return tries, {"validation": "sửa tham số / hỏi lại khách", "business": "giải thích chính sách",
                       "permission": "chuyển cho người"}[r["errorCategory"]]
    return max_tries, "bỏ cuộc, không biết vì sao"


def main():
    for name, transform in (("Có cấu trúc", lambda r: r), ("'Operation failed'", flatten),
                            ("Nuốt lỗi thành rỗng", hide)):
        banner(name)
        total = 0
        for case, results in CASES.items():
            tries, outcome = agent(results, transform)
            total += tries
            print(f"   {case:18} {tries} lần gọi -> {outcome}")
        print("   tổng số lần gọi:", total)

    banner("Subagent báo lên coordinator")
    report = {"status": "partial", "failure_type": "timeout", "attempted": "báo cáo ngành 2026",
              "partial_results": ["2 trong 3 nguồn"], "alternatives": ["thử nguồn thống kê nhà nước"]}
    for k, v in report.items():
        print(f"   {k}: {v}")
    print("   -> báo cáo cuối ghi rõ: 'Phần 2026 thiếu một nguồn do timeout'")


if __name__ == "__main__":
    main()
