# Luyện tập CCAR-F: 30 câu theo 6 kịch bản

Đề thật chọn ngẫu nhiên **4 trong 6** kịch bản, nên bạn cần chắc cả sáu. Đây là câu **tự soạn**, không phải câu hỏi thi thật. Mười hai câu mẫu chính thức nằm ở mục 9 của [exam guide](https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946250/Claude_Certified_Architect_-_Foundations_Exam_Guide.pdf), nên làm sau khi học xong.

**Nhịp độ:** 60 câu trong 120 phút, tức 2 phút mỗi câu. Ba mươi câu này nên xong trong 60 phút. Ghi đáp án ra giấy rồi mới mở. Câu nào chọn nhiều hơn một thì có ghi rõ.

## Cách loại đáp án

| Đáp án sai thường có dạng | Vì sao sai |
|---|---|
| "Nhấn mạnh trong prompt" cho quy tắc có hậu quả tiền bạc | Vẫn là xác suất, cần cổng hoặc hook |
| "Huấn luyện bộ phân loại", "thêm lớp định tuyến" làm bước **đầu tiên** | Quá tay khi chưa thử sửa mô tả hay tiêu chí |
| "Model lớn hơn", "context lớn hơn" | Không chữa được chú ý loãng |
| Chuyển người theo cảm xúc hoặc điểm tự chấm chung | Không đo độ khó thật |
| "Trả rỗng để quy trình chạy tiếp" | Nuốt lỗi |
| "Cho agent đủ mọi tool" | Quá quyền, chọn tool kém đi |
| Một flag hay file cấu hình bạn chưa từng thấy | Có thể là đồ bịa |
| Sửa agent phía sau khi log chỉ ra coordinator | Sai chỗ |

---

## Kịch bản 1: Agent hỗ trợ khách hàng
*Agent dùng Agent SDK, có `get_customer`, `lookup_order`, `process_refund`, `escalate_to_human`. Mục tiêu: giải quyết trên 80% ngay lần đầu.*

### 1 · Domain 1
Chính sách cấm hoàn tiền cho đơn đã khiếu nại qua ngân hàng. Quy định nằm trong system prompt, nhưng 6 trên 4.000 ca vẫn lọt. Mỗi ca lọt gây mất tiền hai lần. Thay đổi nào phù hợp nhất?

- **A.** Đưa quy định lên đầu system prompt, viết hoa và thêm ba ví dụ từ chối.
- **B.** Hook trước `process_refund` tra trạng thái khiếu nại, chặn nếu có và hướng sang escalate.
- **C.** Hook sau `process_refund` ghi log và báo động khi đơn đang bị khiếu nại.
- **D.** Cho một agent thứ hai đọc lại hội thoại mỗi cuối ngày.

<details><summary>Đáp án</summary>

**B.** Cần bảo đảm chắc chắn thì phải chặn bằng code trước khi tool chạy. A giảm tỷ lệ chứ không về 0. C và D phát hiện khi tiền đã đi.
</details>

### 2 · Domain 1
Khách viết: "Đơn DH-1 bị vỡ, đơn DH-2 giao trễ, và đổi giúp tôi email." Agent chỉ xử lý đơn vỡ. Thiết kế nào tốt nhất?

- **A.** Yêu cầu khách gửi mỗi vấn đề một tin nhắn.
- **B.** Chuyển người vì yêu cầu có nhiều vấn đề.
- **C.** Mở ba phiên riêng, mỗi phiên trả lời khách một tin.
- **D.** Tách thành ba mục, điều tra song song với context chung, rồi trả một lời giải quyết gộp.

<details><summary>Đáp án</summary>

**D.** Tách, điều tra, gộp. A đẩy việc cho khách. B là chuyển người vì phức tạp, không phải vì hết khả năng. C mất context chung và làm khách rối.
</details>

### 3 · Domain 2
`process_refund` trả "Operation failed" cho mọi lỗi. Agent thử lại 5 lần cả khi đơn đã quá hạn đổi trả. Sửa ở đâu?

- **A.** Tool trả loại lỗi, cờ thử lại được hay không, và lời giải thích dùng được với khách.
- **B.** Giới hạn agent thử lại tối đa 2 lần cho mọi lỗi.
- **C.** Tool trả thành công kèm số tiền bằng 0 khi không hoàn được.
- **D.** Thêm vào prompt: "đừng thử lại nếu có vẻ là lỗi chính sách".

<details><summary>Đáp án</summary>

