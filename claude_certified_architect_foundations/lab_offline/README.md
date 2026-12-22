# Lab offline CCAR-F: không cần API key, 0 đồng

Mười bài, chỉ dùng thư viện chuẩn của Python (3.10 trở lên). Model được giả lập để lỗi xảy ra đúng lúc bạn cần xem.

```powershell
cd claude_certified_architect_foundations\lab_offline
```
```powershell
python 01_agent_loop.py
```

| Bài | Code | Domain | Nguyên tắc |
|---|---|---|---|
| 1 | [01_agent_loop.py](01_agent_loop.py) | [1](../theory/01_agentic_architecture.md) | Dừng theo `stop_reason` |
| 2 | [02_gates_and_hooks.py](02_gates_and_hooks.py) | [1](../theory/01_agentic_architecture.md) | Cưỡng chế bằng code, chuẩn hoá bằng hook |
| 3 | [03_coordinator.py](03_coordinator.py) | [1](../theory/01_agentic_architecture.md) | Truyền context, song song, chia đủ rộng |
| 4 | [04_tool_errors.py](04_tool_errors.py) | [2](../theory/02_tools_mcp.md), [5](../theory/05_context_reliability.md) | Lỗi có cấu trúc |
| 5 | [05_config_resolver.py](05_config_resolver.py) | [3](../theory/03_claude_code.md) | Chỉ dẫn nào được nạp cho file nào |
| 6 | [06_extraction.py](06_extraction.py) | [4](../theory/04_prompt_structured_output.md) | Nullable, kiểm tra ngữ nghĩa, retry đúng chỗ |
| 7 | [07_batch_sla.py](07_batch_sla.py) | [4](../theory/04_prompt_structured_output.md) | Nhịp gửi batch, gửi lại phần hỏng |
| 8 | [08_case_facts.py](08_case_facts.py) | [5](../theory/05_context_reliability.md) | Giữ con số, tỉa output |
| 9 | [09_human_review.py](09_human_review.py) | [5](../theory/05_context_reliability.md) | Phân khúc, hiệu chỉnh, lấy mẫu phân tầng |
| 10 | [10_provenance.py](10_provenance.py) | [5](../theory/05_context_reliability.md) | Giữ nguồn, tách mâu thuẫn khỏi xu hướng |

**Cách học:** viết dự đoán ra, chạy, rồi làm "Thử phá".

Muốn lab gọi API thật cho agent, hook và subagent: [lab_agents_workflows](../../claude_certified_developer_foundations/lab_agents_workflows/README.md).

---

## Bài 1: Vòng lặp agent
**Đoán trước:** quy tắc "có chữ là xong" chạy được mấy tool?
**Thử phá:** trong `SCRIPT`, đổi `"end_turn"` thành `"max_tokens"`. Quy tắc đúng xử lý ra sao?

<details><summary>Đáp án</summary>

Không tool nào: lượt đầu đã có câu dẫn. Với `max_tokens`, vòng lặp vẫn dừng nhưng bị báo **DỪNG SỚM**. Dừng khác với hoàn tất: câu trả lời có thể bị cụt.
</details>

## Bài 2: Cổng và hook
**Đoán trước:** prompt viết HOA kèm ví dụ thì số lần bỏ qua xác minh có về 0 không?
**Thử phá:** xoá khối `if` đầu tiên trong `pre_tool_use` (hai dòng). Cột "có cổng" thay đổi thế nào?

<details><summary>Đáp án</summary>

Không về 0: còn khoảng 200 trên 10.000. Xoá cổng thì "có cổng" bằng đúng "không cổng", và lệnh hoàn tiền đầu tiên chạy khi chưa biết khách là ai.
</details>

## Bài 3: Coordinator
**Đoán trước:** chạy web và docs cùng lượt tiết kiệm bao nhiêu giây?
**Thử phá:** đổi `"docs": 60` thành `"docs": 400`. Song song còn lợi nhiều không?

<details><summary>Đáp án</summary>

Từ 130 xuống 90 giây. Khi docs mất 400 giây thì chỉ từ 470 xuống 430: nhóm song song lâu bằng việc **chậm nhất**. Lúc đó nên chia nhỏ phần docs.
</details>

