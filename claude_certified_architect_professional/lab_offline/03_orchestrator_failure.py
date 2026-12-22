"""Bài 3: Subagent hỏng thì cứu được. Orchestrator hỏng thì mất hết, trừ khi có checkpoint.

Chạy:  python 03_orchestrator_failure.py
"""
from common import banner

UNITS = [f"hợp đồng {i}" for i in range(1, 21)]
FLAKY = {"hợp đồng 7": 1, "hợp đồng 13": 99}   # số lần đầu tiên bị lỗi
CRASH_AFTER = 12                               # orchestrator chết sau khi gom chừng này kết quả


class Crash(Exception):
    pass


def subagent(unit, attempt):
    if attempt <= FLAKY.get(unit, 0):
        return None
    return f"tóm tắt {unit}"


def orchestrate(store, *, retry, crash):
    calls = 0
    for unit in UNITS:
        if unit in store:
            continue
        for attempt in range(1, (3 if retry else 1) + 1):
            calls += 1
            if (result := subagent(unit, attempt)):
                store[unit] = result
                break
        if crash and len(store) == CRASH_AFTER:
            raise Crash(calls)
    return calls


def report(store, *, check):
    missing = [u for u in UNITS if u not in store]
    if check and missing:
        return f"{len(store)}/{len(UNITS)} hợp đồng. THIẾU: {', '.join(missing)}"
    return "Đã tổng hợp toàn bộ hợp đồng."


def main():
    banner("Subagent lỗi, không đối soát")
    store = {}
    orchestrate(store, retry=False, crash=False)
    print("  ", report(store, check=False), f"  (thật ra có {len(store)}/{len(UNITS)})")

    banner("Có retry và đối soát số trả về với số đã giao")
    store = {}
    calls = orchestrate(store, retry=True, crash=False)
    print("  ", report(store, check=True), f"  ({calls} lần gọi)")

    for name, durable in (("Orchestrator chết, trạng thái chỉ ở trong RAM", False),
                          ("Orchestrator chết, có checkpoint", True)):
        banner(name)
        store = {}
        try:
            orchestrate(store, retry=True, crash=True)
        except Crash as e:
            first = e.args[0]
        if not durable:
            store = {}
        second = orchestrate(store, retry=True, crash=False)
        print(f"   trước khi chết {first} lần gọi, chạy lại thêm {second}, tổng {first + second}")


if __name__ == "__main__":
    main()
