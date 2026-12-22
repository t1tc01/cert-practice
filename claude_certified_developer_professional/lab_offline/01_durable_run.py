"""Bài 1: Checkpoint và idempotency. Agent chết giữa chừng, resume có gửi email hai lần không?

Chạy:  python 01_durable_run.py
"""
import json
import tempfile
from pathlib import Path

from common import banner

STEPS = ["đọc_đơn", "hoàn_tiền", "gửi_email", "đóng_ticket"]
SIDE_EFFECTS = {"hoàn_tiền", "gửi_email"}


class Crash(Exception):
    pass


class OutsideWorld:
    """Hệ thống bên ngoài: không rollback được bằng checkpoint của ta."""

    def __init__(self, dedupe):
        self.dedupe, self.seen, self.log = dedupe, set(), []

    def do(self, action, key):
        if self.dedupe and key in self.seen:
            return "bỏ qua: khoá đã xử lý"
        self.seen.add(key)
        self.log.append(action)
        return "đã làm"


def run(run_id, store, world, *, checkpoint, crash_after=None):
    done = json.loads(store.read_text("utf-8")) if checkpoint and store.exists() else []
    for step in STEPS:
        if step in done:
            continue
        if step in SIDE_EFFECTS:
            # Khoá suy ra từ (lần chạy, bước) nên lần resume tạo lại ĐÚNG khoá cũ.
            world.do(step, key=f"{run_id}:{step}")
        if step == crash_after:
            raise Crash(step)  # chết SAU side effect, TRƯỚC khi ghi checkpoint
        done.append(step)
        store.write_text(json.dumps(done, ensure_ascii=False), "utf-8")


def scenario(name, *, checkpoint, dedupe):
    banner(name)
    with tempfile.TemporaryDirectory() as tmp:
        store, world = Path(tmp) / "ckpt.json", OutsideWorld(dedupe)
        try:
            run("run-42", store, world, checkpoint=checkpoint, crash_after="gửi_email")
        except Crash as e:
            print(f"   process chết ngay sau bước {e}")
        run("run-42", store, world, checkpoint=checkpoint)
        for action in sorted(SIDE_EFFECTS):
            n = world.log.count(action)
            print(f"   {action}: {n} lần {'' if n == 1 else '  <-- TRÙNG'}")


def main():
    scenario("Replay từ đầu, không khoá", checkpoint=False, dedupe=False)
    scenario("Có checkpoint, không khoá", checkpoint=True, dedupe=False)
    scenario("Có checkpoint + khoá idempotency", checkpoint=True, dedupe=True)


if __name__ == "__main__":
    main()
