"""Bài 3: Coordinator và subagent: context cách ly, chạy song song, và chia việc quá hẹp.

Chạy:  python 03_coordinator.py      (thời gian là mô phỏng, không chờ thật)
"""
from common import banner

COST = {"web": 40, "docs": 60, "synthesis": 30}  # giây


def subagent(role, prompt):
    """Subagent chỉ thấy ĐÚNG prompt này. Không có biến toàn cục, không có lịch sử của coordinator."""
    if role == "synthesis":
        return "báo cáo có nguồn" if "https://" in prompt else "Tôi không nhận được phát hiện nào để tổng hợp."
    return f"[{role}] doanh thu tăng 12% (https://vi-du.test/{role}, 2026-03)"


def elapsed(turns):
    """turns: mỗi phần tử là các lệnh gọi trong MỘT lượt trả lời của coordinator."""
    return sum(max(COST[role] for role in calls) for calls in turns)


def coverage(topic_parts, subtasks):
    return [p for p in topic_parts if p not in subtasks]


def main():
    banner("Context không tự truyền")
    findings = [subagent("web", "tìm"), subagent("docs", "đọc")]
    print("   'Hãy tổng hợp các phát hiện ở trên' ->", subagent("synthesis", "Tổng hợp các phát hiện ở trên"))
    print("   đưa phát hiện vào prompt         ->", subagent("synthesis", "Tổng hợp:\n" + "\n".join(findings)))

    banner("Song song = nhiều lệnh gọi trong CÙNG một lượt")
    print("   mỗi lượt một subagent:", elapsed([["web"], ["docs"], ["synthesis"]]), "giây")
    print("   web + docs cùng lượt :", elapsed([["web", "docs"], ["synthesis"]]), "giây")
    print("   cả ba cùng lượt      :", elapsed([["web", "docs", "synthesis"]]),
          "giây, nhưng synthesis chưa có gì để tổng hợp")

    banner("Chia việc quá hẹp")
    topic = ["điện mặt trời", "điện gió", "thuỷ điện", "địa nhiệt"]
    first = ["điện mặt trời", "điện gió"]
    print("   chủ đề 'năng lượng tái tạo', coordinator giao:", first)
    gaps = coverage(topic, first)
    print("   mọi subagent báo THÀNH CÔNG, báo cáo thiếu:", gaps)
    print("   vòng lặp bổ sung: giao thêm", gaps, "-> còn thiếu:", coverage(topic, first + gaps))


if __name__ == "__main__":
    main()
