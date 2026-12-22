# Domain 6: Làm việc với stakeholder và vòng đời hệ thống (7%)

> Domain này đưa cho bạn một **tài liệu** (bản SLA, ADR, gói bàn giao) và hỏi: câu nào sai, thiếu gì?

Thực hành: [lab 11](../lab_offline/README.md).

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **Stakeholder** | Người bị ảnh hưởng hoặc có quyền quyết: nghiệp vụ, pháp lý, bảo mật, vận hành |
| **SLA** | Cam kết mức dịch vụ, có hậu quả khi vi phạm |
| **Discovery** | Giai đoạn khảo sát yêu cầu |
| **ADR** | Architecture Decision Record: bản ghi một quyết định kiến trúc |
| **Trade-off** | Được gì, mất gì khi chọn một phương án |
| **Residual risk** | Rủi ro còn lại sau khi đã làm mọi biện pháp |
| **Assumption register** | Danh sách giả định, mỗi cái có người đi xác nhận |
| **Control register** | Danh sách kiểm soát kèm link bằng chứng |
| **Runbook** | Hướng dẫn từng bước khi có sự cố |

## 2. Cam kết không giữ được

| Câu trong bản nháp | Vấn đề | Viết lại |
|---|---|---|
| "Chính xác 100%" | Model là xác suất | "Tối thiểu 92% trên mẫu hằng tuần theo tập X; dưới mức đó dừng tự động" |
| "Xử lý xong trong 10 giây" (có người duyệt) | Phụ thuộc người | Tách: hệ thống đưa vào hàng chờ trong 10 giây, phòng nghiệp vụ cam kết thời gian duyệt |
| "Sẵn sàng 99,9%" | Tích các phụ thuộc chỉ 99,15% | Hạ cam kết, hoặc thêm đường dự phòng |
| "Trả lời thật nhanh" | Không đo được | "p95 dưới 3 giây, đo tại gateway" |
| "Không bao giờ bịa" | Không chứng minh được | Đòi trích nguồn, có ngưỡng groundedness, có đường lui |

Một dòng SLA tốt nói đủ: **đo cái gì, đo ở đâu, thế nào là vi phạm, rồi sao nữa**, và ngưỡng đó **từ đâu ra**. Điều chưa ai xác nhận thì ghi là **giả định**.

Có hai lối ra khi gặp cam kết hỏng: **làm rõ yêu cầu** hoặc **đổi kiến trúc**. Đáp án "ghi chú rằng sẽ cố gắng hết sức" không phải là một trong hai.

## 3. Architecture Decision Record

```
Quyết định:     triển khai qua cloud marketplace của khách
Ràng buộc:      dữ liệu không rời cloud đã được duyệt (phòng Pháp lý, 03/12)
Đã loại:        Anthropic API + runtime có sẵn: vi phạm ràng buộc trên
Được:           giữ nguyên chứng nhận data residency
Mất:            tính năng mới về chậm; tự vận hành vòng lặp và trạng thái phiên
Đổi ý tốn gì:   khoảng 6 tuần, vì tầng gọi model đã được bọc riêng
Hành vi model:  đúng 94% trên 1.200 hoá đơn (tháng 11); chưa đo hoá đơn viết tay
Rủi ro còn lại: hoá đơn viết tay sai nhiều hơn; người duyệt xem 100% nhóm này
Theo dõi:       tỷ lệ người sửa > 8% trong 7 ngày thì xem lại quyết định
Người chấp nhận rủi ro: trưởng phòng Tài chính
```

| Lỗi trong bản nháp | Sửa |
|---|---|
| Không nhắc ràng buộc mà stakeholder đã nêu | Trả lời thẳng ràng buộc đó |
| "Model sẽ xử lý đúng mọi hoá đơn" | Kết quả eval **kèm phạm vi** |
| Không có phương án bị loại | Thêm, kèm lý do |
| Che rủi ro để trông chắc chắn | Ghi rủi ro còn lại và ai chấp nhận |

## 4. Bàn giao vận hành

**Phép thử:** một đội giỏi nhưng chưa từng dự án này, chỉ cầm gói bàn giao, có **vận hành** và **sửa** được an toàn không?

| Thành phần | Thiếu thì |
|---|---|
| Sơ đồ, prompt, cấu hình có phiên bản | Không biết đang chạy cái gì |
| Decision log kèm phương án bị loại | Đội mới "cải tiến" lại đúng cái từng hỏng |
| Assumption register có người phụ trách | Giả định sai mà không ai biết |
| Control register kèm bằng chứng | Trượt kiểm toán |
| Phụ thuộc và giới hạn: hạn mức, ngày ngừng model | Bất ngờ sập |
| Bộ eval và cách chạy | Không dám sửa prompt |
| Bảng tín hiệu → ngưỡng → người → hành động | Cảnh báo kêu, không ai làm gì |
| Runbook và đường escalate | Sự cố lúc 2 giờ sáng không biết gọi ai |

Đừng quên việc **định kỳ và trôi chậm**: hiệu chỉnh lại judge, xem lại quyền, theo dõi lịch ngừng model. Chúng không tự kêu như một cảnh báo.

## 5. Ví dụ giải đề

> *Gói bàn giao có sơ đồ, prompt, dashboard và runbook sự cố. Ba tháng sau, model đang dùng bị ngừng, dịch vụ trả 404. Thiếu gì?*

<details><summary>Lời giải</summary>

Mục **phụ thuộc có thời hạn**: phiên bản model, ngày ngừng, người theo dõi, và quy trình chuyển (eval, ngưỡng, rollback). Runbook sự cố chỉ giúp **sau** khi đã sập. Thêm dashboard cũng vậy.
</details>

## Tự kiểm tra
1. Khách ghi: "AI phải tuân thủ mọi luật hiện hành và tương lai." Xử lý?
2. ADR viết "chọn agent vì linh hoạt". Còn thiếu gì?

<details><summary>Đáp án</summary>

1. Không cam kết được điều chưa tồn tại. Đổi thành danh sách nghĩa vụ cụ thể, lịch rà soát, và người chịu trách nhiệm cập nhật.
2. Ràng buộc nó giải quyết, phương án bị loại, cái mất, chi phí đổi ý, số đo kèm phạm vi, rủi ro còn lại và người chấp nhận.
</details>

Tiếp theo: [Domain 7](07_enablement.md)
