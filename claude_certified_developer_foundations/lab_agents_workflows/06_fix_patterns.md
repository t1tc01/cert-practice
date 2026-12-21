# Bài 6: Sửa pattern bằng cấu trúc

## Mục tiêu
Thực hành 3 cách sửa ở bài 5 trên agent chạy thật, mỗi cách đặt cạnh phiên bản thiếu pattern.

## Lý thuyết cần nhớ
| Phần | Triệu chứng | Sửa ở đâu | Cách sửa trong code |
|---|---|---|---|
| A | Lặp cùng một lệnh gọi | **Tool** + **harness** | Lỗi nói rõ sai gì và nên làm gì; `pre_tool_use` đếm lệnh trùng và chặn; `max_turns` thấp |
| B | Context đầy output thô | **Kiến trúc** | Tool `investigate_logs` chạy **subagent** có context riêng, chỉ có tool `read_log` (least privilege), trả tóm tắt ≤ 5 dòng |
| C | Quên phát hiện cũ | **Memory bên ngoài** | Tool `save_note` / `read_notes`; phiên mới đọc ghi chú thay vì làm lại từ đầu |

Lỗi "có thể hành động" (actionable) trả lời 3 câu: **sai gì**, **vì sao**, **làm gì tiếp**.

```
"Error"                                   ← model chỉ còn cách đoán và thử lại
"Không có khách tên 'Nguyen Van An'.      ← sai gì
 Tên phải viết đúng dấu tiếng Việt.       ← vì sao
 Các tên gần nhất: ... Nếu có nhiều khả   ← làm gì tiếp
 năng, hỏi lại người dùng."
```

Subagent không làm **tổng** chi phí rẻ đi (nó vẫn đọc log). Cái lợi là context của agent **chính** sạch, nên các bước sau của agent chính chính xác hơn và rẻ hơn.

## Chạy
```powershell
python 06_fix_patterns.py A
python 06_fix_patterns.py B
python 06_fix_patterns.py C
```
Phần B và C đọc log ~500 dòng nên tốn token hơn các bài khác.

## Đoán trước khi chạy
1. A1: model làm gì sau khi nhận "Error"? A2 thì sao?
2. B: context của agent chính ở B1 và B2 chênh nhau cỡ nào?
3. C2 không có tool `read_log`. Làm sao nó trả lời được?

<details><summary>Kết quả mong đợi</summary>

1. A1: thử thêm vài cách viết tên, có khi gọi lặp đúng input cũ, rồi bỏ cuộc hoặc đoán. A2: thường thử "Nguyễn Văn An" ngay lần 2; thấy hai tên gần giống ("An" và "Anh") thì có thể hỏi lại người dùng. Nếu nó gọi trùng, guard chặn.
2. B1 chứa toàn bộ log (hàng chục nghìn ký tự). B2 chỉ chứa vài dòng tóm tắt.
3. Nhờ `read_notes`. Nếu phiên 1 quên `save_note` thì phiên 2 không biết gì. Đó là dấu hiệu nên đưa việc lưu ghi chú vào **Stop hook** (cưỡng chế), thay vì chỉ dặn trong prompt.
</details>

## Thử phá
- A: tắt `pre_tool_use` ở A2 nhưng giữ lỗi actionable. Còn lặp không?
- B: cho subagent thêm tool `delete_log`. Vì sao đó là ý tồi?
- C: xoá câu "lưu lại bằng save_note" khỏi system. Phiên 2 còn nhớ không? Viết một `on_stop` buộc phải có ít nhất 1 ghi chú.

## Tự kiểm tra
- Agent điều tra của bạn chạy 3 tiếng, đọc hàng trăm file. Bạn kết hợp những pattern nào trong bài này, và đặt mỗi pattern ở tầng nào?
