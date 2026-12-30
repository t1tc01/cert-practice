"""Lời giải lab 1.2: Hook trong Agent SDK"""


def tu_choi(ly_do):
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                   "permissionDecisionReason": ly_do}}


def tao_hooks(ma_sv, han_muc, nhat_ky):

    def kiem_xoa_phat(du_lieu, tool_use_id, context):
        toi_da = han_muc()              # để lỗi thoát ra ngoài, on_failure sẽ chặn
        if du_lieu["tool_input"]["so_tien"] > toi_da:
            return tu_choi(f"Chỉ được xoá tối đa {toi_da}đ. Trên mức đó phải có thủ thư trưởng.")
        return {}                       # quên dòng này là hàm trả None, bị tính là hook hỏng

    def gan_ma_sv(du_lieu, tool_use_id, context):
        # Bỏ qua mã do model điền. updatedInput thay TOÀN BỘ input nên phải chép lại trường cũ
        return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "allow",
                                       "updatedInput": {**du_lieu["tool_input"], "ma_sv": ma_sv}}}

    def giu_ho_so_goc(du_lieu, tool_use_id, context):
        if "ho-so-goc/" in du_lieu["tool_input"].get("file_path", ""):
            return tu_choi("ho-so-goc/ là bản lưu, chỉ đọc.")
        return {}

    def ghi_email(du_lieu, tool_use_id, context):
        nhat_ky.append(du_lieu["tool_input"]["toi"])
        return {}

    return {
        "PreToolUse": [
            {"matcher": "mcp__thuvien__xoa_phat", "hooks": [kiem_xoa_phat], "on_failure": "block"},
            {"matcher": "mcp__thuvien__xem_muon", "hooks": [gan_ma_sv], "on_failure": "block"},
            {"matcher": "Write|Edit", "hooks": [giu_ho_so_goc]},    # matcher chỉ so tên tool
        ],
        # Chỉ chạy khi tool đã thành công. Gửi hỏng thì là sự kiện PostToolUseFailure
        "PostToolUse": [{"matcher": "mcp__thuvien__gui_email", "hooks": [ghi_email]}],
    }
