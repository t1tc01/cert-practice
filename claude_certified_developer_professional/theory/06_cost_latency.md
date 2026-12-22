# Domain 6: Tối ưu chi phí và độ trễ ở quy mô lớn (8%)

> Đo trước, cắt sau. Đơn vị đúng là **chi phí cho mỗi lần thành công** và **độ trễ mà người dùng cảm nhận**.

Nền cần có: [Foundations mảng 5](../../claude_certified_developer_foundations/theory/05_model_selection_optimization.md). Thực hành: [lab 8](../lab_offline/README.md).

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **Cost per success** | Tổng chi phí chia cho số tác vụ **đúng** |
| **Routing** | Chọn model ngay từ đầu theo loại yêu cầu |
| **Cascade** | Thử model rẻ trước, không đạt thì leo thang |
| **Metering** | Đo mức dùng theo tenant, tính năng |
| **TTFT** | Time to first token: chờ bao lâu thì thấy chữ đầu tiên |
| **p95** | 95% request nhanh hơn mức này |
| **Critical path** | Chuỗi bước dài nhất quyết định tổng thời gian |
| **Effort** | Tham số `output_config.effort` điều khiển mức suy nghĩ và lượng token |

## 2. Kiến trúc chi phí

### Bước 1: tiền đi đâu?
Chia theo tính năng × tenant × model × loại token (vào, ra, cache đọc, cache ghi). Usage và Cost API của Anthropic nhóm được theo model, workspace, API key. Nó không biết "tenant" hay "tính năng" của bạn: phải tự ghi `usage` của từng response kèm nhãn, hoặc tách workspace.

### Bước 2: chọn đòn bẩy, từ miễn phí tới đánh đổi
| Thứ tự | Đòn bẩy | Ảnh hưởng chất lượng |
|---|---|---|
| 1 | Prompt caching | Không |
| 2 | Bỏ context thừa, rút output | Thường không |
| 3 | Batch cho việc không ai chờ (−50%) | Không, chỉ trễ hơn |
| 4 | Giảm effort | Có thể, cần eval |
| 5 | Routing, cascade, đổi model | Có thể, **bắt buộc** eval |

### Cascade chỉ tốt bằng bộ kiểm tra
Cascade cần một cách biết câu trả lời của model nhỏ **chưa đạt**: schema sai, test hỏng, judge đã hiệu chỉnh. Bộ kiểm tra bỏ sót thì lỗi đi thẳng tới khách. Tự tin do model tự khai không phải bộ kiểm tra đáng tin.

Trước khi xây cascade, thử phương án đơn giản hơn: **một model mạnh ở effort thấp**. Cache gắn với từng model, nên chia lưu lượng qua nhiều model làm giảm tỷ lệ trúng cache.

### Chẩn đoán cache
| Dấu hiệu trong `usage` | Nguyên nhân thường gặp |
|---|---|
| Đọc = 0, ghi > 0 mọi request | Có thứ thay đổi ở đầu prompt: thời gian, id, thứ tự tool |
| Cả hai = 0 | Prefix ngắn hơn mức tối thiểu, hoặc chưa đặt `cache_control` |
| Trúng ban ngày, trượt ban đêm | Khoảng cách request dài hơn TTL |
| Tụt sau một lần deploy | Prefix hoặc model đã đổi |

Cách tìm: lấy hai request liên tiếp, so **từng byte** từ đầu, chỗ khác đầu tiên là thủ phạm.

### Ngân sách và dự báo
- Trần cứng theo tenant, kiểm tra **trước** khi gọi. Cảnh báo không chặn được chi tiêu.
- Khi chạm trần: hạ xuống chế độ rẻ hơn hoặc từ chối rõ ràng.
- Dự báo = số tác vụ × số lượt mỗi tác vụ × token mỗi lượt × giá. Với agent, mỗi lượt gửi lại lịch sử, nên token vào tăng gần theo **bình phương** số lượt nếu không có cache.

## 3. Kỹ thuật độ trễ

### Phân rã trước
```
tổng = hàng đợi + TTFT + sinh output + tool + retrieval + (lặp lại theo số lượt)
```

| Phần chậm | Cách chữa | Không giúp |
|---|---|---|
| TTFT, prompt dài | Cache prefix, bớt context | Rút output |
| Sinh output | Output ngắn, effort thấp, model nhanh hơn | Cache |
| Tool tuần tự mà độc lập | Gọi song song | Đổi model |
| Nhiều lượt | Tool gộp hơn, chuyển thành workflow | Streaming |
| Cảm giác chờ | **Streaming**, báo tiến độ | |

- Streaming cải thiện cảm nhận, **không** giảm tổng thời gian. Hệ thống phía sau chờ JSON hoàn chỉnh thì streaming vô ích.
- Song song hoá chỉ rút phần tool xuống bằng tool **chậm nhất**.
- **Làm nóng cache**: gửi trước prefix chung, hoặc dùng TTL 1 giờ khi các request cách nhau hơn 5 phút.
- Batch là chiều ngược lại: rẻ hơn, chậm hơn.

## 4. Ví dụ giải đề

> *Lượt agent mất 7,8 giây: TTFT 0,8s, ba tool độc lập chạy tuần tự 3,0s, sinh output 4,0s. Mục tiêu: thấy chữ đầu tiên dưới 2,5 giây. Làm gì?*

<details><summary>Lời giải</summary>

**Streaming và chạy tool song song.** Người dùng cảm nhận chữ đầu tiên, nên streaming bỏ được 4,0s chờ; tool song song còn bằng tool chậm nhất (1,5s): 0,8 + 1,5 = 2,3s. Chỉ streaming được 3,8s, chưa đạt. Rút output giảm tổng thời gian nhưng không chạm vào chữ đầu tiên.
</details>

## Tự kiểm tra
1. Chuyển sang model nhỏ giảm 70% chi phí mỗi request nhưng tỷ lệ đúng từ 95% còn 75%. Đánh giá thế nào?
2. Tỷ lệ trúng cache từ 85% xuống 0 sau khi thêm "Bây giờ là 14:03:22" vào system prompt. Sửa?
3. Báo cáo đêm chạy 6 tiếng bằng API thường. Đòn bẩy nào trước?

<details><summary>Đáp án</summary>

1. Tính cost per success và chi phí sửa lỗi. Thêm 20 điểm phần trăm lỗi thường đắt hơn phần tiết kiệm. Cân nhắc routing có eval.
2. Đưa thời gian xuống cuối, trong message mới nhất.
3. Batches API: không ai chờ, giảm 50%, không tranh hạn mức với traffic tương tác.
</details>

Tiếp theo: [Domain 7](07_guardrails_security.md)
