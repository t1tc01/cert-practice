"""Bài 6: Parse phòng thủ khi KHÔNG dùng được structured outputs.

Chạy:  python 06_defensive_parse.py

Nếu model và platform hỗ trợ structured outputs thì dùng nó. Bài này dành cho trường hợp còn lại.
"Model" là danh sách câu trả lời viết sẵn.
"""
import json

from common import banner


class ExtractionFailed(Exception):
    pass


def extract_json(text):
    """Tìm object JSON đầu tiên trong văn bản, bỏ qua lời dẫn và hàng rào markdown."""
    decoder = json.JSONDecoder()
    pos = text.find("{")
    while pos != -1:
        try:
            obj, _ = decoder.raw_decode(text, pos)
            return obj
        except json.JSONDecodeError:
            pos = text.find("{", pos + 1)
    raise ValueError("Không tìm thấy object JSON hợp lệ. Chỉ trả về một object JSON.")


def validate(obj):
    """Hình dạng trước, nghiệp vụ sau. Thông báo lỗi phải đủ rõ để model tự sửa."""
    if set(obj) != {"invoice_id", "amount_vnd"}:
        raise ValueError(f"Cần đúng 2 trường invoice_id, amount_vnd. Đang có: {sorted(obj)}")
    amount = obj["amount_vnd"]
    if amount is None:
        return obj  # 'không có trong tài liệu' là câu trả lời trung thực
    if type(amount) is not int:
        raise ValueError(f"amount_vnd phải là số nguyên hoặc null, không phải {amount!r}")
    if amount <= 0:
        raise ValueError("amount_vnd phải lớn hơn 0; nếu tài liệu không ghi thì dùng null")
    return obj


def extract_with_retry(call_model, max_attempts=3):
    feedback = None
    for attempt in range(1, max_attempts + 1):
        stop_reason, text = call_model(feedback)
        if stop_reason != "end_turn":  # kiểm tra TRƯỚC khi parse
            raise ExtractionFailed(f"stop_reason={stop_reason}, không parse")
        try:
            return validate(extract_json(text))
        except ValueError as e:
            feedback = str(e)
            print(f"   lần {attempt} hỏng, gửi lại lỗi cho model: {feedback}")
    raise ExtractionFailed(f"hỏng sau {max_attempts} lần, chuyển cho người xử lý")


def bad_extract(text):
    try:
        return json.loads(text)["amount_vnd"]
    except Exception:
        return 0  # SAI: lỗi biến thành con số trông hợp lý


def scripted(*replies):
    """Trả lần lượt từng câu; hết thì lặp lại câu cuối."""
    queue = list(replies)
    return lambda feedback: queue.pop(0) if len(queue) > 1 else queue[0]


def main():
    banner("SAI: except -> 0")
    print("   Doanh thu ghi sổ:", bad_extract('Đây là kết quả: {"amount_vnd": 5000000}'), "đ (thực tế 5.000.000đ)")

    cases = {
        "Có lời dẫn và hàng rào markdown": scripted(
            ("end_turn", 'Kết quả đây:\n```json\n{"invoice_id": "HD-1", "amount_vnd": 5000000}\n```')),
        "Sai kiểu, sửa được nhờ phản hồi": scripted(
            ("end_turn", '{"invoice_id": "HD-1", "amount_vnd": "5 triệu"}'),
            ("end_turn", '{"invoice_id": "HD-1", "amount_vnd": 5000000}')),
        "Tài liệu không ghi số tiền": scripted(
            ("end_turn", '{"invoice_id": "HD-2", "amount_vnd": null}')),
        "Bị cắt vì max_tokens": scripted(("max_tokens", '{"invoice_id": "HD-3", "amo')),
        "Hỏng mãi": scripted(*[("end_turn", "Tôi không chắc.")] * 3),
    }
    for name, model in cases.items():
        banner(name)
        try:
            print("   ->", extract_with_retry(model))
        except ExtractionFailed as e:
            print("   -> THẤT BẠI AN TOÀN:", e)


if __name__ == "__main__":
    main()
