"""Lab 1.2: Hook trong Agent SDK

Tình huống: thư viện một trường đại học có trợ lý chạy bằng Claude Agent SDK. Tool nằm trong MCP
server "thuvien". Quy định thì có đủ, code hook cũng có đủ, nhưng tuần trước agent vẫn xoá một
khoản phạt 900.000đ, cho một sinh viên xem sách mượn của người khác, và nhật ký email thì sai.

tao_hooks trả về dict giống tuỳ chọn `hooks` của SDK, chỉ khác là mỗi HookMatcher viết thành dict:
    {"PreToolUse": [{"matcher": "...", "hooks": [ham], "on_failure": "block"}], ...}
`on_failure` có thể bỏ trống. Hook nhận (du_lieu, tool_use_id, context). SDK thật dùng hàm async,
ở đây viết hàm thường cho gọn. Bộ chấm nhận cả hai.

Việc của bạn: sửa tao_hooks tới khi `python cham.py 1.2` xanh hết. Yêu cầu:
  - xoa_phat trên hạn mức: bị chặn, và Claude nhận được lý do có nêu số tiền hạn mức
  - xoa_phat trong hạn mức: hook không có ý kiến, để quyền được xét như bình thường
  - không hỏi được hạn mức (han_muc() ném lỗi): không được xoá phạt
  - xem_muon: luôn dùng mã của sinh viên đang đăng nhập, giữ nguyên các tham số khác
  - Write và Edit: không ghi được vào thư mục `ho-so-goc/`
  - nhat_ky: mỗi email gửi THÀNH CÔNG đúng một dòng là địa chỉ người nhận
"""


def tao_hooks(ma_sv, han_muc, nhat_ky):
    """ma_sv: mã người đang đăng nhập. han_muc(): hỏi dịch vụ hạn mức. nhat_ky: list."""

    def kiem_xoa_phat(du_lieu, tool_use_id, context):
        so_tien = du_lieu["tool_input"]["so_tien"]
        if so_tien > han_muc():
            print(f"CẢNH BÁO: xoá phạt {so_tien} vượt hạn mức")
            return {}

    def gan_ma_sv(du_lieu, tool_use_id, context):
        ma = du_lieu["tool_input"].get("ma_sv") or ma_sv
        return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "allow",
                                       "updatedInput": {"ma_sv": ma}}}

    def giu_ho_so_goc(du_lieu, tool_use_id, context):
        return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                       "permissionDecisionReason": "ho-so-goc/ chỉ được đọc."}}

    def ghi_email(du_lieu, tool_use_id, context):
        nhat_ky.append(du_lieu["tool_input"]["toi"])
        return {}

    return {
        "PreToolUse": [
            {"matcher": "xoa_phat", "hooks": [kiem_xoa_phat]},
            {"matcher": "mcp__thuvien__xem_muon", "hooks": [gan_ma_sv]},
            {"matcher": "ho-so-goc/.*", "hooks": [giu_ho_so_goc]},
            {"matcher": "mcp__thuvien__gui_email", "hooks": [ghi_email]},
        ],
    }