**A.** Agent chỉ quyết định đúng khi biết loại lỗi. B vẫn phí ở lỗi chính sách và bỏ sớm ở lỗi tạm thời. C nuốt lỗi. D bắt model đoán từ một câu không có thông tin.
</details>

### 4 · Domain 5
Khách đòi hoàn chênh lệch vì shop **khác** bán rẻ hơn. Chính sách chỉ nói về giảm giá trên chính website của bạn. Agent nên làm gì?

- **A.** Từ chối, vì chính sách không cho phép.
- **B.** Áp dụng quy tắc giảm giá nội bộ vì tình huống gần giống.
- **C.** Chuyển người kèm tóm tắt, vì chính sách không nói tới trường hợp này.
- **D.** Đo mức bực bội của khách rồi quyết định.

<details><summary>Đáp án</summary>

**C.** Chính sách im lặng là khoảng trống, và khoảng trống là lý do chuyển người. A và B đều tự đặt ra chính sách. D dùng cảm xúc làm thước đo.
</details>

### 5 · Domain 5
Hội thoại 70 lượt được tóm tắt dần. Agent nói với khách "bạn sẽ được hoàn một phần" trong khi trước đó đã chốt 18% trước ngày 12. Cách sửa tốt nhất?

- **A.** Yêu cầu bản tóm tắt viết dài hơn.
- **B.** Lưu số tiền, tỷ lệ, ngày, mã đơn vào khối dữ kiện có cấu trúc, gửi kèm mọi request bên ngoài phần tóm tắt.
- **C.** Bỏ lịch sử, chỉ gửi tin nhắn cuối cùng.
- **D.** Để agent hỏi lại khách con số đã thoả thuận.

<details><summary>Đáp án</summary>

**B.** Dữ kiện giao dịch không nên đi qua tóm tắt. A vẫn phụ thuộc may rủi. C mất mạch hội thoại. D bắt khách làm thay hệ thống.
</details>

---

## Kịch bản 2: Sinh code với Claude Code
*Đội dùng Claude Code để viết, tái cấu trúc, debug và viết tài liệu.*

### 6 · Domain 3
Repo có hàng trăm file migration `*.migration.sql` nằm trong 14 module. Muốn quy ước viết migration chỉ được nạp khi làm việc với các file đó. Làm thế nào?

- **A.** Thêm mục "Migration" vào CLAUDE.md gốc.
- **B.** Đặt CLAUDE.md vào từng module trong 14 module.
- **C.** Một file trong `.claude/rules/` với `paths: ["**/*.migration.sql"]`.
- **D.** Một skill `/migration` mà dev phải nhớ gọi.

<details><summary>Đáp án</summary>

**C.** Theo loại file, nằm rải rác: rule với glob. A nạp mọi lúc. B là 14 bản sao và nạp cho cả file khác. D phụ thuộc trí nhớ.
</details>

### 7 · Domain 3
Stack trace chỉ đúng dòng 88 của `invoice.py`: chia cho 0 khi hoá đơn không có dòng nào. Nên bắt đầu ra sao?

- **A.** Yêu cầu sửa trực tiếp, kèm test cho hoá đơn rỗng.
- **B.** Vào plan mode để khảo sát toàn bộ module hoá đơn.
- **C.** Fork phiên để so ba cách tái cấu trúc.
- **D.** Cho Explore subagent lập bản đồ repo trước.

<details><summary>Đáp án</summary>

**A.** Lỗi khu trú, nguyên nhân rõ thì làm luôn. Ba cách kia là công cụ đúng cho việc khác.
</details>

### 8 · Domain 3
Claude trên máy bạn luôn viết test trước khi viết code. Đồng nghiệp mới clone cùng repo thì không. Nguyên nhân khả dĩ nhất?

- **A.** Đồng nghiệp cần chạy `/compact`.
- **B.** `.claude/rules/` không hoạt động trên máy mới.
- **C.** CLAUDE.md của repo quá dài.
- **D.** Quy ước nằm trong `~/.claude/CLAUDE.md` của bạn, không nằm trong repo.

<details><summary>Đáp án</summary>

**D.** Cấp user không đi theo git. Chuyển quy ước vào CLAUDE.md của dự án, rồi dùng `/memory` để xác nhận.
</details>

### 9 · Domain 3
Skill `/audit-arch` đọc cả repo và in rất nhiều. Sau khi chạy, phiên chính trả lời kém đi. Cần thay đổi gì trong frontmatter?

