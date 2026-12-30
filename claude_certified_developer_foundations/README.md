# Claude Certified Developer – Foundations: tài liệu ôn

Học theo ba lớp: **lý thuyết** (hiểu từ gốc) → **lab** (nhìn tận mắt) → **luyện tập** (giải tình huống).

Xem toàn cảnh ở [Mục 0: Cây kiến thức](theory/00_cay_kien_thuc.md), rồi học từ [Bài 0b: Nền tảng](theory/00_nen_tang.md). Gặp từ lạ thì tra [từ điển](theory/tu_dien.md).

## Lộ trình

| # | Mảng | Lý thuyết | Thực hành |
|---|---|---|---|
| 0 | **Cây kiến thức: mục lục toàn bộ, mỗi ý một câu** | [cây](theory/00_cay_kien_thuc.md) | – |
| 0b | Nền tảng: token, context, API, agent | [0b](theory/00_nen_tang.md) | – |
| 1 | Agents and Workflows | [01](theory/01_agents_workflows.md) | [lab_agents_workflows](lab_agents_workflows/README.md), [bám đề 1.4](lab_de_thi/huong_dan/mang_1.md) |
| 1b | Claude Agent SDK: quyền, hook, session, subagent | [01b](theory/01b_agent_sdk.md) | [bám đề 1.1–1.3](lab_de_thi/huong_dan/mang_1.md) |
| 2 | Applications and Integration | [02](theory/02_applications_integration.md) | [lab_messages_api](lab_messages_api/README.md), [lab_app_boundary](lab_app_boundary/README.md), [offline 1–2](lab_offline/README.md), [bám đề 2.1–2.4](lab_de_thi/huong_dan/mang_2.md) |
| 3 | Claude Code | [03](theory/03_claude_code.md) | [hook thật](lab_agents_workflows/04_claude_code_hooks/README.md), [bám đề 3.1–3.3](lab_de_thi/huong_dan/mang_3.md) |
| 4 | Eval, Testing, and Debugging | [04](theory/04_eval_testing_debugging.md) | [offline 3–4](lab_offline/README.md), [bám đề 4.1–4.4](lab_de_thi/huong_dan/mang_4.md) |
| 5 | Model Selection and Optimization | [05](theory/05_model_selection_optimization.md) | [offline 5](lab_offline/README.md), [bám đề 5.1–5.3](lab_de_thi/huong_dan/mang_5.md) |
| 6 | Prompt and Context Engineering | [06](theory/06_prompt_context_engineering.md) | [offline 6–7](lab_offline/README.md), [bám đề 6.1–6.4](lab_de_thi/huong_dan/mang_6.md) |
| 7 | Security and Safety | [07](theory/07_security_safety.md) | [offline 8](lab_offline/README.md), [bám đề 7.1–7.4](lab_de_thi/huong_dan/mang_7.md) |
| 8 | Tools and MCP | [08](theory/08_tools_mcp.md) | [offline 9](lab_offline/README.md), [bám đề 8.1–8.4](lab_de_thi/huong_dan/mang_8.md) |
| – | Dạng đề và mẹo chọn đáp án | [dang_de](theory/dang_de.md) | – |
| – | Ôn tập: 26 câu có đáp án | [luyen_tap](theory/luyen_tap.md) | – |
| – | Đề ôn mảng 1: 42 câu, có ví dụ code | [de_mang_1](theory/de_mang_1.md) | – |
| – | Đề ôn mảng 2: 60 câu, có ví dụ code | [de_mang_2](theory/de_mang_2.md) | – |
| – | Đề ôn mảng 3: 50 câu, có ví dụ code | [de_mang_3](theory/de_mang_3.md) | – |
| – | Đề ôn mảng 4: 50 câu, có ví dụ code | [de_mang_4](theory/de_mang_4.md) | – |
| – | Đề ôn mảng 5: 60 câu, có ví dụ code | [de_mang_5](theory/de_mang_5.md) | – |
| – | Đề ôn mảng 6: 50 câu, có ví dụ code | [de_mang_6](theory/de_mang_6.md) | – |
| – | Đề ôn mảng 7: 50 câu, có ví dụ code | [de_mang_7](theory/de_mang_7.md) | – |
| – | Đề ôn mảng 8: 50 câu, có ví dụ code | [de_mang_8](theory/de_mang_8.md) | – |
| – | Đề trộn các mảng: 60 câu, có ví dụ code | [de_thi_thu](theory/de_thi_thu.md) | – |

**Lab bám đề** ([lab_de_thi](lab_de_thi/README.md)) có 30 lab cho cả 8 mảng: code sai đúng kiểu đáp án bẫy, bạn sửa, máy chấm.

`lab_de_thi` và `lab_offline` không cần API key. Ba lab còn lại gọi API thật và tốn tiền (trừ các bài trên giấy và bài hook).

## Năm ý xuyên suốt cả 8 mảng
1. **Đơn giản nhất đủ dùng.** Một lần gọi → workflow → agent.
2. **Bắt buộc thì cưỡng chế bằng code.** Prompt chỉ là đề nghị.
3. **Tìm lớp gây lỗi trước khi sửa.** Xem model thực sự nhận được gì.
4. **Đo rồi mới kết luận.** Eval trước và sau, so theo từng category.
5. **Giả định model sẽ bị lừa.** Giới hạn thứ nó có thể làm, không chỉ thứ nó nên làm.

## Về độ chính xác
Nội dung bám theo bản tóm tắt mục tiêu thi, các chi tiết dễ đổi được đối chiếu với tài liệu chính thức vào tháng 12/2026. Phần nằm ngoài ghi chú gốc được đánh dấu "Ngoài phạm vi ghi chú gốc". Sản phẩm thay đổi nhanh, trước khi thi hãy xem lại:

- API: https://platform.claude.com/docs
- Claude Code: https://code.claude.com/docs
- MCP: https://modelcontextprotocol.io
