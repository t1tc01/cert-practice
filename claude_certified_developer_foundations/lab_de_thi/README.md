# Lab bám đề thi: sửa code hỏng tới khi xanh

> Mỗi lab là một đoạn code hoặc cấu hình **sai đúng kiểu các đáp án bẫy trong đề**. Bạn sửa, máy chấm từng ca.

Không cần API key, không tốn tiền, không cài thêm gì. Chỉ cần Python 3.10 trở lên.

```powershell
cd claude_certified_developer_foundations\lab_de_thi
```

Xem mọi lab và bạn đang làm tới đâu:

```powershell
python cham.py
```

Chấm một lab:

```powershell
python cham.py 2.1
```

## Cách học

1. Mở phần hướng dẫn của mảng, đọc **tình huống**, viết ra câu trả lời cho mục "Đoán trước".
2. Chạy `python cham.py 2.1` khi **chưa sửa gì**. Mỗi dòng ✘ cho biết điều phải đúng, bài làm đang sai thế nào, và nên đọc mục nào.
3. Sửa file trong `bai/`, chấm lại. Sửa từng ca một, đừng sửa hết rồi mới chạy.
4. Bí thì mở "Gợi ý". Vẫn bí thì xem file cùng tên trong `dap_an/`.
5. Xanh hết thì đọc "Giải thích" và làm "Thử phá", rồi làm đề ôn của mảng đó.

Lời giải của bạn không cần giống `dap_an/`. Bộ chấm kiểm tra **hành vi**, không so chữ. Muốn làm lại từ đầu một lab:

```powershell
git checkout -- bai/m2_1_vong_lap_tool.py
```

Lab dạng thư mục (3.1, 3.2, 3.3, 7.4, 8.3) thì xoá cả thư mục trước, vì file bạn đã thêm hoặc di chuyển không tự mất:

```powershell
Remove-Item -Recurse bai/m3_1_cau_hinh; git checkout -- bai/m3_1_cau_hinh
```

## Các lab

