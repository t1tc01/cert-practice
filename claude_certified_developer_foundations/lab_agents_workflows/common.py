"""Phần dùng chung cho lab Agents & Workflows.

run_agent() là một harness tự host tối giản: vòng lặp tool_use + giới hạn cứng + 3 loại hook.
Bài 2 viết tay lại vòng lặp này từng bước để bạn hiểu; các bài khác dùng lại nó.

Đổi model để tập rẻ hơn:  $env:LAB_MODEL = "claude-haiku-5-5"
"""
import json
import os

import anthropic

MODEL = os.environ.get("LAB_MODEL", "claude-opus-5-5")
client = anthropic.Anthropic()


def text_of(r):
    return "".join(b.text for b in r.content if b.type == "text")


def banner(title):
    print(f"\n{'=' * 10} {title} {'=' * 10}")


def run_agent(system, user, tools, handlers, *, max_turns=10, token_budget=60_000,
              pre_tool_use=None, post_tool_use=None, on_stop=None, quiet=False):
    """Chạy agent loop. Trả về (response cuối, messages, tổng token đã dùng).

    Hook (đều tuỳ chọn):
      pre_tool_use(name, input)    -> None để cho chạy, hoặc chuỗi lý do để CHẶN.
      post_tool_use(name, input, output) -> chạy SAU khi tool đã chạy (không ngăn được gì).
      on_stop(messages)            -> None để cho dừng, hoặc chuỗi để ĐẨY agent làm tiếp.
    """
    log = (lambda *a: None) if quiet else print
    messages = [{"role": "user", "content": user}]
    used = 0
    r = None
    for turn in range(1, max_turns + 1):
        r = client.messages.create(model=MODEL, max_tokens=4000, system=system,
                                   tools=tools, messages=messages)
        used += r.usage.input_tokens + r.usage.output_tokens
        messages.append({"role": "assistant", "content": r.content})
        log(f"[vòng {turn}] stop_reason={r.stop_reason}  tổng token={used}")

        if r.stop_reason == "tool_use":
            results = []
            for b in r.content:  # chạy MỌI khối tool_use, không chỉ khối đầu
                if b.type != "tool_use":
                    continue
                log(f"   → {b.name}({json.dumps(b.input, ensure_ascii=False)})")
                reason = pre_tool_use(b.name, b.input) if pre_tool_use else None
                if reason:
                    log(f"   ✗ PreToolUse CHẶN: {reason}")
                    results.append({"type": "tool_result", "tool_use_id": b.id,
                                    "content": f"Bị chặn bởi chính sách: {reason}", "is_error": True})
                    continue
                try:
                    out, err = str(handlers[b.name](**b.input)), False
                except Exception as e:
                    out, err = f"{type(e).__name__}: {e}", True
                log(f"   ← {out[:150]!r}")
                if post_tool_use:
                    post_tool_use(b.name, b.input, out)
                results.append({"type": "tool_result", "tool_use_id": b.id,
                                "content": out, "is_error": err})
            messages.append({"role": "user", "content": results})

        elif r.stop_reason == "end_turn":
            push_back = on_stop(messages) if on_stop else None
            if push_back:
                log(f"   ↺ Stop hook đẩy lại: {push_back}")
                messages.append({"role": "user", "content": push_back})
                continue
            log("   ✓ Kết thúc:", text_of(r)[:300])
            return r, messages, used

        else:  # max_tokens, refusal, ...
            log(f"   ! Dừng bất thường: {r.stop_reason}")
            return r, messages, used

        if used > token_budget:
            log(f"   ! Vượt ngân sách {token_budget} token, harness dừng.")
            return r, messages, used

    log(f"   ! Chạm giới hạn {max_turns} vòng, harness dừng.")
    return r, messages, used