- **A.** `argument-hint: "[thư mục]"`
- **B.** `context: fork`
- **C.** `allowed-tools: Read, Grep`
- **D.** `paths: ["**/*"]`

<details><summary>Đáp án</summary>

**B.** Skill chạy trong context riêng, phiên chính chỉ nhận kết luận. A gợi ý tham số. C nói về tool, output vẫn tràn vào phiên. D không cách ly gì.
</details>

### 10 · Domain 5
Sau ba giờ khảo sát, Claude bắt đầu nói "dự án kiểu này thường có lớp Repository", dù trước đó nó đã tìm ra lớp `LedgerStore`. Cách xử lý nào phù hợp?

- **A.** Hỏi lại cùng câu với giọng cứng rắn hơn.
- **B.** Yêu cầu Claude đọc lại toàn bộ file từ đầu trong phiên này.
- **C.** Ghi phát hiện chính ra scratchpad, `/compact`, và giao phần khảo sát dài cho subagent.
- **D.** Coi đó là kiến thức mới và cập nhật tài liệu.

<details><summary>Đáp án</summary>

**C.** Đây là dấu hiệu context xuống cấp. B nhồi thêm vào context đã đầy. D ghi lại một điều sai.
</details>

---

## Kịch bản 3: Hệ thống nghiên cứu multi-agent
*Coordinator giao việc cho các subagent: tìm web, phân tích tài liệu, tổng hợp, viết báo cáo.*

### 11 · Domain 1
Ba chủ đề con độc lập, mỗi cái mất 2 phút, nhưng tổng thời gian là 6 phút. Prompt của coordinator đã ghi "chạy song song". Log cho thấy mỗi lượt trả lời có một lệnh gọi subagent. Sửa gì?

- **A.** Gộp ba chủ đề vào một subagent.
- **B.** Giảm số tool của mỗi subagent.
- **C.** Cho các subagent gọi trực tiếp lẫn nhau.
- **D.** Để coordinator phát cả ba lệnh gọi subagent trong cùng một lượt trả lời.

<details><summary>Đáp án</summary>

**D.** Song song xảy ra khi các lệnh gọi nằm trong một lượt. A vẫn tuần tự. B không liên quan. C phá mô hình đi qua coordinator.
</details>

### 12 · Domain 1
Subagent tổng hợp viết báo cáo mượt mà nhưng không có nguồn nào, và vài số không khớp tài liệu. Prompt của nó là: "Tổng hợp kết quả nghiên cứu về pin thể rắn." Nguyên nhân gốc?

- **A.** Coordinator không đưa phát hiện và metadata nguồn vào prompt.
- **B.** Subagent tổng hợp cần thêm web search.
- **C.** Subagent dùng model quá nhỏ.
- **D.** Coordinator nên gọi subagent này hai lần.

<details><summary>Đáp án</summary>

**A.** Subagent không thừa hưởng context, nên nó viết theo kiến thức sẵn có. B tạo thêm việc sai chuyên môn. C và D không đưa được dữ liệu vào.
</details>

### 13 · Domain 1
Câu hỏi "GDP Việt Nam năm 2024 là bao nhiêu?" vẫn chạy đủ bốn subagent, mất 5 phút. Cải tiến nào đúng nhất?

- **A.** Cache câu trả lời cho mọi câu hỏi.
- **B.** Đặt thời gian tối đa 30 giây cho mỗi subagent.
- **C.** Để coordinator đánh giá độ phức tạp rồi chỉ gọi những subagent cần thiết.
- **D.** Bỏ subagent phân tích tài liệu khỏi hệ thống.

<details><summary>Đáp án</summary>

**C.** Coordinator chọn agent theo câu hỏi. B cắt ngang cả câu khó. D làm hỏng những câu cần tài liệu. A không giúp câu hỏi mới.
</details>

### 14 · Domain 5
Nguồn A nói tỷ lệ áp dụng là 22%, nguồn B nói 35%. Cả hai uy tín, cùng năm. Subagent phân tích tài liệu nên làm gì?

- **A.** Trả về 28,5% và ghi "trung bình các nguồn".
- **B.** Trả cả hai số kèm nguồn, ngày, phương pháp và đánh dấu mâu thuẫn để coordinator xử lý.
- **C.** Chọn số của nguồn được trích dẫn nhiều hơn.
- **D.** Bỏ cả hai vì không đáng tin.

<details><summary>Đáp án</summary>

**B.** Giữ nguồn và để tầng trên quyết định. A tạo ra con số không ai công bố. C giấu sự bất đồng. D mất thông tin thật.
</details>

