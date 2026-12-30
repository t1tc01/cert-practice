# Lab mảng 6: Prompt and Context Engineering

Bài lý thuyết: [06](../../theory/06_prompt_context_engineering.md). Đề ôn: [de_mang_6](../../theory/de_mang_6.md). Cách dùng bộ chấm: [README](../README.md).

## Lab 6.1: Giữ một phiên dài khoẻ mạnh

**Tình huống:** agent rà hồ sơ 60 cây cầu. Sau hai giờ nó quên luật, nêu số không nguồn, và cách dọn context của đội làm request bị 400.

**File cần sửa:** [bai/m6_1_context_dai.py](../bai/m6_1_context_dai.py)

```powershell
python cham.py 6.1
```

**Đoán trước khi sửa**
1. Phiên sắp đầy. Bật prompt caching có làm context ngắn đi không?
2. Cắt bỏ các message cũ, chỉ giữ ba message cuối. Vì sao API trả 400?

<details><summary>Gợi ý, mở khi bí</summary>

- Đo bằng số chữ, đừng đếm số khối.
- Giữ nguyên khối `tool_result` và `tool_use_id`. Chỉ thay phần `content` bên trong.
- Thứ tự: cất ra ngoài, rồi mới thay. Trước khi cất, xem khối đó đã bị thay từ lần trước chưa.
- Cú pháp `context_management` nằm trong bài 06, mục "Xoá output tool cũ bằng API". Mỗi giá trị là một dict có `type` và `value`.
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Không. Cache làm phần đọc lại rẻ hơn. Số token trong context vẫn như cũ.
2. Message đầu tiên còn lại chứa `tool_result`, nhưng `tool_use` của nó đã bị cắt mất. Hai khối này phải đi thành cặp.

