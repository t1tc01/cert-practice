"""Bài 6: Message Batches (bất đồng bộ, giảm 50% giá, khớp theo custom_id).

Chạy:
  python 06_batch.py            # gửi batch, in ra batch id
  python 06_batch.py <batch_id> # xem trạng thái; khi "ended" thì in kết quả

Batch thường xong trong vài phút (tối đa 24 giờ). Phù hợp với việc không ai ngồi chờ.

Quan sát:
  - Thứ tự kết quả có thể KHÁC thứ tự gửi -> luôn ghép theo custom_id.
  - Mỗi kết quả có result.type: succeeded / errored / canceled / expired.

Thử phá: thêm một request có model sai tên -> chỉ request đó "errored",
các request khác vẫn "succeeded".
"""
import sys

from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
from anthropic.types.messages.batch_create_params import Request

from common import MODEL, client, text_of

QUESTIONS = {f"so-{n}": f"Số {n} có phải số nguyên tố không? Trả lời 1 câu." for n in (7, 12, 97, 221)}

if len(sys.argv) == 1:
    batch = client.messages.batches.create(requests=[
        Request(custom_id=cid, params=MessageCreateParamsNonStreaming(
            model=MODEL, max_tokens=1000,
            messages=[{"role": "user", "content": q}]))
        for cid, q in QUESTIONS.items()
    ])
    print("Đã gửi batch:", batch.id)
    print("Vài phút sau chạy:  python 06_batch.py", batch.id)
    sys.exit()

batch_id = sys.argv[1]
batch = client.messages.batches.retrieve(batch_id)
print("processing_status:", batch.processing_status, "| request_counts:", batch.request_counts)
if batch.processing_status != "ended":
    print("Chưa xong, lát nữa chạy lại.")
    sys.exit()

answers = {}
for res in client.messages.batches.results(batch_id):
    print("về theo thứ tự:", res.custom_id, res.result.type)
    if res.result.type == "succeeded":
        answers[res.custom_id] = text_of(res.result.message)
    else:
        answers[res.custom_id] = f"<{res.result.type}>"

print("\nGhép lại theo custom_id:")
for cid, q in QUESTIONS.items():
    print(f"  {q}\n    -> {answers.get(cid)}")
