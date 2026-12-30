"""Lời giải lab 6.1: Giữ một phiên dài khoẻ mạnh"""
import json

DA_CAT = "[Đã cất ra ngoài. Đọc lại bằng mã "


def _dai(khoi):
    noi_dung = khoi.get(khoi["type"]) or khoi.get("content") or khoi.get("input") or ""
    return len(noi_dung if isinstance(noi_dung, str) else json.dumps(noi_dung, ensure_ascii=False))


def thu_chiem_nhieu_nhat(messages):
    chu = {}
    for m in messages:
        khoi = m["content"]
        if isinstance(khoi, str):
            khoi = [{"type": "text", "text": khoi}]
        for k in khoi:
            chu[k["type"]] = chu.get(k["type"], 0) + _dai(k)
    return max(chu, key=chu.get)


def don_tool_cu(messages, luu, giu=2):
    ma = [k["tool_use_id"] for m in messages if isinstance(m["content"], list)
          for k in m["content"] if k["type"] == "tool_result"]
    cu = set(ma[:-giu] if giu else ma)

    def don(k):
        if k["type"] != "tool_result" or k["tool_use_id"] not in cu:
            return k
        if str(k["content"]).startswith(DA_CAT):    # đã cất rồi, cất nữa là ghi đè bản thật
            return k
        luu(k["tool_use_id"], k["content"])         # cất TRƯỚC. Lỗi ở đây thì chưa có gì bị xoá
        return {**k, "content": f"{DA_CAT}{k['tool_use_id']}]"}     # khối còn nguyên, chỉ thay chữ

    return [m if isinstance(m["content"], str) else {**m, "content": [don(k) for k in m["content"]]}
            for m in messages]


def tao_request(model, luat, messages, tools, tool_quan_trong):
    return {
        "model": model, "max_tokens": 4000, "tools": tools,
        "system": luat,             # tóm tắt chỉ đụng tới messages
        "messages": messages,
        "betas": ["context-management-2025-06-27"],
        "context_management": {"edits": [
            {"type": "clear_thinking_20251015",             # luôn đứng đầu danh sách
             "keep": {"type": "thinking_turns", "value": 3}},
            {"type": "clear_tool_uses_20250919",
             "trigger": {"type": "input_tokens", "value": 100_000},
             "keep": {"type": "tool_uses", "value": 5},
             "clear_at_least": {"type": "input_tokens", "value": 10_000},
             "exclude_tools": list(tool_quan_trong)},
        ]},
    }
