"""Phần dùng chung cho lab "Ranh giới ứng dụng".

Đổi model để tập rẻ hơn:  $env:LAB_MODEL = "claude-haiku-5-5"
"""
import os

import anthropic

MODEL = os.environ.get("LAB_MODEL", "claude-opus-5-5")
client = anthropic.Anthropic()  # tự nhận ANTHROPIC_API_KEY hoặc profile từ `ant auth login`


def text_of(r):
    """Gộp mọi khối text của response (content[0] có thể là thinking)."""
    return "".join(b.text for b in r.content if b.type == "text")


def ask(system, user, max_tokens=2000, **kw):
    """Gọi một lượt đơn giản, trả về (text, response)."""
    params = {"model": MODEL, "max_tokens": max_tokens,
              "messages": [{"role": "user", "content": user}], **kw}
    if system:
        params["system"] = system
    r = client.messages.create(**params)
    if r.stop_reason == "refusal":
        return "<refusal>", r
    return text_of(r), r


def banner(title):
    print(f"\n{'=' * 10} {title} {'=' * 10}")
