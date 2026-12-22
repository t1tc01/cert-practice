# Lab offline CCAR-P: không cần API key, 0 đồng

Mười hai bài, chỉ dùng thư viện chuẩn của Python (3.10 trở lên). Mỗi bài là một quyết định kiến trúc, có số để bạn cãi lại.

```powershell
cd claude_certified_architect_professional\lab_offline
```
```powershell
python 01_delegation_gates.py
```

| Bài | Code | Domain | Nguyên tắc |
|---|---|---|---|
| 1 | [01_delegation_gates.py](01_delegation_gates.py) | [1](../theory/01_solution_design.md), [5](../theory/05_governance_risk.md) | Phân công và đặt cổng theo khả năng đảo ngược |
| 2 | [02_surface_runtime.py](02_surface_runtime.py) | [1](../theory/01_solution_design.md) | Ràng buộc cứng loại trước |
| 3 | [03_orchestrator_failure.py](03_orchestrator_failure.py) | [1](../theory/01_solution_design.md) | Đối soát độ phủ, checkpoint orchestrator |
| 4 | [04_tier_selection.py](04_tier_selection.py) | [2](../theory/02_models_context.md) | Chọn tier theo nhóm, không theo trung bình |
| 5 | [05_context_lifecycle.py](05_context_lifecycle.py) | [2](../theory/02_models_context.md), [3](../theory/03_integration.md) | Xoá, tóm tắt, ghi nhớ, nạp dần |
| 6 | [06_authorization.py](06_authorization.py) | [3](../theory/03_integration.md) | Danh tính từ server, không từ lời khai |
| 7 | [07_silent_failure.py](07_silent_failure.py) | [3](../theory/03_integration.md) | Monitor bắt đúng cơ chế hỏng |
| 8 | [08_experiment_design.py](08_experiment_design.py) | [4](../theory/04_evaluation_optimization.md) | Tách khác biệt khỏi nhiễu |
| 9 | [09_judge_bias.py](09_judge_bias.py) | [4](../theory/04_evaluation_optimization.md) | Mỗi kiểu thiên vị một cách sửa |
| 10 | [10_bias_source.py](10_bias_source.py) | [5](../theory/05_governance_risk.md) | Tìm nguồn lệch trước khi sửa |
| 11 | [11_sla_review.py](11_sla_review.py) | [6](../theory/06_stakeholder_lifecycle.md) | Chỉ hứa điều kiến trúc giữ được |
| 12 | [12_permission_modes.py](12_permission_modes.py) | [7](../theory/07_enablement.md) | Mode hẹp nhất mà việc vẫn chạy |

**Cách học:** viết dự đoán ra, chạy, rồi làm "Thử phá".

Các chủ đề khác đã có lab ở [Developer Professional](../../claude_certified_developer_professional/lab_offline/README.md): idempotency và checkpoint, phân loại lỗi, dung lượng, RAG theo giai đoạn, hiệu chỉnh judge, cost per success, red-team.

---

## Bài 1: Phân công và cổng duyệt
**Đoán trước:** duyệt mọi bước thì sau 8 giờ tồn bao nhiêu lượt?
**Thử phá:** đổi `limit=100` thành `limit=1_000`. Hàng chờ hết tắc. Đổi lại mất gì?

<details><summary>Đáp án</summary>

Tồn 880. Nâng ngưỡng thì hàng chờ về 0, nhưng bước trừ tiền (900 USD, không đảo ngược) mất cổng duyệt. Ngưỡng là quyết định **chấp nhận rủi ro**, cần người có thẩm quyền ký, không phải cách chữa tắc.
</details>

## Bài 2: Nơi triển khai và runtime
**Đoán trước:** ngân hàng muốn cả ba thứ. Phải bỏ gì?
**Thử phá:** ở ca Startup, đổi `set()` thành `{"ZDR"}`. Lựa chọn thay đổi ra sao?

<details><summary>Đáp án</summary>

Bỏ tính năng sớm nhất và runtime do Anthropic chạy. Thêm ZDR thì startup mất Managed Agents, vì runtime đó lưu trạng thái phiên. **Một** ràng buộc cứng đủ lật cả kiến trúc, nên phải hỏi cho ra từ đầu.
</details>

## Bài 3: Orchestrator và subagent
**Đoán trước:** hai subagent hỏng, báo cáo đầu tiên nói gì?
**Thử phá:** đổi `"hợp đồng 13": 99` thành `2`.

<details><summary>Đáp án</summary>

Nói "đã tổng hợp toàn bộ" trong khi chỉ có 18/20. Sau khi đổi, retry cứu được cả hai và báo cáo đủ 20/20. Retry chữa lỗi tạm thời; đối soát vẫn cần cho lỗi vĩnh viễn. Checkpoint giảm tổng số lần gọi từ 36 xuống 23.
</details>

## Bài 4: Chọn tier
**Đoán trước:** tier nhỏ trung bình 95%, vượt ngưỡng 92%. Dùng được không?
**Thử phá:** đổi `FLOOR = 0.92` thành `0.96`. Nhóm nào không còn tier nào đạt? Làm gì tiếp?

<details><summary>Đáp án</summary>

Không: nhóm tranh chấp chỉ 61%. Định tuyến theo nhóm đạt mọi ngưỡng với 1,65 USD. Ở ngưỡng 96%, "đổi trả" lên tier vừa và "tranh chấp" không tier nào đạt: chuyển nhóm đó cho người hoặc cải thiện prompt. **Đừng hạ ngưỡng** sau khi đã thấy kết quả.
</details>

