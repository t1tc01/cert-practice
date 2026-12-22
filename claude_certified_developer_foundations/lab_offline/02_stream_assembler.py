"""Bài 2: Ghép event streaming, gồm input_json_delta và lỗi giữa chừng.

Chạy:  python 02_stream_assembler.py

Các event có dạng giống API thật nhưng được viết sẵn, nên bạn thấy được những ca hiếm:
lỗi giữa luồng dù HTTP đã là 200, và tool input bị cắt vì max_tokens.
"""
import json

from common import banner


class StreamFailed(Exception):
    pass


def assemble(events):
    """Trả về (blocks, stop_reason). Mỗi tool_use hoàn chỉnh có thêm khoá 'input'."""
    blocks, partial, stop_reason, finished = {}, {}, None, False
    for ev in events:
        match ev["type"]:
            case "content_block_start":
                blocks[ev["index"]] = dict(ev["content_block"])
                partial[ev["index"]] = ""
            case "content_block_delta":
                d = ev["delta"]
                if d["type"] == "text_delta":
                    blocks[ev["index"]]["text"] += d["text"]
                elif d["type"] == "input_json_delta":
                    partial[ev["index"]] += d["partial_json"]  # CHỈ gom, chưa parse
            case "content_block_stop":
                b = blocks[ev["index"]]
                if b["type"] == "tool_use":
                    try:
                        b["input"] = json.loads(partial[ev["index"]] or "{}")
                    except json.JSONDecodeError:
                        b["input"], b["broken"] = None, True
            case "message_delta":
                stop_reason = ev["delta"]["stop_reason"]
            case "message_stop":
                finished = True
            case "error":  # HTTP đã trả 200, lỗi đến trong thân luồng
                raise StreamFailed(ev["error"]["type"])
            case _:
                pass  # ping, event mới: bỏ qua, không crash
    if not finished:
        raise StreamFailed("luồng đứt trước message_stop")
    return list(blocks.values()), stop_reason


def tool_events(pieces, stop_reason):
    yield {"type": "message_start", "message": {}}
    yield {"type": "content_block_start", "index": 0,
           "content_block": {"type": "text", "text": ""}}
    yield {"type": "content_block_delta", "index": 0,
           "delta": {"type": "text_delta", "text": "Để tôi lưu ghi chú."}}
    yield {"type": "content_block_stop", "index": 0}
    yield {"type": "content_block_start", "index": 1,
           "content_block": {"type": "tool_use", "id": "toolu_1", "name": "save_note", "input": {}}}
    for p in pieces:
        yield {"type": "content_block_delta", "index": 1,
               "delta": {"type": "input_json_delta", "partial_json": p}}
    yield {"type": "content_block_stop", "index": 1}
    yield {"type": "message_delta", "delta": {"stop_reason": stop_reason}}
    yield {"type": "message_stop"}


PIECES = ['{"title": "Họp', ' tuần", "bo', 'dy": "Chốt ngày 5"}']


def main():
    banner("SAI: parse từng mảnh")
    for p in PIECES:
        try:
            print("  ", json.loads(p))
        except json.JSONDecodeError as e:
            print(f"   {p!r}: JSONDecodeError ({e.msg})")

    banner("ĐÚNG: gom rồi parse sau content_block_stop")
    blocks, stop = assemble(tool_events(PIECES, "tool_use"))
    print("   stop_reason:", stop)
    print("   input      :", blocks[1]["input"])

    banner("max_tokens cắt giữa tool input")
    blocks, stop = assemble(tool_events(PIECES[:2], "max_tokens"))
    print("   stop_reason:", stop, "| hỏng:", blocks[1].get("broken", False))
    print("   -> KHÔNG chạy tool. Gọi lại với max_tokens cao hơn.")

    banner("Lỗi giữa luồng (HTTP vẫn 200)")

    def broken():
        yield from list(tool_events(PIECES, "tool_use"))[:3]
        yield {"type": "error", "error": {"type": "overloaded_error"}}

    try:
        assemble(broken())
    except StreamFailed as e:
        print(f"   StreamFailed: {e}. Phần chữ đã hiện là chưa hoàn chỉnh.")


if __name__ == "__main__":
    main()
