# Lab mảng 2: Applications and Integration

Bài lý thuyết: [02](../../theory/02_applications_integration.md). Đề ôn: [de_mang_2](../../theory/de_mang_2.md). Cách dùng bộ chấm: [README](../README.md).

## Lab 2.1: Vòng lặp tool

**Tình huống:** trợ lý kho của chuỗi hiệu thuốc chạy tốt ở bản demo. Ra thực tế thì hay bị 400, hay im lặng sau câu "Để tôi kiểm tra...", và có lần đặt một đơn hàng bị cụt.

**File cần sửa:** [bai/m2_1_vong_lap_tool.py](../bai/m2_1_vong_lap_tool.py)

```powershell
python cham.py 2.1
```

**Đoán trước khi sửa**
1. Claude xin hai tool trong một lượt. Trả hai `tool_result` trong hai message riêng thì điều gì xảy ra?
2. Response dừng vì `max_tokens` và khối cuối là `tool_use`. Chạy tool rồi báo `is_error` có được không?

<details><summary>Gợi ý, mở khi bí</summary>

- Đọc `stop_reason` trước, rồi mới đọc `content`. Mỗi giá trị là một nhánh.
- Gom kết quả vào một danh sách, rồi `append` một lần.
- Vòng `while True` nên thành `for _ in range(...)`.
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Lỗi 400. Message ngay sau phải có đủ `tool_result` cho mọi `tool_use`, nên message đầu tiên đã thiếu một kết quả.
2. Không. Input đã bị cắt, chạy là làm sai việc thật. Bỏ response đó và gọi lại với trần cao hơn.

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| Hiện "Để tôi kiểm tra..." rồi im | Thấy có chữ là coi như xong | Dặn Claude trả lời đầy đủ trong một lượt |
| 400, `tool_use` không có `tool_result` | Trả thiếu hoặc tách ra nhiều message | Retry với backoff |
| Lưu trang bị cụt | Chạy `tool_use` khi `stop_reason` là `max_tokens` | Báo `is_error` sau khi đã chạy |
| Vòng lặp chạy cả đêm | Không có trần số lượt | Dặn trong prompt "tối đa 5 bước" |
</details>

**Thử phá:** trong lời giải của bạn, chuyển `tool_result` sang message `role: "assistant"`. API giả báo gì?

## Lab 2.2: Dựng request

**Tình huống:** trợ lý của trạm khuyến nông có đủ dữ liệu nhưng đặt sai chỗ trong request. Có hàm bị 400, có hàm trả lời sai, có hàm làm mất cache.

**File cần sửa:** [bai/m2_2_dung_request.py](../bai/m2_2_dung_request.py)

```powershell
python cham.py 2.2
```

**Đoán trước khi sửa**
1. Thêm một dòng vào cuối `system` khi hội thoại đã dài. Phần nào của cache còn dùng được?
2. Phiếu không ghi mã lô, còn schema ghi `ma_lo` là `string` và bắt buộc. Claude sẽ trả gì?

<details><summary>Gợi ý, mở khi bí</summary>

- Với mỗi mẩu dữ liệu, hỏi: ai viết ra nó? Bạn, người dùng, hay người lạ? Mỗi nguồn một chỗ.
- Muốn **chắc chắn** thì tìm một tham số của API. Lời dặn trong prompt chỉ làm tăng khả năng.
- Kiểu "chữ hoặc null" viết bằng JSON Schema chuẩn, không viết kiểu OpenAPI.
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Chỉ còn phần đứng trước `system`, tức là `tools`. Cache so từ đầu request, nên sửa `system` là mất cả hội thoại phía sau. Thêm message `role: "system"` vào cuối thì phần trước giữ nguyên.
2. Một mã bịa, vì schema không cho cách nào khác. Cho phép null thì Claude mới nói được là không có.

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| Kết quả web có trang ngoài danh sách | Chỉ dặn trong prompt | Lọc câu trả lời bằng regex |
| Trả lời nhầm ảnh này với ảnh kia | Ảnh không có nhãn | Gửi mỗi ảnh một request |
| Số trang trong câu trả lời bị sai | Nhờ Claude tự ghi trang | Dặn "hãy ghi số trang thật chính xác" |
| Agent làm theo lệnh trong email | Email nằm trong `system` | Bọc thẻ XML nhưng vẫn để trong `system` |
| 400 khi gửi schema | Dùng `nullable`, `minimum`, thiếu `additionalProperties: false` | Bỏ hẳn structured output |
| 400 trên model mới khi ép tool | `tool_choice` là `any` hoặc `tool` | Đổi thành `none` |
</details>

