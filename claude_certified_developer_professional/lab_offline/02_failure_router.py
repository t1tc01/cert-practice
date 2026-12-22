"""Bài 2: Phân nhánh theo loại lỗi, so với "hỏng gì cũng retry". Kèm circuit breaker.

Chạy:  python 02_failure_router.py
"""
from collections import Counter

from common import banner

# Mỗi request thật sự cần gì để thành công (model giả lập biết trước).
WORKLOAD = (["ok"] * 80 + ["rate_limit"] * 8 + ["too_long_output"] * 6
            + ["refusal"] * 4 + ["bad_request"] * 2)


def fake_api(kind, attempt, max_tokens):
    """Trả về (http, stop_reason)."""
    if kind == "rate_limit" and attempt < 2:
        return 429, None
    if kind == "bad_request":
        return 400, None
    if kind == "refusal":
        return 200, "refusal"
    if kind == "too_long_output" and max_tokens < 4000:
        return 200, "max_tokens"
    return 200, "end_turn"


def blind(kind):
    for attempt in range(5):
        if fake_api(kind, attempt, 1000) == (200, "end_turn"):
            return "thành công", attempt + 1
    return "bỏ cuộc", 5


def routed(kind):
    max_tokens, calls = 1000, 0
    for attempt in range(5):
        calls += 1
        http, stop = fake_api(kind, attempt, max_tokens)
        if http in (429, 500, 529):
            continue  # thật: chờ retry-after, hoặc backoff + jitter
        if http >= 400:
            return "báo lỗi cho dev", calls
        if stop == "refusal":
            return "đường xử lý an toàn", calls
        if stop == "max_tokens":
            max_tokens = 4000
            continue
        if stop == "model_context_window_exceeded":
            return "cắt bớt context", calls
        return "thành công", calls
    return "bỏ cuộc", calls


class Breaker:
    """closed -> open sau N lỗi liên tiếp -> half-open sau cooldown -> closed nếu thử thành công."""

    def __init__(self, threshold=3, cooldown=10):
        self.threshold, self.cooldown = threshold, cooldown
        self.fails, self.opened_at = 0, None

    def allow(self, now):
        return self.opened_at is None or now - self.opened_at >= self.cooldown

    def record(self, ok, now):
        if ok:
            self.fails, self.opened_at = 0, None
        else:
            self.fails += 1
            if self.fails >= self.threshold:
                self.opened_at = now


def main():
    for name, policy in (("Retry mù", blind), ("Phân nhánh theo loại lỗi", routed)):
        banner(name)
        outcomes, calls = Counter(), 0
        for kind in WORKLOAD:
            outcome, n = policy(kind)
            outcomes[outcome] += 1
            calls += n
        print(f"   {calls} lần gọi cho {len(WORKLOAD)} request")
        for outcome, n in outcomes.most_common():
            print(f"   {n:3}  {outcome}")

    banner("Circuit breaker: dịch vụ sập từ giây 5 đến giây 34")
    breaker, line, sent_while_down = Breaker(), "", 0
    for t in range(50):
        down = 5 <= t < 35
        if not breaker.allow(t):
            line += "-"
            continue
        breaker.record(not down, t)
        sent_while_down += down
        line += "x" if down else "."
    print("   " + line)
    print("   . thành công   x lỗi   - không gọi, trả lời suy giảm ngay")
    print(f"   Chỉ {sent_while_down} lần gọi vào dịch vụ đang sập, thay vì 30")


if __name__ == "__main__":
    main()
