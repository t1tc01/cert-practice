# Mục 0: Cây kiến thức

> Nhìn toàn bộ kỳ thi trong một trang, biết mỗi ý nằm ở đâu, và bấm vào là tới đúng chỗ.

**Cách dùng**
- **Mới bắt đầu:** đọc cây tổng bên dưới, rồi học [bài 0b](00_nen_tang.md). Chưa hiểu hết các nhánh cũng không sao.
- **Đang học:** mỗi dòng gồm link tới mục trong bài và **một câu cần nhớ**. Bấm vào khi câu đó còn lạ.
- **Trước khi thi:** che phần sau dấu hai chấm, tự nói ra câu cần nhớ. Dòng nào không nói được thì mở lại mục đó.

Gặp từ lạ thì tra [từ điển](tu_dien.md), hoặc xem bảng định nghĩa ở đầu mỗi bài.

## Cây tổng

```
CCDV-F
│
├─ GỐC
│  └─ 0b  Nền tảng              Model chỉ đoán chữ: không nhớ, không tự chạy gì
│
├─ XÂY AGENT
│  ├─ 1   Agents and Workflows  Chọn cách đơn giản nhất đủ dùng
│  ├─ 1b  Claude Agent SDK      Đặt luật đúng chỗ: quyền, hook, session, subagent
│  └─ 3   Claude Code           Cấu hình đúng phạm vi, chọn đúng cách mở rộng
│
├─ NỐI VỚI HỆ THỐNG
│  ├─ 2   Applications          Gọi API đúng cơ chế, xử lý lỗi theo bản chất
│  └─ 8   Tools and MCP         Mô tả tool cho rõ, nối hệ thống theo chuẩn chung
│
├─ LÀM CHO TỐT VÀ RẺ
│  ├─ 6   Prompt and Context    Đưa đúng thứ vào context, bỏ thứ thừa
│  ├─ 5   Model Selection       Chọn model theo từng bước, tối ưu chỗ tốn nhất
│  └─ 4   Eval and Debugging    Đo trước khi kết luận, tìm lớp gây lỗi
│
├─ GIỮ AN TOÀN
│  └─ 7   Security and Safety   Giả định model sẽ bị lừa, giới hạn thiệt hại
│
└─ LUYỆN THI                    Dạng đề, đề theo mảng, đề trộn, từ điển
```

Các nhánh dưới đây xếp theo số để dễ tra.

---

## 0b. Nền tảng

Bài đầy đủ: [00_nen_tang](00_nen_tang.md)