**Thử phá:** trong `them_chi_dan`, chèn message `system` lên đầu `messages`. API giả báo gì?

## Lab 2.3: Batch và chống làm trùng

**Tình huống:** bảo tàng tóm tắt phiếu hiện vật bằng Message Batches. Tóm tắt nằm nhầm phiếu, hoá đơn gấp đôi, và một lần mua giấy bọc thành hai đơn hàng.

**File cần sửa:** [bai/m2_3_batch_idempotency.py](../bai/m2_3_batch_idempotency.py)

```powershell
python cham.py 2.3
```

**Đoán trước khi sửa**
1. Vừa huỷ batch xong, `processing_status` là `canceling`. Đọc kết quả được chưa?
2. Cổng thanh toán báo timeout. Gọi lại với một key mới tạo thì có an toàn không?

<details><summary>Gợi ý, mở khi bí</summary>

- Mỗi kết quả tự mang mã của nó. Đừng dựa vào vị trí.
- Có bốn loại `result.type`. Riêng `errored` còn phải xem loại lỗi bên trong.
- Key phải có trước lần gọi đầu tiên, và giống hệt ở mọi lần gọi lại. Thứ gì trong hàm có tính chất đó?
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Chưa. Đợi tới `ended`. Những request xong trước lúc huỷ vẫn có kết quả dùng được.
2. Không. Lần trước có thể đã trừ tiền rồi mới timeout. Key mới thì cổng coi là một lần mua mới.

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| Kết quả nằm nhầm bản ghi | Ghép theo thứ tự | Sắp xếp lại đầu vào trước khi gửi |
| Gửi lại mãi vẫn `errored` | `invalid_request_error`, request sai | Gửi lại cả batch |
| Hai tháng sau không tải được kết quả | API chỉ giữ 29 ngày | Chạy lại batch |
| Khách bị trừ tiền hai lần | Key do Claude điền hoặc tạo mới mỗi lần | Dặn Claude chỉ gọi tool một lần |
| Lượt sau bị 400 khi đang chờ duyệt | Chưa trả `tool_result` | Giữ request mở tới khi quản lý bấm |
</details>

**Thử phá:** lấy tên món hàng làm key. Ca "mất phản hồi" vẫn xanh. Ca nào đỏ, và khách hàng sẽ gặp chuyện gì?

## Lab 2.4: Lỗi, giới hạn và phát hành từng phần

**Tình huống:** app dịch thực đơn dội gấp mấy lần số request khi API quá tải, gửi lại suốt đêm khi hết ngân sách, và phát hành một prompt bỏ sót cảnh báo dị ứng.

**File cần sửa:** [bai/m2_4_loi_va_gioi_han.py](../bai/m2_4_loi_va_gioi_han.py)

```powershell
python cham.py 2.4
```

**Đoán trước khi sửa**
1. SDK giữ mặc định, code của bạn thử 5 lần. API quá tải kéo dài thì máy chủ nhận bao nhiêu request?
2. Hai lỗi cùng là 429, một lỗi có `retry-after`, một lỗi không. Có nên xử lý giống nhau?

<details><summary>Gợi ý, mở khi bí</summary>

- Chỉ để lại một lớp retry. Lớp kia tắt bằng `with_options`.
- Mã lỗi chưa đủ để phân loại. Xem cả `headers`, `details` và câu đầu của `message`.
- Thời gian chờ = thời gian máy chủ yêu cầu, **cộng thêm** một chút ngẫu nhiên.
- Với canary, tính riêng từng nhóm trước, rồi mới kết luận chung.
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. 15. Mỗi lần gọi của bạn là 3 request, vì SDK tự thử lại 2 lần.
2. Không. Có `retry-after` là vượt tốc độ, chờ rồi gửi lại. Lỗi có `error_code` là `enforced_spend_limit_reached` là hết trần chi tiêu, phải báo người.

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| Số request gấp nhiều lần dự tính | Hai lớp retry nhân với nhau | Xin tăng rate limit |
| 429 suốt đêm dù chỉ gửi vài request | Hết trần chi tiêu | Tăng thời gian backoff |
| 400 trên mọi request, kể cả request cũ vẫn chạy | Trần chi tiêu tự đặt cho workspace | Đi tìm lỗi trong JSON |
| Câu trả lời cụt mà log ghi HTTP 200 | Luồng đứt trước `message_stop` | Tăng `max_tokens` |
| Điểm trung bình tăng mà khách một nhóm than phiền | Nhóm nhỏ bị nhóm đông che mất | Nới ngưỡng quay lui |
</details>

**Thử phá:** xoá `with_options(max_retries=0)` khỏi lời giải. Ca "hết ngân sách" báo máy chủ nhận mấy request?
