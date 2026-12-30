# Lab mảng 5: Model Selection and Optimization

Bài lý thuyết: [05](../../theory/05_model_selection_optimization.md). Đề ôn: [de_mang_5](../../theory/de_mang_5.md). Cách dùng bộ chấm: [README](../README.md).

## Lab 5.1: Thinking, effort và ngân sách token

**Tình huống:** hãng bảo trì thang máy đổi model và gặp một loạt lỗi 400. Chỗ không lỗi thì trả lời rỗng, hoặc bị cắt giữa chừng.

**File cần sửa:** [bai/m5_1_thinking_token.py](../bai/m5_1_thinking_token.py)

```powershell
python cham.py 5.1
```

**Đoán trước khi sửa**
1. Request cũ có `budget_tokens` và `temperature`. Chỉ đổi tên model sang Opus 5.6 thì chuyện gì xảy ra?
2. Câu trả lời bị cắt vì `max_tokens`. Khi nào tăng trần, khi nào hạ effort?

<details><summary>Gợi ý, mở khi bí</summary>

- Copy request ra bản mới trước khi sửa. Người gọi có thể còn dùng bản cũ.
- Mỗi model nhận một bộ tham số khác nhau. Lập bảng "model này nhận gì" rồi mới viết code.
- Tìm khối chữ theo `type`, đừng theo vị trí.
- Khi bị cắt, đọc lại đề xem thứ gì **không được** hy sinh.
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Lỗi 400. Model mới dùng `thinking: {"type": "adaptive"}` và `effort`, không nhận `budget_tokens`, `temperature` hay prefill.
2. Việc sau đó cần suy luận sâu thì tăng trần. Việc đơn giản thì hạ effort, vì phần lớn token đã đi vào thinking.

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| 400 ngay sau khi đổi model | Tham số cũ không còn được nhận | Retry với backoff |
| `content[0].text` lỗi hoặc rỗng | Khối đầu tiên là thinking | Tắt thinking |
| Input còn chỗ mà vẫn quá cửa sổ | Quên cộng `max_tokens`, tool và system | Chỉ đếm tin nhắn cuối |
| Câu trả lời cụt, thinking rất dài | Thinking cũng tính vào `max_tokens` | Dặn "trả lời ngắn thôi" |
| Đổi model xong tiền và độ trễ khác hẳn | Effort mặc định của hai model khác nhau | Kết luận model mới kém |
</details>

**Thử phá:** trong lời giải của bạn, bỏ dòng ghi effort. Request vẫn chạy, nhưng ca nào đỏ và vì sao điều đó đáng lo?

## Lab 5.2: Prompt cache

**Tình huống:** công ty khai hải quan đã bật cache cho trợ lý tra thủ tục. Lần nào cũng trả phí ghi, gần như không lần nào được đọc.

**File cần sửa:** [bai/m5_2_prompt_cache.py](../bai/m5_2_prompt_cache.py)

```powershell
python cham.py 5.2
```

Bộ chấm có một cache giả. Nó đếm 4 ký tự là một token và dùng ngưỡng 512 token của Opus 5.6. Model khác có ngưỡng khác, nên hãy tra bảng trước khi dùng thật.

**Đoán trước khi sửa**
1. Đầu system prompt có dòng "Bây giờ là 14:01:22". Nó ảnh hưởng tới bao nhiêu phần của cache?
2. Hội thoại đang dài thì bộ phận pháp chế gửi thêm một quy định. Sửa vào system prompt thì mất gì?

<details><summary>Gợi ý, mở khi bí</summary>