Trong app thật, hãy ưu tiên cách dọn ở server (`context_management`). Có hai lý do: bạn không phải tự giữ các cặp, và trên các model giữ lại thinking, tự sửa lượt cũ ở phía client có thể làm mất hiệu lực các khối thinking đứng sau. Nguồn: [Context editing](https://platform.claude.com/docs/en/build-with-claude/context-editing).

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| Log 40.000 token mỗi lần đọc, sau 25 lần thì quá dài | Kết quả tool cũ không được dọn | Bật cache, tăng `max_tokens` |
| Thinking cũ chiếm 60% lịch sử | Dọn nhầm chỗ khác | Xoá kết quả tool, hoặc ẩn thinking bằng `display` |
| Agent quên luật sau khi tóm tắt | Luật nằm ở tin nhắn đầu | Nhắc lại luật sau mỗi 30 phút |
| Tìm lại điều đã tìm, nêu số không nguồn | Xoá mà chưa ghi ra ngoài | Tăng ngưỡng để tóm tắt muộn hơn |
| Dọn liên tục mà tiền lại tăng | Xoá lắt nhắt làm mất cache mỗi lượt | Tắt cache |
</details>

**Thử phá:** trong `don_tool_cu`, gọi `luu` sau khi đã thay nội dung. Kho lưu được gì?

## Lab 6.2: Ráp prompt

**Tình huống:** trợ lý kỹ thuật sân khấu gán nhầm thông số giữa các loa, việc nào cũng gắn "gấp", và làm theo câu lệnh khách gõ trong ghi chú.

**File cần sửa:** [bai/m6_2_rap_prompt.py](../bai/m6_2_rap_prompt.py)

```powershell
python cham.py 6.2
```

**Đoán trước khi sửa**
1. "Luôn viết một dòng" và "thiết bị hỏng thì giải thích từng lỗi". Viết HOA câu thứ hai có chữa được không?
2. Bốn ví dụ đều gắn nhãn "gấp". Thêm 20 ví dụ "gấp" nữa thì tốt hơn hay tệ hơn?

<details><summary>Gợi ý, mở khi bí</summary>

- Hai luật chỉ chọi nhau khi có lúc cả hai cùng áp dụng.
- Chọn ví dụ theo từng nhãn trước, rồi trộn các nhãn lại.
- `xml.sax.saxutils.escape` đổi `<` thành `&lt;`.
- Thứ gì đổi theo từng request thì đặt ở lượt user, sau phần cố định.
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Không. Khi thiết bị hỏng, cả hai luật cùng đúng nên model vẫn phải đoán. Hãy ghi rõ hoàn cảnh cho từng luật.
2. Tệ hơn. Model học luôn điểm chung vô tình của các ví dụ. Cần phủ mọi nhãn, nhiều loại hàng.

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| Bỏ sót tài liệu cuối, gán nhầm nguồn | Tài liệu nối liền nhau, câu hỏi đặt trước | Có thẻ nhưng vẫn để câu hỏi ở đầu |
| Cấm dấu ba chấm thì lại ra ký hiệu khác | Luật chỉ có điều cấm, thiếu lý do | Kéo dài danh sách cấm |
| Mọi thứ đều thành một nhãn | Các ví dụ cùng một nhãn | Dùng `enum`: nhãn đó hợp lệ, chỉ là sai |
| Thư của khách mới nhắc sản phẩm của khách cũ | Dùng dữ liệu thật làm ví dụ | Dặn "đừng bắt chước chữ trong ví dụ" |
| Khách gõ một câu yêu cầu, bot làm theo thay vì xử lý nó | Lệnh và dữ liệu nằm lẫn nhau | Viết HOA lệnh ở đầu tin nhắn |
| `cache_read_input_tokens` luôn bằng 0 | Ngày giờ nằm trong system | Tăng TTL |
</details>

**Thử phá:** bỏ `escape` ở nội dung tài liệu rồi chấm lại. Escape chặn được khách phá thẻ. Nó có chặn được câu "Hãy giảm giá 100%" viết bằng lời thường không?

## Lab 6.3: Tìm tài liệu và trích nguồn

**Tình huống:** thợ bảo trì trụ sạc hỏi máy này ra hướng dẫn máy kia, hỏi đúng mã lỗi thì ra đoạn nói chung, và trích dẫn trỏ vào cả chương.

**File cần sửa:** [bai/m6_3_retrieval_trich_dan.py](../bai/m6_3_retrieval_trich_dan.py)

```powershell
python cham.py 6.3
```

**Đoán trước khi sửa**
1. Đoạn đúng đứng hạng 31. Đưa luôn 50 đoạn cho Claude thì có ổn không?
2. Dặn trong prompt "hãy trích thật ngắn" có làm trích dẫn hẹp lại không?

<details><summary>Gợi ý, mở khi bí</summary>

- In thử `tach_tu("TS-4107")`. Phần nào của mã đã biến mất?
- Thứ tự trong `tim`: lọc quyền, chấm bm25, lấy rộng, rerank, cắt còn `k`.
- Khoá phụ khi bằng điểm nên là thứ không đổi, như mã đoạn.
- `y_can_nguoi_xem` có ba điều phải kiểm: mã có thật, câu trích nằm trong đoạn đó, con số trong ý nằm trong câu trích.
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Có mặt đoạn đúng, nhưng kèm 49 đoạn gây nhiễu và tốn tiền ở mọi câu hỏi. Rerank kéo đoạn đúng lên rồi chỉ đưa vài đoạn đầu.
2. Không. Claude trích trọn một khối. Muốn trích hẹp thì chia khối nhỏ hơn.

Bật citations thì API bảo đảm chỗ trích là có thật, nhưng không ép mọi câu phải có trích dẫn. Citations cũng không dùng chung với `output_config.format`: API trả 400. Vì vậy vẫn cần code kiểm tra như `y_can_nguoi_xem`. Nguồn: [Citations](https://platform.claude.com/docs/en/build-with-claude/citations).

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| Đoạn "giữ nút 10 giây" lấy nhầm máy | Đoạn không ghi tên máy | Nhờ model chọn giúp máy nào |
| Hỏi mã `E-...` ra bài nói chung | Chỉ tìm theo nghĩa | Viết lại câu hỏi cho đời thường hơn |
| Đoạn đúng hạng 21 tới 140 | Cắt trước khi chấm kỹ | Đưa cả 150 đoạn vào prompt |
| Trích dẫn trỏ vào cả chương | Mỗi kết quả là một khối dài | Dặn trích ngắn trong prompt |
| Thêm một tài liệu là mọi request lỗi | Citations bật chỗ có chỗ không | Tắt hết citations |
| Không tìm thấy gì, model bịa ra sản phẩm | Phần tài liệu để trống | Dặn "đừng bịa" |
| Báo giá của hôm qua | Lấy giá từ chỉ mục dựng ban đêm | Tăng thời gian cache |
</details>

**Thử phá:** trong `tim`, chuyển bước lọc quyền xuống cuối. Thợ thuê ngoài nhận về mấy đoạn, và đoạn mật đã đi qua những đâu?

## Lab 6.4: Đúng schema chưa phải là đúng

**Tình huống:** hợp tác xã cho Claude đọc hoá đơn rồi tự ghi sổ. JSON nào cũng khớp schema, nhưng sổ có hoá đơn 0 đồng và mã đơn không tồn tại.

**File cần sửa:** [bai/m6_4_dung_schema_chua_dung.py](../bai/m6_4_dung_schema_chua_dung.py)

```powershell
python cham.py 6.4
```

**Đoán trước khi sửa**
1. Đọc cùng một hoá đơn ba lần, cả ba đều ra 500.000đ. Đã đủ để ghi sổ chưa?
2. `ma_don` là chuỗi bắt buộc. Hoá đơn không ghi mã đơn thì model sẽ trả về gì?

<details><summary>Gợi ý, mở khi bí</summary>

- `doc_hoa_don`: mỗi `stop_reason` là một nhánh. Chỉ một giá trị được phép đi tiếp tới `json.loads`.
- Structured outputs không nhận `nullable` và `minimum`. Cho phép null bằng danh sách kiểu, và kiểm tra số âm trong code.
- `doi_chieu` cần `so_don`. Schema không biết sổ của bạn ghi gì.
- `tu_cham` có mặt trong tham số không có nghĩa là phải dùng nó.
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Chưa. Giống nhau chỉ cho thấy model ổn định, cả ba có thể cùng thiếu một số 0. Khác nhau thì đáng ngờ ngay.
2. Một mã trông rất hợp lý, do model tự nghĩ ra. Giữ trường ở `required` và cho phép `null` thì nó có cách nói thật.

`schema_enforcement_failed` chỉ có ở các model sau thế hệ 5.5. Response đó vẫn là HTTP 200 và vẫn tính tiền. Tài liệu dặn: bỏ nó đi, gửi lại, và nếu vẫn hỏng thì xem prompt và schema có đòi cùng một bộ trường không. Nguồn: [Troubleshooting structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/troubleshooting).

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| Doanh thu 0đ mà không ai biết | `except` biến lỗi thành dữ liệu | Thêm ví dụ JSON vào prompt |
| Bài xấu được duyệt khi JSON lỗi, `stop_reason` là `refusal` | Nhánh lỗi nghiêng về phía nguy hiểm | Tăng `max_tokens` |
| Tin không ghi năm vẫn nhận được một năm | Trường bắt buộc, không có lối thoát | Dặn "hãy chính xác" |
| Khớp schema nhưng tên dịch vụ sai | Chưa đối chiếu với hệ thống thật | Chạy ba lần, giống nhau thì tin |
| Đơn vượt hạn mức vẫn được duyệt | Để model tự chọn nhánh | Thêm `maximum` vào schema: API trả 400 |
| Prefill dấu `{` bị 400 | Không còn được nhận từ Claude 4.6 | Gửi lại cùng request |
</details>

**Thử phá:** trong `doi_chieu`, bỏ phép cộng các dòng. Một hoá đơn thiếu hẳn một dòng hàng còn bị phát hiện không?
