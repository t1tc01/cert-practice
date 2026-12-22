# Claude Certified Architect – Foundations (CCAR-F): tài liệu ôn

Đề này hỏi **chọn thiết kế nào**. Bạn nhận một hệ thống đang có vấn đề và bốn cách sửa nghe đều hợp lý, rồi chọn cách trúng nguyên nhân gốc với công sức vừa phải.

Nếu còn lạ với agent, tool và prompt, học [Developer Foundations](../claude_certified_developer_foundations/README.md) trước. Các bài ở đây dẫn lại sang đó thay vì giảng lại.

## Đề thi

| | |
|---|---|
| Số câu | 60 |
| Thời gian | 120 phút, 2 phút mỗi câu |
| Cấu trúc | **4 kịch bản, chọn ngẫu nhiên từ 6** |
| Dạng câu | Chọn một hoặc nhiều; đề nói rõ cần chọn mấy |
| Điểm đạt | 720 trên thang 100–1.000 |
| Lệ phí | 125 USD |
| Nơi thi | Pearson VUE: tại nhà (OnVUE) hoặc trung tâm |
| Hiệu lực | 12 tháng, gia hạn đúng hạn thì miễn phí |
| Thi lại | Chờ 14, 30, rồi 90 ngày; tối đa 4 lần trong 12 tháng |
| Đăng ký | Qua Anthropic Partner Academy. Theo Practica, bạn cần thuộc tổ chức trong Claude Partner Network và từ 18 tuổi |

Nguồn: exam guide v1.1, tháng 11/2026.

## Lộ trình

| Domain | Tỉ trọng | Lý thuyết | Thực hành |
|---|---|---|---|
| 1. Kiến trúc agent và điều phối | **27%** | [01](theory/01_agentic_architecture.md) | [lab 1, 2, 3](lab_offline/README.md) |
| 2. Thiết kế tool và MCP | 18% | [02](theory/02_tools_mcp.md) | [lab 4](lab_offline/README.md) |
| 3. Cấu hình Claude Code và quy trình | 20% | [03](theory/03_claude_code.md) | [lab 5](lab_offline/README.md) |
| 4. Prompt và output có cấu trúc | 20% | [04](theory/04_prompt_structured_output.md) | [lab 6, 7](lab_offline/README.md) |
| 5. Context và độ tin cậy | 15% | [05](theory/05_context_reliability.md) | [lab 8, 9, 10](lab_offline/README.md) |

Sau đó làm [30 câu luyện tập](theory/luyen_tap.md). Từ lạ thì tra [từ điển](theory/tu_dien.md). Học theo thứ tự 1 → 5 là hợp lý: mỗi bài dùng lại khái niệm của bài trước.

## Sáu kịch bản

| Kịch bản | Domain chính | Điểm hay hỏi |
|---|---|---|
| 1. Agent hỗ trợ khách hàng | 1, 2, 5 | Cổng xác minh, hook số tiền, khi nào chuyển người |
| 2. Sinh code với Claude Code | 3, 5 | CLAUDE.md, command, plan mode |
| 3. Nghiên cứu multi-agent | 1, 2, 5 | Chia việc, truyền context, lỗi, nguồn |
| 4. Công cụ cho lập trình viên | 2, 3, 1 | Tool có sẵn, MCP, khảo sát codebase |
| 5. Claude Code trong CI/CD | 3, 4 | `-p`, output JSON, giảm báo nhầm |
| 6. Trích xuất dữ liệu | 4, 5 | Nullable, retry, batch, người duyệt |

## Sáu phản xạ của đề này
1. **Bắt buộc thì dùng code, khuyến khích thì dùng prompt.**
2. **Sửa nguyên nhân gốc bằng cách nhỏ nhất.** Mô tả tool và tiêu chí rõ đi trước bộ phân loại hay hạ tầng mới.
3. **Subagent chỉ biết những gì bạn đưa vào prompt.**
4. **Lỗi phải nói được nó là lỗi gì.** Không nuốt, không gộp chung.
5. **Đúng schema chưa phải là đúng.** Thiếu thông tin thì để null.
6. **Không tin số gộp.** Chia theo loại, theo trường, theo nguồn.

## Chỗ đề khác với sản phẩm hiện tại

Khi thi, trả lời theo exam guide. Khi làm thật, dùng cột phải.

| Chủ đề | Exam guide v1.1 | Tài liệu sản phẩm, 12/2026 |
|---|---|---|
| Tool sinh subagent | `Task`, phải có trong `allowedTools` | Tên là `Agent`; ví dụ đưa vào `allowedTools` để tự động duyệt |
| Cấp subagent | Một cấp, qua coordinator | Lồng nhau được, có giới hạn độ sâu |
| `tool_choice` `any` hoặc ép tool | Cách chuẩn để chắc có output cấu trúc | Lỗi 400 trên các model mới; dùng structured outputs hoặc `auto` + `strict` |
| `allowed-tools` của skill | Giới hạn tool | Chỉ duyệt sẵn; chặn bằng `disallowed-tools` hoặc luật deny |
| `.claude/commands/` | Nơi đặt slash command | Vẫn chạy, đã gộp vào skill |
| Edit trùng đoạn neo | Read rồi Write | Thêm cách: neo dài hơn, `replace_all` |
| Số ví dụ few-shot | 2–4 | 3–5 |

## Không có trong đề
Fine-tuning, xác thực và thanh toán API, triển khai MCP server, embedding và vector database, computer use, xử lý ảnh, streaming, rate limit và tính giá, OAuth, cấu hình cloud, chi tiết prompt caching, đếm token. Đừng dành thời gian cho các mục này.

## Thực hành thật
Lab ở đây là mô phỏng. Exam guide khuyên có khoảng 6 tháng kinh nghiệm và tự làm bốn việc:

- [ ] Agent nhiều tool: vòng lặp theo `stop_reason`, lỗi có cấu trúc, một hook chặn số tiền ([lab gọi API thật](../claude_certified_developer_foundations/lab_agents_workflows/README.md))
- [ ] Cấu hình Claude Code cho một repo thật: CLAUDE.md, hai rule có `paths`, một skill `context: fork`, một MCP server trong `.mcp.json`
- [ ] Đường ống trích xuất: schema nullable, vòng kiểm tra và thử lại, một batch 100 tài liệu
- [ ] Hệ thống nghiên cứu: hai subagent song song, một timeout giả, hai nguồn mâu thuẫn

## Nguồn và độ chính xác
- **Phạm vi**: [exam guide chính thức v1.1](https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946250/Claude_Certified_Architect_-_Foundations_Exam_Guide.pdf), đủ 30 task statement. [Practica](https://certprep.practica.asia/vi/ccar-f) là trang ôn độc lập, có thêm câu hỏi và thi thử.
- **Chi tiết sản phẩm**: đối chiếu với tài liệu chính thức vào 12/2026. Các mục này đổi nhanh, hãy xem lại trước khi thi: [API](https://platform.claude.com/docs), [Claude Code](https://code.claude.com/docs), [MCP](https://modelcontextprotocol.io).
- **Lời giảng, ví dụ, lab, câu hỏi**: tự soạn. Số liệu trong lab là giả lập.