- Xếp prompt theo nhịp thay đổi: ít đổi đứng trước, đổi mỗi request đứng cuối.
- Mỗi nhịp thay đổi cần một breakpoint riêng ở **cuối** phần đó.
- In hai request liên tiếp ra rồi so từng ký tự. Chỗ khác nhau đầu tiên là chỗ cache dừng.
- `cache_control` đặt ở cấp cao nhất của request sẽ tự bám theo khối cuối cùng.
- Khi chẩn đoán, bỏ qua request đầu. Request đầu lúc nào cũng phải ghi.
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Toàn bộ phần system và hội thoại đứng sau nó. Cache so từng ký tự từ đầu, khác một ký tự là dừng ở đó.
2. Mất cache của system và cả hội thoại. Thêm một message `role: "system"` vào cuối thì phần trước còn nguyên, và lời đó vẫn có uy của người vận hành.

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| Lần nào cũng ghi, không đọc | Giờ, tên người hoặc ID nằm ở đầu prompt | Tăng TTL lên 1 giờ |
| Nội dung y hệt mà vẫn không trúng | Thứ tự tool hoặc khoá JSON đổi mỗi lần | Thêm breakpoint |
| `read` và `write` đều bằng 0 | Prefix ngắn hơn ngưỡng, API không báo gì | Nghĩ là lỗi API |
| Cứ 20 phút mới có một request | TTL 5 phút đã hết | Bỏ hẳn cache |
| Phần đọc đứng yên, input tăng dần | Hội thoại chưa có breakpoint | Rút gọn system prompt |
| Lượt có rất nhiều tool thì mất cache | Dò ngược chỉ 20 vị trí | Tăng TTL |
</details>

**Thử phá:** trong lời giải của bạn, thêm một dấu cách vào cuối hướng dẫn ở lượt thứ hai. Đọc `usage` xem còn lại bao nhiêu.

## Lab 5.3: Chi phí, chọn model và phát hành

**Tình huống:** hoá đơn của nền tảng cho thuê nhà tăng gấp đôi. Đội đã bật cache khắp nơi, hạ `max_tokens`, đổi sang tier rẻ nhất, và hoá đơn vẫn tăng.

**File cần sửa:** [bai/m5_3_chi_phi.py](../bai/m5_3_chi_phi.py)

```powershell
python cham.py 5.3
```

Giá trong bài là giá giả. Giá thật thì tra ở trang [Pricing](https://platform.claude.com/docs/en/about-claude/pricing).

**Đoán trước khi sửa**
1. Phần lớn tiền nằm ở output. Bật prompt caching giảm được bao nhiêu?
2. Model A rẻ bằng nửa model B nhưng hay làm sai. Cần thêm con số nào để biết cái nào rẻ hơn?

<details><summary>Gợi ý, mở khi bí</summary>

- Đo trước, chọn đòn bẩy sau. Cộng tiền theo từng tính năng và từng loại token.
- Với mỗi đòn bẩy, hỏi hai câu: nó giảm loại token nào, và nó phạm điều kiện nào của đề?
- p95: sắp xếp độ trễ tăng dần rồi lấy phần tử ở vị trí 95%.
- Khi so hai phiên bản, so từng nhóm trước. Số trung bình là thứ xem sau cùng.
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Gần như không giảm gì. Cache chỉ làm rẻ input. Output thì cần batch, đổi tier, hạ effort hoặc bỏ phần sinh thừa.
2. Tỉ lệ làm xong. Lấy tổng tiền, gồm cả lần hỏng, chia cho số việc đạt.

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| Bật cache mà tiền không giảm | Tiền nằm ở output, hoặc prompt chỉ dùng một lần | Cache thêm nhiều chỗ |
| Việc chạy đêm, không ai chờ | Trả giá đầy đủ cho thứ có thể batch | Đổi model khi đề cấm đổi cách viết |
| Hạ `max_tokens`, câu trả lời cụt | Trần chỉ cắt ngang, không làm Claude viết gọn | Hạ thêm nữa |
| Trung bình nhanh mà khách vẫn kêu chậm | Phần đuôi p95 rất chậm | Báo cáo độ trễ trung bình |
| Bản mới tốt hơn, một nhóm khách phàn nàn | Trung bình giấu mất nhóm nhỏ | Phát hành 100% vì điểm chung tăng |
| Một sáng gọi API bị 404 | Model đã ngừng, không ai theo dõi lịch | Retry |
</details>

**Thử phá:** trong lời giải của bạn, đổi `so_mau_toi_thieu` mặc định thành 5. Ca nào đỏ, và nó đang bảo vệ bạn khỏi điều gì?
