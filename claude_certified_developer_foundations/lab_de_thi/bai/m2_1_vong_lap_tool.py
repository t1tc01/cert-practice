"""Lab 2.1: Vòng lặp tool

Tình huống: trợ lý kho của một chuỗi hiệu thuốc. Claude hỏi tồn kho ở nhiều chi nhánh cùng lúc.
Code dưới đây chạy được ở bản demo, nhưng ngoài thực tế thì hay lỗi 400, hay im lặng giữa chừng,
và có lần đặt một đơn hàng bị cụt.

Việc của bạn: sửa hai hàm dưới đây tới khi `python cham.py 2.1` xanh hết. Yêu cầu:
  - chạy MỌI tool mà Claude xin, và chỉ những tool của bạn
  - tool hỏng thì Claude phải biết là hỏng, app không được sập
  - response bị cắt giữa chừng thì không chạy tool trong đó
  - vòng lặp luôn có điểm dừng
"""


def chay_tool(khoi, kho_tool):
    """Chạy một khối tool_use, trả về khối tool_result. kho_tool: {tên: hàm(input)}"""
    ket_qua = kho_tool[khoi["name"]](khoi["input"])
    return {"type": "tool_result", "tool_use_id": khoi["id"], "content": str(ket_qua)}


def tro_ly(api, model, cau_hoi, tools, kho_tool, max_tokens=2000, toi_da_luot=8):
    """Chạy tới khi Claude trả lời xong. Trả về phần chữ của câu trả lời cuối."""
    messages = [{"role": "user", "content": cau_hoi}]
    while True:
        r = api.messages.create(model=model, max_tokens=max_tokens, tools=tools, messages=messages)
        if r["content"][0]["type"] == "text":
            return r["content"][0]["text"]
        messages.append({"role": "assistant", "content": r["content"]})
        for khoi in r["content"]:
            if khoi["type"] in ("tool_use", "server_tool_use"):
                messages.append({"role": "user", "content": [chay_tool(khoi, kho_tool)]})
