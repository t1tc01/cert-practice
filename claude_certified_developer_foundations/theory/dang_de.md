# Dạng đề và mẹo chọn đáp án

> Nhận ra đề đang hỏi loại gì, tự đoán hình dạng đáp án trước khi đọc các lựa chọn, rồi dùng mẹo để loại phần còn lại.

Các con số trong bài đếm trên một bộ đề luyện Agents and Workflows gồm 175 câu khác nhau, 715 lựa chọn. Chọn bừa một lựa chọn thì đúng khoảng **27%**, đó là mốc để so.

**Giới hạn:** số liệu đếm bằng từ khoá nên là ước lượng, lấy từ một bộ đề và một mảng. Đề thật có thể khác. Các ví dụ dưới đây là tự soạn, không phải câu trong đề.

## 1. Quy trình năm bước

1. **Đọc câu hỏi cuối trước.** "Most reliably", "most directly" và "best fits" hỏi ba thứ khác nhau (mục 2).
2. **Tìm câu "Traces show..."** và nói lại nguyên nhân bằng một câu ngắn: "subagent không có thông tin X", "không có gì chặn lệnh Y".
3. **Gạch chân ràng buộc cứng:** "must", "every", "never", "unattended", "while still...", "without changing...".
4. **Tự đoán đáp án trước khi đọc lựa chọn.** Ví dụ: "phải là một hook chặn trước". Bước này chống bị câu chữ hay dẫn đi.
5. **Loại, rồi so hai lựa chọn còn lại** ở đúng chỗ chúng khác nhau (mục 4).

## 2. Năm dạng đề

| Dạng | Dấu hiệu | Đề thực sự hỏi | Số câu |
|---|---|---|---|
| A. Cưỡng chế | "most reliably", "ensures", "prevents" | Cái gì đúng **kể cả khi model làm sai**? | 34 |
| B. Tìm gốc lỗi | "most directly fixes" | Sửa ở **đúng chỗ sinh lỗi**, không phải chỗ thấy lỗi | 34 |
| C. Chọn thiết kế | "fits best", "which pattern/approach" | Thiết kế **đơn giản nhất** thoả mọi ràng buộc | 38 |
| D. Chọn hai | "Select two" | Hai lỗi khác nhau, **mỗi đáp án chữa một lỗi** | 18 |
| E. Hiểu cơ chế | "Which explanation is correct", "what happens" | Bạn có biết quy tắc thật không | phần còn lại |

Các dạng có thể chồng nhau, nên cột cuối không cộng thành 175.

### Dạng A: "most reliably"
Hỏi: *"Nếu model làm sai ở đúng lượt này, thứ gì chặn nó lại?"* Lựa chọn nào không trả lời được thì loại.

Đáp án đúng thường thuộc một trong bốn nhóm:

- **Gỡ khả năng:** bớt tool bằng `tools` hoặc `disallowed_tools`.
- **Chặn trước:** hook `PreToolUse`, hoặc kiểm tra ngay trong hàm xử lý tool.
- **Giới hạn cứng:** `maxTurns`, trần chi phí, bộ đếm.
- **Chuyển bước đó sang code:** workflow cố định, lịch chạy nền.

> *Agent hỗ trợ đôi khi tặng voucher quá 200.000đ dù prompt đã cấm.* Đáp án là kiểm tra số tiền trước khi tool chạy. Viết lại prompt, gửi cảnh báo hay đổi sang model mạnh hơn đều vẫn để voucher đi ra.

### Dạng B: "most directly fixes"
Lần ngược từ triệu chứng về nơi thông tin bị mất hoặc sai lần đầu.

| Trace cho thấy | Gốc | Đừng chọn |
|---|---|---|
| Kết luận "không có dữ liệu" khi tool lỗi | Lỗi bị trả thành kết quả rỗng | Dặn model nghi ngờ kết quả rỗng |
| Subagent tìm lại từ đầu | Prompt giao việc thiếu thông tin | Tăng số lượt cho nó |
| Dừng khi còn đang gọi tool | Vòng lặp xét sai `stop_reason` | Dặn model đừng viết chữ trước khi gọi tool |
| Hỏi lại điều khách vừa nói | Mỗi tin nhắn một session mới | Dặn model đọc lại tin cũ |

Mẹo kiểm tra: lựa chọn đúng làm triệu chứng **không thể xuất hiện**. Lựa chọn sai làm nó ít hơn, muộn hơn, hoặc dễ phát hiện hơn.

### Dạng C: "fits best"
Hỏi theo thứ tự và dừng ở câu đầu tiên khớp:

1. Một lần gọi đã đạt yêu cầu chưa? → Giữ nguyên, chỉ thêm khi eval cho thấy thiếu.
2. Các bước có biết trước không? → Workflow, code giữ thứ tự.
3. Bước sau tuỳ kết quả bước trước? → Agent có giới hạn.
4. Có cả hai? → Lai: workflow bên ngoài, agent ở đúng bước không đoán được.

Rồi đối chiếu ràng buộc về nơi chạy:

| Đề nói | Hướng |
|---|---|
| Không có đội hạ tầng, chạy lâu, xem kết quả sau | Managed Agents |
| **Lệnh và file** phải ở máy mình, vòng lặp để Anthropic giữ cũng được | Managed Agents + self-hosted sandbox |
| **Cả vòng lặp và transcript** phải ở máy mình | Agent SDK tự host |
| Một lần gọi, không cần tool | Messages API trực tiếp |
| Nhiều trạng thái, dừng chờ người vài ngày, soi từng nhánh | Đồ thị trạng thái có checkpoint bền |

### Dạng D: "Select two"
Đếm số lỗi trong đề **trước khi** đọc lựa chọn. Thường có đúng hai, và mỗi đáp án chữa một lỗi.

> *Phiên mới mất một giờ đọc lại code, **và** tính năng đánh dấu xong thì chạy hỏng.* Lỗi một cần nhật ký tiến độ. Lỗi hai cần kiểm tra end-to-end trước khi đánh dấu. Hai lựa chọn cùng nói về nhật ký thì chắc chắn có một cái sai.

Chọn xong, thử bỏ từng cái: nếu bỏ đi mà vẫn đủ chữa cả hai lỗi, bạn đang chọn trùng.

### Dạng E: hiểu cơ chế
Mẹo ít tác dụng ở đây, cần thuộc quy tắc. Ôn [bài 1b](01b_agent_sdk.md): thứ tự xét quyền, thứ tự ưu tiên giữa các hook, `allowed_tools` không cấm gì, subagent không thấy hội thoại.

### Đề có SCENARIO dài
Có 36 câu mở đầu bằng một đoạn bối cảnh, dùng lại cho nhiều câu. Đọc phần QUESTION trước, rồi quay lại bối cảnh **chỉ để tìm ràng buộc**. Thường có một chi tiết quyết định giữa hai lựa chọn cuối, ví dụ "mạng yếu" nghĩa là tool phải chạy ở backend, không phải trên thiết bị.

## 3. Mẹo loại, kèm số liệu

| Lựa chọn nói rằng... | Đúng / xuất hiện | Vì sao thường sai |
|---|---|---|
| Nhắc model bằng system prompt, `CLAUDE.md` hoặc mô tả tool | **1 / 82** | Chỉ là đề nghị |
| Tăng giới hạn, đổi sang model hoặc context lớn hơn | **0 / 45** | Lỗi vẫn còn, chỉ đến muộn hơn |
| Retry, backoff, gửi lại | 2 / 18 | Lỗi thiết kế thì thử lại vẫn lỗi |
| `PostToolUse`, cảnh báo, ghi log để xem sau | 2 / 17 | Sự việc đã xảy ra |
| Có "always", "never", "guarantee", "every possible" | 1 / 13 | Hứa quá mức |
| Lưu hoặc nạp lại **toàn bộ** transcript | 1 / 12 | Tốn context, vẫn không biết cái gì quan trọng |
| Nhờ model tự đọc lại, tự kiểm tra | 0 / 10 | Người làm sai tự chấm bài mình |
| Dùng cache để sửa lỗi hành vi | 0 / 6 | Cache giảm tiền và độ trễ, không đổi nội dung |

Dòng đầu không tính các lựa chọn sửa `prompt` hoặc `description` của chính subagent, xem mục 5. Đáp án đúng duy nhất ở dòng này cũng không nhắc model: nó **tắt** việc tự nạp `CLAUDE.md`.

Nhóm nên nghiêng về:

| Lựa chọn nói rằng... | Đúng / xuất hiện |
|---|---|
| Khai báo rõ danh sách tool của subagent hoặc của phiên | 6 / 7 |
| Hook `PreToolUse` | 10 / 16 |
| Giao việc **đơn giản** cho model rẻ hơn | Cả bốn đáp án đúng có nhắc tới hạng model đều thuộc loại này |

`PreToolUse` vẫn sai sáu lần, thường vì cấu hình: matcher là đường dẫn, trả `ask` khi cần ép giá trị, trông vào thứ tự đăng ký, hoặc ghi log trước khi biết việc có thành công.

### Các mẹo này đủ để đậu không?
**Không.** Áp dụng toàn bộ bảng loại lên các câu chọn một, trung bình còn khoảng ba lựa chọn, và đoán bừa trong số đó đúng chừng 36% thay vì 25%. Chúng cũng loại nhầm đáp án đúng ở 7 trên 157 câu. Mẹo dùng để thu hẹp, kiến thức mới là thứ chọn ra đáp án.

## 4. Mẹo mạnh nhất: cặp sinh đôi

Khi hai lựa chọn có câu chữ gần giống nhau, đáp án đúng nằm trong cặp đó ở **27 trên 28 câu** có cặp như vậy (trong 157 câu chọn một). Người ra đề viết đáp án đúng, rồi đổi một chi tiết để làm bẫy.

