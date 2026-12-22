"""Bài 4: Chẩn đoán RAG theo giai đoạn, và vì sao hybrid search cứu được mã định danh.

Chạy:  python 04_rag_stages.py

"Vector search" ở đây là bản giả: so theo CHỦ ĐỀ, cố tình mù với mã lỗi, giống điểm yếu
thường gặp của embedding.
"""
import re

from common import banner

CHUNKS = {
    "c1": ("mạng", "Lỗi E-4012: hết thời gian chờ khi nối tới cổng thanh toán."),
    "c2": ("mạng", "Lỗi E-4021: chứng chỉ TLS của cổng thanh toán đã hết hạn."),
    "c3": ("mạng", "Kết nối mạng chậm thường do cấu hình proxy."),
    "c4": ("hoàn tiền", "Khách được hoàn tiền trong 14 ngày kể từ khi nhận hàng."),
    "c5": ("hoàn tiền", "Hàng giảm giá không áp dụng chính sách đổi trả."),
    "c6": ("tài khoản", "Đặt lại mật khẩu ở trang Cài đặt."),
}
QUESTIONS = [  # (câu hỏi, chủ đề mà "embedding" nhận ra, chunk đúng)
    ("E-4021 nghĩa là gì?", "mạng", "c2"),
    ("Mua rồi muốn lấy lại tiền thì sao?", "hoàn tiền", "c4"),
    ("Quên pass thì làm thế nào?", "tài khoản", "c6"),
]


def words(text):
    return set(re.findall(r"[\w-]+", text.lower()))


def vector(question, topic):
    return [c for c, (t, _) in CHUNKS.items() if t == topic]


def lexical(question, topic):
    scored = {c: len(words(question) & words(text)) for c, (_, text) in CHUNKS.items()}
    return [c for c in sorted(scored, key=lambda c: -scored[c]) if scored[c]]


def hybrid(question, topic, k=60):
    """Reciprocal Rank Fusion: cộng 1/(k + hạng) từ mỗi danh sách."""
    score = {}
    for ranking in (vector(question, topic), lexical(question, topic)):
        for rank, c in enumerate(ranking, 1):
            score[c] = score.get(c, 0) + 1 / (k + rank)
    return sorted(score, key=lambda c: -score[c])


def recall_at(search, k):
    return sum(gold in search(q, topic)[:k] for q, topic, gold in QUESTIONS) / len(QUESTIONS)


def diagnose(gold_in_index, gold_in_candidates, gold_in_top, answer_ok):
    if answer_ok:
        return "ổn"
    if not gold_in_index:
        return "nạp dữ liệu / chunking"
    if not gold_in_candidates:
        return "embedding / search"
    if not gold_in_top:
        return "reranking"
    return "generation (lúc này mới sửa prompt)"


def main():
    banner("Recall của chunk đúng")
    print(f"   {'':10}{'recall@1':>10}{'recall@3':>10}")
    for name, search in (("vector", vector), ("lexical", lexical), ("hybrid", hybrid)):
        print(f"   {name:10}{recall_at(search, 1):>10.0%}{recall_at(search, 3):>10.0%}")
    print("\n   Hạng 1 cho 'E-4021 nghĩa là gì?':")
    for name, search in (("vector", vector), ("hybrid", hybrid)):
        print(f"      {name:8}{CHUNKS[search(*QUESTIONS[0][:2])[0]][1]}")

    banner("Trả lời sai: hỏng ở giai đoạn nào?")
    for case in ((False, False, False, False), (True, False, False, False),
                 (True, True, False, False), (True, True, True, False)):
        print("   trong index={}, trong top-50={}, trong top-5={}".format(
            *("có" if x else "KHÔNG" for x in case[:3])), "->", diagnose(*case))


if __name__ == "__main__":
    main()
