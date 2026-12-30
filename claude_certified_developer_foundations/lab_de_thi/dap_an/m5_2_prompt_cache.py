"""Lời giải lab 5.2: Prompt cache"""
import copy
import json


def chon_ttl(cach_nhau_phut):
    if cach_nhau_phut < 5:
        return "5m"                     # mỗi lần đọc lại tự gia hạn, ghi rẻ hơn
    return "1h" if cach_nhau_phut < 60 else None


def tao_request(model, tools, huong_dan, so_tay, cau_hoi, bay_gio, nhan_vien, cach_nhau_phut):
    ttl = chon_ttl(cach_nhau_phut)
    danh_dau = {"cache_control": {"type": "ephemeral", "ttl": ttl}} if ttl else {}
    return {
        "model": model, "max_tokens": 2000,
        "tools": sorted(tools, key=lambda t: t["name"]),        # thứ tự cố định
        "system": [                     # mỗi nhịp thay đổi một breakpoint: ít đổi đứng trước
            {"type": "text", "text": huong_dan, **danh_dau},
            {"type": "text", "text": json.dumps(so_tay, ensure_ascii=False, sort_keys=True),
             **danh_dau},
        ],
        # Phần hay đổi nằm SAU phần dùng chung
        "messages": [{"role": "user", "content":
                      f"Bây giờ là {bay_gio}. Nhân viên: {nhan_vien}.\n{cau_hoi}"}],
        **danh_dau,                     # breakpoint tự động ở khối cuối, dời theo hội thoại
    }


def tiep_tuc(request_truoc, message_moi, chi_dan_moi=None):
    moi = copy.deepcopy(request_truoc)
    for m in moi["messages"]:           # tối đa 4 breakpoint, nên gỡ dấu của các lượt trước
        if isinstance(m["content"], str):
            m["content"] = [{"type": "text", "text": m["content"]}]
        for k in m["content"]:
            k.pop("cache_control", None)
    if "cache_control" in moi:          # đúng chỗ lần trước đã ghi, phòng khi lượt này quá 20 khối
        moi["messages"][-1]["content"][-1]["cache_control"] = moi["cache_control"]
    moi["messages"] += copy.deepcopy(message_moi)
    if chi_dan_moi:                     # thêm vào CUỐI, mọi thứ phía trước giữ nguyên từng ký tự
        moi["messages"].append({"role": "system", "content": chi_dan_moi})
    return moi


def chan_doan(cac_usage):
    sau = cac_usage[1:]                 # request đầu luôn là ghi, chưa nói lên điều gì
    doc = [u["cache_read_input_tokens"] for u in sau]
    ghi = [u["cache_creation_input_tokens"] for u in sau]
    if not any(doc):
        return "luon_ghi" if any(ghi) else "khong_cache"
    if doc[0] == doc[-1] and sau[-1]["input_tokens"] > sau[0]["input_tokens"]:
        return "lich_su_chua_cache"
    return "tot"