Cách làm: bỏ qua phần giống nhau, tìm **đúng chỗ khác**, rồi hỏi chỗ khác đó ứng với ràng buộc nào trong đề.

| Trục khác nhau | Chọn bên nào |
|---|---|
| Hook ghi lại / hook chặn lại | Chặn, nếu đề nói "ngăn" |
| `PreToolUse` / `PostToolUse` | Trước để ngăn, sau để ghi việc **đã thành công** |
| `description` / `prompt` của subagent | `description`: khi nào giao. `prompt`: làm thế nào |
| `resume` theo ID / `continue_conversation` | `resume`, nếu có nhiều người dùng |
| Trả tóm tắt / trả toàn văn | Tóm tắt, nếu lỗi là context đầy |
| Giá trị do model điền / do code lấy từ đăng nhập | Do code |
| Kho riêng từng khách / một kho chung | Riêng |
| Giới hạn cho subagent / cho cả phiên | Nơi đang lặp |
| Trả `is_error` kèm lý do / kèm mã lỗi ngắn | Kèm lý do model đọc hiểu được |
| Tên tool đầy đủ / tên server / đường dẫn trong matcher | Tên đầy đủ `mcp__server__tool` |

## 5. Ngoại lệ: khi mẹo quay lại cắn bạn

**Sửa prompt là đáp án đúng** khi lỗi là *thiếu thông tin*, không phải *không tuân thủ*:

| Tình huống | Vì sao prompt đúng |
|---|---|
| Subagent không biết tiêu chí, tên file, lỗi cụ thể | Nó không thấy hội thoại, phải viết vào prompt giao việc |
| Agent chính không chịu giao việc, hoặc giao nhầm | `description` mơ hồ, mà đó là thứ nó dựa vào để chọn |
| Mở mười subagent cho câu hỏi đơn giản | Chưa ai nói mức công sức cho từng loại câu |
| Prompt đang bảo "cứ tìm tới khi chắc chắn" | Chính chỉ dẫn gây lỗi. Sửa nó, và thêm giới hạn cứng |

Phân biệt bằng một câu hỏi: *model **đã được dặn** mà vẫn làm sai, hay **chưa từng được cho biết**?* Đã dặn → cưỡng chế bằng code. Chưa biết → bổ sung thông tin.

**`PostToolUse` đúng** khi đề cần ghi lại việc đã làm xong: "every edit must be recorded", "log each email that was sent".

**Thêm agent đúng** khi việc độc lập, đọc nhiều trả ít, hoặc cần người kiểm tra không dính vào bản nháp. Nếu đề nói các phần phụ thuộc nhau, việc nhỏ, hoặc chi phí vừa tăng sau khi tách, thì đáp án là **gộp lại**.

**Giới hạn số lượt đúng** khi đề nói "chạy hàng giờ" và *chưa có* giới hạn. **Tăng** giới hạn thì gần như luôn sai.

## 6. Mẹo không có tác dụng

| Mẹo truyền miệng | Thực tế trên 157 câu chọn một |
|---|---|
| Chọn câu dài nhất | Đúng 17%, tệ hơn đoán bừa |
| Chọn câu ngắn nhất | Đúng 22% |
| Thiên về một chữ cái | A 41, B 38, C 43, D 35: gần như đều |
| Thấy từ kỹ thuật lạ thì chọn | Nhiều bẫy dùng tính năng **có thật** nhưng làm việc khác, như `memory`, `background`, `strict`, `timeout` |

Với bẫy cuối, hãy tự hỏi: "tính năng này đổi **hành vi nào**?" `strict` ép hình dạng input, không kiểm tra giá trị đúng sai. `background` đổi lúc chờ, không đổi kết quả.

## 7. Khi còn phân vân

1. Chọn lựa chọn mà **code** quyết định, thay vì model quyết định.
2. Vẫn ngang nhau thì chọn cái tác động **sớm hơn** trong chuỗi sự kiện.
3. Vẫn ngang nhau thì chọn cái **ít thành phần hơn**, miễn là đủ mọi ràng buộc.
4. Lựa chọn tự nói ra điểm yếu của nó ("mà không kiểm tra...", "chấp nhận bỏ qua...") thì loại.
5. Đừng bỏ trống: đánh dấu một đáp án rồi quay lại sau.

## 8. Ghi lỗi sau mỗi lần làm đề

Chép đáp án đúng không giúp nhiều. Hãy ghi ba dòng cho mỗi câu sai:

```
Gốc lỗi trong đề:    subagent không nhận được tiêu chí
Vì sao tôi chọn sai: thấy "kiểm tra lại ở bước cuối" nghe chắc chắn
Dấu hiệu lần sau:    "delegation prompt holds only..." → thiếu thông tin
```

Sau vài chục câu, dòng thứ hai sẽ lặp lại. Đó là thứ cần sửa, hơn là từng câu riêng lẻ.

Luyện tiếp: [Luyện tập có đáp án](luyen_tap.md) · Tra cứu: [bài 1b](01b_agent_sdk.md) · [Từ điển](tu_dien.md)