### 15 · Domain 2
Agent viết báo cáo hay dùng `fetch_url` để mở trang quảng cáo và blog, trong khi nó chỉ cần mở lại tài liệu đã được duyệt. Thay đổi nào tốt nhất?

- **A.** Thay bằng `load_document`, chỉ nhận địa chỉ thuộc kho tài liệu đã duyệt.
- **B.** Thêm vào prompt danh sách website không nên mở.
- **C.** Cấp thêm web search để nó tìm nguồn tốt hơn.
- **D.** Bỏ mọi tool của agent viết báo cáo.

<details><summary>Đáp án</summary>

**A.** Tool ràng buộc khiến việc sai không làm được. B là nhắc nhở. C mở rộng thêm. D lấy đi cả nhu cầu hợp lệ.
</details>

---

## Kịch bản 4: Công cụ cho lập trình viên
*Agent giúp kỹ sư khám phá codebase lạ, dùng tool có sẵn và MCP server.*

### 16 · Domain 2
Cần tìm mọi nơi dùng hàm `computeTax`. Hàm này được `billing/index.ts` export lại dưới tên `calcVat`. Cách nào đủ?

- **A.** Glob `**/*computeTax*`.
- **B.** Grep `computeTax` trên toàn repo.
- **C.** Read toàn bộ file trong repo.
- **D.** Xác định mọi tên được export của hàm, rồi Grep từng tên.

<details><summary>Đáp án</summary>

**D.** Nơi gọi `calcVat` không chứa chữ `computeTax`, nên B sót. A tìm tên file. C tốn context vô ích.
</details>

### 17 · Domain 2
MCP server có tool `semantic_code_search` rất tốt, mô tả là "Searches code". Agent cứ dùng Grep. Bước đầu tiên?

- **A.** Cấm Grep.
- **B.** Viết lại mô tả: nó tìm theo ý nghĩa, trả về gì, và khi nào hơn Grep.
- **C.** Đổi sang model khác.
- **D.** Viết một bộ định tuyến chọn tool theo từ khoá.

<details><summary>Đáp án</summary>

**B.** Model chọn theo mô tả, và mô tả hiện tại không cho lý do nào. A bỏ mất một tool vẫn cần. D quá tay.
</details>

### 18 · Domain 2
Cả đội cần MCP server nội bộ, xác thực bằng token riêng của từng người. Cấu hình thế nào?

- **A.** Mỗi người tự thêm vào `~/.claude.json` theo hướng dẫn trên wiki.
- **B.** Commit `.mcp.json` chứa một token dùng chung.
- **C.** Commit `.mcp.json` tham chiếu `${INTERNAL_TOKEN}`, mỗi người đặt biến môi trường của mình.
- **D.** Ghi token vào CLAUDE.md của dự án.

<details><summary>Đáp án</summary>

**C.** Chia sẻ cấu hình, không chia sẻ bí mật. A dễ lệch giữa các máy. B và D đưa bí mật vào git.
</details>

### 19 · Domain 1
Agent đã phân tích xong module thanh toán. Bạn muốn thử hai hướng tái cấu trúc mà không để hướng này ảnh hưởng hướng kia, và không phân tích lại. Dùng gì?

- **A.** Fork phiên hiện tại thành hai nhánh.
- **B.** Hai phiên mới hoàn toàn.
- **C.** Thử lần lượt cả hai trong cùng một phiên.
- **D.** `/compact` rồi yêu cầu chọn một hướng.

<details><summary>Đáp án</summary>

**A.** Fork giữ nền phân tích chung và tách phần sau. B phải phân tích lại. C để hướng đầu ảnh hưởng hướng sau. Nhớ rằng fork không tách file, nên hai nhánh cùng sửa code thì cần worktree.
</details>

### 20 · Domain 1
Yêu cầu: "Thêm test đầy đủ cho hệ thống cũ 300 file, chưa có test." Cách chia việc nào phù hợp nhất?

- **A.** Viết test lần lượt theo thứ tự chữ cái của tên file.
- **B.** Lập trước danh sách cố định 300 việc và không đổi.
- **C.** Một prompt duy nhất yêu cầu viết toàn bộ test.
- **D.** Lập bản đồ cấu trúc, chọn vùng tác động lớn, lập kế hoạch ưu tiên và chỉnh khi lộ phụ thuộc.

<details><summary>Đáp án</summary>

