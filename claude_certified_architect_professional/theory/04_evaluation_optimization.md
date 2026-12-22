# Domain 4: Evaluation, kiểm thử và tối ưu (17%)

> Eval tồn tại để **ra một quyết định**. Không biết quyết định nào thì chưa viết được eval.

Nền cần có: [Developer Professional domain 5](../../claude_certified_developer_professional/theory/05_evaluation.md) và [domain 6](../../claude_certified_developer_professional/theory/06_cost_latency.md). Thực hành: [lab 8, 9](../lab_offline/README.md).

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **Metric dimension** | Chiều đánh giá: độ đúng, groundedness, độ trễ, chi phí, an toàn, bảo mật |
| **Groundedness** | Câu trả lời có dựa trên nguồn đã đưa vào không |
| **Release gate** | Điều kiện phải đạt mới được phát hành |
| **LLM-as-judge** | Dùng model để chấm output của model |
| **Rubric** | Bảng tiêu chí chấm điểm |
| **Judge drift** | Judge thay đổi cách chấm theo thời gian hoặc theo phiên bản |
| **Run-to-run variance** | Cùng input, mỗi lần chạy ra một kết quả |
| **Regression** | Thứ từng đúng nay bị sai |
| **Pin** | Ghim đúng một phiên bản model |
| **Re-baseline** | Đo lại mốc so sánh trên phiên bản mới |

## 2. Lỗi lọt ra production: thiếu chiều nào?

| Lỗi đã lọt | Chiều bị thiếu | Metric chặn được |
|---|---|---|
| Trả lời hay nhưng bịa điều khoản | Groundedness | Tỷ lệ khẳng định có nguồn chống lưng |
| Lộ mã khách khác | Bảo mật | Code quét định danh trong output |
| Đúng nhưng mất 20 giây | Độ trễ | p95 theo nhóm |
| Hoá đơn tháng tăng gấp ba | Chi phí | Chi phí mỗi ca thành công |
| Chấm điểm "giọng văn" trong khi sai số tiền | Chấm nhầm **mục tiêu** | So trường số tiền |

Thêm ca vào chiều đã đo rồi không lấp được chiều **chưa từng đo**.

**Chọn cách chấm rẻ nhất mà đáng tin:** code (schema, số, định danh, độ trễ) → judge đã hiệu chỉnh (độ trung thực, giọng điệu) → người (ca mới lạ, rủi ro cao).

## 3. Dựng eval từ quy trình nghiệp vụ

1. **Quyết định** nào cần hỗ trợ? Đổi model, đổi prompt, hay cho phát hành?
2. Quyết định đó chạm vào **bước** nào của quy trình? Chỉ đánh giá bước đó.
3. Lấy input thật, đúng phân bố khi chạy, thêm ca biên và ca phá hoại.
4. Nhãn lấy từ kết quả nghiệp vụ **đã ghi nhận**: khoản hoàn được duyệt, ticket không mở lại.
5. Ngưỡng đạt đi từ yêu cầu nghiệp vụ, **chốt trước khi chạy**. "Prototype được 87% nên lấy ngưỡng 85%" là làm ngược.

| Sản phẩm | Thêm phương pháp |
|---|---|
| Hội thoại | Bộ ca nhiều lượt |
| Không được để khách gặp lỗi | Shadow testing |
| Có trường cấu trúc | Kiểm tra bằng code |

## 4. LLM-as-judge: thiên vị nào, sửa cách đó

| Kiểu bất đồng với người | Thiên vị | Cách sửa |
|---|---|---|
| Hay chọn câu đứng trước | **Position** | Chấm cả hai thứ tự, chỉ nhận khi nhất quán |
| Hay chọn câu dài | **Verbosity** | Rubric theo nội dung, nhãn phán quyết giới hạn |
| Hay chọn output cùng dòng model | **Self-preference** | Judge là model khác với model được chấm |
| Tháng trước khớp người, tháng này không | **Judge drift** | Ghim phiên bản judge, hiệu chỉnh lại trên tập nhãn cố định |

Với mọi judge: đòi lý do kèm điểm, và đối chiếu với nhãn của người trước khi tin. "Hãy chấm công bằng" không sửa được gì.

## 5. So sánh hai cấu hình

| Quy tắc | Vì sao |
|---|---|
| Đổi **một** biến | Đổi cả prompt lẫn model thì không biết cái nào có công |
| Cùng một bộ ca cho cả hai | Khác bộ ca là so cả độ khó |
| Chốt trước metric chính và **mức chênh tối thiểu** đáng kể | Tránh chọn con số đẹp sau khi xem |
| Nêu metric phụ không được tụt | Đúng hơn nhưng chậm gấp đôi có thể là thua |
| **Nhiều lượt mỗi ca** | Một lượt không tách được khác biệt khỏi nhiễu |
| Xem từng nhóm trước khi tuyên bố | Trung bình che nhóm bị tụt |

