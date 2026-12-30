"""Lời giải lab 5.1: Thinking, effort và ngân sách token"""
import copy

from api_gia import HAIKU_CU, OPUS, SONNET

MUC_EFFORT = ["low", "medium", "high", "xhigh", "max"]


def chuyen_request(cu, model_moi, effort, luoc_do=None):
    moi = copy.deepcopy(cu)             # giữ bản cũ nguyên vẹn để còn đường quay lại
    moi["model"] = model_moi
    for t in ("temperature", "top_p", "top_k"):
        moi.pop(t, None)                # bị từ chối kể cả khi đặt đúng giá trị mặc định

    cau_hinh = dict(moi.pop("output_config", {}))
    if model_moi == HAIKU_CU:           # model này chỉ hiểu kiểu cũ và không có effort
        cau_hinh.pop("effort", None)
        moi["thinking"] = {"type": "enabled",
                           "budget_tokens": max(1024, min(4000, moi["max_tokens"] // 2))}
    else:
        cau_hinh["effort"] = effort     # mức mặc định khác nhau theo model, nên luôn ghi rõ
        moi["thinking"] = {"type": "adaptive"}

    if moi["messages"][-1]["role"] == "assistant":      # prefill
        moi["messages"].pop()
        cau_hinh["format"] = {"type": "json_schema", "schema": luoc_do}
    if cau_hinh:
        moi["output_config"] = cau_hinh

    chon = moi.get("tool_choice", {})
    if model_moi in (OPUS, SONNET) and chon.get("type") in ("any", "tool"):
        moi["tool_choice"] = {"type": "auto"}
        ten = chon.get("name") or " hoặc ".join(t["name"] for t in moi["tools"])
        moi["messages"].append({"role": "system", "content": f"Hãy gọi tool {ten} để trả lời."})
    return moi


def doc_tra_loi(r):
    # Câu dễ không có khối thinking. Thinking bị ẩn vẫn tính tiền, nên chỉ tin usage
    van_ban = "".join(k["text"] for k in r["content"] if k["type"] == "text")
    return van_ban, r["usage"]["output_tokens"]


def vua_cua_so(dem_token, request, cua_so):
    phan_input = {k: request[k] for k in ("model", "messages", "system", "tools", "tool_choice",
                                          "thinking", "output_config") if k in request}
    return dem_token(**phan_input) + request["max_tokens"] <= cua_so


def gui_lai_khi_cat(request, r, can_suy_luan_sau):
    if r["stop_reason"] == "model_context_window_exceeded":
        return None                     # hết chỗ trong cửa sổ: phải chia nhỏ input
    effort = request["output_config"]["effort"]
    if can_suy_luan_sau or effort == "low":
        return {**request, "max_tokens": request["max_tokens"] * 2}
    thap_hon = MUC_EFFORT[MUC_EFFORT.index(effort) - 1]
    return {**request, "output_config": {**request["output_config"], "effort": thap_hon}}
