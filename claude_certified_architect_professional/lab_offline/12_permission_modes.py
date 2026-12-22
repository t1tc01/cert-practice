"""Bài 12: Cùng một hành động, mỗi permission mode xử lý khác nhau. Deny thắng ở mọi mode.

Chạy:  python 12_permission_modes.py      (mô hình giản lược, không đọc cấu hình thật)
"""
from common import banner

DENY = {"đọc .env"}
ALLOW = {"chạy test"}
ACTIONS = {  # hành động: loại
    "đọc mã nguồn": "read", "sửa file trong repo": "edit", "chạy test": "shell",
    "curl ra ngoài": "shell", "đọc .env": "read",
}


def decide(mode, action):
    kind = ACTIONS[action]
    if action in DENY:
        return "CHẶN"                       # xét trước mọi mode
    if mode == "bypassPermissions":
        return "chạy"
    if kind == "read":
        return "chạy"
    if mode == "plan" and kind == "edit":
        return "chưa cho sửa"
    if action in ALLOW:
        return "chạy"
    if mode == "acceptEdits" and kind == "edit":
        return "chạy"
    if mode == "auto":
        return "chạy" if kind == "edit" else "classifier xét"
    if mode == "dontAsk":
        return "CHẶN"
    return "hỏi người"


MODES = ("default", "acceptEdits", "plan", "auto", "dontAsk", "bypassPermissions")


def main():
    banner("Ma trận")
    print(" " * 23 + "".join(f"{m:19}" for m in MODES))
    for action in ACTIONS:
        print(f"   {action:20}" + "".join(f"{decide(m, action):19}" for m in MODES))

    banner("Chọn mode cho CI không có người trông")
    for mode in MODES:
        results = {a: decide(mode, a) for a in ACTIONS}
        if "hỏi người" in results.values():
            why = "có lúc phải hỏi, mà không có ai trả lời"
        elif results["curl ra ngoài"] == "chạy":
            why = "cho cả lệnh lạ chạy: chỉ dùng trong container cô lập"
        elif "classifier xét" in results.values():
            why = "phụ thuộc phán đoán của một model, không phải bảo đảm"
        else:
            why = "HỢP: chạy đúng thứ đã duyệt, còn lại chặn"
        print(f"   {mode:18} {why}")


if __name__ == "__main__":
    main()
