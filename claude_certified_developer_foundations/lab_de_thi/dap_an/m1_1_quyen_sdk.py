"""Lời giải lab 1.1: Quyền trong Agent SDK"""


def tro_ly_ca_truc(hoi):
    return {
        "permission_mode": "default",
        # Chỉ duyệt sẵn tool xem. Tool nào không khớp ở đây thì rơi xuống can_use_tool
        "allowed_tools": ["Read", "mcp__toanha__xem_*"],
        "can_use_tool": hoi,
    }


def kiem_ke_dem():
    return {
        "permission_mode": "dontAsk",               # mọi câu hỏi biến thành từ chối, không treo
        "tools": ["Read", "Grep", "Glob"],          # tool có sẵn khác thì Claude không thấy nữa
        "allowed_tools": ["Read", "Grep", "Glob"],
    }


def bang_tin_sang():
    return {
        "permission_mode": "dontAsk",
        # Dấu * chỉ có tác dụng sau tiền tố mcp__<server>__. "mcp__*" bị bỏ qua
        "allowed_tools": ["mcp__toanha__xem_*"],
    }


def ra_soat_quy_trinh():
    return {
        "permission_mode": "default",
        "tools": ["Read", "Grep", "Glob", "Edit", "Agent", "Skill"],    # thiếu Skill là mất skill
        "allowed_tools": ["Read", "Grep", "Glob", "Edit", "Agent"],
        "skills": ["bao-cao-tuan"],
        "agents": {
            "soat_loi": {
                "description": "Đọc quy trình vận hành và liệt kê chỗ sai. Dùng sau khi sửa file.",
                "prompt": "Liệt kê lỗi kèm tên file và số dòng.",
                "tools": ["Read", "Grep", "Glob"],  # bỏ trống là thừa hưởng cả Edit
            },
        },
    }
