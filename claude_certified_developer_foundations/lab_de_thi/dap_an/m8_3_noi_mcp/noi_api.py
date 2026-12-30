"""Lời giải lab 8.3: Nối MCP server vào Claude Code và Messages API"""


def chon_pham_vi(ca_doi_dung, dung_o_moi_project):
    if ca_doi_dung:
        return "project"                # ghi vào .mcp.json, đi theo repo
    return "user" if dung_o_moi_project else "local"


def chon_cach_noi(s):
    # Connector gọi từ phía Anthropic, chỉ qua HTTP, và chỉ hỗ trợ tools
    if s["transport"] == "stdio" or s["can"] - {"tools"}:
        return "client_rieng"
    if s["tu_internet"]:
        return "connector"
    return "tunnel" if s["bat_buoc_connector"] else "client_rieng"


def tao_request(model, messages, ds_tool, duoc_mo, can_duyet, token):
    nhieu = len(duoc_mo) >= 10
    mac_dinh = {"enabled": False}       # server thêm tool mới thì vẫn tắt
    if nhieu:
        mac_dinh["defer_loading"] = True
    tools = [{"type": "mcp_toolset", "mcp_server_name": "lich", "default_config": mac_dinh,
              "configs": {ten: {"enabled": True} for ten in sorted(duoc_mo)}}]
    # Tool của connector chạy xong rồi app mới thấy. Client tool thì dừng lại ở app để hỏi khách
    tools += [{"name": t["name"], "description": t["description"], "input_schema": t["inputSchema"]}
              for t in ds_tool if t["name"] in can_duyet]
    if nhieu:
        tools.append({"type": "tool_search_tool_bm25_20251119", "name": "tool_search_tool_bm25"})
    return {
        "model": model, "max_tokens": 2000, "messages": messages,
        "betas": ["mcp-client-2025-11-20"],
        "mcp_servers": [{"type": "url", "url": "https://mcp.lich-cuoi.example/mcp",
                         "name": "lich", "authorization_token": token}],
        "tools": tools,
    }


def kiem_tra_token(claims, server_nay, quyen_can, bay_gio):
    if claims is None or claims["exp"] <= bay_gio:
        return 401
    aud = claims.get("aud", [])
    if server_nay not in ([aud] if isinstance(aud, str) else aud):      # so cả chuỗi
        return 401
    return 200 if quyen_can in claims.get("scope", "").split() else 403


def header_goi_kho_anh(token_cua_khach, lay_token_rieng):
    return {"Authorization": f"Bearer {lay_token_rieng('kho_anh')}"}
