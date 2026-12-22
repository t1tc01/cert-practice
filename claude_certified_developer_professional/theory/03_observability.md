# Domain 3: Observability và giám sát production (12%)

> Hệ thống LLM hiếm khi "sập". Nó vẫn trả 200 và **sai dần**. Observability phải nhìn được chất lượng, không chỉ nhìn uptime.

Thực hành: [lab 5, 6](../lab_offline/README.md).

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **Monitoring / observability** | Biết **có** chuyện / đủ dữ liệu để hiểu **vì sao** |
| **Trace** | Toàn bộ hành trình của một request |
| **Span** | Một đoạn việc trong trace, có đầu, cuối, thuộc tính và span cha |
| **Metric** | Con số gộp theo thời gian |
| **SLI** | Chỉ số đo trải nghiệm người dùng, ví dụ tỷ lệ tác vụ hoàn thành |
| **SLO** | Mục tiêu cho SLI, ví dụ 99,9% trong 30 ngày |
| **Error budget** | Phần được phép hỏng: 100% − SLO |
| **Burn rate** | Tốc độ tiêu error budget. 1 nghĩa là hết đúng lúc cuối kỳ |
| **Drift** | Chất lượng hoặc phân phối input trôi dần |
| **Cohort** | Nhóm trace có chung đặc điểm |
| **ZDR** | Zero data retention: Anthropic không lưu nội dung sau khi trả lời |

## 2. Instrument một agent

```
trace: "xử lý ticket 881"                      tenant=T3  prompt=v8
├─ span gọi model      model, token vào/ra, cache đọc/ghi, stop_reason, request-id, TTFT
├─ span tool crm       tham số (đã che), thời gian, lỗi?
├─ span retrieval      id các chunk trả về, điểm
└─ span gọi model      ...
```

| Ghi gì | Trả lời câu hỏi |
|---|---|
| `stop_reason` | Có bị cắt, bị từ chối không? |
| Token đọc/ghi cache | Cache còn hoạt động không? |
| `request-id` (header trả về) | Gửi cho Anthropic hỗ trợ |
| Phiên bản prompt, model | Lỗi bắt đầu từ thay đổi nào? |
| Id nguồn đã dùng | Câu trả lời dựa vào đâu? |
| Quyết định (chọn nhánh, từ chối, duyệt) | Vì sao agent làm vậy? |

**Trace context** (header `traceparent`) phải truyền qua mọi agent và dịch vụ, nếu không mỗi agent thành một trace rời.

**Bẫy cộng đôi token:** trong Messages API, `input_tokens` **không** gồm phần cache. Trong span OpenTelemetry của Anthropic, `gen_ai.usage.input_tokens` **đã gồm** cache đọc và ghi.

### Quyền riêng tư
| Yêu cầu | Cấu hình |
|---|---|
| Mặc định | Chỉ metadata: model, token, thời gian, stop reason, id |
| Cần nối các sự kiện cùng nội dung | Lưu **hash có khoá** thay cho nội dung |
| Môi trường dev với dữ liệu giả | Bật ghi nội dung |
| ZDR hoặc dữ liệu y tế | Tắt nội dung ở production |

ZDR chỉ ràng buộc phía Anthropic. Nếu **bạn** ghi prompt vào hệ thống log của mình, dữ liệu vẫn nằm đó.

Claude Code cũng xuất OpenTelemetry (`CLAUDE_CODE_ENABLE_TELEMETRY=1`), mặc định che prompt; bật nội dung prompt bằng `OTEL_LOG_USER_PROMPTS=1`.

## 3. SLI, SLO và cảnh báo

### SLI tốt cho hệ thống LLM
| Loại | SLI |
|---|---|
| Độ tin cậy | Tỷ lệ tác vụ hoàn thành, không phải tỷ lệ HTTP 200 |
| Tốc độ | TTFT p95, tổng thời gian p95 |
| Chất lượng | Điểm groundedness trên mẫu, tỷ lệ người dùng phải hỏi lại |
| Dừng bất thường | Tỷ lệ `refusal`, `max_tokens` |
| Chi phí | Cost per task, token mỗi phiên |

