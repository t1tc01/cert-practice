"""Lời giải lab 2.4: Lỗi, giới hạn và phát hành từng phần"""
import random

from api_gia import LoiApi

SO_LAN = 4


def phan_loai(loi):
    if loi.details.get("error_code") == "enforced_spend_limit_reached":
        return "bao_nguoi"              # 429 nhưng hết trần chi tiêu tháng, chờ bao lâu cũng vậy
    if loi.status_code == 400 and loi.message.startswith("You have reached your specified"):
        return "bao_nguoi"              # trần do chính mình đặt trong Console
    if loi.status_code in (401, 403) or loi.headers.get("x-should-retry") == "false":
        return "bao_nguoi"
    if loi.status_code == 429 or loi.status_code >= 500:
        return "thu_lai"
    return "sua_request"


def goi_claude(client, request, ngu):
    client = client.with_options(max_retries=0)     # chỉ một lớp retry, là vòng lặp này
    for lan in range(SO_LAN):
        try:
            return client.messages.create(**request)
        except LoiApi as loi:
            if phan_loai(loi) != "thu_lai" or lan == SO_LAN - 1:
                raise
            cho = float(loi.headers.get("retry-after") or 2 ** lan)
            ngu(cho + random.uniform(0, cho / 2))   # jitter chỉ cộng thêm, không bớt đi


def doc_luong(cac_event):
    chu, da_dong, stop_reason = "", False, None
    for ev in cac_event:
        if ev["type"] == "content_block_delta" and ev["delta"]["type"] == "text_delta":
            chu += ev["delta"]["text"]
        elif ev["type"] == "message_delta":
            stop_reason = ev["delta"]["stop_reason"]
        elif ev["type"] == "message_stop":
            da_dong = True
        elif ev["type"] == "error":
            break                       # HTTP vẫn là 200, SDK không tự thử lại
    return {"chu": chu, "du": da_dong and stop_reason != "max_tokens"}


def xet_canary(so_lieu, nguong_tut=0.03, so_ca_toi_thieu=200):
    du_ca = [n for n in so_lieu.values() if n["so_ca"] >= so_ca_toi_thieu]
    if any(n["cu"] - n["moi"] > nguong_tut for n in du_ca):     # từng nhóm, không lấy trung bình
        return "quay_lui"
    return "mo_rong" if len(du_ca) == len(so_lieu) else "cho_them"
