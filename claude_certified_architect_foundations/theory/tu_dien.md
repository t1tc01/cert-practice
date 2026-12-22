# Từ điển CCAR-F

Mỗi thuật ngữ một câu. Từ cơ bản (token, context, tool, prompt...) nằm ở [từ điển Developer Foundations](../../claude_certified_developer_foundations/theory/tu_dien.md).

## Agent và phiên
| Thuật ngữ | Nghĩa |
|---|---|
| Agentic loop | Gọi model, chạy tool, trả kết quả, lặp tới khi xong |
| `AgentDefinition` | Cấu hình một loại subagent: mô tả, prompt, tool |
| `allowedTools` | Danh sách tool được tự động duyệt trong Agent SDK |
| Coordinator | Agent trung tâm chia việc và gộp kết quả |
| Dynamic decomposition | Sinh việc con theo thứ vừa phát hiện |
| `end_turn` | `stop_reason` cho biết model đã xong |
| `fork_session` | Tách nhánh hội thoại, giữ nguyên bản gốc |
| Handoff | Bàn giao việc kèm thông tin đủ để người nhận tự làm tiếp |
| Hub-and-spoke | Mọi liên lạc đi qua coordinator |
| Manifest | Bảng trạng thái các agent để chạy tiếp sau crash |
| Prerequisite gate | Cổng chặn tool sau cho tới khi tool trước thành công |
| PreToolUse / PostToolUse | Hook chạy trước / sau khi tool chạy |
| Prompt chaining | Chuỗi bước cố định |
| `--resume` | Mở lại một phiên theo tên hoặc ID |
| `Task` / `Agent` | Tên cũ (dùng trong đề) / tên hiện tại của tool sinh subagent |

## Tool và MCP
| Thuật ngữ | Nghĩa |
|---|---|
| Business error | Lỗi do chính sách, thử lại vô ích |
| `errorCategory`, `isRetryable` | Quy ước tự đặt để agent biết cách phục hồi |
| `isError` | Cờ của MCP báo lần gọi tool thất bại |
| `.mcp.json` | Cấu hình MCP server của dự án, đưa lên git |
| MCP resource | Dữ liệu để đọc, hợp làm danh mục |
| Transient error | Lỗi tạm thời, thử lại được |
| `tool_choice` | `auto`, `any`, hoặc ép một tool |
| Valid empty result | Truy vấn thành công nhưng không có kết quả |

## Claude Code
| Thuật ngữ | Nghĩa |
|---|---|
| `argument-hint` | Gợi ý tham số khi gõ lệnh |
| `context: fork` | Chạy skill trong context riêng |
| Explore subagent | Subagent chỉ đọc để khảo sát code |
| `@path` import | Chèn file khác vào CLAUDE.md |
| Interview pattern | Để Claude hỏi bạn trước khi làm |
| `--json-schema` | Ép hình dạng output khi chạy `-p` |
| `/memory` | Xem file chỉ dẫn nào đang nạp |
| `-p`, `--print` | Chạy một lần rồi thoát, không tương tác |
| `paths` | Glob quyết định rule nạp khi nào |
| Plan mode | Khảo sát và lập kế hoạch, chưa sửa file |

## Trích xuất và review
| Thuật ngữ | Nghĩa |
|---|---|
| Attention dilution | Chú ý loãng khi nhồi quá nhiều file vào một lượt |
| `custom_id` | Mã ghép request với kết quả trong batch |
| `detected_pattern` | Mẫu code đã kích hoạt một phát hiện |
| Few-shot | Ví dụ mẫu trong prompt |
| Nullable | Được phép là `null` |
| Semantic error | Đúng schema nhưng sai nghĩa |
| `stated_total` / `calculated_total` | Tổng ghi trên giấy / tổng cộng lại |
| Strict mode | Bảo đảm input của tool đúng schema |

## Độ tin cậy
| Thuật ngữ | Nghĩa |
|---|---|
| Calibration | Chỉnh để điểm tin cậy khớp tỷ lệ đúng thật |
| Case facts | Dữ kiện nguyên văn nằm ngoài phần tóm tắt |
| Coverage annotation | Ghi chú phần nào của báo cáo còn thiếu nguồn |
| Lost in the middle | Dễ sót phần giữa của input dài |
| Provenance | Nguồn gốc của khẳng định |
| Scratchpad | File ghi chú của agent |
| Stratified sampling | Lấy mẫu đều theo từng nhóm |

Quay lại [README](../README.md)
