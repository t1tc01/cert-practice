# Lab mảng 4: Eval, Testing, and Debugging

Bài lý thuyết: [04](../../theory/04_eval_testing_debugging.md). Đề ôn: [de_mang_4](../../theory/de_mang_4.md). Cách dùng bộ chấm: [README](../README.md).

## Lab 4.1: Đo đúng điều bạn sợ

**Tình huống:** một chợ đồ cũ tìm tin bán hàng giả. Báo cáo tuần nào cũng đẹp, mà khách vẫn mua phải hàng giả và người bán thật vẫn bị gỡ oan.

**File cần sửa:** [bai/m4_1_do_dung.py](../bai/m4_1_do_dung.py)

```powershell
python cham.py 4.1
```

**Đoán trước khi sửa**
1. Hai prompt cùng accuracy 98%. Đội soát chỉ xem nổi 50 tin mỗi ngày. Accuracy có giúp chọn được bản tốt hơn không?
2. Điểm chung tăng từ 60% lên 70%. Có trường hợp nào vẫn phải chặn merge không?

<details><summary>Gợi ý, mở khi bí</summary>

- Với mỗi số đo, viết ra câu "trong các ..., bao nhiêu phần ...". Chỗ "trong các ..." chính là mẫu số.
- Nhóm không có ca nào thì chưa có bằng chứng. Chưa có bằng chứng khác với đạt.
- Khi chia bộ, chia theo tin gốc trước rồi mới lấy các ca của từng tin.
- Khi so hai bản ở CI, tách riêng bộ hồi quy và so danh sách `id` trước khi so điểm.
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Không. Accuracy gộp cả những tin thật rất dễ đoán. Trong 50 tin đội xem được, bản nào chứa nhiều tin giả hơn thì bản đó thắng.
2. Có. Bài khó tăng nhiều có thể che việc cũ đang hỏng. Bộ hồi quy tụt là đủ để chặn.

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| Accuracy 99% mà gần như không bắt được ca nào | Ca cần tìm quá hiếm | Thêm dữ liệu cho con số 99% đáng tin hơn |
| Điểm khớp chung cao, người dùng vẫn kêu bị gỡ oan | Mẫu số là mọi bài, không phải bài bị gỡ | Đo số bài xấu bị lọt |
| 100% trên bộ test, ngoài đời báo nhầm liên tục | Bộ test chỉ có một phía | Nâng ngưỡng lên 99,9% |
| Điểm từ 71% lên 96% sau mười vòng sửa | Prompt đã được nắn theo bộ test | Chạy lại ba lần rồi lấy trung bình |
| pass@3 đạt 99%, khách vẫn gặp lỗi | pass@k tính cả câu sai hai lần | Báo cáo pass@5 |
| Tổng tăng, hôm sau tính năng cũ hỏng | Trộn bộ khó với bộ hồi quy | Thêm bài vào bộ chung |
</details>

**Thử phá:** trong `cong_ci` của bạn, bỏ đoạn so danh sách `id`. Xoá hai ca đang trượt khỏi bộ hồi quy thì điểm thành bao nhiêu?

## Lab 4.2: Chọn và kiểm chứng grader

**Tình huống:** bộ chấm của hãng xe khách báo 98%, nhưng khách ra bến không có chỗ. Đổi model thì điểm tụt một nửa dù câu nào đọc cũng đúng.

**File cần sửa:** [bai/m4_2_grader.py](../bai/m4_2_grader.py)

```powershell
python cham.py 4.2
```

**Đoán trước khi sửa**
1. Judge chỉ được đọc câu trả lời, không được đọc chính sách. Nó chấm được điều gì và không chấm được điều gì?
2. Judge và người đồng ý với nhau 80%. Con số này có thể đến từ một judge không bắt được lỗi nào không?

<details><summary>Gợi ý, mở khi bí</summary>

- Đếm được, so được thì dùng code. Chỉ hỏi judge phần còn lại.
- `soat_judge`: thứ người chấm nhìn thấy có đổi khi judge đổi ý không?
- `cham_doi_ve` nhận bốn tham số. Hai trong số đó là lời kể và đường đi, không phải kết quả.
- Môi trường là dict lồng dict. `dict(ban_goc)` vẫn dùng chung các dict bên trong.
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Nó chấm được giọng văn. Nó không biết mức phí trong câu có đúng không, nên con số bịa nghe hợp lý vẫn được cho qua.
2. Có. Khi 8 trên 10 bài đều tốt, judge nói "đạt" cho mọi bài cũng đồng ý 80%. Vì vậy phải xem riêng những bài người chấm trượt.

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| Đổi model, điểm toán tụt mạnh, model viết "0,75" còn đáp án là "75%" | Grader so chuỗi | Dặn model viết đúng định dạng của đáp án |
| Bài sai sự thật luôn bị điểm đồng cảm thấp | Một lần gọi chấm nhiều tiêu chí | Nhân hệ số để bù |
| Judge cho qua câu bịa | Judge không có nguồn | Dùng hai judge rồi bỏ phiếu |
| Agent làm đúng nhưng đi đường khác thì bị trượt | Chấm chuỗi lệnh gọi | Thêm dần các chuỗi được chấp nhận |
| Agent nói "đã đặt" mà không có gì trong hệ thống | Chấm lời nói | Bắt agent xác nhận rõ ràng hơn |
| Từ trial thứ 12 đều trượt, có trial đạt nhanh bất thường | Các trial dùng chung môi trường | Tăng dung lượng đĩa |
| 0% sau 60 lần chạy với mọi model | Đề hoặc grader hỏng | Xoá bài đó, hoặc chờ model mạnh hơn |
</details>