**D.** Việc mở thì cần phân rã thích ứng. A bỏ qua mức độ quan trọng. B không phản ứng được với thứ vừa phát hiện. C quá rộng cho một lượt.
</details>

---

## Kịch bản 5: Claude Code trong CI/CD
*Pipeline review tự động, sinh test, phản hồi trên pull request.*

### 21 · Domain 3
Script CI cần đăng mỗi phát hiện thành một comment đúng dòng. Hiện nó tách văn bản bằng regex và hay hỏng. Cách nào đúng?

- **A.** Yêu cầu trong prompt: "luôn trả lời đúng một định dạng".
- **B.** `claude -p` với `--output-format json` và `--json-schema`.
- **C.** Viết regex chặt hơn.
- **D.** Chạy Claude chế độ tương tác và chép kết quả.

<details><summary>Đáp án</summary>

**B.** Ép hình dạng output bằng schema. A là đề nghị. C vẫn đọc văn xuôi. D không tự động được.
</details>

### 22 · Domain 4 · *chọn HAI*
Review tự động có 4 loại phát hiện. Loại "comment lỗi thời" sai 70%, ba loại kia sai dưới 5%. Dev bắt đầu bỏ qua mọi comment. Hai việc nên làm?

- **A.** Tạm tắt loại "comment lỗi thời" trong khi sửa prompt cho nó.
- **B.** Thêm câu "chỉ báo khi thật sự chắc chắn" cho cả bốn loại.
- **C.** Chỉ giữ phát hiện xuất hiện trong hai trên ba lần chạy.
- **D.** Viết tiêu chí cụ thể: chỉ báo khi comment mô tả hành vi trái với code.

<details><summary>Đáp án</summary>

**A và D.** Khôi phục niềm tin ngay, rồi sửa gốc bằng tiêu chí rõ. B không cho model thước đo nào. C bỏ mất lỗi thật chỉ thỉnh thoảng bắt được.
</details>

### 23 · Domain 1
PR đổi kiểu trả về của một hàm ở `api/`, làm hỏng nơi gọi ở `jobs/`. Hệ thống review từng file một cách độc lập và không bắt được. Thiếu gì?

- **A.** Lượt review từng file kỹ hơn.
- **B.** Model có context lớn hơn cho mỗi file.
- **C.** Một lượt tích hợp riêng xem luồng dữ liệu giữa các file.
- **D.** Quy định PR không được sửa quá 5 file.

<details><summary>Đáp án</summary>

**C.** Lỗi nằm **giữa** các file, nên không lượt đơn file nào thấy. Mô hình đầy đủ là lượt từng file cộng lượt xuyên file.
</details>

### 24 · Domain 3
Mỗi lần push thêm commit, bot đăng lại toàn bộ comment cũ. Sửa thế nào?

- **A.** Chỉ chạy review ở commit đầu tiên của PR.
- **B.** Xoá mọi comment cũ trước mỗi lần chạy.
- **C.** Giới hạn 3 comment mỗi lần.
- **D.** Đưa các phát hiện lần trước vào context, yêu cầu chỉ báo cái mới hoặc chưa được sửa.

<details><summary>Đáp án</summary>

**D.** A bỏ sót lỗi ở commit sau. B xoá cả trao đổi của dev. C cắt tuỳ tiện.
</details>

### 25 · Domain 4
Phiên Claude Code vừa viết 600 dòng được yêu cầu "tự review thật kỹ" và nói không có lỗi. Người khác tìm ra hai lỗi rõ ràng. Cải tiến nào hiệu quả nhất?

- **A.** Dùng một phiên độc lập, chỉ nhận code và tiêu chí, không nhận lý lẽ của phiên viết.
- **B.** Bật suy nghĩ lâu hơn trong cùng phiên.
- **C.** Yêu cầu cùng phiên review ba lần.
- **D.** Yêu cầu phiên đó tự chấm điểm tin cậy.

<details><summary>Đáp án</summary>

**A.** Phiên viết còn giữ các giả định của chính nó. B, C, D đều nằm trong cùng context đó.
</details>

---

## Kịch bản 6: Trích xuất dữ liệu
*Trích thông tin từ tài liệu lộn xộn, kiểm tra bằng JSON Schema, chuyển cho hệ thống sau.*

### 26 · Domain 4
Trường `payment_method` có enum `["card", "bank", "cash"]`. Hoá đơn trả bằng ví điện tử bị ghi là "card". Sửa schema thế nào?