Trong lab 8, hai prompt **giống hệt nhau** chạy một lượt vẫn "có bản thắng" trong khoảng 90% thí nghiệm. Ngân sách cố định thì cân giữa thêm ca (phủ rộng) và thêm lượt (ước lượng nhiễu).

## 6. Tìm nguyên nhân gốc từ trace

| Bằng chứng trong trace | Lỗi | Sửa |
|---|---|---|
| Nội dung đúng **không** có trong context | Retrieval | Chunk, hybrid, độ sâu |
| Có trong context, output nói trái hoặc nói thêm | Hallucination | Đòi trích dẫn, bước kiểm chứng |
| Chỉ dẫn hiểu được hai cách | Prompt | Làm rõ |
| Tool báo lỗi hoặc rỗng, agent hiểu thành "không có" | Tool, subagent | Lỗi có cấu trúc |
| Kém đi ngay sau khi đổi tier | Model không hợp | Chọn model qua eval |

Câu hỏi đầu tiên luôn là: **thứ đúng có tới được model không?** Sửa nhầm lớp thì mất một vòng mà nguyên nhân còn nguyên.

## 7. Tối ưu chi phí và độ trễ

Phân rã theo request và theo thành phần để tìm chỗ **tập trung**, rồi mới chọn cách.

| Chỗ tập trung | Cách sửa |
|---|---|
| Vài request có input khổng lồ | Giới hạn, tỉa, xử lý riêng nhóm đó |
| Tiền tố ổn định, cache hit thấp | Đưa phần động xuống sau breakpoint; xem request có thưa hơn TTL không |
| Tier lớn làm việc dễ | Định tuyến nhóm dễ xuống tier nhỏ |
| Việc không ai chờ | Batch, giảm 50% |
| Output hoặc thinking dài quá mức | Giới hạn độ dài, giảm effort |

Xong thì chạy lại eval để chắc chưa thủng **sàn chất lượng**.

## 8. Đổi phiên bản model

Coi như một lần phát hành: ghim phiên bản, có cổng eval, có điều kiện rollback chốt trước.

| Kết quả hồi quy | Thời gian còn lại | Làm gì |
|---|---|---|
| Đạt ở mọi nhóm | Bất kỳ | Chuyển, theo dõi |
| Tụt ở vài nhóm | Còn nhiều | **Giữ ghim, sửa prompt cho nhóm đó, đo lại mốc**, chuyển trước hạn |
| Tụt ở vài nhóm | Sắp hết | Sửa gấp; định tuyến nhóm đó sang model khác hoặc cho người |
| Trung bình tăng, một nhóm tụt | Bất kỳ | Không chuyển chỉ vì trung bình |

Anthropic báo trước **ít nhất 60 ngày** khi ngừng một model phát hành công khai. Qua ngày đó request trả **404**, nên "ở lại phiên bản cũ" không phải là một kế hoạch. Cloud marketplace có thể có lịch riêng.

## 9. Ví dụ giải đề

> *Judge thích bản B hơn 68%. Người chấm mù thấy hai bản ngang nhau. Output của B dài gấp đôi, và luôn được đưa vào trước. Kiểm tra gì?*

<details><summary>Lời giải</summary>

Có **hai** nghi phạm: vị trí và độ dài. Chấm cả hai thứ tự để loại vị trí. Nếu B vẫn thắng thì sửa rubric theo nội dung, rồi hiệu chỉnh lại với nhãn của người. Chỉ đảo thứ tự sẽ không chạm tới thiên vị độ dài.
</details>

## Tự kiểm tra
1. Prompt mới hơn prompt cũ 2 điểm, một lượt trên 40 ca. Phát hành không?
2. Suite 500 ca kiểm tra độ đúng đều xanh, khách phàn nàn bot chép dữ liệu người khác. Thêm 500 ca nữa?
3. Trace cho thấy điều khoản đúng nằm trong context, câu trả lời lại trích điều khoản không tồn tại. Loại lỗi?

<details><summary>Đáp án</summary>

1. Chưa. Chạy nhiều lượt trên cùng bộ ca và so với mức chênh tối thiểu đã chốt.
2. Không. Thiếu chiều **bảo mật**: thêm kiểm tra lộ định danh bằng code.
3. Hallucination. Đòi trích dẫn và kiểm tra trích dẫn có thật, đừng sửa retrieval.
</details>

Tiếp theo: [Domain 5](05_governance_risk.md)