**Thử phá:** cho `so_khop` hiểu dấu chấm là phần lẻ như kiểu Mỹ. Cặp số nào trong bộ kiểm tra sẽ trượt đầu tiên?

## Lab 4.3: Đọc trace, tìm lớp hỏng

**Tình huống:** tám hồ sơ lỗi của tổng đài chung cư. Ca trực trước điền sẵn kết luận theo cảm tính, và hồ sơ nào cũng sai.

**File cần sửa:** [bai/m4_3_doc_trace.py](../bai/m4_3_doc_trace.py)

```powershell
python cham.py 4.3
```

**Đoán trước khi sửa**
1. HTTP 200 có nghĩa là câu trả lời dùng được chưa?
2. Hai request cùng trả 429. Có khi nào một cái nên thử lại, còn cái kia thì không?

<details><summary>Gợi ý, mở khi bí</summary>

- Đi theo ba câu hỏi: model đã nhận gì, nó trả gì, code sau đó làm gì? Dừng ở câu đầu tiên có điều lạ.
- Nếu model trả lời hợp lý dựa trên thứ nó nhận được, lỗi nằm trước nó.
- `phan_loai`: đọc `stop_reason` trước, rồi `stop_details`. Với lỗi HTTP thì đọc cả `error_code`.
- Danh sách `stop_reason` có thể dài thêm. Luôn có nhánh mặc định.
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Chưa. `max_tokens`, `refusal`, `model_context_window_exceeded` và `schema_enforcement_failed` đều là HTTP 200.
2. Có. Hết hạn mức phút này thì chờ rồi thử lại. Hết trần chi tiêu tháng (`enforced_spend_limit_reached`) thì thử lại vô ích, phải báo người.

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| JSON cụt, phần nhìn thấy rất ngắn, `max_tokens` | Thinking cũng tính vào trần | Thêm ví dụ JSON vào prompt |
| `refusal` lặp lại sau mỗi lần thử | Bộ phân loại an toàn từ chối, gửi lại y nguyên thường vẫn vậy | Retry với backoff |
| Bot nói "không có đơn nào" trong lúc API kho đang lỗi | Tool đổi timeout thành `[]` | Dặn model nói mơ hồ hơn |
| Cùng câu hỏi, mỗi lần một đáp án | Nhiều tài liệu bằng điểm | Hỏi ba lần rồi bỏ phiếu |
| Nhãn của model đúng, database lưu sai | Danh sách nhãn cũ ở bước sau | Giải thích nhãn kỹ hơn trong prompt |
| 400 "You have reached your specified workspace API usage limits" | Chạm trần do tổ chức tự đặt | Tìm lỗi trong payload, hoặc đổi API key |
| `end_turn` với `content` rỗng sau kết quả tool | App chèn chữ sau `tool_result` | Gửi lại câu trả lời rỗng |
| Agent chỉ liệt kê gợi ý, không sửa file | Prompt xin "đề xuất" | Đổi quyền hoặc đổi model |
</details>

**Thử phá:** gửi vào `phan_loai` của bạn một `stop_reason` chưa từng có. Nó đưa cho người, hay lặng lẽ coi là xong?

## Lab 4.4: Tìm gốc trong pipeline

**Tình huống:** hãng thuê xe máy nhận sáu lời than và định viết lại prompt. Model ở đây là hàm giả, chỉ trả lời theo đúng thứ nó nhận được, nên lỗi phải nằm ở chỗ khác.

**File cần sửa:** [bai/m4_4_tim_goc.py](../bai/m4_4_tim_goc.py)

```powershell
python cham.py 4.4
```

**Đoán trước khi sửa**
1. Đổi sang model mạnh hơn thì chữa được lời than nào trong sáu lời?
2. Bản phát hành có ba thay đổi và gây lỗi. Hoàn cả ba thì hết lỗi. Bạn đã biết thủ phạm chưa?

<details><summary>Gợi ý, mở khi bí</summary>

- Với mỗi lời than, in ra thứ đi vào và thứ đi ra ở từng hàm. Hàm đầu tiên có đầu ra sai là chỗ cần sửa.
- Tìm các chỗ code "đoán hộ": lỗi thành danh sách rỗng, nhãn lạ thành `khac`, giờ thiếu múi giờ thành UTC.
- Khoá sắp xếp có thể là một tuple: `(điểm, mã)`.
- `tim_thu_pham`: nhớ bật lại thay đổi trước rồi mới hoàn thay đổi tiếp theo.
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Không lời nào. Cả sáu lỗi nằm trước hoặc sau model.
2. Chưa. Bạn mới hết cháy, chưa biết nguyên nhân. Hoàn từng thay đổi một, giữ nguyên các thay đổi còn lại, rồi so tỷ lệ lỗi.

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| Trả lời theo quy định của nơi khác | Không lọc theo điều app đã biết | Lấy nhiều tài liệu hơn |
| Nhận xét của người này nằm ở hồ sơ người kia | Ghép batch theo thứ tự dòng | Ghép theo tên người trong câu trả lời |
| Lịch lệch bảy tiếng | Giờ không kèm múi giờ | Bảo model tự trừ 7 |
| Lỗi tăng sau khi đổi prompt và thư viện cùng lúc | Đổi hai thứ một lần | Sửa prompt ngay, vì JSON do model viết |
| Phiếu với nhãn mới rơi vào `khac` | Nhãn lạ bị đổi âm thầm | Thêm ví dụ cho nhãn mới |
</details>

**Thử phá:** trong `tim_thu_pham`, hoàn dồn dần (hoàn cái một, rồi hoàn thêm cái hai). Nếu hai thay đổi phải bật cùng lúc mới gây lỗi, cách này đổ tội cho ai?