| Lab | Tên | Ý hay bị hỏi trong đề |
|---|---|---|
| | **[Mảng 1: Agents and Workflows](huong_dan/mang_1.md)** | |
| 1.1 | Quyền trong Agent SDK | `allowed_tools` không phải là giới hạn, dấu `*` duyệt sẵn cả tool nguy hiểm, `dontAsk`, tool của agent phụ |
| 1.2 | Hook trong Agent SDK | Matcher sai tên, hook hỏng thì cho qua, `updatedInput`, chọn đúng sự kiện |
| 1.3 | Kết quả lần chạy và session | Đọc `subtype`, `resume` đúng hội thoại, tiến độ nằm trên đĩa |
| 1.4 | Sự kiện của Managed Agents | Nối lại luồng mà không sót tin, `requires_action`, không chạy tool hai lần |
| | **[Mảng 2: Applications and Integration](huong_dan/mang_2.md)** | |
| 2.1 | Vòng lặp tool | Đủ `tool_result` cho mọi `tool_use`, `pause_turn`, tool call bị cắt |
| 2.2 | Dựng request | Chỉ dẫn giữa hội thoại, ảnh, PDF có trích dẫn, schema có null, không ép tool |
| 2.3 | Batch và chống làm trùng | Ghép theo `custom_id`, `expired` và `errored`, khoá idempotency, chờ duyệt |
| 2.4 | Lỗi, giới hạn, phát hành từng phần | Lỗi nào nên thử lại, hai lớp retry nhân nhau, luồng đứt giữa chừng, canary theo nhóm |
| | **[Mảng 3: Claude Code](huong_dan/mang_3.md)** | |
| 3.1 | Cấu hình Claude Code | Phạm vi settings, mẫu của luật deny, phiên cloud thiếu gì, CLAUDE.md nào được nạp |
| 3.2 | Viết hook cho đúng | `PreToolUse` hay `PostToolUse`, mã thoát 2, `onFailure`, `stop_hook_active` |
| 3.3 | Skill, plugin và CI | Cấu trúc plugin, skill chỉ người gọi, `claude -p` với `--json-schema`, quyền của workflow |
| | **[Mảng 4: Eval, Testing, and Debugging](huong_dan/mang_4.md)** | |
| 4.1 | Đo đúng điều bạn sợ | Recall trong sức soát, ngưỡng từng nhóm, bộ giữ riêng, cổng CI |
| 4.2 | Chọn và kiểm chứng grader | Code chấm thứ đếm được, soát judge, chấm kết quả thay vì đường đi, đề hỏng |
| 4.3 | Đọc trace, tìm lớp hỏng | Tám hồ sơ lỗi, chọn lớp hỏng và việc làm đầu tiên |
| 4.4 | Tìm gốc trong pipeline | Hoà điểm khi xếp hạng, lỗi tool thành danh sách rỗng, hoàn từng thay đổi |
| | **[Mảng 5: Model Selection and Optimization](huong_dan/mang_5.md)** | |
| 5.1 | Thinking, effort, ngân sách token | Đổi model thì cái gì bị 400, tăng trần hay hạ effort, đếm cả request |
| 5.2 | Prompt cache | Đặt breakpoint, thứ phá cache, chọn TTL, đọc `usage` ra bệnh |
| 5.3 | Chi phí, chọn model, phát hành | Tiền trên mỗi việc đạt, đòn bẩy đúng chỗ, p95, model sắp ngừng |
| | **[Mảng 6: Prompt and Context Engineering](huong_dan/mang_6.md)** | |
| 6.1 | Giữ một phiên dài khoẻ mạnh | Thứ gì chiếm context, dọn kết quả tool cũ, luật còn sau khi tóm tắt |
| 6.2 | Ráp prompt | Luật chọi nhau, nói điều cần làm kèm lý do, chọn ví dụ, tài liệu trước câu hỏi sau |
| 6.3 | Tìm tài liệu và trích nguồn | Thêm bối cảnh cho đoạn, tìm đúng mã, rerank, lọc quyền trước, kiểm trích dẫn |
| 6.4 | Đúng schema chưa phải là đúng | Trường null, câu trả lời bị cắt, đối chiếu với sổ, không tin điểm tự chấm |
| | **[Mảng 7: Security and Safety](huong_dan/mang_7.md)** | |
| 7.1 | Luật nằm trong hàm xử lý tool | Danh tính lấy từ phiên, số âm, đường dẫn thoát thư mục, duyệt đúng một lần |
| 7.2 | Nội dung của người lạ | Chỗ đặt nội dung lạ, màn lọc hỏng thì chặn, kiểm host, che dữ liệu cá nhân |
| 7.3 | Key, proxy và token | Proxy gắn key, xoay key khác với lộ key, kiểm `aud`, WIF |
| 7.4 | Chính sách cho cả công ty | Managed settings, sandbox, tắt mặc định tool MCP, ngưỡng riêng cho ca tấn công |
| | **[Mảng 8: Tools and MCP](huong_dan/mang_8.md)** | |
| 8.1 | Thiết kế tool | Tên và mô tả, bỏ tham số code đã biết, câu lỗi có cách sửa |
| 8.2 | MCP server qua stdio | stdout chỉ có giao thức, tool, resource hay prompt, hai loại lỗi |
| 8.3 | Nối MCP server | Phạm vi cài, token trong biến môi trường, connector không dừng lại để hỏi được |
| 8.4 | Nhiều tool và chọn cơ chế | Gộp tool, tìm kiếm tool, gọi tool bằng code, chọn skill, MCP hay hook |

Bấm vào tên mảng để mở phần hướng dẫn.

## Trong thư mục có gì

| Thư mục, file | Là gì |
|---|---|
| `bai/` | Bài của bạn. **Chỉ sửa ở đây** |
| `huong_dan/` | Tình huống, gợi ý, giải thích, theo từng mảng |
| `kiem_tra/` | Các ca chấm. Đọc được, và nên đọc khi không hiểu vì sao trượt |
| `dap_an/` | Lời giải mẫu |
| `api_gia.py` | Messages API giả: không gọi mạng, nhưng trả lỗi 400 khi request phạm luật |
| `cham.py`, `khung.py` | Chương trình chấm |

`api_gia.py` là bản rút gọn, chỉ có những luật hay bị hỏi. Request qua được ở đây chưa chắc qua được API thật. Muốn chạy với API thật thì sang [lab_messages_api](../lab_messages_api/README.md), [lab_app_boundary](../lab_app_boundary/README.md) và [lab_agents_workflows](../lab_agents_workflows/README.md).
