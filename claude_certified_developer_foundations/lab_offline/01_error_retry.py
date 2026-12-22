"""Bài 1: Rẽ nhánh theo loại lỗi, backoff + jitter, và bẫy nhân số lần thử.

Chạy:  python 01_error_retry.py

"Máy chủ" là giả lập và thời gian chờ chỉ được cộng dồn (không ngủ thật).
Lưu ý: SDK anthropic đã tự retry 2 lần. Bài này viết tay để bạn hiểu bên trong,
không phải để bạn bọc thêm một lớp retry quanh SDK.
"""
import random

from common import banner

RETRYABLE = {429, 500, 502, 503, 504, 529}


class ApiError(Exception):
    def __init__(self, status, kind, retry_after=None):
        super().__init__(f"{status} {kind}")
        self.status, self.retry_after = status, retry_after


class FakeServer:
    """Trả lần lượt các kết quả trong kịch bản; hết kịch bản thì lặp lại phần tử cuối."""

    def __init__(self, *script):
        self.script, self.calls = script, 0

    def call(self):
        step = self.script[min(self.calls, len(self.script) - 1)]
        self.calls += 1
        if isinstance(step, ApiError):
            raise step
        return step


def call_with_retry(fn, max_retries=2, base=1.0, cap=30.0):
    """Thử tối đa 1 + max_retries lần. Trả về (kết quả, tổng số giây đáng lẽ phải chờ)."""
    waited = 0.0
    for attempt in range(max_retries + 1):
        try:
            return fn(), waited
        except ApiError as e:
            if e.status not in RETRYABLE:
                print(f"   {e}: lỗi vĩnh viễn, KHÔNG retry")
                raise
            if attempt == max_retries:
                print(f"   {e}: hết lượt thử")
                raise
            if e.retry_after is not None:
                delay, why = e.retry_after, "theo retry-after"
            else:
                delay, why = random.uniform(0, min(cap, base * 2 ** attempt)), "backoff + jitter"
            waited += delay
            print(f"   {e}: chờ {delay:.2f}s ({why})")


def run(title, server, **kw):
    banner(title)
    try:
        result, waited = call_with_retry(server.call, **kw)
        print(f"   -> {result!r} sau {server.calls} lần gọi, chờ tổng {waited:.2f}s")
    except ApiError as e:
        print(f"   -> thất bại: {e}, đã gọi {server.calls} lần")


if __name__ == "__main__":
    run("529 hai lần rồi thành công",
        FakeServer(ApiError(529, "overloaded_error"), ApiError(529, "overloaded_error"), "OK"))
    run("429 có retry-after = 7",
        FakeServer(ApiError(429, "rate_limit_error", retry_after=7), "OK"))
    run("400: request sai, thử lại vô ích",
        FakeServer(ApiError(400, "invalid_request_error")))

    banner("Bẫy: vòng lặp 5 lần của bạn bọc ngoài SDK đã retry 2 lần")
    server = FakeServer(ApiError(529, "overloaded_error"))

    def sdk_call():  # SDK: 1 lần đầu + 2 lần retry, làm trong im lặng
        for i in range(3):
            try:
                return server.call()
            except ApiError:
                if i == 2:
                    raise

    for _ in range(5):
        try:
            sdk_call()
        except ApiError:
            pass
    print(f"   Bạn tưởng thử 5 lần, máy chủ đang quá tải nhận {server.calls} lần.")