## Bài 4: Lỗi tool
**Đoán trước:** tổng số lần gọi khi mọi lỗi đều là "Operation failed"?
**Thử phá:** ở ca "quá hạn đổi trả", đổi `False` thành `True`. Một cờ sai tốn gì?

<details><summary>Đáp án</summary>

15 lần, so với 6. Gắn nhầm cờ retry cho lỗi chính sách thì ca đó gọi 4 lần rồi bỏ cuộc, tổng thành 9, và khách không được giải thích. Nuốt lỗi thành rỗng chỉ tốn 5 lần gọi, trông rẻ nhất, nhưng cả bốn ca lỗi đều nói sai với khách.
</details>

## Bài 5: Chỉ dẫn được nạp
**Đoán trước:** `packages/api/user.test.ts` nạp mấy file?
**Thử phá:** đổi `"**/*.test.tsx"` thành `"*.test.tsx"`. `Button.test.tsx` còn nhận quy ước test không?

<details><summary>Đáp án</summary>

Năm file trên máy An. Trong mô phỏng này, bỏ `**/` thì mẫu chỉ khớp file ở gốc repo, nên `packages/web/Button.test.tsx` mất quy ước mà không có báo lỗi nào. Trên dự án thật, kiểm tra bằng `/memory`.
</details>

## Bài 6: Trích xuất
**Đoán trước:** HD-1 thiếu hạn thanh toán, retry mấy lần thì có?
**Thử phá:** trong `extract`, đổi `if kind == "định dạng"` thành `if kind != "mâu thuẫn"`, tức retry cả khi thiếu thông tin.

<details><summary>Đáp án</summary>

Không bao giờ có. Bản gốc gọi 1 lần rồi chuyển người. Sau khi đổi, HD-1 tốn 3 lần gọi và vẫn null. Chỉ HD-3 (sai định dạng) được retry cứu.
</details>

## Bài 7: Batch
**Đoán trước:** SLA 30 giờ, gom mỗi 8 giờ có kịp không?
**Thử phá:** trong `def chunk`, đổi `limit=200` thành `limit=300`.

<details><summary>Đáp án</summary>

Không, tệ nhất 32 giờ. Mảnh 300 vẫn vượt trần 200: chỉ còn 7 mảnh nhưng 5 mảnh lại lỗi. Gửi lại mà chưa sửa đúng nguyên nhân thì mất thêm một vòng 24 giờ.
</details>

## Bài 8: Case facts
**Đoán trước:** bản tóm tắt nghe rất hợp lý. Nó giữ được mấy trong bốn dữ kiện?
**Thử phá:** trong `case_facts`, xoá mục `"tỷ lệ"`.

<details><summary>Đáp án</summary>

Không dữ kiện nào. Xoá mục đó thì 15% biến mất trong khi ba mục kia vẫn còn: case facts chỉ giữ thứ bạn **nghĩ tới trước**, nên phải thiết kế theo loại ca.
</details>

## Bài 9: Người duyệt
**Đoán trước:** gộp 97,5%. Chữ viết tay được bao nhiêu?
**Thử phá:** đổi số lượng "viết tay" từ `200` thành `2_000`. Model có kém đi không?

<details><summary>Đáp án</summary>

Khoảng 57%. Tăng số lượng thì con số gộp tụt xuống khoảng 92% dù model không đổi: con số gộp phụ thuộc **tỷ lệ pha trộn**. Lưu ý: bài này tìm ngưỡng và đo trên cùng một tập, nên ngưỡng hơi lạc quan. Làm thật thì đo lại trên tập khác.
</details>

## Bài 10: Nguồn gốc
**Đoán trước:** hai số xe điện khác nhau là mâu thuẫn hay xu hướng?
**Thử phá:** ở "Viện A" của "thị phần", đổi `"date": "2025"` thành `"2024"`. Kết luận mới có đáng tin không?

<details><summary>Đáp án</summary>

Xu hướng, vì khác năm và cùng cách đo. Sau khi đổi, "thị phần" cũng bị xếp là XU HƯỚNG, và điều đó **không** đáng tin: một bên khảo sát, một bên tính doanh số. Ngày thôi chưa đủ, phải giữ cả phương pháp.
</details>

Quay lại [README](../README.md)
