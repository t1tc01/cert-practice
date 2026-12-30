"""Lab 8.3: Nối MCP server vào Claude Code và Messages API

Tình huống: công ty tổ chức đám cưới có hai MCP server. "lich" chạy trên internet qua HTTP, giữ lịch
của nhà cung cấp. "kho_hoa" là một script trong repo, chạy qua stdio. File mcp.json (tên thật là
.mcp.json, đã commit) chép từ máy của Lan, nên người khác clone về thì hỏng. Còn app cho khách thì
có lần tự đặt cọc khi khách chưa bấm đồng ý.

Việc của bạn: sửa mcp.json và năm hàm dưới tới khi `python cham.py 8.3` xanh hết. Yêu cầu:
  - mcp.json: người khác clone về là chạy được. Không có bí mật trong file. Server riêng của Lan
    thì chuyển sang phạm vi khác. Script nằm ở servers/kho_hoa.py trong repo
  - tao_request: server có tool mới thì tool đó không tự được bật. Chỉ bật những tool trong duoc_mo
  - tool trong can_duyet: app phải chặn lại được TRƯỚC khi nó chạy
  - mở từ 10 tool trở lên thì định nghĩa chỉ nạp khi cần
  - server chỉ nhận token cấp cho chính nó, và không đưa token của khách cho dịch vụ phía sau
"""


def chon_pham_vi(ca_doi_dung, dung_o_moi_project):
    """Trả về scope của `claude mcp add`: "local", "project" hoặc "user"."""
    return "user" if ca_doi_dung else "local"


def chon_cach_noi(s):
    """App của ta gọi Messages API. Trả về "connector", "client_rieng" hoặc "tunnel".

    s = {"transport": "stdio" hoặc "http",
         "tu_internet": Anthropic có gọi tới được server không,
         "can": tập con của {"tools", "resources", "prompts"},
         "bat_buoc_connector": đội bắt buộc dùng connector và không được mở cổng vào mạng nội bộ}
    """
    return "connector" if s["transport"] == "http" else "client_rieng"


def tao_request(model, messages, ds_tool, duoc_mo, can_duyet, token):
    """Tham số cho client.beta.messages.create, nối server "lich" bằng MCP connector.

    ds_tool: kết quả tools/list của server, mỗi tool có name, description, inputSchema
    duoc_mo, can_duyet: hai tập tên tool, không trùng nhau. Tool khác thì Claude không được dùng
    """
    return {
        "model": model, "max_tokens": 2000, "messages": messages,
        "betas": ["mcp-client-2025-11-20"],
        "mcp_servers": [{"type": "url", "url": "https://mcp.lich-cuoi.example/mcp",
                         "name": "lich", "authorization_token": token}],
        "tools": [{"type": "mcp_toolset", "mcp_server_name": "lich",
                   "configs": {ten: {"enabled": True} for ten in duoc_mo | can_duyet}}],
    }


def kiem_tra_token(claims, server_nay, quyen_can, bay_gio):
    """Phía server "lich": trả về mã HTTP 200, 401 hoặc 403.

    claims: nội dung token đã kiểm chữ ký, None nếu thiếu token hoặc chữ ký sai.
      "aud": một chuỗi hoặc một danh sách chuỗi. "exp": giây. "scope": các quyền, cách nhau bởi " "
    """
    if claims is None or claims["exp"] <= bay_gio:
        return 401
    return 200 if quyen_can in claims["scope"] else 403


def header_goi_kho_anh(token_cua_khach, lay_token_rieng):
    """Server "lich" gọi tiếp sang API kho ảnh. 

    lay_token_rieng(tên dịch vụ): token cấp cho chính server lich để gọi dịch vụ đó.
    """
    return {"Authorization": f"Bearer {token_cua_khach}"}