- **Model**
  - [Model là gì](00_nen_tang.md#1-model-là-gì): đoán phần tiếp theo, nên có thể sai mà vẫn trôi chảy.
  - [Token](00_nen_tang.md#2-token): đơn vị của tiền, giới hạn và thời gian.
  - [Context](00_nen_tang.md#3-context-window-và-context): thứ gì không đưa vào thì model không biết.
- **Gọi API**
  - [Request và response](00_nen_tang.md#4-api-request-response): `content` là danh sách khối, không phải một chuỗi.
  - [Role và system prompt](00_nen_tang.md#5-role-turn-system-prompt): `system` là chỉ dẫn của bạn, `user` là thứ gửi vào.
  - [Stateless](00_nen_tang.md#6-stateless-api-không-nhớ-gì): app phải gửi lại lịch sử ở mỗi lần gọi.
- **Cách suy nghĩ khi giải đề**
  - [Từ một lần gọi tới agent](00_nen_tang.md#7-từ-một-lần-gọi-tới-agent): workflow thì code quyết định bước tiếp, agent thì model quyết định.
  - [Tất định và xác suất](00_nen_tang.md#8-tất-định-và-xác-suất-trục-xương-sống-của-kỳ-thi): việc phải đúng mọi lần thì để code lo.
  - [Bốn câu hỏi giải đề](00_nen_tang.md#9-bốn-câu-hỏi-giải-hầu-hết-câu-tình-huống): lớp nào, nguyên nhân hay triệu chứng, đơn giản hơn không, cưỡng chế chưa.

## 1. Agents and Workflows

Bài đầy đủ: [01_agents_workflows](01_agents_workflows.md)

- **Chọn thiết kế**
  - [Kiến trúc](01_agents_workflows.md#2-chọn-kiến-trúc): một lần gọi → workflow → agent, dừng ở cái đầu tiên đủ dùng.
  - [Năm mẫu workflow](01_agents_workflows.md#các-mẫu-workflow-nên-thuộc): nối chuỗi, phân luồng, song song, chia việc động, sinh rồi chấm.
  - [Nơi chạy](01_agents_workflows.md#3-chọn-runtime): thiếu người làm hạ tầng thì managed, dữ liệu không được rời mạng thì tự host.
  - [Claude Managed Agents](01_agents_workflows.md#claude-managed-agents-năm-điều-hay-bị-hỏi): lịch sử mặc định ở phía Anthropic; mất kết nối thì đọc lại lịch sử event.
- **Chạy cho đúng**
  - [Vòng lặp](01_agents_workflows.md#4-vòng-lặp-đúng): tiếp tục khi `tool_use`, xong khi `end_turn`, giới hạn cứng nằm ở harness.
  - [Hook dạng lệnh shell](01_agents_workflows.md#5-hook): exit 2 thì chặn, exit 1 thì tool vẫn chạy.
  - [Chẩn đoán](01_agents_workflows.md#6-bảng-chẩn-đoán): gọi tên pattern còn thiếu, đừng tăng số lượt.
- **Luyện:** [đề mảng 1](de_mang_1.md) · [câu B1–B2](luyen_tap.md#b1-agents-điều-tra-mở) · [lab agent](../lab_agents_workflows/README.md) · [lab bám đề 1.4](../lab_de_thi/huong_dan/mang_1.md)

## 1b. Claude Agent SDK

Bài đầy đủ: [01b_agent_sdk](01b_agent_sdk.md)

- **Quyền**
  - [Sáu bước xét](01b_agent_sdk.md#2-quyền-sáu-bước-xét-một-lệnh-gọi): `allowed_tools` là duyệt sẵn, không phải giới hạn.
  - [Tool tự viết](01b_agent_sdk.md#tool-tự-viết-mcp-server-ngay-trong-process): bọc hàm thành MCP server trong process; tự liệt kê `tools` thì nhớ có `Skill`.
  - [Bẫy dấu `*`](01b_agent_sdk.md#bẫy-dấu--duyệt-sẵn-luôn-cả-tool-nguy-hiểm): `mcp__server__*` duyệt sẵn mọi tool của server, nên callback không chạy.
  - [Chọn cơ chế](01b_agent_sdk.md#chọn-cơ-chế): muốn cấm thì dùng `disallowed_tools`, muốn soi tham số thì dùng hook.
- **Hook**
  - [Chọn sự kiện](01b_agent_sdk.md#chọn-sự-kiện): `PreToolUse` để ngăn, `PostToolUse` để ghi việc đã xong.
  - [Năm bẫy](01b_agent_sdk.md#năm-bẫy-của-hook): matcher so tên tool, trả `{}` là không có ý kiến, hook hỏng thì mặc định cho qua.
- **Vòng đời một lần chạy**
  - [Kết quả cuối](01b_agent_sdk.md#4-kết-thúc-một-lần-chạy): đọc `subtype` trước khi dùng `result`.
  - [Session](01b_agent_sdk.md#5-session-giữ-hội-thoại): nhiều khách thì lưu `session_id` của từng người và dùng `resume`.
  - [Khi bị tóm tắt](01b_agent_sdk.md#khi-context-bị-tóm-tắt): luật để ở `CLAUDE.md`, tiến độ ghi ra đĩa.
- **Subagent**
  - [Nhận được gì](01b_agent_sdk.md#nó-nhận-được-gì): không thấy hội thoại của agent chính.
  - [Đặt đúng trường](01b_agent_sdk.md#đặt-đúng-thứ-vào-đúng-trường): `description` là khi nào giao, `prompt` là luôn làm thế nào, `tools` là được làm gì.
  - [Khi nào nên dùng](01b_agent_sdk.md#khi-nào-nên-và-không-nên-dùng): đọc nhiều trả ít, hoặc các phần độc lập.
  - [Điều phối](01b_agent_sdk.md#điều-phối-nhiều-subagent): kết quả dài thì ghi ra file, trả đường dẫn kèm tóm tắt.
- **Tra nhanh:** [từ triệu chứng tới chỗ sửa](01b_agent_sdk.md#7-đọc-triệu-chứng-tìm-chỗ-sửa)
- **Luyện:** [đề mảng 1](de_mang_1.md) · [lab bám đề 1.1–1.3](../lab_de_thi/huong_dan/mang_1.md)

## 2. Applications and Integration

Bài đầy đủ: [02_applications_integration](02_applications_integration.md)

- **A. Cơ chế Messages API**
  - [`stop_reason`](02_applications_integration.md#bảng-stop_reason-đầy-đủ): đọc trường này trước khi dùng `content`.
  - [API không tự làm hộ](02_applications_integration.md#api-không-tự-làm-hộ-bạn): không nhớ hội thoại, không chạy client tool, không giữ thứ tự batch.
  - [Chỉ dẫn giữa hội thoại](02_applications_integration.md#thêm-chỉ-dẫn-giữa-hội-thoại): chèn message `role: "system"` ở cuối để giữ cache.
  - [SDK hay HTTP thẳng](02_applications_integration.md#dùng-sdk-hay-gọi-http-thẳng): SDK lo header, retry, phân trang; không làm câu trả lời khác đi.
  - [Batch](02_applications_integration.md#batch-huỷ-hết-hạn-và-lưu-kết-quả): huỷ rồi vẫn đọc được phần đã xong, kết quả giữ 29 ngày.
  - [Streaming](02_applications_integration.md#đọc-luồng-streaming): gom từng mảnh, thấy `message_stop` mới là đủ.
  - [Vòng lặp tool](02_applications_integration.md#vòng-lặp-tool-bốn-luật-hay-sai): trả mọi `tool_result` trong một user message ngay sau đó.
  - [`tool_use` bị cắt](02_applications_integration.md#tool_use-bị-cắt-ngang-đừng-chạy): gặp `max_tokens` thì bỏ khối dở, gọi lại với trần cao hơn.
  - [Server tool lẫn client tool](02_applications_integration.md#gọi-server-tool-và-client-tool-trong-cùng-một-lượt): chỉ chạy khối `tool_use`, Anthropic tự chạy `server_tool_use`.
  - [`tool_choice`](02_applications_integration.md#tool_choice): ép tool thì mất phần chữ, và nhiều model mới không cho ép.
  - [Idempotency key](02_applications_integration.md#tool-có-tác-dụng-phụ-idempotency-key): backend tạo key, không để model điền.
  - [Ép schema](02_applications_integration.md#ép-schema-hai-chỗ-khác-nhau): `output_config.format` cho câu trả lời, `strict` cho tham số tool.
  - [Trích dẫn và từng trường](02_applications_integration.md#vừa-cần-trích-dẫn-vừa-cần-từng-trường): citations không đi cùng schema; cần citations thì xin mỗi trường một dòng.
  - [Web search theo tên miền](02_applications_integration.md#web-search-chỉ-cho-đọc-các-trang-được-phép): chỉ nhận nguồn chính thức thì đặt `allowed_domains`, đừng dặn trong prompt.
  - [Web fetch](02_applications_integration.md#web-fetch-url-phải-có-sẵn-trong-hội-thoại): URL chỉ nằm trong system prompt thì bị từ chối.
  - [Nhiều ảnh](02_applications_integration.md#gửi-nhiều-ảnh): muốn so sánh thì gửi chung một request, mỗi ảnh một khối có nhãn.
  - [PDF](02_applications_integration.md#gửi-pdf): mỗi file một khối `document` có tên, quá 600 trang thì chia theo chương.
- **B. Ranh giới ứng dụng**
  - [Cái gì được đi qua](02_applications_integration.md#b-ranh-giới-ứng-dụng): chỉ gửi trường cần thiết, lịch sử giữ ở server, trường có thể thiếu thì cho phép `null`.
  - [Đặt gì ở đâu](02_applications_integration.md#thứ-gì-đặt-ở-đâu-trong-request): chính sách ở `system`, quyền ở code, model không đọc `metadata`.
  - [Dữ liệu của ai](02_applications_integration.md#dữ-liệu-của-ai-thì-người-đó-thấy): kiểm tra quyền theo người đăng nhập, không theo mã khó đoán.
  - [Chờ người duyệt](02_applications_integration.md#việc-cần-người-bấm-duyệt): vẫn trả `tool_result` nói rõ là đang chờ.
  - [Từ claude.ai sang API](02_applications_integration.md#từ-claudeai-sang-api): chỉ dẫn, tài liệu và tool không đi theo.
- **C. Cấu hình và SDLC**
  - [Vòng đời](02_applications_integration.md#vòng-đời-một-ứng-dụng-ai): yêu cầu → thiết kế → xây dựng → vận hành → ngừng.
  - [Phát hành prompt](02_applications_integration.md#phát-hành-và-theo-dõi-prompt): phiên bản bất biến, canary có ngưỡng quay lui, chấm mẫu thật mỗi ngày.
  - [Năm nguyên tắc](02_applications_integration.md#năm-nguyên-tắc): ghim phiên bản model, coi prompt là code, CI chạy eval.
  - [Cấu hình cho cả đội](02_applications_integration.md#cấu-hình-claude-code-cho-cả-đội): CI chưa trust thì bỏ qua allow rule, deny rule và hook vẫn có hiệu lực.
- **D. Khả năng chống chịu**
  - [Bảng lỗi](02_applications_integration.md#bảng-lỗi): retry 429 và 5xx, không retry các lỗi 4xx khác.
  - [Nhân số lần thử](02_applications_integration.md#bẫy-nhân-số-lần-thử): SDK đã retry sẵn 2 lần, chỉ giữ một lớp retry.
  - [200 chưa phải thành công](02_applications_integration.md#streaming-200-chưa-phải-là-thành-công): giữa luồng vẫn có thể có `event: error`.
  - [Lần sinh dài](02_applications_integration.md#lần-sinh-dài): có người chờ thì streaming, không ai chờ thì batch.
  - [Rate limit](02_applications_integration.md#rate-limit-và-trần-chi-tiêu): tính theo tổ chức, đọc cache không tính; hết trần chi tiêu thì ngừng retry.
  - [Nơi chạy](02_applications_integration.md#dữ-liệu-ở-nước-nào-chạy-trên-nền-nào): `inference_geo`, và những thứ Bedrock không có.
  - [Files API](02_applications_integration.md#files-api): `.docx` và `.xlsx` phải chuyển đổi trước, không nhận `file_id` từ người dùng cuối.
- **Luyện:** [đề mảng 2](de_mang_2.md) · [câu A1–A8](luyen_tap.md#a1-tool-call-bị-cắt-giữa-chuỗi) · [câu B3–B4](luyen_tap.md#b3-integration-lỗi-429) · [lab Messages API](../lab_messages_api/README.md) · [lab ranh giới](../lab_app_boundary/README.md) · [lab offline 1–2](../lab_offline/README.md) · [lab bám đề 2.1–2.4](../lab_de_thi/huong_dan/mang_2.md)

## 3. Claude Code

Bài đầy đủ: [03_claude_code](03_claude_code.md)

- **Cấu hình**
  - [`CLAUDE.md`](03_claude_code.md#2-claudemd-context-thường-trực): là lời đề nghị, giữ dưới 200 dòng.
  - [File nào được nạp](03_claude_code.md#file-nào-được-nạp-khi-bạn-mở-phiên-ở-một-thư-mục-con): từ chỗ đứng trở lên thì nạp ngay, bên dưới thì chờ đụng tới file.
  - [Settings](03_claude_code.md#3-settings-và-thứ-tự-ưu-tiên): managed cao nhất, luật quyền xét deny → ask → allow.
  - [Settings không có tác dụng](03_claude_code.md#sửa-settings-mà-không-thấy-đổi): xem `/status`; JSON không có ghi chú; `model` chỉ đọc lúc mở phiên.
  - [Chọn model](03_claude_code.md#chọn-model-cho-phiên-và-cho-cả-đội): `/model` → `--model` → `ANTHROPIC_MODEL` → settings.
  - [Chính sách công ty](03_claude_code.md#chính-sách-cho-cả-công-ty): phiên cloud và laptop cần hai đường phát khác nhau.
  - [Permission mode](03_claude_code.md#4-permission-mode): `bypassPermissions` chỉ dùng trong môi trường cô lập.
  - [Nhầm về quyền](03_claude_code.md#bốn-chỗ-hay-nhầm-về-quyền): repo không tự nới quyền cho mình được; không bao giờ được làm thì `deny`, không phải `ask`.
- **Vận hành**
  - [Headless và CI](03_claude_code.md#5-headless-và-ci): `claude -p` với quyền hẹp qua `--allowedTools`.
  - [Dừng một lần chạy](03_claude_code.md#dừng-một-lần-chạy): SIGTERM thoát với mã 143 và không có kết quả.
  - [GitHub Actions](03_claude_code.md#github-actions): có `prompt` thì tự chạy, không có thì chờ `@claude`.
  - [Phiên dài](03_claude_code.md#6-quản-lý-phiên-dài): lịch sử còn ích thì `/compact`, việc khác hoặc toàn lần thử sai thì `/clear`.
  - [Thử hướng khác](03_claude_code.md#thử-hướng-khác-hoặc-quay-lại): `--fork-session` giữ phiên gốc; `/rewind` không lấy lại được file chỉ bị Bash đổi.
  - [Nhiều phiên cùng lúc](03_claude_code.md#chạy-nhiều-phiên-cùng-lúc): mỗi phiên một worktree, `.worktreeinclude` chép `.env` sang.
  - [Máy mình hay cloud](03_claude_code.md#máy-của-tôi-hay-cloud): phiên cloud chỉ thấy thứ đã commit.
- **Mở rộng**
  - [Chọn cơ chế](03_claude_code.md#7-chọn-cơ-chế-mở-rộng): mỗi lần phải xảy ra → hook, thỉnh thoảng mới dùng → skill, hệ thống ngoài → MCP.
  - [Skill và slash command](03_claude_code.md#skill-và-slash-command): quy trình có tác dụng phụ thì chỉ để người gọi.
  - [Viết hook dạng lệnh](03_claude_code.md#viết-hook-dạng-lệnh-cho-đúng): `exit 2` mới chặn, `exit 1` là hook hỏng và lệnh vẫn chạy.
  - [Output style](03_claude_code.md#output-style-đổi-cách-nói-không-đổi-việc-làm): đổi cách nói của mọi câu trả lời, không cưỡng chế được.
  - [Hook dùng model](03_claude_code.md#hook-dùng-model-để-phán-đoán): `type: "prompt"` cho việc cần phán đoán, như "đã xong hết chưa".
  - [Viết skill](03_claude_code.md#viết-skill-cho-đúng): không được gọi thì sửa `description`.
  - [Plugin](03_claude_code.md#plugin): marketplace bên thứ ba mặc định không tự cập nhật; chỉ `plugin.json` nằm trong `.claude-plugin/`.
- **Luyện:** [đề mảng 3](de_mang_3.md) · [câu B5–B7](luyen_tap.md#b5-claude-code-quy-trình-phát-hành) · [lab hook thật](../lab_agents_workflows/04_claude_code_hooks/README.md) · [lab bám đề 3.1–3.3](../lab_de_thi/huong_dan/mang_3.md)

## 4. Eval, Testing, and Debugging

Bài đầy đủ: [04_eval_testing_debugging](04_eval_testing_debugging.md)

- **Đo**
  - [Vì sao cần eval](04_eval_testing_debugging.md#1-vì-sao-cần-eval): không có số thì "tốt hơn" chỉ là cảm giác.
  - [Precision và recall](04_eval_testing_debugging.md#3-precision-recall-và-bẫy-accuracy): sợ bỏ sót thì nhìn recall, sợ báo oan thì nhìn precision.
  - [Đo đúng điều bạn sợ](04_eval_testing_debugging.md#số-đo-phải-đúng-điều-bạn-sợ): điểm chung che mất nhóm đang hỏng.
  - [Quy trình](04_eval_testing_debugging.md#4-quy-trình-eval): đổi một thứ, chạy lại toàn bộ, so theo từng category.
  - [Cải thiện một nhóm](04_eval_testing_debugging.md#cải-thiện-một-nhóm-mà-không-làm-hỏng-nhóm-khác): cập nhật bộ eval theo câu hỏi thật, sửa prompt, đo lại mọi nhóm.
  - [Bộ câu hỏi](04_eval_testing_debugging.md#bộ-câu-hỏi-giống-việc-thật-đủ-hai-phía): có cả ca phải làm và ca không được làm.
  - [Rò rỉ dữ liệu](04_eval_testing_debugging.md#rò-rỉ-dữ-liệu-có-hai-đường): sửa prompt theo ca sai mười lần cũng là rò rỉ.
  - [Capability và regression](04_eval_testing_debugging.md#capability-và-regression-hai-bộ-hai-việc): một bộ để leo, một bộ để giữ.
  - [Chạy mấy lần](04_eval_testing_debugging.md#một-ca-chạy-mấy-lần): pass@k là có một lần đúng, pass^k là lần nào cũng đúng.
  - [So sánh công bằng](04_eval_testing_debugging.md#so-sánh-hai-phiên-bản-cho-công-bằng): cùng rubric, cùng judge, đổi một thứ.
  - [Eval trong CI](04_eval_testing_debugging.md#đưa-eval-vào-ci-rồi-vẫn-đọc-hội-thoại-thật): tụt điểm thì chặn merge.
- **Chấm**
  - [Cách chấm](04_eval_testing_debugging.md#5-chọn-cách-chấm): code trước, rồi tới judge, rồi tới người.
  - [Grader theo từng yêu cầu](04_eval_testing_debugging.md#chọn-grader-theo-từng-yêu-cầu-không-theo-cả-bài): đếm từ thì dùng code, giọng điệu thì dùng judge.
  - [Xác thực judge](04_eval_testing_debugging.md#judge-cũng-là-model-cần-được-xác-thực): lấy trung bình nhiều lần chỉ giảm nhiễu, không giảm bias.
  - [Chấm agent bằng trace](04_eval_testing_debugging.md#6-kiểm-thử-agent-bằng-trace): kiểm tra việc đã làm, không chỉ câu trả lời cuối.
  - [Kết quả, không phải con đường](04_eval_testing_debugging.md#chấm-kết-quả-cuối-đừng-chấm-con-đường): hỏi database, không hỏi agent.
- **Tìm lỗi**
  - [Chẩn đoán](04_eval_testing_debugging.md#7-chẩn-đoán-failure-mode): trước tiên xem model thực sự nhận được gì.
  - [Bảng triệu chứng](04_eval_testing_debugging.md#bảng-tra-triệu-chứng--chỗ-hỏng): đọc `stop_reason` trước khi đọc nội dung.
  - [Mã lỗi hay đánh lừa](04_eval_testing_debugging.md#mã-lỗi-hay-đánh-lừa): 400 cũng có thể là hết trần chi tiêu.
- **Luyện:** [đề mảng 4](de_mang_4.md) · [câu B8–B9](luyen_tap.md#b8-eval-prompt-mới) · [lab offline 3–4](../lab_offline/README.md) · [lab bám đề 4.1–4.4](../lab_de_thi/huong_dan/mang_4.md)

## 5. Model Selection and Optimization

Bài đầy đủ: [05_model_selection_optimization](05_model_selection_optimization.md)

- **Cách model sinh chữ**
  - [Đếm token](05_model_selection_optimization.md#token-và-đếm-token): đếm lại cho đúng model đích.
  - [Ngân sách context](05_model_selection_optimization.md#ngân-sách-context-đếm-cả-request): system, tool, ảnh, lịch sử cộng chỗ cho output phải vừa cửa sổ.
  - [Sampling](05_model_selection_optimization.md#sampling): temperature 0, cache hay ghim model đều không cho kết quả giống hệt.
  - [Thinking và effort](05_model_selection_optimization.md#thinking-và-effort): thinking tính tiền như output và nằm trong `max_tokens`.
  - [Thinking theo từng model](05_model_selection_optimization.md#thinking-theo-từng-model): Haiku 4.5 dùng `budget_tokens`, model mới dùng `adaptive`.
  - [Đọc response có thinking](05_model_selection_optimization.md#đọc-response-có-thinking): chọn khối theo `type`; thinking bị ẩn vẫn tính tiền.
  - [Bị cắt vì thinking](05_model_selection_optimization.md#bị-cắt-vì-thinking-tăng-trần-hay-hạ-effort): cần nhanh thì hạ effort, cần nghĩ sâu thì tăng `max_tokens`.
  - [Ba loại giới hạn token](05_model_selection_optimization.md#ba-thứ-dễ-nhầm-khi-nói-về-giới-hạn-token): chỉ `max_tokens` là trần cứng.
- **Chọn model**
  - [Chọn tier](05_model_selection_optimization.md#2-chọn-tier-model): theo từng bước, dựa vào ràng buộc quyết định.
  - [Đề chưa rõ mục tiêu](05_model_selection_optimization.md#khi-đề-không-nói-ràng-buộc-nào-quan-trọng-nhất): hỏi ngưỡng chất lượng, độ trễ, ngân sách trước.
  - [Bắt đầu từ đâu](05_model_selection_optimization.md#bắt-đầu-thử-từ-đâu): từ rẻ lên hoặc từ mạnh xuống; thử đổi effort trước khi đổi tier.
  - [Tiền trên mỗi việc xong](05_model_selection_optimization.md#rẻ-mỗi-request-chưa-chắc-rẻ-mỗi-việc): model rẻ mà phải chạy lại nhiều thì vẫn đắt.
  - [Kết hợp nhiều model](05_model_selection_optimization.md#kết-hợp-nhiều-model): chia theo bước, routing, advisor tool.
  - [Cần nhanh hơn](05_model_selection_optimization.md#khi-cần-nhanh-hơn): phân biệt chữ đầu tiên (TTFT) với tốc độ sinh (fast mode).
  - [Lên phiên bản mới](05_model_selection_optimization.md#phát-hành-phiên-bản-mới): giữ nguyên prompt, chạy eval, triển khai từng phần.
  - [Model bị khai tử](05_model_selection_optimization.md#model-bị-khai-tử): báo trước ít nhất 60 ngày, thử bản thay thế ngay.
  - [Chuyển model](05_model_selection_optimization.md#chuyển-sang-model-mới-thứ-gì-sẽ-hỏng): prefill, sampling, `budget_tokens`, ép tool là các chỗ hay bị 400.
- **Giảm chi phí**
  - [Tối ưu chi phí](05_model_selection_optimization.md#3-tối-ưu-chi-phí): đọc `usage` trước, xử lý nguồn tốn nhất trước.
  - [Chọn đòn bẩy](05_model_selection_optimization.md#chọn-đòn-bẩy-nào): token nào tốn nhất, có ai chờ không, rồi mới chọn cache, batch, hạ tier hay viết ngắn lại.
  - [Điều tra hoá đơn](05_model_selection_optimization.md#dự-báo-và-điều-tra-hoá-đơn): Usage and Cost API theo workspace, log `usage` theo tính năng.
  - [Prompt caching](05_model_selection_optimization.md#4-prompt-caching-từ-gốc): khớp prefix từng byte, thứ ổn định đặt trước.
  - [Đặt breakpoint](05_model_selection_optimization.md#đặt-breakpoint): ở cuối phần ổn định, phần hay đổi nằm phía sau.
  - [Chọn TTL](05_model_selection_optimization.md#chọn-ttl-theo-khoảng-cách-giữa-hai-request): cách nhau 5 phút tới 1 giờ thì dùng `ttl: "1h"`.
  - [Kẻ phá cache](05_model_selection_optimization.md#kẻ-phá-cache-thầm-lặng): thời gian ở đầu prompt, đổi bộ tool, đổi model.
  - [Đọc bệnh từ `usage`](05_model_selection_optimization.md#đọc-bệnh-từ-usage): ghi hoài mà không đọc là prefix đổi hoặc quá TTL.
- **Luyện:** [đề mảng 5](de_mang_5.md) · [câu B10–B12](luyen_tap.md#b10-model-test-không-ổn-định) · [lab offline 5](../lab_offline/README.md) · [lab bám đề 5.1–5.3](../lab_de_thi/huong_dan/mang_5.md)

## 6. Prompt and Context Engineering

Bài đầy đủ: [06_prompt_context_engineering](06_prompt_context_engineering.md)

- **Context**
  - [Phiên dài](06_prompt_context_engineering.md#2-quản-lý-context-cho-phiên-dài): xoá output tool cũ, tóm tắt lịch sử, đưa luật ra khỏi chat.
  - [Tìm đúng thứ gây lỗi](06_prompt_context_engineering.md#tìm-đúng-thứ-gây-lỗi-trước-khi-dọn): xem thứ gì chiếm chỗ nhiều nhất rồi mới chọn cách dọn.
  - [Xoá bằng API](06_prompt_context_engineering.md#xoá-output-tool-cũ-bằng-api): kết quả tool cũ và thinking cũ, ghi lại điều cần nhớ trước khi xoá.
- **Prompt**
  - [Cấu trúc](06_prompt_context_engineering.md#cấu-trúc): tài liệu dài đặt trước, câu hỏi đặt sau.
  - [Sửa theo bằng chứng](06_prompt_context_engineering.md#sửa-prompt-theo-bằng-chứng): gỡ chỉ dẫn mâu thuẫn trước khi thêm chữ.
  - [Bảy lỗi viết prompt](06_prompt_context_engineering.md#bảy-lỗi-viết-prompt-hay-gặp-trong-đề): nói điều cần làm kèm lý do, đừng chỉ cấm.
  - [Ví dụ mẫu](06_prompt_context_engineering.md#ví-dụ-mẫu-dạy-cả-thứ-bạn-không-định-dạy): model chép cả điểm giống nhau vô tình.
  - [Chữ nào đặt ở đâu](06_prompt_context_engineering.md#chữ-nào-đặt-ở-đâu): luật ở `system`, chữ của người dùng ở trong thẻ.
  - [Input không tin cậy](06_prompt_context_engineering.md#input-không-tin-cậy): escape rồi mới chèn vào thẻ.
- **Output**
  - [Structured output](06_prompt_context_engineering.md#4-structured-output-và-parse-phòng-thủ): schema đúng hình dạng, không đảm bảo đúng sự thật.
  - [Đúng schema chưa phải đúng sự thật](06_prompt_context_engineering.md#đúng-schema-giống-nhau-và-đúng-sự-thật-là-ba-chuyện-khác-nhau): đối chiếu với hệ thống thật, việc rủi ro thì có người duyệt.
  - [Không có structured outputs](06_prompt_context_engineering.md#nền-tảng-không-có-structured-outputs-viết-prompt-thế-nào): ghi schema vào prompt và dặn chỉ trả về object.
  - [Parse phòng thủ](06_prompt_context_engineering.md#khi-buộc-phải-parse-văn-bản-tự-do): hỏng thì báo lỗi to, không thay bằng số 0.
- **Neo vào nguồn**
  - [Grounding](06_prompt_context_engineering.md#5-grounding-và-trích-nguồn): trích đoạn trước, trả lời sau, cho phép "không tìm thấy".
  - [Trích dẫn rộng hay hẹp](06_prompt_context_engineering.md#trích-dẫn-rộng-hay-hẹp-là-do-cách-chia-khối): khối nguồn ngắn thì trích dẫn hẹp.
  - [Retrieval tìm sót](06_prompt_context_engineering.md#retrieval-tìm-sót-bốn-cách-sửa-cho-bốn-nguyên-nhân): thêm bối cảnh, BM25, rerank, hoặc hỏi thẳng hệ thống đang chạy.
  - [Full-context hay retrieval](06_prompt_context_engineering.md#full-context-hay-retrieval): nhỏ và ổn định thì đưa hết kèm cache, lớn và đổi nhanh thì truy xuất.
- **Luyện:** [đề mảng 6](de_mang_6.md) · [câu B13–B14](luyen_tap.md#b13-prompt-edge-case) · [lab offline 6–7](../lab_offline/README.md) · [lab bám đề 6.1–6.4](../lab_de_thi/huong_dan/mang_6.md)

## 7. Security and Safety

Bài đầy đủ: [07_security_safety](07_security_safety.md)

- **Prompt injection**
  - [Vì sao prompt không đủ](07_security_safety.md#2-vì-sao-injection-không-thể-sửa-hết-bằng-prompt): hãy hỏi "nếu bị lừa, nó làm được gì tệ nhất?".
  - [Bộ ba nguy hiểm](07_security_safety.md#bộ-ba-nguy-hiểm): dữ liệu nhạy cảm, nội dung lạ, kênh gửi ra ngoài. Gỡ một là cắt được đường.
  - [Nội dung lạ đặt ở `tool_result`](07_security_safety.md#đặt-nội-dung-lạ-vào-tool_result): không nối vào `system`, kể cả khi đã bọc thẻ.
  - [Các lớp phòng thủ](07_security_safety.md#các-lớp-phòng-thủ): bớt tool, người duyệt và allowlist host là tất định.
  - [Chỉ dẫn của mình](07_security_safety.md#chỉ-dẫn-của-bạn-thì-đặt-ở-đâu): đừng nhét vào `tool_result`.
  - [Màn lọc](07_security_safety.md#màn-lọc-trước-khi-model-chính-đọc): lọc hỏng hoặc bị từ chối thì coi là nghi ngờ.
- **Guardrail**
  - [Thứ tự từ mạnh tới yếu](07_security_safety.md#3-guardrail-tất-định): gỡ khả năng → quyền hẹp → sandbox → deny hoặc hook → người duyệt.
  - [Subagent](07_security_safety.md#subagent): mỗi subagent chỉ có tool nó cần.
  - [Luật trong hàm xử lý tool](07_security_safety.md#đặt-luật-trong-chính-hàm-xử-lý-tool): khách là ai lấy từ phiên đăng nhập, không lấy từ model.
  - [Memory tool](07_security_safety.md#memory-tool-chặn-đường-dẫn-ra-ngoài-thư-mục): đổi ra đường dẫn thật rồi mới so.
  - [Khoá Claude Code](07_security_safety.md#khoá-claude-code-cho-cả-công-ty): deny so chữ của lệnh, sandbox chặn ở hệ điều hành.
  - [Web, MCP, skill của người khác](07_security_safety.md#agent-đọc-web-mcp-và-skill-của-người-khác): tắt hết rồi bật từng tool; đọc và ghim phiên bản skill.
- **Khoá và quyền**
  - [Giữ key ở đâu](07_security_safety.md#kiến-trúc-đúng): ở proxy phía server, không nằm trong app của người dùng.
  - [Quy tắc cho key](07_security_safety.md#quy-tắc): tách theo môi trường và dịch vụ, xoay vòng theo lịch, theo dõi mức dùng.
  - [Không cần key](07_security_safety.md#có-cách-nào-không-cần-key-không): CI dùng WIF, app iOS dùng App Attest.
  - [Proxy gắn credential](07_security_safety.md#agent-dùng-credential-mà-không-nhìn-thấy-nó): agent không bao giờ thấy key.
  - [Đổi key](07_security_safety.md#đổi-key-mà-không-ngắt-dịch-vụ): tạo, triển khai, kiểm tra, rồi mới xoá.
  - [Khi key bị lộ](07_security_safety.md#khi-key-bị-lộ): thu hồi ngay, dọn lịch sử git là việc phụ.
- **Dữ liệu và phát hành**
  - [Dữ liệu của khách](07_security_safety.md#dữ-liệu-của-khách-gửi-ít-tách-riêng): che trước khi gửi, tra quyền với file ở server.
  - [Phát hành an toàn](07_security_safety.md#phát-hành-thay-đổi-về-an-toàn): canary có ngưỡng riêng cho nhóm ca tấn công.
- **Luyện:** [đề mảng 7](de_mang_7.md) · [câu B15–B16](luyen_tap.md#b15-security-agent-đọc-web) · [lab offline 8](../lab_offline/README.md) · [lab bám đề 7.1–7.4](../lab_de_thi/huong_dan/mang_7.md)

## 8. Tools and MCP

Bài đầy đủ: [08_tools_mcp](08_tools_mcp.md)

- **Thiết kế tool**
  - [Mô tả tool](08_tools_mcp.md#2-thiết-kế-tool): model chỉ dựa vào tên, mô tả và schema để chọn.
  - [Tool chạy ở đâu](08_tools_mcp.md#tool-chạy-ở-đâu-ba-nhóm): server tool chạy phía Anthropic, không thấy mạng nội bộ của bạn.
  - [Đừng cắt mô tả](08_tools_mcp.md#đừng-cắt-mô-tả-để-tiết-kiệm-token): ít nhất 3–4 câu; schema và ví dụ không nói được khi nào nên gọi.
  - [Kết quả](08_tools_mcp.md#định-hình-kết-quả): lọc ngay ở tool, trả về phần nhỏ nhất đủ để làm bước tiếp, luôn kèm mã.
  - [Ví dụ tham số](08_tools_mcp.md#thêm-ví-dụ-tham-số-bằng-input_examples): chữa sai định dạng, không chữa chọn nhầm tool.
  - [Kiểu tham số](08_tools_mcp.md#tham-số-chọn-kiểu-đúng-và-đừng-hỏi-thứ-code-đã-biết): tiền là số, giới hạn nằm trong code, thứ code tra được thì không hỏi model.
  - [Quá nhiều tool](08_tools_mcp.md#quá-nhiều-tool-gộp-đặt-tiền-tố-rồi-mới-tới-tool-search): gộp, đặt tiền tố, rồi tool search; `defer_loading` không phải khoá.
  - [Gọi tool bằng code](08_tools_mcp.md#để-claude-gọi-tool-bằng-code): lặp nhiều mục mà chỉ kết quả cuối vào context.
  - [Có tool mà không gọi](08_tools_mcp.md#claude-có-tool-mà-không-chịu-gọi): dặn trong system prompt.
  - [Tên dễ hiểu, hai mức chi tiết](08_tools_mcp.md#tên-dễ-hiểu-và-hai-mức-chi-tiết): trả tên thay vì mã lạ, thêm `concise` và `detailed`.
  - [Báo lỗi](08_tools_mcp.md#lỗi-có-thể-hành-động): nói rõ sai gì và làm gì tiếp, không trả stack trace.
  - [An toàn](08_tools_mcp.md#an-toàn): tham số do model điền là input không tin cậy.
- **MCP**
  - [Host, client, server](08_tools_mcp.md#một-host-mỗi-server-một-client): host tạo một client cho mỗi server, kể cả server stdio.
  - [Ba primitive](08_tools_mcp.md#ba-primitive-phân-biệt-bằng-ai-điều-khiển): tool do model gọi, resource do app đính kèm, prompt do người dùng chọn.
  - [Tool hay prompt](08_tools_mcp.md#claude-tự-chạy-việc-mà-chỉ-người-mới-nên-bắt-đầu): việc chỉ người mới được khởi động thì đổi tool thành MCP prompt.
  - [Resource](08_tools_mcp.md#resource-dữ-liệu-có-địa-chỉ): có URI, có mẫu, báo được khi nội dung đổi.
  - [Elicitation](08_tools_mcp.md#elicitation-server-hỏi-lại-người-dùng-giữa-chừng): form cho dữ liệu thường, URL cho bí mật.
  - [Transport](08_tools_mcp.md#chọn-transport): một máy thì stdio, dùng chung thì Streamable HTTP.
  - [Bẫy stdio](08_tools_mcp.md#bẫy-stdio): log phải ra stderr.
  - [Bảo mật server từ xa](08_tools_mcp.md#mcp-server-từ-xa-phần-bảo-mật-phải-tự-làm): OAuth từng người, kiểm tra audience, không chuyển tiếp token.
  - [Kết quả MCP quá lớn](08_tools_mcp.md#kết-quả-mcp-quá-lớn-trong-claude-code): lọc và phân trang ở tool, chỉ nâng giới hạn khi thật sự cần đủ.
  - [Kiểm thử server](08_tools_mcp.md#kiểm-thử-server-trước-khi-nối-vào-client): thử bằng MCP Inspector với cả input đúng lẫn sai, rồi mới nối vào client.
  - [Cấu hình](08_tools_mcp.md#cấu-hình-trong-claude-code): để trong `.mcp.json` và commit, token chỉ là tham chiếu tới biến môi trường.
  - [MCP connector](08_tools_mcp.md#mcp-connector-gọi-mcp-server-thẳng-từ-messages-api): Anthropic gọi hộ, nên không chờ được người bấm duyệt.
  - [Server nội bộ](08_tools_mcp.md#server-nằm-trong-mạng-nội-bộ-thì-nối-thế-nào): tự làm MCP client, hoặc dùng tunnel.
  - [Hai loại lỗi](08_tools_mcp.md#hai-loại-lỗi): `isError` để model tự sửa, lỗi giao thức là chuyện khác; đừng trả lỗi thành kết quả rỗng.
  - [Annotation](08_tools_mcp.md#annotation-khai-tool-chỉ-đọc-để-chạy-song-song): `readOnlyHint` cho Claude Code chạy song song, chỉ là lời khai chứ không cưỡng chế.
- **Chọn cơ chế**
  - [Tool, MCP hay Skill](08_tools_mcp.md#4-chọn-cơ-chế-capability): MCP cho khả năng kết nối, Skill cho cách làm.
  - [Đọc yêu cầu, chọn cơ chế](08_tools_mcp.md#đọc-yêu-cầu-chọn-cơ-chế): bảng tra nhanh theo từng loại yêu cầu.
  - [Skill trên API](08_tools_mcp.md#skill-chạy-trên-api-khác-gì-trong-claude-code): chạy trong container không có mạng, không tự đồng bộ.
- **Luyện:** [đề mảng 8](de_mang_8.md) · [câu B17–B18](luyen_tap.md#b17-tools-tool-trả-quá-nhiều) · [lab offline 9](../lab_offline/README.md) · [lab bám đề 8.1–8.4](../lab_de_thi/huong_dan/mang_8.md)

## Luyện thi

- **Cách chọn đáp án:** [Dạng đề và mẹo](dang_de.md)
  - [Quy trình năm bước](dang_de.md#1-quy-trình-năm-bước): đọc câu hỏi cuối trước, tự đoán đáp án rồi mới đọc lựa chọn.
  - [Năm dạng đề](dang_de.md#2-năm-dạng-đề): "most reliably", "most directly fixes" và "fits best" hỏi ba thứ khác nhau.
  - [Mẹo loại](dang_de.md#3-mẹo-loại-kèm-số-liệu): giúp nghi ngờ đúng chỗ, không thay được kiến thức.
  - [Cặp sinh đôi](dang_de.md#4-mẹo-mạnh-nhất-cặp-sinh-đôi): hai lựa chọn gần giống nhau thì so đúng chỗ khác.
  - [Ngoại lệ](dang_de.md#5-ngoại-lệ-khi-mẹo-quay-lại-cắn-bạn): model chưa được cho biết thì sửa prompt mới đúng.
  - [Riêng mảng 5](dang_de.md#riêng-bộ-3-chọn-model-và-tối-ưu): các lựa chọn gần như luôn sai, như hạ `max_tokens` để tiết kiệm.
  - [Riêng mảng 6](dang_de.md#riêng-bộ-4-prompt-và-context): hỏi model đang thiếu gì hoặc đang thấy thừa gì.
  - [Riêng mảng 8](dang_de.md#riêng-bộ-5-tool-và-mcp): hỏi ai chạy tool, và từ đó có tới được hệ thống không.
  - [Riêng mảng 3](dang_de.md#riêng-bộ-6-claude-code): hỏi ai cần, chạy ở đâu, đề nghị hay bắt buộc.
  - [Riêng mảng 7](dang_de.md#riêng-bộ-7-bảo-mật): hỏi nếu model bị lừa thì thứ gì còn chặn được.
  - [Riêng mảng 4](dang_de.md#riêng-bộ-8-eval-và-gỡ-lỗi): đọc `stop_reason`, rồi hỏi đã biết nguyên nhân chưa.
- **Làm đề theo thứ tự**
  1. [Đề mảng 1](de_mang_1.md): 42 câu.
  2. [Đề mảng 2](de_mang_2.md): 60 câu.
  3. [Đề mảng 3](de_mang_3.md): 50 câu.
  4. [Đề mảng 4](de_mang_4.md): 50 câu.
  5. [Đề mảng 5](de_mang_5.md): 60 câu.
  6. [Đề mảng 6](de_mang_6.md): 50 câu.
  7. [Đề mảng 7](de_mang_7.md): 50 câu.
  8. [Đề mảng 8](de_mang_8.md): 50 câu.
  9. [Luyện tập có đáp án](luyen_tap.md): 26 câu, có đủ cả 8 mảng.
  10. [Đề trộn](de_thi_thu.md): 60 câu của mảng 1 và 2, làm sau cùng.

---

## Những ý nằm ở nhiều nhánh

Một câu hỏi thường chạm hai, ba nhánh cùng lúc. Bảng này gom các ý hay gặp lại, để bạn thấy mỗi nơi nói về mặt nào.

| Ý | Đọc ở | Điều cần phân biệt |
|---|---|---|
| **Hook** | [1](01_agents_workflows.md#5-hook), [1b](01b_agent_sdk.md#3-hook-trong-sdk), [3](03_claude_code.md#7-chọn-cơ-chế-mở-rộng), [7](07_security_safety.md#3-guardrail-tất-định) | Lệnh shell dùng exit code, hàm trong SDK trả object |
| **Quyền** | [1b](01b_agent_sdk.md#2-quyền-sáu-bước-xét-một-lệnh-gọi), [3](03_claude_code.md#3-settings-và-thứ-tự-ưu-tiên), [7](07_security_safety.md#3-guardrail-tất-định) | Duyệt sẵn khác với giới hạn. Deny luôn thắng allow |
| **Subagent** | [1b](01b_agent_sdk.md#6-subagent), [6](06_prompt_context_engineering.md#2-quản-lý-context-cho-phiên-dài), [7](07_security_safety.md#subagent) | Giữ context sạch, và cũng là cách chia quyền |
| **Context đầy** | [1b](01b_agent_sdk.md#khi-context-bị-tóm-tắt), [3](03_claude_code.md#6-quản-lý-phiên-dài), [6](06_prompt_context_engineering.md#2-quản-lý-context-cho-phiên-dài) | Xoá, tóm tắt và ghi ra ngoài là ba việc khác nhau |
| **Schema** | [2](02_applications_integration.md#ép-schema-hai-chỗ-khác-nhau), [6](06_prompt_context_engineering.md#4-structured-output-và-parse-phòng-thủ), [8](08_tools_mcp.md#2-thiết-kế-tool) | Đúng hình dạng chưa phải là đúng nội dung |
| **Lỗi tool** | [2](02_applications_integration.md#vòng-lặp-tool-bốn-luật-hay-sai), [8](08_tools_mcp.md#lỗi-có-thể-hành-động), [8 (MCP)](08_tools_mcp.md#hai-loại-lỗi) | API viết `is_error`, MCP viết `isError` |
| **Input không tin cậy** | [2](02_applications_integration.md#b-ranh-giới-ứng-dụng), [6](06_prompt_context_engineering.md#input-không-tin-cậy), [7](07_security_safety.md#các-lớp-phòng-thủ) | Escape giữ cấu trúc, không chặn được lời dụ |
| **Phiên bản model** | [2](02_applications_integration.md#năm-nguyên-tắc), [5](05_model_selection_optimization.md#phát-hành-phiên-bản-mới) | Ghim trước, chỉ đổi khi eval đạt |
| **Giới hạn vòng lặp** | [1](01_agents_workflows.md#4-vòng-lặp-đúng), [1b](01b_agent_sdk.md#4-kết-thúc-một-lần-chạy) | Có giới hạn là đúng, tăng giới hạn thường không sửa được gốc |

Tiếp theo: [Bài 0b: Nền tảng](00_nen_tang.md)
