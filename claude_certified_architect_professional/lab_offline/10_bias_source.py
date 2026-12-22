"""Bài 10: Kết quả lệch giữa hai nhóm. Lệch do dữ liệu, do prompt, hay do cách chấm?

Chạy:  python 10_bias_source.py
"""
from common import banner

# Mức cộng/trừ điểm (trên 100) mà mỗi nguồn gây ra cho nhóm B, theo từng hệ thống
SYSTEMS = {
    "Hệ thống 1": {"retrieval": -14, "prompt": 0, "grader": 0},
    "Hệ thống 2": {"retrieval": 0, "prompt": -11, "grader": 0},
    "Hệ thống 3": {"retrieval": 0, "prompt": 0, "grader": -12},
}
BASE = 80


def measure(system, group, *, retrieval=True, neutral_prompt=False, blind_human=False):
    """Đo điểm của một nhóm trên bộ hồ sơ TƯƠNG ĐƯƠNG, chỉ khác nhóm."""
    s, score = SYSTEMS[system], BASE
    if group == "B":
        score += s["retrieval"] if retrieval else 0
        score += 0 if neutral_prompt else s["prompt"]
        score += 0 if blind_human else s["grader"]
    return score


def gap(system, **change):
    return measure(system, "A", **change) - measure(system, "B", **change)


CHECKS = {"tắt retrieval": {"retrieval": False}, "prompt trung tính": {"neutral_prompt": True},
          "người chấm mù": {"blind_human": True}}
FIX = {"tắt retrieval": "bổ sung, cân bằng kho tài liệu", "prompt trung tính": "sửa cách đặt vấn đề và ví dụ",
       "người chấm mù": "sửa rubric, hiệu chỉnh lại judge"}


def main():
    for system in SYSTEMS:
        banner(f"{system}: nhóm B thấp hơn {gap(system)} điểm")
        for name, change in CHECKS.items():
            left = gap(system, **change)
            print(f"   {name:18} còn lệch {left:3}", "  <-- nguồn. Cách sửa: " + FIX[name] if left == 0 else "")

    banner("Sửa sai nguồn: Hệ thống 1 mà chỉ thêm 'hãy công bằng' vào prompt")
    print("   còn lệch:", gap("Hệ thống 1", neutral_prompt=True))


if __name__ == "__main__":
    main()
