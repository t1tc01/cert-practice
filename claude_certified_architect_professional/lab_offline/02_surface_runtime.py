"""Bài 2: Chọn nơi triển khai và runtime. Ràng buộc cứng loại trước, sở thích xét sau.

Chạy:  python 02_surface_runtime.py
Bảng dưới là mô hình ĐÃ GIẢN LƯỢC, theo giả định của exam guide: runtime do Anthropic chạy không có trên
cloud marketplace. Tính năng từng nền tảng đổi nhanh: tra tài liệu khi làm thật.
"""
from common import banner

OPTIONS = {
    "Anthropic API + Managed Agents": {
        "tính năng sớm nhất", "Anthropic chạy vòng lặp"},
    "Anthropic API + vòng lặp tự viết": {"tính năng sớm nhất", "ZDR", "kiểm soát vòng lặp"},
    "Cloud marketplace + vòng lặp tự viết": {"trong cloud của khách", "kiểm soát vòng lặp"},
}

CASES = {
    "Startup, việc chạy nhiều giờ, đội 2 người": (set(), ["Anthropic chạy vòng lặp", "tính năng sớm nhất"]),
    "Ngân hàng, dữ liệu phải ở trong cloud đã duyệt": (
        {"trong cloud của khách"}, ["tính năng sớm nhất", "Anthropic chạy vòng lặp"]),
    "Hợp đồng cấm lưu prompt": ({"ZDR"}, ["Anthropic chạy vòng lặp"]),
    "Vừa trong cloud của khách, vừa để Anthropic chạy vòng lặp": (
        {"trong cloud của khách", "Anthropic chạy vòng lặp"}, []),
}


def choose(hard, wishes):
    alive = {n: have for n, have in OPTIONS.items() if hard <= have}
    if not alive:
        return None, []
    best = max(alive, key=lambda n: sum(w in alive[n] for w in wishes))
    return best, [w for w in wishes if w not in alive[best]]


def main():
    for case, (hard, wishes) in CASES.items():
        banner(case)
        print("   ràng buộc cứng:", ", ".join(sorted(hard)) or "không có")
        best, given_up = choose(hard, wishes)
        if best is None:
            print("   -> KHÔNG phương án nào đạt. Quay lại hỏi: ràng buộc nào thật sự cứng?")
            continue
        print("   ->", best)
        print("   phải chấp nhận mất:", ", ".join(given_up) or "không gì trong danh sách mong muốn")


if __name__ == "__main__":
    main()
