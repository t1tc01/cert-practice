"""Lab 6.1: Giữ một phiên dài khoẻ mạnh

Tình huống: agent rà hồ sơ kiểm định của 60 cây cầu. Mỗi lần đọc một hồ sơ là vài chục nghìn chữ.
Sau hai giờ nó quên luật "mọi số đo phải kèm mã hồ sơ", nêu số liệu không nguồn, và cách dọn context
của đội làm request bị lỗi 400.

Việc của bạn: sửa ba hàm dưới đây tới khi `python cham.py 6.1` xanh hết. Yêu cầu:
  - thu_chiem_nhieu_nhat: trả về LOẠI khối chiếm nhiều chữ nhất: "text", "thinking", "tool_use" hoặc
    "tool_result". Dọn nhầm thứ nhỏ thì không đỡ gì
  - don_tool_cu: giữ nguyên `giu` kết quả tool mới nhất. Kết quả cũ hơn được thay bằng một dòng ngắn
    có mã để đọc lại. Request sau khi dọn vẫn hợp lệ, câu hỏi đầu của người dùng vẫn còn
      + luu(ma, noi_dung) cất bản đầy đủ ra ngoài, ma là tool_use_id. Chưa cất được thì chưa được
        xoá
      + hàm này chạy lại ở MỌI lượt, nên lần sau không được làm hỏng bản đã cất ở lần trước
      + không sửa vào `messages` gốc
  - tao_request: trả về dict tham số cho client.beta.messages.create
      + luật còn nguyên văn ở mọi request, kể cả khi `messages` đã bị tóm tắt
      + API tự dọn cả kết quả tool cũ lẫn thinking cũ (context editing). Vẫn giữ vài lần gọi tool
        và vài lượt thinking gần nhất
      + mỗi lần dọn tool phải xoá ít nhất 10.000 token, để bõ công ghi lại cache
      + không bao giờ dọn kết quả của các tool trong `tool_quan_trong`
"""


def thu_chiem_nhieu_nhat(messages):
    dem = {}
    for m in messages:
        khoi = m["content"] if isinstance(m["content"], list) else [{"type": "text"}]
        for k in khoi:
            dem[k["type"]] = dem.get(k["type"], 0) + 1
    return max(dem, key=dem.get)


def don_tool_cu(messages, luu, giu=2):
    return messages[-(giu + 1):]


def tao_request(model, luat, messages, tools, tool_quan_trong):
    dau = {"role": "user", "content": f"Luật của phiên này: {luat}"}
    return {
        "model": model, "max_tokens": 4000, "tools": tools,
        "messages": [dau] + messages,
        "context_management": {"edits": [
            {"type": "clear_tool_uses_20250919",
             "trigger": {"type": "input_tokens", "value": 100_000},
             "keep": 5},
            {"type": "clear_thinking_20251015",
             "keep": {"type": "thinking_turns", "value": 0}},
        ]},
    }