### Vì sao cảnh báo theo burn rate?
Ngưỡng tức thời hỏng cả hai chiều: đánh thức người vì một đỉnh 5 phút vô hại, và im lặng trước một chỗ rò 1% kéo dài cả ngày. Với SLO 99,9% trong 30 ngày, Google SRE Workbook khuyên:

| Mức | Cửa sổ dài | Cửa sổ ngắn | Burn rate | Ngân sách đã mất |
|---|---|---|---|---|
| Gọi ngay | 1 giờ | 5 phút | 14,4 | 2% |
| Gọi ngay | 6 giờ | 30 phút | 6 | 5% |
| Tạo ticket | 3 ngày | 6 giờ | 1 | 10% |

Cửa sổ dài chứng minh chuyện đáng kể, cửa sổ ngắn chứng minh nó **còn đang** xảy ra.

### Drift
- Sau mỗi lần đổi model hoặc prompt: so với **baseline trước thay đổi**, theo từng slice.
- Không đổi gì mà chất lượng vẫn giảm: kiểm tra phân phối input, nguồn dữ liệu, tool phía sau.
- Token mỗi phiên tăng vọt thường là agent bị lặp. Cảnh báo bất thường **cộng với** trần cứng số lượt và ngân sách; cảnh báo một mình không dừng được vòng lặp.

## 4. Phân tích trace ở quy mô lớn

**Lấy mẫu có chủ đích.** Giữ 100% trace lỗi, từ chối, chậm, đắt; cộng một nền ngẫu nhiên để so sánh. Quyết định sau khi trace kết thúc gọi là *tail-based sampling*. Mẫu đồng đều 3% vứt 97% số lỗi hiếm.

**Quy trình cohort:**
1. Tính tỷ lệ lỗi theo từng chiều: tenant, tool, model, phiên bản prompt, độ dài input.
2. Kết hợp chiều: "tool `crm`" chỉ hơi cao, "tenant T3 **và** tool `crm`" thì rất cao.
3. Đo tác động: bao nhiêu người, bao nhiêu tiền.
4. **Replay có kiểm soát** để xác nhận nguyên nhân. Tương quan chưa phải nguyên nhân.

Tính tỷ lệ trên metric đầy đủ, không trên mẫu đã ưu tiên lỗi, vì mẫu đó cố ý lệch.

## 5. Ví dụ giải đề

> *Dashboard xanh: 99,98% HTTP 200, độ trễ ổn. Khách phàn nàn câu trả lời cụt từ tuần trước, sau khi đổi model. Bổ sung gì trước?*

<details><summary>Lời giải</summary>

**SLI theo `stop_reason` và điểm chất lượng lấy mẫu, so với baseline trước khi đổi model.** Tỷ lệ `max_tokens` tăng sẽ lộ ra ngay. "Hạ ngưỡng cảnh báo độ trễ", "tăng retry" và "ghi toàn bộ prompt" đều không đo đúng thứ đang hỏng.
</details>

## Tự kiểm tra
1. Bệnh viện yêu cầu không lưu nội dung. Làm sao vẫn debug được?
2. Burn rate 6 duy trì thì bao lâu hết ngân sách 30 ngày?
3. Trace của supervisor và worker không nối được với nhau. Thiếu gì?

<details><summary>Đáp án</summary>

1. Ghi metadata, hash có khoá, id nguồn, stop reason, phiên bản prompt; tái hiện lỗi bằng dữ liệu giả.
2. 30 / 6 = 5 ngày.
3. Chưa truyền trace context (`traceparent`) khi giao việc.
</details>

Tiếp theo: [Domain 4](04_debugging_incidents.md)
