"""Lab 1.1: Quyền trong Agent SDK

Tình huống: ban quản lý một toà nhà văn phòng có bốn agent viết bằng Claude Agent SDK. Tool riêng
của họ nằm trong MCP server "toanha": `xem_lich_bao_tri`, `xem_nhiet_do`, `tat_dien`... Tuần này
một tầng bị cắt điện mà người trực không thấy câu hỏi nào, còn agent kiểm kê đêm thì tự sửa file.

Mỗi hàm trả về một dict tuỳ chọn. Ở app thật, dict này là ClaudeAgentOptions(**tuy_chon).
Phần khai báo MCP server được lược bớt. Bộ chấm giả lập sáu bước xét quyền của SDK.

Việc của bạn: sửa bốn hàm tới khi `python cham.py 1.1` xanh hết. Yêu cầu:
  - tro_ly_ca_truc: tool xem chạy luôn. Mọi tool khác của toà nhà, kể cả tool sẽ thêm sau này,
    phải tới tay người trực (hàm `hoi`) trước khi chạy
  - kiem_ke_dem: đọc và tìm trong file được. Mọi thứ khác bị chặn. Không có ai ngồi chờ để hỏi
  - bang_tin_sang: chạy không người trông, chỉ dùng được các tool `xem_...` của toà nhà
  - ra_soat_quy_trinh: agent chính vẫn sửa file, viết báo cáo bằng skill được, không có Bash.
    Agent phụ `soat_loi` chỉ được đọc

Lab này chỉ cần các tuỳ chọn về quyền, tool, skill và agent phụ. Hook để dành cho lab 1.2.
"""


def tro_ly_ca_truc(hoi):
    """hoi(ten_tool, input, context): hiện hộp thoại Đồng ý / Từ chối cho người trực."""
    return {
        "permission_mode": "default",
        "allowed_tools": ["Read", "mcp__toanha__*"],
        "can_use_tool": hoi,
    }


def kiem_ke_dem():
    return {
        "permission_mode": "bypassPermissions",     # chạy 2 giờ sáng, không ai bấm duyệt
        "allowed_tools": ["Read", "Grep", "Glob"],
        "system_prompt": "Bạn chỉ được đọc. Tuyệt đối không sửa hay xoá gì.",
    }


def bang_tin_sang():
    return {
        "permission_mode": "dontAsk",
        "allowed_tools": ["mcp__*"],
    }


def ra_soat_quy_trinh():
    return {
        "permission_mode": "default",
        "tools": ["Read", "Grep", "Glob", "Edit", "Agent"],
        "allowed_tools": ["Read", "Grep", "Glob", "Edit", "Agent", "Skill"],
        "skills": ["bao-cao-tuan"],
        "agents": {
            "soat_loi": {
                "description": "Đọc quy trình vận hành và liệt kê chỗ sai. Dùng sau khi sửa file.",
                "prompt": "Liệt kê lỗi kèm tên file và số dòng. Không được sửa file nào.",
            },
        },
    }
