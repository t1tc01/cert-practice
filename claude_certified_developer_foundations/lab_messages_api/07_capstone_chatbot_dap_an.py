"""ĐÁP ÁN Bài 7: chatbot terminal. Tự làm 07_capstone_chatbot.py trước rồi hãy đọc.

Chạy:  python 07_capstone_chatbot_dap_an.py      (gõ "exit" để thoát)

Ép ra nhánh max_tokens để xem tận mắt:
       $env:LAB_MAX_TOKENS = "300"; python 07_capstone_chatbot_dap_an.py
       (xong thì: Remove-Item Env:LAB_MAX_TOKENS)

--------------------------------------------------------------------------------
Ý TƯỞNG CHÍNH

API không nhớ gì giữa các lần gọi. "Trí nhớ" của chatbot chính là list `messages`
mà bạn gửi lại từ đầu mỗi lần. Vì vậy cả bài xoay quanh một câu hỏi:

    Sau mỗi response, `messages` phải trông thế nào để lần gọi SAU vẫn hợp lệ?

  stop_reason   Ai làm tiếp?      Thêm gì vào messages                  Rồi
  -----------   ---------------   -----------------------------------   ---------
  end_turn      người dùng        assistant                             return
  tool_use      code của bạn      assistant + 1 user chứa tool_result   gọi lại
  pause_turn    server Anthropic  assistant (KHÔNG thêm user)           gọi lại
  max_tokens    người dùng        assistant, nếu phần cụt còn dùng được return
  refusal       người dùng        không thêm, và GỠ cả lượt này         return
  giá trị lạ    người dùng        không thêm, và GỠ cả lượt này         return

"Một lượt" (turn) = từ câu người dùng gõ đến câu trả lời cuối. Một lượt có thể gồm
nhiều lần gọi API, nên one_turn() là vòng lặp còn ask_claude() là một lần gọi.
--------------------------------------------------------------------------------
"""
import os
from datetime import datetime

import anthropic

from common import MODEL, client

# Phải đủ cho cả thinking lẫn câu trả lời, vì thinking cũng tính vào max_tokens.
MAX_TOKENS = int(os.environ.get("LAB_MAX_TOKENS", "16000"))
MAX_CALLS = 10  # số lần gọi API tối đa trong một lượt, để không lặp vô hạn

tools = [
    # Hai client tool: có input_schema, CODE CỦA BẠN chạy -> khối "tool_use".
    {"name": "get_time", "description": "Giờ hiện tại trên máy người dùng.",
     "input_schema": {"type": "object", "properties": {}}},
    {"name": "calculator", "description": "Tính một biểu thức số học, ví dụ '12*(3+4)'.",
     "input_schema": {"type": "object", "properties": {"expr": {"type": "string"}},
                      "required": ["expr"]}},
    # Server tool: có type kèm phiên bản, ANTHROPIC chạy -> khối "server_tool_use".
    {"type": "web_search_20260318", "name": "web_search"},
]


def run_tool(name, args):
    """Chạy một client tool. Cứ ném exception khi lỗi, run_client_tools() sẽ bắt."""
    if name == "get_time":
        return datetime.now().isoformat(timespec="seconds")
    if name == "calculator":
        allowed = set("0123456789+-*/(). ")
        if not set(args["expr"]) <= allowed:
            raise ValueError("Biểu thức chứa ký tự không cho phép")
        # Thêm so với đề: bộ lọc ký tự ở trên vẫn cho "**" lọt qua, và "9**9**9**9"
        # đủ làm treo máy. Input của tool do model sinh ra, nên coi là không tin cậy.
        if "**" in args["expr"]:
            raise ValueError("Không hỗ trợ luỹ thừa")
        return str(eval(args["expr"]))  # đã lọc ký tự, chỉ dùng cho bài tập
    raise ValueError(f"Không biết tool {name}")