- **A.** Đổi trường thành chuỗi tự do.
- **B.** Bỏ trường này khỏi schema.
- **C.** Thêm `"other"` kèm trường mô tả chi tiết, và `"unclear"` cho ca mập mờ.
- **D.** Thử lại cho tới khi model chọn giá trị khác.

<details><summary>Đáp án</summary>

**C.** Enum đóng ép model chọn sai. A mất khả năng thống kê. D vô ích vì không có lựa chọn đúng.
</details>

### 27 · Domain 4
Validation báo lỗi ở bốn tài liệu. Ca nào thử lại kèm lỗi cụ thể có khả năng thành công nhất?

- **A.** Mã số thuế không có trong bản scan.
- **B.** Ngày được trả là "5 tháng 3, 2026" trong khi cần `YYYY-MM-DD`.
- **C.** Tổng ghi trên giấy khác tổng các dòng.
- **D.** Phụ lục có đơn giá không được gửi kèm.

<details><summary>Đáp án</summary>

**B.** Thông tin có sẵn, chỉ sai định dạng. A và D thiếu nguồn. C là mâu thuẫn của chính tài liệu: gắn cờ cho người xem.
</details>

### 28 · Domain 4
Tài liệu tới liên tục, cam kết có kết quả trong 36 giờ. Dùng Message Batches và muốn chừa ít nhất 4 giờ dự phòng. Gom tối đa bao lâu một lần?

- **A.** 4 giờ
- **B.** 12 giờ
- **C.** 24 giờ
- **D.** 8 giờ

<details><summary>Đáp án</summary>

**D.** 36 − 24 − 4 = 8 giờ. Mười hai giờ vừa khít 36, không còn dự phòng.
</details>

### 29 · Domain 4 · *chọn HAI*
Hệ thống nhận hợp đồng, hoá đơn, biên nhận, mỗi loại một tool trích xuất. Không biết trước loại nào. Thỉnh thoảng model trả lời bằng văn xuôi. Theo exam guide, hai điều nào đúng?

- **A.** `tool_choice: "any"` bảo đảm model gọi một tool và tự chọn tool nào.
- **B.** `tool_choice: "auto"` bảo đảm luôn có output cấu trúc.
- **C.** Output đúng schema vẫn cần kiểm tra ngữ nghĩa riêng.
- **D.** Ép tool `extract_invoice` cho mọi tài liệu là cách an toàn nhất.

<details><summary>Đáp án</summary>

**A và C.** `auto` cho phép trả lời bằng chữ. D ép sai schema cho hợp đồng. Khi làm thật trên model mới, `any` trả lỗi 400: dùng structured outputs hoặc `auto` với tool `strict`.
</details>

### 30 · Domain 5
Độ chính xác chung 98% trên 50.000 tài liệu. Đội muốn bỏ người duyệt với ca có độ tin cậy trên 0,9. Cần làm gì **trước**?

- **A.** Kiểm tra độ chính xác theo từng loại tài liệu và từng trường, và hiệu chỉnh ngưỡng trên tập có nhãn.
- **B.** Lấy 100 tài liệu ngẫu nhiên từ toàn bộ rồi đọc.
- **C.** Nâng ngưỡng lên 0,95 cho chắc.
- **D.** Hỏi model xem loại tài liệu nào nó thấy khó.

<details><summary>Đáp án</summary>

**A.** Con số chung có thể che một nhóm rất kém, và điểm tin cậy chưa hiệu chỉnh thì chưa có nghĩa. B gần như không chạm tới nhóm hiếm: cần mẫu phân tầng. C đổi một con số đoán lấy một con số đoán khác.
</details>

---

## Chấm điểm

Tính theo **domain** (ghi ở đầu mỗi câu) và theo **kịch bản**.

| Domain | Câu | Đọc lại |
|---|---|---|
| 1 | 1, 2, 11, 12, 13, 19, 20, 23 | [01](01_agentic_architecture.md) |
| 2 | 3, 15, 16, 17, 18 | [02](02_tools_mcp.md) |
| 3 | 6, 7, 8, 9, 21, 24 | [03](03_claude_code.md) |
| 4 | 22, 25, 26, 27, 28, 29 | [04](04_prompt_structured_output.md) |
| 5 | 4, 5, 10, 14, 30 | [05](05_context_reliability.md) |

Sai từ hai câu trở lên trong một domain thì đọc lại bài và chạy lab tương ứng. Với mỗi câu sai, ghi lại bạn đã nhầm **dạng nào** trong bảng "Cách loại đáp án".

Quay lại [README](../README.md)
