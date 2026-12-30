"""Lời giải lab 8.4: Nhiều tool và chọn cơ chế"""
import copy

VIEC = "hanh_dong"
CODE = "code_execution_20260120"


def gop(cac_tool, ten, mo_ta):
    schema = [t["input_schema"] for t in cac_tool.values()]
    chung = [p for p in schema[0]["required"] if all(p in s["required"] for s in schema)]
    can = "; ".join(f"{viec} cần {', '.join(t['input_schema']['required'])}"
                    for viec, t in cac_tool.items())
    thuoc_tinh = {VIEC: {"type": "string", "enum": list(cac_tool), "description": f"Việc: {can}"}}
    for s in schema:
        thuoc_tinh.update(copy.deepcopy(s["properties"]))
    return {"name": ten, "description": mo_ta,
            "input_schema": {"type": "object", "properties": thuoc_tinh,
                             "required": [VIEC] + chung, "additionalProperties": False}}


def thieu_gi(cac_tool, tham_so):
    # Schema không nói được "việc này thì cần thêm gì", nên code tự kiểm tra
    if tham_so.get(VIEC) not in cac_tool:
        return [VIEC]
    can = cac_tool[tham_so[VIEC]]["input_schema"]["required"]
    return [p for p in can if p not in tham_so]


def chon_nap(tools, hay_dung, bi_cam):
    con = [dict(t) for t in tools if t["name"] not in bi_cam]   # hoãn nạp không phải là cấm
    if len(con) < 10:
        return con
    for t in con:
        if t["name"] not in hay_dung:
            t["defer_loading"] = True
            t.pop("cache_control", None)        # hai thứ này không đi cùng nhau được
    return [{"type": "tool_search_tool_regex_20251119", "name": "tool_search_tool_regex"}] + con


def goi_bang_code(tools, lap_nhieu):
    moi = copy.deepcopy(tools)
    for t in moi:
        if t["name"] in lap_nhieu:
            t["allowed_callers"] = [CODE]
            t.pop("strict", None)               # gọi bằng code không hỗ trợ strict
    return [{"type": CODE, "name": "code_execution"}] + moi


def tiep_tuc(request, r, ket_qua):
    tra = [{"type": "tool_result", "tool_use_id": i, "content": kq} for i, kq in ket_qua.items()]
    return {**request,
            "container": r["container"]["id"],  # đoạn code đang dừng nằm trong container này
            "messages": request["messages"] + [{"role": "assistant", "content": r["content"]},
                                               {"role": "user", "content": tra}]}


def chon_co_che(yc):
    ai = yc["kich_hoat"]                # hỏi "ai khởi động" trước, rồi mới hỏi "là thứ gì"
    if ai != "claude":
        return {"luon_luon": "hook", "nguoi_dung": "prompt", "ung_dung": "resource"}[ai]
    if yc["la"] == "cach_lam":
        return "skill"
    return "mcp" if yc["so_app"] > 1 else "tool"