# ==============================================================================
# TODO 1: ask_claude
# ==============================================================================
def ask_claude(messages, session):
    """Gọi API (stream), in chữ ra màn hình, trả về Message cuối cùng.

    `session` giữ container id. web_search bản 20260318 có thể lọc kết quả bằng code
    chạy trong một container; khi response trả về container thì các lần gọi sau phải
    gửi lại id đó, nếu không server mở container mới và mất dữ liệu đang dở.
    """
    extra = {"container": session["container"]} if session["container"] else {}

    # `with` đảm bảo kết nối được đóng kể cả khi có lỗi giữa chừng.
    with client.messages.stream(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        tools=tools,        # gửi MỌI lần gọi, kể cả lúc trả tool_result hay resume
        messages=messages,
        **extra,
    ) as stream:
        # text_stream chỉ nhả chữ của khối text; thinking và tool_use bị bỏ qua.
        # Thiếu flush=True thì chữ nằm trong bộ đệm rồi hiện ra từng cục.
        for text in stream.text_stream:
            print(text, end="", flush=True)

        # Chữ trên màn hình CHƯA đủ để đi tiếp: stop_reason chỉ về ở event
        # message_delta gần cuối (bài 4), còn lịch sử thì cần đủ mọi khối.
        # SDK đã ráp sẵn tất cả vào Message này.
        r = stream.get_final_message()

    if r.container:  # response sau có thể không kèm container: khi đó giữ id cũ
        session["container"] = r.container.id
    return r


# ==============================================================================
# TODO 2: one_turn (và hai hàm phụ)
# ==============================================================================
def run_client_tools(content):
    """Chạy mọi khối tool_use, trả về list tool_result cho MỘT user message."""
    results = []
    for b in content:
        # Chỉ "tool_use". Khối "server_tool_use" (web_search) đã do server chạy;
        # gửi tool_result cho nó là sai.
        if b.type != "tool_use":
            continue
        print(f"\n  [tool] {b.name}({b.input})", end="", flush=True)
        result = {"type": "tool_result", "tool_use_id": b.id}  # id phải khớp
        try:
            result["content"] = run_tool(b.name, b.input)
        except Exception as e:
            # Tool lỗi VẪN phải có tool_result: thiếu dù chỉ một cái là lần gọi sau
            # bị 400. is_error giúp Claude biết để giải thích hoặc thử cách khác.
            result["content"] = f"{type(e).__name__}: {e}"
            result["is_error"] = True
        print(f" -> {result['content']}", flush=True)
        results.append(result)
    return results


def can_keep_truncated(content):
    """Phần trả lời bị cụt vì max_tokens có lưu vào lịch sử được không?

    Chỉ lưu khi nó dừng giữa một khối text và không có lời gọi tool nào còn treo:
      - cụt ở tool_use: input dở dang, không được chạy; mà lưu một tool_use không có
        tool_result theo sau thì lượt kế tiếp bị 400.
      - cụt ở thinking: chưa có chữ nào cho người dùng, khối thinking cũng dở dang.
    """
    if not content or content[-1].type != "text" or not content[-1].text.strip():
        return False
    calls = {b.id for b in content if b.type in ("tool_use", "server_tool_use")}
    answered = {getattr(b, "tool_use_id", None) for b in content}
    return calls <= answered


