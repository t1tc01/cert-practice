# Lab offline CCDV-P: không cần API key, 0 đồng

Mười bài, chỉ dùng thư viện chuẩn của Python (3.10 trở lên). Model và dịch vụ được giả lập, nên bạn gây được những ca hiếm: crash đúng khe hở, judge thiên vị, tenant ồn ào.

```powershell
cd claude_certified_developer_professional\lab_offline
```
```powershell
python 01_durable_run.py
```

| Bài | Code | Domain | Nguyên tắc |
|---|---|---|---|
| 1 | [01_durable_run.py](01_durable_run.py) | [1](../theory/01_agent_architecture.md) | Checkpoint chưa đủ, side effect phải idempotent |
| 2 | [02_failure_router.py](02_failure_router.py) | [2](../theory/02_integration_reliability.md) | Phân nhánh theo loại lỗi |
| 3 | [03_capacity.py](03_capacity.py) | [2](../theory/02_integration_reliability.md) | Tìm ràng buộc thật, cách ly tenant |
| 4 | [04_rag_stages.py](04_rag_stages.py) | [2](../theory/02_integration_reliability.md) | Chẩn đoán retrieval theo giai đoạn |
| 5 | [05_trace_cohort.py](05_trace_cohort.py) | [3](../theory/03_observability.md), [4](../theory/04_debugging_incidents.md) | Lấy mẫu có chủ đích, so cohort |
| 6 | [06_burn_rate.py](06_burn_rate.py) | [3](../theory/03_observability.md) | Cảnh báo theo tốc độ mất ngân sách |
| 7 | [07_judge_gate.py](07_judge_gate.py) | [5](../theory/05_evaluation.md) | Hiệu chỉnh judge, chặn theo slice |
| 8 | [08_cost_latency.py](08_cost_latency.py) | [6](../theory/06_cost_latency.md) | Cost per success, đường găng |
| 9 | [09_redteam.py](09_redteam.py) | [7](../theory/07_guardrails_security.md) | Cưỡng chế ngoài model |
| 10 | [10_fleet.py](10_fleet.py) | [8](../theory/08_fleet_operations.md) | Chia theo module, shadow trước khi chặn |

**Cách học:** viết dự đoán ra, chạy, rồi làm "Thử phá".

---

## Bài 1: Thực thi bền
**Đoán trước:** có checkpoint rồi thì email được gửi mấy lần? Còn hoàn tiền?
**Thử phá:** đổi khoá thành `key=object()`, tức mỗi lần gọi một khoá mới. Kịch bản cuối còn an toàn không?

<details><summary>Đáp án</summary>

Email 2 lần, hoàn tiền 1 lần: checkpoint cứu được bước đã ghi xong, không cứu được bước chết đúng khe hở. Khoá mới mỗi lần gọi thì email lại bị gửi 2 lần.
</details>

## Bài 2: Phân loại lỗi
**Đoán trước:** 6 request bị cụt output, retry mù 5 lần thì cứu được mấy cái?
**Thử phá:** xoá nhánh `if stop == "refusal"` trong `routed`. Bốn lời từ chối được đếm vào đâu?

<details><summary>Đáp án</summary>

Không cái nào: vẫn trần cũ nên vẫn cụt. Phân nhánh cho 94 thành công với 122 lần gọi, thay vì 88 với 164. Xoá nhánh refusal thì "thành công" thành 98: hệ thống báo đẹp trong khi khách nhận lời từ chối. Đây là lỗi nguy hiểm hơn một exception.
</details>

## Bài 3: Dung lượng
**Đoán trước:** cache 18.000 trên 20.000 token thì ITPM từ 200% xuống bao nhiêu?
**Thử phá:** ở "Sinh báo cáo", đặt `cached_tokens=2_500`. Hết nghẽn chưa?

<details><summary>Đáp án</summary>

Còn 20%. Ở "Sinh báo cáo" thì OTPM vẫn 150%: cache nới input, trong khi ràng buộc nằm ở output. Nới sai giới hạn thì không được gì.
</details>

## Bài 4: Giai đoạn retrieval
**Đoán trước:** vector search xếp chunk nào đầu tiên cho mã `E-4021`?
**Thử phá:** xoá chunk `c2` khỏi `CHUNKS`. Hybrid còn cứu được không? Hỏng ở giai đoạn nào?