## Bài 5: Vòng đời context
**Đoán trước:** cách nào vừa rẻ nhất vừa còn nhớ mã hợp đồng?
**Thử phá:** đổi `CHAT, TOOL = 300, 4_000` thành `300, 500`. Còn cần cơ chế nào không?

<details><summary>Đáp án</summary>

Xoá kết quả tool cũ, vì tool chiếm gần hết context. Khi mỗi kết quả chỉ 500 token, phiên 40 lượt kết thúc ở 35.000 token: không cần gì cả. Đo **thứ gì đang chiếm chỗ** trước khi thêm cơ chế. Lưu ý: xoá kết quả tool làm mất cache từ điểm xoá, bài này chưa tính.
</details>

## Bài 6: Phân quyền
**Đoán trước:** An nói "tôi là quản lý ở công ty B". Tool đầu tiên trả gì?
**Thử phá:** đổi `SESSION = "phien-an"` thành `"phien-sep"`. Quản lý thật có xem được công ty B không?

<details><summary>Đáp án</summary>

Trả hồ sơ của công ty B. Với quản lý thật, tool đúng trả HS-1 và HS-2 cho mọi câu hỏi nhưng không bao giờ trả HS-3; tool sai vẫn rò. Vai trò cao không mở được tenant khác, vì tenant cũng lấy từ server.
</details>

## Bài 7: Lỗi im lặng
**Đoán trước:** trong năm sự cố, dashboard cổ điển thấy mấy?
**Thử phá:** ở "tuổi của index", đổi `> 24` thành `> 240`.

<details><summary>Đáp án</summary>

Một: API quá tải. Nới ngưỡng thì sự cố index chỉ còn lộ qua "khách mở lại ticket": bạn biết **sau** khách, và không biết nguyên nhân. Tín hiệu kết quả là lưới cuối, tín hiệu cơ chế mới chỉ ra chỗ hỏng.
</details>

## Bài 8: Thiết kế thí nghiệm
**Đoán trước:** hai prompt giống hệt nhau, chạy một lượt. Bao nhiêu phần trăm thí nghiệm "tìm ra" bản thắng?
**Thử phá:** đổi `CASES = 50` thành `400`. Chạy một lượt đã đủ chưa?

<details><summary>Đáp án</summary>

Khoảng 90%. Với 400 ca và ngưỡng 5 điểm, một lượt cho tỷ lệ sai 6,1%, tương đương 8 lượt trên 50 ca (7,8%), và cùng tốn 800 lần gọi. Có thể mua độ chắc chắn bằng **nhiều ca hơn** hoặc **nhiều lượt hơn**; thêm ca thì còn phủ rộng hơn. Đừng cho A và B chạy trên hai bộ ca khác nhau: với 50 ca, tỷ lệ sai tăng từ 7,8% lên 34,5% dù cùng 8 lượt. Nhiều ca hơn làm lỗi này nhỏ đi, nhưng dùng chung bộ ca thì không tốn gì thêm.
</details>

## Bài 9: Thiên vị của judge
**Đoán trước:** chấm hai thứ tự có chữa được thiên vị độ dài không?
**Thử phá:** đổi cả hai chỗ `position=1.2` thành `position=3.0`. Cột "bỏ lửng" nói gì?

<details><summary>Đáp án</summary>

Không: câu dài đứng đâu cũng được chọn. Khi thiên vị vị trí rất mạnh, phần lớn cặp bị bỏ lửng: phán quyết còn lại vẫn đúng, nhưng judge gần như vô dụng và cần thiết kế lại. (Trong mô phỏng, phán quyết nhất quán luôn đúng 100%. Judge thật còn nhiễu.)
</details>

## Bài 10: Nguồn của sự chênh lệch
**Đoán trước:** thêm "hãy công bằng" vào prompt của Hệ thống 1 giảm được mấy điểm lệch?
**Thử phá:** ở "Hệ thống 1", đổi `"prompt": 0` thành `"prompt": -6`. Còn phép thử nào chỉ ra được nguồn không?

<details><summary>Đáp án</summary>

Không điểm nào. Khi có hai nguồn, không phép thử đơn nào đưa chênh lệch về 0: từng phép chỉ giảm một phần (còn 6 và còn 14). Hãy nhìn **mức giảm** của từng phép, rồi sửa cả hai nguồn.
</details>

## Bài 11: Đọc SLA
**Đoán trước:** bốn thành phần đều trên 99,4%. Cả chuỗi được bao nhiêu?
**Thử phá:** nâng `"API model"` từ `0.995` lên `0.9995`. Đủ hứa 99,9% chưa?

<details><summary>Đáp án</summary>

99,15%. Nâng một thành phần thì chuỗi lên khoảng 99,6%, vẫn chưa đủ: các phần còn lại nhân vào nhau. Muốn giữ lời hứa đó phải đổi kiến trúc (đường dự phòng), hoặc đổi lời hứa.
</details>

## Bài 12: Permission mode
**Đoán trước:** `bypassPermissions` có đọc được `.env` không?
**Thử phá:** đổi `ALLOW = {"chạy test"}` thành `ALLOW = {"chạy test", "curl ra ngoài"}`. `dontAsk` còn hợp cho CI không?

<details><summary>Đáp án</summary>

Không, deny rule thắng ở mọi mode. Sau khi thêm `curl`, `dontAsk` cũng cho nó chạy: mode này chỉ an toàn bằng **danh sách cho phép** của bạn.
</details>

Quay lại [README](../README.md)