def one_turn(messages, session):
    """Chạy cho tới khi Claude trả lời xong lượt này.

    Bất biến: khi hàm này return, `messages` luôn ở trạng thái gửi tiếp được.
    """
    # Vị trí của câu người dùng vừa gõ. Gỡ cả lượt = cắt list từ đây.
    # Vì sao không dùng messages.pop()? pop() chỉ đúng nếu hỏng ngay lần gọi đầu.
    # Nếu Claude đã gọi tool rồi mới bị refusal thì lượt này đã dài
    #   user, assistant(tool_use), user(tool_result)
    # và pop() bỏ sót hai message đầu, để lại một tool_use không có kết quả.
    start = len(messages) - 1

    def undo(reason):
        del messages[start:]
        print(f"\n  [!] {reason} Lượt này không được lưu vào lịch sử.")

    for _ in range(MAX_CALLS):
        try:
            r = ask_claude(messages, session)
        except anthropic.APIError as e:
            # Mất mạng, 429, 529, 400... SDK đã tự retry các lỗi tạm thời rồi.
            # Gỡ lượt để người dùng gõ lại được, thay vì chết cả chương trình.
            undo(f"Lỗi API ({type(e).__name__}): {e}")
            return

        print(f"\n  [{r.stop_reason} | {r.usage.input_tokens} in / "
              f"{r.usage.output_tokens} out]", flush=True)

        # Luôn rẽ nhánh theo stop_reason TRƯỚC khi dùng content.
        match r.stop_reason:
            case "end_turn":
                # Lưu NGUYÊN r.content, không phải chỉ phần text: lượt sau cần cả
                # thinking, tool_use và kết quả tìm kiếm, đúng như API đã trả về.
                # (Hiếm khi content rỗng; API không nhận assistant rỗng.)
                if r.content:
                    messages.append({"role": "assistant", "content": r.content})
                return

            case "tool_use":
                # Thứ tự bắt buộc: assistant chứa tool_use, rồi NGAY SAU là một user
                # message chứa ĐỦ mọi tool_result. Không chèn gì vào giữa.
                messages.append({"role": "assistant", "content": r.content})
                messages.append({"role": "user", "content": run_client_tools(r.content)})
                # Không return: quay lại đầu vòng để Claude đọc kết quả.

            case "pause_turn":
                # Không phải lỗi. Server chạm giới hạn vòng lặp của nó và nhờ bạn
                # gọi lại. KHÔNG thêm user "tiếp đi": API tự nhận ra lượt đang dở.
                messages.append({"role": "assistant", "content": r.content})

            case "max_tokens" | "model_context_window_exceeded":
                # Giá trị thứ hai: đầy context window thay vì chạm max_tokens.
                # Cách xử lý phần bị cụt giống nhau.
                if can_keep_truncated(r.content):
                    messages.append({"role": "assistant", "content": r.content})
                    print("  [!] Câu trả lời bị cụt. Gõ \"viết tiếp\" để nghe phần còn lại.")
                else:
                    undo("Bị cắt khi chưa trả lời xong; hãy tăng max_tokens "
                         "hoặc hỏi ngắn hơn.")
                return

            case "refusal":
                # Về với HTTP 200, KHÔNG có exception. Có thể đã in ra vài chữ trước
                # khi bị chặn: phần đó không phải câu trả lời, đừng dùng.
                category = getattr(r.stop_details, "category", None)
                undo(f"Claude từ chối yêu cầu này (loại: {category}). "
                     "Bỏ qua phần chữ đã hiện ở trên, nếu có.")
                return

            case other:
                # API có thể thêm stop_reason mới. Không đoán, không crash.
                undo(f"stop_reason lạ: {other!r}.")
                return

    # Hết vòng for mà chưa return: Claude gọi tool hoặc pause quá nhiều lần.
    undo(f"Đã gọi API {MAX_CALLS} lần mà chưa xong, dừng lại.")


def main():
    # Cả hai sống suốt cuộc hội thoại, nên nằm NGOÀI vòng while.
    messages = []
    session = {"container": None}
    while True:
        try:
            user = input("\nBạn: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if user == "exit":
            break
        if not user:  # API không nhận khối text rỗng
            continue
        messages.append({"role": "user", "content": user})
        print("Claude: ", end="", flush=True)
        one_turn(messages, session)


if __name__ == "__main__":
    main()


# ==============================================================================
# SO VỚI BÀI CỦA BẠN: lỗi hay gặp
# ==============================================================================
#  Triệu chứng                              Nguyên nhân thường gặp
#  ---------------------------------------  ---------------------------------------
#  400 ở vòng 2, nhắc tới tool_result       Quên append assistant trước tool_result,
#                                           hoặc thiếu tool_result cho một tool_use
#  400 ở LƯỢT SAU, sau một refusal/max_     Chỉ pop() một message, hoặc đã lưu một
#  tokens                                   tool_use bị cụt
#  Claude quên kết quả tool ở lượt trước    Chỉ lưu text thay vì cả r.content
#  Claude trả lời lạc đề sau pause_turn     Đã thêm user "tiếp đi"
#  Chữ hiện ra từng cục                     Thiếu flush=True
#  `messages` quên sạch sau mỗi câu         Khai báo messages = [] trong vòng while
#
# TỰ KIỂM TRA (trả lời rồi hãy đọc phần đáp)
#  1. Câu "Bây giờ mấy giờ? Lấy giờ đó nhân 2 thử" cần mấy lần gọi API?
#     -> Thường là 3: ra get_time, ra calculator, rồi end_turn. Hai tool không gọi
#        song song được vì calculator cần kết quả của get_time.
#  2. Muốn hỏi người dùng trước khi chạy tool nguy hiểm thì chèn vào đâu?
#     -> Trong run_client_tools(), ngay trước run_tool(). Nếu người dùng không đồng
#        ý thì vẫn trả tool_result, với is_error=True và nội dung "người dùng từ chối".
#  3. Vì sao usage input tăng dần qua từng câu dù bạn gõ rất ngắn?
#     -> Mỗi lần gọi đều gửi lại toàn bộ messages. Đó là giá của việc API không nhớ.