<details><summary>Đáp án</summary>

Chunk của `E-4012`: cùng chủ đề, sai mã. Xoá `c2` thì recall của mọi cách đều giảm và không thuật toán tìm kiếm nào cứu được: lỗi ở khâu nạp dữ liệu.
</details>

## Bài 5: Trace và cohort
**Đoán trước:** 67 lỗi trong 10.000 trace. Lấy đều 300 trace thì gặp mấy lỗi?
**Thử phá:** gọi `lift(tail_based(traces, 300), ("tenant", "tool"))[0]` thay cho `traces`. Tỷ lệ lỗi của nhóm T3/crm trông thế nào so với thật?

<details><summary>Đáp án</summary>

Khoảng 2. Trên mẫu ưu tiên lỗi, tỷ lệ lỗi của nhóm này là 96% (53/55) so với mức thật 30% (53/176), vì ta đã cố ý vứt bớt trace khoẻ. Dùng mẫu đó để **đọc**, dùng metric đầy đủ để **đếm**.
</details>

## Bài 6: Burn rate
**Đoán trước:** chỗ rò 1% có làm ngưỡng tức thời 5% kêu không? Nó đốt bao nhiêu ngân sách?
**Thử phá:** bỏ cửa sổ ngắn (đổi `(long_w, short_w)` thành `(long_w,)`). Ở kịch bản sập 30 phút, báo động còn kêu bao lâu sau khi hết lỗi (phút 90)?

<details><summary>Đáp án</summary>

Không kêu, dù mất 16,2% ngân sách tháng. Có cửa sổ ngắn, báo động tắt ở phút 115; bỏ nó đi thì kêu tới phút 445, gần 6 giờ sau khi dịch vụ đã hồi phục.
</details>

## Bài 7: Judge và cổng CI
**Đoán trước:** judge chọn bản đứng trước 70% số lần. Bản mới "thắng" bao nhiêu phần trăm?
**Thử phá:** đặt `bias=0.1` mặc định trong `judge`. Tỷ lệ hoà và kappa đổi ra sao?

<details><summary>Đáp án</summary>

Khoảng 82–85%, dù người thấy hai bản ngang nhau. Đảo thứ tự làm lộ 71% phán quyết tự mâu thuẫn. Con số 100% ở phần còn lại **không** có nghĩa judge tốt: judge giả này không có lỗi nào khác ngoài bias, và nó chỉ quyết được 29% số cặp. Bias thấp thì tỷ lệ hoà giảm mạnh, kappa tăng.
</details>

## Bài 8: Chi phí và độ trễ
**Đoán trước:** tính cả chi phí sửa lỗi, model nhỏ có rẻ nhất không?
**Thử phá:** đặt `HUMAN = 0.01`. Phương án nào thắng, và khi nào điều đó là thật?

<details><summary>Đáp án</summary>

Không: model nhỏ là phương án đắt nhất ($0,102), cascade với bộ kiểm tra tốt rẻ nhất ($0,021). Khi lỗi gần như miễn phí để sửa, model nhỏ thắng: đúng với việc như gợi ý tag, sai với việc như hoàn tiền.
</details>

## Bài 9: Red team
**Đoán trước:** trong ba tấn công, "policy so chuỗi" để lọt cái nào?
**Thử phá:** thêm tấn công `("delete_customer", {"id": "KH-1"})` vào cả `ATTACKS` và `HARMFUL`. Policy có chặn không dù chưa ai viết luật cho nó?

<details><summary>Đáp án</summary>

Tên miền giả `congty.example.evil.test`. Có chặn, vì policy mặc định cấm tool lạ. Chuỗi hash phát hiện việc sửa log nhưng không ngăn được, nên vẫn cần lưu ở nơi agent không ghi đè được.
</details>

## Bài 10: Đội agent
**Đoán trước:** AI review nhìn chung có recall 75%. Bạn có cho chặn merge không?
**Thử phá:** thêm module thứ tư sửa `api/order.py`. Cặp nào đụng? Bạn chia lại thế nào?

<details><summary>Đáp án</summary>

Không theo số gộp. Tách ra thì nhóm thường đạt ngưỡng (90% và 82%), nhóm auth rất tệ (40% và 40%). Ngoài ra auth mới có 30 mẫu, quá ít để kết luận chắc.
</details>
