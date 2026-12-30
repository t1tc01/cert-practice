# Dạng đề và mẹo chọn đáp án

> Nhận ra đề đang hỏi loại gì, tự đoán hình dạng đáp án trước khi đọc các lựa chọn, rồi dùng mẹo để loại phần còn lại.

Các con số trong bài đếm trên tám bộ đề luyện, đã bỏ câu trùng:

| | Mảng | Số câu | Số lựa chọn | Chọn bừa một lựa chọn |
|---|---|---|---|---|
| **Bộ 1** | Agents and Workflows | 175 | 715 | đúng 27% |
| **Bộ 2** | Applications and Integration | 268 | 1113 | đúng 29% |
| **Bộ 3** | Model Selection and Optimization | 150 | 618 | đúng 28% |
| **Bộ 4** | Prompt and Context Engineering | 139 | 573 | đúng 28% |
| **Bộ 5** | Tools and MCP | 110 | 460 | đúng 29% |
| **Bộ 6** | Claude Code | 70 | 284 | đúng 26% |
| **Bộ 7** | Security and Safety | 87 | 366 | đúng 30% |
| **Bộ 8** | Eval, Testing, and Debugging | 82 | 338 | đúng 28% |

**Giới hạn:** số liệu đếm bằng từ khoá nên là ước lượng. Bảng ở mục 3 so bộ 1 với bộ 2; [bộ 3](#riêng-bộ-3-chọn-model-và-tối-ưu), [bộ 4](#riêng-bộ-4-prompt-và-context), [bộ 5](#riêng-bộ-5-tool-và-mcp), [bộ 6](#riêng-bộ-6-claude-code), [bộ 7](#riêng-bộ-7-bảo-mật) và [bộ 8](#riêng-bộ-8-eval-và-gỡ-lỗi) có bảng riêng. Đề thật có thể khác. Các ví dụ dưới đây là tự soạn, không phải câu trong đề.

**Bài học từ việc đo hai lần:** nhiều mẹo rất mạnh ở bộ 1 lại gần như vô dụng ở bộ 2. Chỉ mẹo *cặp sinh đôi* (mục 4) giữ nguyên sức mạnh ở cả hai.

## 1. Quy trình năm bước

1. **Đọc câu hỏi cuối trước.** "Most reliably", "most directly" và "best fits" hỏi ba thứ khác nhau (mục 2).
2. **Tìm câu "Traces show..."** và nói lại nguyên nhân bằng một câu ngắn: "subagent không có thông tin X", "không có gì chặn lệnh Y".
3. **Gạch chân ràng buộc cứng:** "must", "every", "never", "unattended", "while still...", "without changing...".
4. **Tự đoán đáp án trước khi đọc lựa chọn.** Ví dụ: "phải là một hook chặn trước". Bước này chống bị câu chữ hay dẫn đi.
5. **Loại, rồi so hai lựa chọn còn lại** ở đúng chỗ chúng khác nhau (mục 4).

## 2. Năm dạng đề

| Dạng | Dấu hiệu | Đề thực sự hỏi | Số câu (bộ 1) |
|---|---|---|---|
| A. Cưỡng chế | "most reliably", "ensures", "prevents" | Cái gì đúng **kể cả khi model làm sai**? | 34 |
| B. Tìm gốc lỗi | "most directly fixes" | Sửa ở **đúng chỗ sinh lỗi**, không phải chỗ thấy lỗi | 34 |
| C. Chọn thiết kế | "fits best", "which pattern/approach" | Thiết kế **đơn giản nhất** thoả mọi ràng buộc | 38 |
| D. Chọn hai | "Select two" | Hai lỗi khác nhau, **mỗi đáp án chữa một lỗi** | 18 |
| E. Hiểu cơ chế | "Which explanation is correct", "what happens" | Bạn có biết quy tắc thật không | phần còn lại |

Các dạng có thể chồng nhau, nên cột cuối không cộng thành 175. Ở bộ 2, "most directly" xuất hiện nhiều nhất (58 câu), còn "most reliably" chỉ có 22 câu.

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
| Hỏi lại điều khách vừa nói | Mỗi tin nhắn một session mới, hoặc request chỉ gửi tin mới nhất | Dặn model đọc lại tin cũ; đưa mã phiên vào `metadata` |
| Lỗi parse JSON của tool khi streaming | Parse từng mảnh `partial_json` | Bật `strict` |
| 400 lặp lại ở mọi lần thử | Request sai | Thêm số lần retry |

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

**Chấm từng lựa chọn một, đừng chấm theo cặp.** Lỗi hay gặp nhất là chọn đúng một cái rồi lấy đại cái thứ hai cho đủ. Với mỗi lựa chọn, hỏi: "câu này tự nó đúng không, và nó chữa lỗi số mấy?" Lựa chọn không chữa lỗi nào trong đề thì loại, dù nội dung có vẻ hay.

Đề ghi **"Select ALL"** (thường là dạng ghép cặp) không cho biết có mấy đáp án. Xét từng dòng như một câu đúng/sai riêng.

Chọn xong, thử bỏ từng cái: nếu bỏ đi mà vẫn đủ chữa cả hai lỗi, bạn đang chọn trùng.

### Dạng E: hiểu cơ chế
Mẹo ít tác dụng ở đây, cần thuộc quy tắc. Ôn [bài 1b](01b_agent_sdk.md): thứ tự xét quyền, thứ tự ưu tiên giữa các hook, `allowed_tools` không cấm gì, subagent không thấy hội thoại. Với câu về API, ôn [mảng 2, phần A](02_applications_integration.md): event streaming, vòng lặp tool, giới hạn của schema.

### Đề có SCENARIO dài
Bộ 1 và bộ 2 đều có khoảng 40 câu mở đầu bằng một đoạn bối cảnh, dùng lại cho nhiều câu. Đọc phần QUESTION trước, rồi quay lại bối cảnh **chỉ để tìm ràng buộc**. Thường có một chi tiết quyết định giữa hai lựa chọn cuối, ví dụ "mạng yếu" nghĩa là tool phải chạy ở backend, không phải trên thiết bị.

## 3. Mẹo loại, kèm số liệu

Mỗi ô là số lần **đúng / xuất hiện**.

| Lựa chọn nói rằng... | Bộ 1 | Bộ 2 | Kết luận |
|---|---|---|---|
| Tăng giới hạn, đổi sang model hoặc context lớn hơn | 0 / 45 | 6 / 47 | **Vẫn nên nghi ngờ.** Ngoại lệ ở mục 5 |
| Nhờ model tự đọc lại, tự kiểm tra | 0 / 10 | 0 / 6 | **Loại được**, mẫu còn nhỏ |
| Có "always", "never", "guarantee", "every possible" | 1 / 13 | 3 / 15 | Hơi nghi ngờ |
| `PostToolUse`, cảnh báo, ghi log để xem sau | 2 / 17 | 1 / 7 | Hơi nghi ngờ, trừ khi đề yêu cầu ghi lại |
| Sửa system prompt, `CLAUDE.md` hoặc mô tả tool | 1 / 82 | 26 / 132 | **Chỉ loại khi đề đòi bắt buộc** |
| Nhắc tới cache | 0 / 6 | 10 / 49 | Không dùng để loại |
| Retry, backoff, gửi lại | 2 / 18 | 24 / 91 | Không dùng để loại |
| Lưu hoặc nạp lại **toàn bộ** transcript | 1 / 12 | 2 / 4 | Tuỳ mảng, xem dưới |

**Vì sao cùng một mẹo lại đổi kết quả?** Vì hai mảng hỏi chuyện khác nhau:

- **Prompt, `CLAUDE.md`.** Bộ 1 hay hỏi cách *cưỡng chế*, nên nhắc model là sai. Bộ 2 còn hỏi chỉ dẫn *nên đặt ở đâu*, và khi đó `CLAUDE.md` hay system prompt là đáp án.
- **Retry, cache.** Ở bộ 2 đây chính là chủ đề được hỏi, nên chúng có mặt trong cả đáp án đúng lẫn sai.
- **Gửi lại toàn bộ lịch sử.** Với agent chạy dài thì tốn context. Với Messages API thì **bắt buộc**, vì API không nhớ gì.

Nhóm nên nghiêng về:

| Lựa chọn nói rằng... | Bộ 1 | Bộ 2 |
|---|---|---|
| Khai báo rõ danh sách tool của subagent hoặc của phiên | 6 / 7 | chưa đo |
| Hook `PreToolUse` | 10 / 16 | 4 / 7 |

`PreToolUse` sai thường vì cấu hình: matcher là đường dẫn, trả `ask` khi cần ép giá trị, trông vào thứ tự đăng ký, hoặc ghi log trước khi biết việc có thành công.

Ở bộ 1, cả bốn đáp án đúng có nhắc tới hạng model đều là **giao việc đơn giản cho model rẻ hơn**, không phải đổi sang model mạnh hơn.

### Riêng bộ 3: chọn model và tối ưu

Mảng này có nhiều câu hỏi "giảm chi phí nhiều nhất" (17 / 150 câu). Hầu hết giải được bằng hai câu hỏi: **loại token nào lớn nhất**, và **có ai đang chờ không**.

| Lựa chọn nói rằng... | Đúng / xuất hiện | Vì sao |
|---|---|---|
| Hạ `max_tokens` để tiết kiệm, để nhanh hơn hoặc để có thêm chỗ | 0 / 15 | Chỉ cắt ngang câu trả lời |
| Ước lượng token bằng hệ số, số ký tự hoặc số từ | 0 / 9 | Phải dùng `count_tokens` với model đích |
| Cache làm trống context, hoặc làm output giống hệt | 0 / 7 | Cache chỉ đổi giá và độ trễ |
| Chọn theo benchmark công khai | 0 / 5 | Không đo việc của bạn |
| Chuyển cả hệ thống lên tier cao hơn | 1 / 12 | Chỉ đúng khi eval cho thấy tier dưới không đạt |
| Tăng `max_tokens` | 4 / 21 | Chỉ đúng khi câu trả lời bị cắt vì chạm trần này |
| Chuyển sang batch | 7 / 22 | Cả 7 lần đúng đều **không có ai chờ** |
| Kéo TTL của cache lên 1 giờ | 4 / 14 | Cả 4 lần đúng, request đều cách nhau **quá 5 phút** |
| Chuyển sang bản model mới trước, kiểm tra hoặc cảnh báo sau | 0 / 11 | Phải đo xong mới chuyển |
| Streaming để rẻ hơn hoặc để chương trình có kết quả sớm hơn | 0 / 5 | Số token và tổng thời gian vẫn vậy |

Mẫu của mỗi dòng còn nhỏ, nên hãy nhớ cột "Vì sao" hơn là con số.

**Bốn kiểu bẫy riêng của mảng này:**

1. **Bịa ra cách API hoạt động.** "Tool chỉ tính tiền khi được gọi", "API nhớ các lần gọi trước theo key", "batch không giới hạn kích thước", "lượt bị từ chối luôn miễn phí". Gặp một luật chưa từng thấy trong tài liệu thì nghi ngờ trước.
2. **Đo sai đơn vị.** Giá mỗi token hay mỗi request nghe hợp lý, nhưng đề có "nhiều lượt hơn", "phải chạy lại" thì phải tính **tiền trên mỗi việc hoàn thành**.
3. **Sửa trước khi biết nguyên nhân.** Đề hỏi "vì sao hoá đơn tăng" thì chọn cách **tách số liệu**, chưa chọn cách cắt giảm.
4. **Cách đúng, nhưng chữa phần nhỏ.** Cache phần hướng dẫn ba câu là kỹ thuật có thật, nhưng vô ích khi tài liệu dài mới là phần tốn tiền. Đề hỏi "largest" thì so **kích thước phần được chữa**.

**Đọc kỹ vế "without", "while still", "keeps".** Khoảng một phần năm số câu (30 / 150) có điều kiện này ở câu hỏi cuối, và nó loại được một hai lựa chọn trước khi bạn phải tính toán. Xem bảng "mà không..." ở [bài 05](05_model_selection_optimization.md#chọn-đòn-bẩy-nào).

### Riêng bộ 4: prompt và context

Mảng này hỏi đi hỏi lại một chuyện: **model đang thiếu gì, hoặc đang thấy thừa gì?** Tìm ra rồi thì đáp án gần như tự lộ.

| Lựa chọn nói rằng... | Đúng / xuất hiện | Vì sao |
|---|---|---|
| Tăng giới hạn, đổi sang model hoặc cửa sổ lớn hơn | 0 / 48 | Thứ gây nhiễu vẫn nằm đó |
| Hạ temperature | 0 / 15 | Đổi mức ngẫu nhiên, không thêm thông tin |
| Viết hoa, nhấn mạnh, nhắc lại ở nhiều chỗ | gần như không, 30 lần | Model đã đọc rồi, chỉ là câu đó không đủ rõ |
| Xoá ký hiệu, cắt chữ bằng code sau khi nhận | 0 / 8 | Che triệu chứng |
| Hứa "always", "guarantee", "every possible" | 0 / 6 | Prompt không bảo đảm được |
| Thêm **nhiều** ví dụ hơn | 2 / 15 | Thường thiếu đa dạng, không thiếu số lượng |
| Dùng `/compact` hoặc compaction | 12 / 37 | Đúng khi lịch sử còn ích. Xem [bảng so sánh](03_claude_code.md#compact-hay-clear) |
| Giao cho subagent | 10 / 20 | Đúng khi output dài mà chỉ cần kết luận |
| Thẻ XML | 12 / 20 | Đúng khi model lẫn dữ liệu với chỉ dẫn |

**Bốn câu hỏi để giải nhanh:**

1. **Luật đang mâu thuẫn hay đang thiếu?** Hai luật chọi nhau thì gộp lại kèm điều kiện. Thiếu thì bổ sung lý do, tiêu chí hoặc ví dụ.
2. **Thứ gì chiếm chỗ nhiều nhất trong context?** Output tool, thinking cũ, hay lịch sử không liên quan. Mỗi thứ một cách dọn. Cache không dọn gì cả.
3. **Thông tin mất ở bước nào?** Mất khi tóm tắt thì đưa ra file hoặc system prompt. Mất khi cắt đoạn thì thêm bối cảnh cho đoạn.
4. **Khi không đọc được kết quả thì code làm gì?** Lựa chọn nào tự duyệt, tự gỡ, tự gửi trong lúc chưa chắc thì loại.

**Ba kiểu bẫy riêng của mảng này:**

1. **Sửa đúng một nửa.** Thêm thẻ tên nguồn nhưng vẫn để câu hỏi lên đầu. Thêm nhiều ví dụ nhưng tất cả cùng một phía. Mô tả nhãn mới nhưng chỉ chạy lại các ca vừa sai.
2. **Dặn model làm việc nó không có dữ liệu để làm.** "Chỉ nhắc sản phẩm có bán" khi model không biết danh mục. "Trích đúng câu" khi khối nguồn dài cả chương.
3. **Kết quả giống nhau bị coi là đúng.** Chạy ba lần ra cùng con số, model tự chấm 9/10: không cái nào chứng minh con số có trong tài liệu.

### Riêng bộ 5: tool và MCP

Mảng này chủ yếu hỏi: **chọn cơ chế nào**, và **sửa ở đâu**. Các lựa chọn hầu hết là tính năng có thật, nên phải biết mỗi thứ *làm được gì và không làm được gì*.

| Lựa chọn nói rằng... | Đúng / xuất hiện | Vì sao |
|---|---|---|
| Dặn model trong system prompt | 1 / 35 | Lần đúng duy nhất: model **có tool mà không chịu gọi** |
| Tăng giới hạn, đổi model lớn hơn | 2 / 14 | Cả hai lần đúng đều là tăng `max_tokens` khi lệnh gọi tool bị cắt ngang |
| Hứa "always", "never", "guarantee" | 0 / 6 | Prompt, mô tả và annotation không bảo đảm được. `strict` chỉ bảo đảm hình dạng tham số |
| Cache định nghĩa tool | 0 / 4 | Rẻ hơn, nhưng không chọn đúng hơn |
| Hook `PostToolUse` | 0 / 3 | Tool đã chạy rồi |
| `tool_choice` | 1 / 10 | Ép *có gọi*, không ép *gọi đúng* |
| `strict: true` | 3 / 12 | Đúng khi sai kiểu hoặc thiếu trường. Sai khi chọn nhầm tool |
| Server stdio | 2 / 16 | Nhiều người dùng chung thì cần HTTP |
| Mô tả tool | 10 / 37 | Đúng khi model **chọn nhầm**. Sai khi đề đòi cưỡng chế |
| `is_error` kèm lý do | 5 / 9 | Đúng khi tool hỏng mà model tưởng là thành công |
| Streamable HTTP | 8 / 15 | Đúng khi dùng chung hoặc chạy từ xa |

**Năm câu hỏi để giải nhanh:**

1. **Ai chạy nó, và từ chỗ đó có tới được hệ thống không?** Server tool, connector và skill trên API đều chạy phía Anthropic. Đề nói "mạng nội bộ", "localhost", "private" thì loại cả ba, còn lại client tool, MCP client của app, hoặc tunnel.
2. **Một app hay nhiều app?** Một thì custom tool. Nhiều thì MCP server.
3. **Thiếu khả năng kết nối, hay thiếu cách làm?** Kết nối thì tool hoặc MCP. Cách làm thì Skill. Thiếu cả hai thì cần cả hai.
4. **Ai được quyền khởi động?** Model thì tool. Người dùng thì prompt. App đính kèm thì resource.
5. **Lỗi sinh ra ở đâu?** Chọn nhầm tool thì sửa mô tả. Sai định dạng thì `input_examples`. Vượt quyền thì sửa code của tool. Kết quả quá dài thì lọc ở tool.

**Bốn kiểu bẫy riêng của mảng này:**

1. **Thêm token cho thứ không tới được.** Server nằm trong mạng riêng thì `authorization_token` không làm nó hiện ra trên internet.
2. **Nhầm "nạp muộn" với "cấm".** `defer_loading`, annotation và `allowed_callers` không chặn ai. `enabled: false` và code của tool mới chặn.
3. **Chờ người duyệt ở chỗ đã muộn.** Thấy `mcp_tool_use` nghĩa là server đã chạy rồi. Muốn chờ khách bấm thì phải là client tool.
4. **Cắt kết quả thay vì chọn kết quả.** Cắt ở 1.000 token có thể mất đúng trường cần dùng. Trả các trường cần thiết mới đúng.

### Riêng bộ 6: Claude Code

Mảng này hỏi: **đặt cấu hình ở file nào**, và **cơ chế nào cưỡng chế được**. Hầu hết lựa chọn là tính năng có thật, nên phải nhớ *nạp lúc nào* và *ai nhìn thấy*.

| Lựa chọn nói rằng... | Đúng / xuất hiện | Vì sao |
|---|---|---|
| Đặt ở `~/.claude` của từng người | 1 / 21 | Đồng đội, CI và phiên cloud đều không thấy |
| Ghi một câu vào `CLAUDE.md` hoặc prompt | 4 / 38 | Chỉ là đề nghị. Đúng khi đề hỏi sự thật luôn liên quan |
| `user-invocable: false` | 0 / 5 | Nó chặn **người** gọi, không chặn Claude |
| Đổi sang `acceptEdits` | 1 / 9 | Chỉ duyệt sẵn việc sửa file |
| Auto memory | 0 / 3 | Chỉ nằm trên máy bạn |
| Viết lại cho mạnh hơn | 2 / 9 | Cả hai lần đúng đều là sửa **`description` của skill** |
| Commit vào repo | 11 / 28 | Đúng khi cả đội, CI hoặc cloud cần |
| Deny rule | 3 / 4 | Đúng khi "không bao giờ được" |
| `disable-model-invocation: true` | 3 / 5 | Đúng khi chỉ người được khởi động |
| Plugin | 6 / 13 | Đúng khi nhiều repo cần cùng một bộ, có phiên bản |

**Bốn câu hỏi để giải nhanh:**

1. **Ai cần nó?** Riêng tôi thì `~/.claude` hoặc `.local`. Cả đội thì commit. Nhiều repo thì plugin. Bắt buộc cả công ty thì managed.
2. **Nó chạy ở đâu?** Phiên cloud và CI chỉ thấy thứ **đã commit**.
3. **Đề nghị hay bắt buộc?** Bắt buộc thì hook hoặc deny. "Hỏi trước" mà ai cũng bấm đồng ý thì đổi sang deny.
4. **Được nạp lúc nào?** Mọi phiên, khi đụng file, khi gõ lệnh, hay khi có sự kiện.

**Ba kiểu bẫy riêng của mảng này:**

1. **Đúng tính năng, sai scope.** Hook viết đúng nhưng nằm ở file cá nhân.
2. **Nhầm duyệt sẵn với giới hạn.** `allowed-tools` và `--allowedTools` không cấm tool nào khác. Muốn khoá thì thêm `dontAsk` hoặc deny.
3. **Hook chạy mà không chặn.** `exit 1`, `PostToolUse`, hook async, hoặc hook bị hỏng.

### Riêng bộ 7: bảo mật

Mảng này hỏi một câu duy nhất dưới nhiều dạng: **nếu model bị lừa hoàn toàn, thứ gì vẫn còn chặn được?**

| Lựa chọn nói rằng... | Đúng / xuất hiện | Vì sao |
|---|---|---|
| Dặn model trong prompt hoặc `CLAUDE.md` | 6 / 77 | Lần đúng là khi đề hỏi *chỉ dẫn của mình đặt ở đâu*, hoặc thêm vào bên cạnh lớp cưỡng chế |
| Mã hoá, đổi sang Base64 | 0 / 6 | Không đổi được ai có quyền làm gì |
| Ghi log, cảnh báo, soát lại sau | 4 / 28 | Việc đã xảy ra rồi. Đúng khi đề hỏi *phát hiện* |
| Chỉ xoay vòng key | 3 / 13 | Key mới lại lộ đúng chỗ cũ |
| Bọc thẻ XML hoặc JSON | 3 / 14 | Giúp phân biệt, không chặn được |
| Classifier lọc trước | 6 / 23 | Một lớp có ích, không thay được lớp cưỡng chế |
| Hook | 14 / 42 | Đúng khi là `PreToolUse` và chặn thật |
| Người duyệt | 16 / 35 | Đúng cho việc không hoàn tác được |
| Quyền hẹp, đúng phạm vi | 22 / 44 | Đúng một nửa. Xem có hẹp **đúng chỗ** không |
| Deny rule | 11 / 23 | Sai khi đề có script hoặc lệnh shell viết kiểu khác |
| Sandbox, cô lập | 9 / 16 | Đúng khi lo về lệnh shell |
| Kiểm tra trong code của tool | 8 / 12 | Tỷ lệ cao nhất: mọi lệnh gọi đều đi qua |

**Bốn câu hỏi để giải nhanh:**

1. **Chỗ kiểm tra có đi vòng qua được không?** Regex trên câu lệnh thì được. Hệ điều hành và code của tool thì không.
2. **Danh tính và số tiền lấy từ đâu?** Từ phiên đăng nhập và database thì đúng. Từ tham số model điền thì sai.
3. **Khi lớp kiểm tra bị hỏng thì sao?** Cho qua là sai.
4. **Code chạy ở đâu?** CI thì WIF. App iOS thì App Attest. Trình duyệt thì qua backend. Dịch vụ chung thì service account.

**Ba kiểu bẫy riêng của mảng này:**

1. **Đúng lớp, sai thứ tự.** Key bị lộ mà việc đầu tiên là dọn lịch sử git. Đổi key theo lịch mà xoá key cũ trước khi triển khai key mới.
2. **Hẹp ở một chỗ, rộng ở chỗ khác.** Cấm `Write` nhưng để Bash. Allowlist domain nhưng cho cả `github.com`. WIF cho mọi repo của công ty.
3. **Tin vào lời khai.** Annotation của server lạ, `file_id` do client gửi, model tự nói "đã được duyệt".

### Riêng bộ 8: eval và gỡ lỗi

Khoảng một nửa số câu là **đọc trace rồi tìm gốc lỗi**, nửa còn lại là **thiết kế eval**. Mảng này có nhiều lựa chọn "nghe rất siêng" nhất: chạy lại nhiều lần, thêm nhiều ví dụ, theo dõi thêm.

| Lựa chọn nói rằng... | Đúng / xuất hiện | Vì sao |
|---|---|---|
| Tăng giới hạn, đổi model lớn hơn | 2 / 29 | Một lần là `max_tokens` khi `stop_reason` nói vậy, một lần là trần chi tiêu tự đặt |
| Lấy điểm trung bình, điểm chung | 1 / 27 | Che mất đúng nhóm đang hỏng |
| Hạ temperature | 0 / 4 | Đo một cấu hình khác bản chạy thật |
| Thêm **nhiều** ca hơn, không nói loại nào | 0 / 6 | Thiếu *loại*, không thiếu số lượng |
| Dựa vào mức tự tin model khai | 0 / 7 | Model tự chấm mình |
| Retry, backoff | 4 / 24 | Chỉ đúng với lỗi tạm thời |
| Chạy lại nhiều lần | 9 / 44 | Đúng khi đề hỏi về **độ ổn định** |
| Sửa prompt | 10 / 36 | Đúng khi trace cho thấy model làm **đúng theo** câu chữ hiện có |
| Judge hoặc rubric | 14 / 57 | Sai khi code kiểm tra được |
| Đọc trace, ghi log đầy đủ | 14 / 32 | Đúng khi **chưa biết** nguyên nhân |
| Chấm riêng từng nhóm, từng tiêu chí | 5 / 9 | Ngược với điểm chung |

**Bốn câu hỏi để giải nhanh:**

1. **`stop_reason` hoặc mã lỗi là gì?** Có trong đề thì nó gần như chỉ thẳng đáp án. Tra [bảng triệu chứng](04_eval_testing_debugging.md#bảng-tra-triệu-chứng--chỗ-hỏng).
2. **Đã biết nguyên nhân chưa?** Chưa thì chọn cách tìm ra nó. Rồi thì chọn cách sửa đúng chỗ đó.
3. **Con số đang đo có phải điều đề lo không?** Không thì đổi phép đo, đừng đổi prompt.
4. **Code có tự kiểm tra được không?** Được thì bỏ các lựa chọn dùng judge.

**Ba kiểu bẫy riêng của mảng này:**

1. **Tin lời agent.** "Yêu cầu nó xác nhận đã xong", "thêm trường `tests_passed`". Phải hỏi database hoặc tự chạy test.
2. **Ổn định bị coi là đúng.** Judge chấm giống nhau mười lần vẫn có thể sai cả mười lần.
3. **Đổi hai thứ một lúc.** Prompt mới chấm bằng rubric mới thì điểm tăng không nói lên điều gì.

### Nhóm câu bị bỏ trống ở bộ 1 và 2

Phân tích thêm 172 câu chưa làm (9 câu bộ 1, 163 câu bộ 2). Chúng hay rơi vào sáu nhóm dưới đây, phần lớn là chuyện vận hành chứ không phải viết prompt:

| Nhóm | Câu hỏi để giải | Đáp án sai hay gặp |
|---|---|---|
| **Vòng đời dự án** | Đang ở giai đoạn nào? Đã có số để so chưa? | Phát hành rồi theo dõi, làm lại từ đầu |
| **Đặt chỉ dẫn ở đâu** | Ai viết chữ này, và model có đọc trường này không? | `metadata`, kết quả tool, `CLAUDE.md` cho app khách hàng |
| **Của ai** | Danh tính lấy từ phiên đăng nhập hay từ chữ trong chat? | ID khó đoán, dặn model không tiết lộ |
| **429 loại nào** | Có `retry-after` không? `error_code` là gì? | Thêm API key, retry lâu hơn |
| **Nền tảng khác** | Tính năng này có ở đó không? | "Chỉ cần đổi model ID" |
| **Settings và plugin** | File nào thắng, và khoá này được đọc **lúc nào**? | Viết lại luật cho rõ hơn |

**Ba kiểu bẫy mới gặp ở nhóm này:**

1. **Đúng thứ, sai thời điểm.** Kiểm tra sau khi phát hành, tính baseline sau khi đã sửa, xoá sau khi quy định cấm lưu. Tìm chữ "trước khi" trong câu hỏi.
2. **Tính năng có thật nhưng không đi theo.** Chỉ dẫn của project trên claude.ai không sang API, `file_id` không sang workspace khác, settings đẩy bằng MDM không tới phiên cloud.
3. **Bằng chứng cho cả hệ thống, không cho từng request.** Ảnh chụp cài đặt không chứng minh request nào đã chạy ở đâu. Cần trường trong `usage` hoặc log của chính request đó.

### Các mẹo này đủ để đậu không?
**Không.** Thử loại máy móc theo cả bảng rồi đoán bừa trong phần còn lại, ở các câu chọn một:

| | Đoán bừa | Loại rồi đoán | Loại nhầm đáp án đúng |
|---|---|---|---|
| Bộ 1 | 25% | 36% | 7 / 157 câu |
| Bộ 2 | 25% | 27,5% | **47 / 216 câu** |

Ở bộ 2, mẹo loại gần như không giúp gì. Kiến thức mới là thứ chọn ra đáp án.

## 4. Mẹo mạnh nhất: cặp sinh đôi

Khi hai lựa chọn có câu chữ gần giống nhau, đáp án đúng nằm trong cặp đó ở **27 / 28 câu** của bộ 1 và **22 / 23 câu** của bộ 2. Chỉ một phần nhỏ số câu có cặp như vậy, nhưng gặp thì rất đáng tin. Người ra đề viết đáp án đúng, rồi đổi một chi tiết để làm bẫy.

Bộ 4 ít cặp như vậy hơn hẳn. Tính các cặp trùng nhau từ một nửa số từ trở lên thì có 9 câu, và đáp án đúng nằm trong cặp ở 8 câu. Bộ 5 cũng ra đúng 8 / 9 câu, bộ 6 là 12 / 13, bộ 7 là 4 / 5, bộ 8 là 6 / 6.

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
| Batch cho mọi request / chỉ cho phần không ai chờ | Chỉ phần không ai chờ |
| ID lấy từ câu hỏi / ID từ phiên đăng nhập | Phiên đăng nhập |
| Ghim model ngay trong code / trong cấu hình | Cấu hình, và chỉ đổi sau khi eval đạt |
| `--output-format json` / thêm `--json-schema` | Có schema, nếu cần ép nội dung |
| Key do model điền / do backend tạo | Backend |
| Breakpoint sau phần hướng dẫn / sau tài liệu dài | Sau khối **cuối cùng còn giống nhau** |
| Đọc `usage` ở `message_start` / ở `message_delta` cuối | `message_delta` cuối |
| Đo thời gian tới chữ đầu / tới khi xong | Cái mà yêu cầu nhắc tới |
| Đếm token phần cố định / cả hội thoại thật | Cả hội thoại thật |
| Tăng effort / lên tier ở effort thấp | Tăng effort trước, nếu chưa thử |
| Canary / shadow | Canary, nếu cần phản ứng của khách thật. Shadow, nếu khách chưa được thấy |
| Sửa `system` ở đầu / thêm message `system` ở cuối | Ở cuối, nếu phải giữ cache |
| `model` trong định nghĩa subagent / biến môi trường | Định nghĩa, nếu chỉ một subagent đổi |
| Managed `CLAUDE.md` / managed settings | Settings, nếu phải cưỡng chế |
| `/compact` / `/clear` | `/clear`, nếu lịch sử toàn lần thử sai. `/compact`, nếu lịch sử còn ích |
| Chạy lại ca vừa sai / chạy cả bộ | Cả bộ |
| Tiêu chí ở tin nhắn đầu / ở system prompt | System prompt, nếu phiên bị tóm tắt |
| Nhiều ví dụ hơn / ví dụ đa dạng hơn | Đa dạng hơn |
| Xoá kết quả tool / xoá thinking cũ | Thứ nào **lớn hơn** trong context |
| Chữ nguồn ở `context` / ở `source` | `source`, nếu cần trích dẫn |
| Lỗi thì duyệt / lỗi thì chuyển người | Chuyển người |
| Schema dạng mảng / các trường có tên | Trường có tên, nếu mục nào cũng phải có |
| Mô tả tool / `input_examples` | Mô tả, nếu chọn nhầm tool. Ví dụ, nếu sai định dạng tham số |
| Elicitation kiểu form / kiểu URL | URL, nếu là bí mật hoặc thanh toán |
| Phạm vi `project` / `user` / `local` | `project`, nếu cả đội cùng cần |
| Một API key chung / OAuth từng người | Từng người, nếu quyền khác nhau |
| Tool trong connector / client tool | Client tool, nếu phải chờ người bấm hoặc server ở mạng riêng |
| Kết quả rỗng / `is_error` kèm lý do | `is_error`, nếu **không tra được** |
| Liệt kê tool cấm / liệt kê tool cho phép | Cho phép, để tool mới tự động bị tắt |
| Kiểu chuỗi / kiểu số cho số tiền | Số, kèm đơn vị trong mô tả |
| `~/.claude/settings.json` / `.claude/settings.json` đã commit | Đã commit, nếu cloud, CI hoặc đồng đội cần |
| `ask` / `deny` | `deny`, nếu không bao giờ được làm |
| `exit 1` / `exit 2` | `exit 2`, nếu phải chặn |
| `disallowedTools` / `tools` của subagent | `tools`, nếu muốn khoá chặt. Liệt kê cái cấm thì sót Bash và MCP |
| Tạo key mới trước / xoá key cũ trước | Tạo mới trước, nếu đổi theo lịch. Chặn key cũ trước, nếu **bị lộ** |
| Key cá nhân / key của service account | Service account, nếu là dịch vụ chạy chung |
| Chỉ ghim repo / ghim repo **và nhánh** | Cả hai |
| pass@k / pass^k | pass^k, nếu khách cần lần nào cũng đúng |
| Khớp chuỗi lệnh gọi / kiểm tra trạng thái cuối | Trạng thái cuối, trừ khi thứ tự là yêu cầu an toàn |
| Một judge nhiều tiêu chí / mỗi tiêu chí một judge | Mỗi tiêu chí một judge |

## 5. Ngoại lệ: khi mẹo quay lại cắn bạn

**Sửa prompt là đáp án đúng** khi lỗi là *thiếu thông tin*, không phải *không tuân thủ*:

| Tình huống | Vì sao prompt đúng |
|---|---|
| Subagent không biết tiêu chí, tên file, lỗi cụ thể | Nó không thấy hội thoại, phải viết vào prompt giao việc |
| Agent chính không chịu giao việc, hoặc giao nhầm | `description` mơ hồ, mà đó là thứ nó dựa vào để chọn |
| Mở mười subagent cho câu hỏi đơn giản | Chưa ai nói mức công sức cho từng loại câu |
| Prompt đang bảo "cứ tìm tới khi chắc chắn" | Chính chỉ dẫn gây lỗi. Sửa nó, và thêm giới hạn cứng |

Phân biệt bằng một câu hỏi: *model **đã được dặn** mà vẫn làm sai, hay **chưa từng được cho biết**?* Đã dặn → cưỡng chế bằng code. Chưa biết → bổ sung thông tin.

**Sửa `CLAUDE.md` hoặc system prompt đúng** khi đề hỏi *chỉ dẫn nên nằm ở đâu*: quy ước cho cả đội, persona, một nguồn chung thay cho nhiều bản sao. Nếu đề có chữ "must" hay "reliably prevents" thì quay về cưỡng chế bằng code.

**Chuyển sang batch đúng** khi đề nói rõ không ai chờ: "overnight", "results are read on Monday". Chỉ cần có người ngồi chờ thì batch sai, dù đề đang hỏi về chi phí.

**Tăng `max_tokens` đúng** khi trace ghi `stop_reason` là `max_tokens`, kể cả khi phần thinking đã ăn hết trần. Lúc đó chính cái trần là gốc lỗi.

**Retry đúng** với lỗi tạm thời: 429 theo `retry-after`, 529 và lỗi giữa luồng thì backoff, có giới hạn số lần. **Sai** với 400, 404 và các lỗi do request.

**`PostToolUse` đúng** khi đề cần ghi lại việc đã làm xong: "every edit must be recorded", "log each email that was sent".

**Thêm agent đúng** khi việc độc lập, đọc nhiều trả ít, hoặc cần người kiểm tra không dính vào bản nháp. Nếu đề nói các phần phụ thuộc nhau, việc nhỏ, hoặc chi phí vừa tăng sau khi tách, thì đáp án là **gộp lại**.

**Giới hạn số lượt đúng** khi đề nói "chạy hàng giờ" và *chưa có* giới hạn. **Tăng** số lượt thì gần như luôn sai.

## 6. Mẹo không có tác dụng

Đo trên các câu chọn một: 157 câu ở bộ 1, 216 câu ở bộ 2, 130 câu ở bộ 3, 119 câu ở bộ 4, 87 câu ở bộ 5, 65 câu ở bộ 6, 65 câu ở bộ 7, 71 câu ở bộ 8.

| Mẹo truyền miệng | Bộ 1 | Bộ 2 | Bộ 3 | Bộ 4 | Bộ 5 | Bộ 6 | Bộ 7 | Bộ 8 |
|---|---|---|---|---|---|---|---|---|
| Chọn câu dài nhất | đúng 17% | đúng 20% | đúng 21% | đúng 21% | đúng 17% | đúng 17% | đúng 18% | đúng 13% |
| Chọn câu ngắn nhất | đúng 22% | đúng 19% | đúng 15% | đúng 15% | đúng 16% | đúng 17% | đúng 18% | đúng 20% |
| Thiên về một chữ cái | A 41, B 38, C 43, D 35 | A 63, B 56, C 42, D 55 | A 30, B 35, C 38, D 27 | A 29, B 21, C 27, D 42 | A 18, B 27, C 22, D 20 | A 12, B 19, C 18, D 16 | chưa đo | A 23, B 18, C 18, D 12 |

Hai mẹo đầu còn thua đoán bừa. Chữ D nhiều hơn ở bộ 4, nhưng lại ít nhất ở bộ 1 và bộ 3, nên không dựa vào được.

**Thấy từ kỹ thuật lạ thì chọn** cũng là mẹo hỏng. Nhiều bẫy dùng tính năng **có thật** nhưng làm việc khác, như `memory`, `background`, `strict`, `timeout`, `metadata`, `idempotentHint`.

Với bẫy này, hãy tự hỏi: "tính năng này đổi **hành vi nào**?" `strict` ép hình dạng input, không kiểm tra giá trị đúng sai. `background` đổi lúc chờ, không đổi kết quả.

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

Luyện tiếp: [Đề mảng 1](de_mang_1.md) · [Đề mảng 2](de_mang_2.md) · [Đề mảng 3](de_mang_3.md) · [Đề mảng 4](de_mang_4.md) · [Đề mảng 5](de_mang_5.md) · [Đề mảng 6](de_mang_6.md) · [Đề mảng 7](de_mang_7.md) · [Đề mảng 8](de_mang_8.md) · [Đề trộn 60 câu](de_thi_thu.md) · [Luyện tập có đáp án](luyen_tap.md) · Tra cứu: [bài 1b](01b_agent_sdk.md) · [Từ điển](tu_dien.md)
