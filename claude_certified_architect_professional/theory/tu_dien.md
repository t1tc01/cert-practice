# Từ điển CCAR-P

Mỗi thuật ngữ một câu. Từ nền nằm ở [từ điển CCAR-F](../../claude_certified_architect_foundations/theory/tu_dien.md); từ về vận hành ở [từ điển CCDV-P](../../claude_certified_developer_professional/theory/tu_dien.md).

## Kiến trúc
| Thuật ngữ | Nghĩa |
|---|---|
| Accountability | Ai phải giải trình cho kết quả |
| Augmented LLM | Một lần gọi model có thêm tool, retrieval hoặc bộ nhớ |
| Binding constraint | Ràng buộc chặt nhất, quyết định thiết kế |
| Coverage reconciliation | Đối soát: số kết quả trả về bằng số việc đã giao |
| Delegation boundary | Tới đâu thì model được tự quyết |
| Deployment surface | Nơi gọi Claude: Anthropic API, Bedrock, Vertex AI, Foundry |
| Managed Agents | Dịch vụ của Anthropic chạy hộ vòng lặp và trạng thái phiên |
| Reversibility | Làm sai thì quay lại được không |
| Skills-based pattern | Quy trình đóng thành Skill có phiên bản, dùng lại nhiều nơi |
| Stakes | Sai thì thiệt hại lớn cỡ nào |
| System of record | Hệ thống giữ bản dữ liệu chính thức |

## Model và context
| Thuật ngữ | Nghĩa |
|---|---|
| Adaptive thinking | Model tự quyết khi nào và nghĩ bao nhiêu |
| Effort | Tham số chỉnh mức công sức của model |
| Output contract | Mô tả chính xác output phải có gì |
| Progressive context | Đưa thông tin vào đúng lúc cần |
| Quality floor | Mức chất lượng tối thiểu, chốt trước khi đo |
| Underspecification | Prompt bỏ trống điều quan trọng |

## Tích hợp
| Thuật ngữ | Nghĩa |
|---|---|
| Agentic search | Model tự gọi tool để tìm, đọc, tìm tiếp |
| Confused deputy | Chương trình quyền cao bị người quyền thấp lợi dụng |
| Contextual retrieval | Thêm ngữ cảnh tài liệu vào mỗi chunk trước khi index |
| Hybrid retrieval | Tìm theo nghĩa kết hợp theo từ khoá |
| Index freshness | Tuổi của index so với dữ liệu gốc |
| Least privilege | Chỉ cấp đúng quyền cần |
| Progressive discovery | Danh mục trước, chi tiết khi cần |
| Tenant | Một khách hàng trong hệ thống dùng chung |

## Đánh giá
| Thuật ngữ | Nghĩa |
|---|---|
| Groundedness | Câu trả lời có dựa trên nguồn không |
| Judge drift | Judge đổi cách chấm theo thời gian |
| Minimum effect | Mức chênh nhỏ nhất được coi là đáng kể |
| Position bias | Thiên vị câu đứng trước |
| Re-baseline | Đo lại mốc trên phiên bản mới |
| Run-to-run variance | Cùng input, mỗi lần một kết quả |
| Self-preference | Judge thiên vị output cùng dòng model |
| Verbosity bias | Thiên vị câu dài |

## Quản trị
| Thuật ngữ | Nghĩa |
|---|---|
| Approval fatigue | Duyệt quá nhiều nên bấm đồng ý theo quán tính |
| BAA | Thoả thuận bắt buộc khi xử lý dữ liệu y tế theo HIPAA |
| Data residency | Dữ liệu được xử lý và lưu ở đâu |
| Evidence artifact | Bằng chứng xem và kiểm tra lại được |
| Exposure | Khả năng × tác động, sau khi tính kiểm soát đã có |
| Fail closed | Bộ kiểm soát hỏng thì chặn |
| Residual risk | Rủi ro còn lại sau khi đã kiểm soát |
| ZDR | Zero data retention: không lưu prompt và câu trả lời |

## Vòng đời và hỗ trợ đội
| Thuật ngữ | Nghĩa |
|---|---|
| ADR | Bản ghi một quyết định kiến trúc |
| Assumption register | Danh sách giả định có người đi xác nhận |
| Control register | Danh sách kiểm soát kèm bằng chứng |
| `dontAsk` | Chỉ chạy thứ đã duyệt, còn lại chặn |
| Managed settings | Cấu hình tổ chức áp, người dùng không ghi đè |
| Marketplace | Danh mục plugin được phép cài |
| Named owner | Một người cụ thể chịu trách nhiệm |
| Plugin | Gói skill, hook, subagent, command, MCP |
| Runbook | Hướng dẫn từng bước khi có sự cố |

Quay lại [README](../README.md)
