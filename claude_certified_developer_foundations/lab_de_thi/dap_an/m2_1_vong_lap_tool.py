"""Lời giải lab 2.1: Vòng lặp tool"""


def chay_tool(khoi, kho_tool):
    try:
        ket_qua = kho_tool[khoi["name"]](khoi["input"])
    except Exception as e:      # tool hỏng vẫn phải có tool_result, nếu không request sau bị 400
        return {"type": "tool_result", "tool_use_id": khoi["id"], "is_error": True,
                "content": f"{type(e).__name__}: {e}"}
    return {"type": "tool_result", "tool_use_id": khoi["id"], "content": str(ket_qua)}


def tro_ly(api, model, cau_hoi, tools, kho_tool, max_tokens=2000, toi_da_luot=8):
    messages = [{"role": "user", "content": cau_hoi}]
    for _ in range(toi_da_luot):
        r = api.messages.create(model=model, max_tokens=max_tokens, tools=tools, messages=messages)

        # Đọc stop_reason TRƯỚC khi đọc content
        if r["stop_reason"] == "max_tokens":
            max_tokens *= 2                 # bỏ response cụt, gửi lại request cũ với trần cao hơn
            continue
        if r["stop_reason"] == "pause_turn":
            messages.append({"role": "assistant", "content": r["content"]})     # gửi lại nguyên văn
            continue
        if r["stop_reason"] != "tool_use":
            return "".join(k["text"] for k in r["content"] if k["type"] == "text")

        messages.append({"role": "assistant", "content": r["content"]})
        messages.append({"role": "user", "content": [       # MỌI kết quả trong MỘT message
            chay_tool(k, kho_tool) for k in r["content"] if k["type"] == "tool_use"]})
    raise RuntimeError(f"Chưa xong sau {toi_da_luot} lượt")
