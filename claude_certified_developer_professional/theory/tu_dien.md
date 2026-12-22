# Từ điển CCDV-P

Mỗi thuật ngữ một câu. Từ cơ bản (token, context, tool, RAG...) nằm ở [từ điển Foundations](../../claude_certified_developer_foundations/theory/tu_dien.md).

## Kiến trúc và trạng thái
| Thuật ngữ | Nghĩa |
|---|---|
| Blast radius | Phạm vi thiệt hại tối đa khi một phần hỏng hoặc bị chiếm |
| Checkpoint | Trạng thái lưu ở ranh giới bước để chạy tiếp sau khi chết |
| Compaction | Thay lượt cũ bằng bản tóm tắt |
| Context editing | Xoá kết quả tool cũ khỏi context |
| Deferred loading | Chỉ nạp định nghĩa tool khi cần, qua tool search |
| Durable execution | Thực thi sống sót qua crash và deploy |
| Fan-out / fan-in | Tách ra chạy song song / gom kết quả |
| Handoff | Bàn giao việc và context giữa các agent |
| Idempotency key | Khoá giúp hệ thống nhận bỏ qua yêu cầu trùng |
| Programmatic tool calling | Model viết code gọi tool, chỉ output cuối vào context |
| Supervisor / worker | Agent chia việc / agent làm việc |

## Độ tin cậy và quy mô
| Thuật ngữ | Nghĩa |
|---|---|
| Acceleration / ramp limit | Giới hạn tốc độ tăng tải, dù còn dưới hạn mức |
| Backpressure | Bên nhận báo bên gửi chậm lại |
| Binding constraint | Giới hạn chạm tới đầu tiên |
| Canary | Cho một phần nhỏ người dùng thật chạy bản mới |
| Circuit breaker | Tạm ngừng gọi dịch vụ đang hỏng |
| Feature parity | Hai nền tảng có cùng tính năng |
| Graceful degradation | Phục vụ mức thấp hơn thay vì sập |
| ITPM / OTPM | Token vào / ra mỗi phút |
| Jitter | Phần ngẫu nhiên trong thời gian chờ |
| Noisy neighbor | Tenant chiếm tài nguyên của tenant khác |
| Shadow | Chạy song song, không dùng kết quả |
| Token passthrough | Chuyển token của client xuống API sau, bị cấm trong MCP |

## Retrieval
| Thuật ngữ | Nghĩa |
|---|---|
| BM25 | Thuật toán tìm theo từ khoá phổ biến |
| Groundedness | Mức câu trả lời được nguồn ủng hộ |
| Hybrid search | Kết hợp lexical và vector |
| Recall@k | Tỷ lệ câu hỏi có tài liệu đúng trong k kết quả đầu |
| Reranking | Xếp lại ứng viên bằng model chính xác hơn |
| RRF | Gộp nhiều bảng xếp hạng bằng tổng 1/(k + hạng) |

## Observability và sự cố
| Thuật ngữ | Nghĩa |
|---|---|
| Blameless postmortem | Phân tích sự cố tập trung vào hệ thống |
| Burn rate | Tốc độ tiêu error budget |
| Cohort | Nhóm trace có chung đặc điểm |
| Drift | Chất lượng hoặc input trôi dần |
| Error budget | Phần được phép hỏng theo SLO |
| MTTR | Thời gian trung bình để khôi phục |
| Runbook | Hướng dẫn từng bước cho một loại sự cố |
| Shed load | Chủ động từ chối bớt tải |
| SLI / SLO | Chỉ số đo / mục tiêu cho chỉ số đó |
| Span / trace | Một đoạn việc / toàn bộ hành trình |
| Tail-based sampling | Quyết định giữ trace sau khi nó kết thúc |
| TTFT | Thời gian tới token đầu tiên |

## Evaluation
| Thuật ngữ | Nghĩa |
|---|---|
| Calibration | Đối chiếu judge với nhãn người |
| Cohen's kappa | Mức đồng ý sau khi trừ may rủi |
| Contamination | Ca eval lọt vào prompt hoặc dữ liệu huấn luyện |
| Golden set | Ca đại diện có đáp án được xác nhận |
| Guardrail metric | Chỉ số không được xấu đi trong A/B test |
| Held-out | Phần để riêng, không dùng khi chỉnh |
| Position / verbosity bias | Judge thiên vị theo vị trí / độ dài |
| Saturation | Mọi bản đều đạt gần tối đa |
| Slice | Nhóm con của tập eval |

## Bảo mật
| Thuật ngữ | Nghĩa |
|---|---|
| Audience | Bên mà token được cấp cho |
| Confused deputy | Dịch vụ quyền cao bị lợi dụng làm thay |
| Lethal trifecta | Dữ liệu riêng tư + input không tin cậy + kênh ra ngoài |
| Memory poisoning | Cài chỉ dẫn độc vào bộ nhớ dài hạn |
| NIST AI RMF | Khung quản trị rủi ro: Govern, Map, Measure, Manage |
| OWASP Top 10 for LLM | Danh mục rủi ro kỹ thuật của ứng dụng LLM |
| Tool poisoning | Chỉ dẫn độc trong mô tả hoặc output của tool |
| WIF | Đổi token ngắn hạn của nền tảng lấy credential ngắn hạn |
| ZDR | Nhà cung cấp không lưu nội dung |

## Đội agent
| Thuật ngữ | Nghĩa |
|---|---|
| Escalation | Chuyển cho người khi vượt thẩm quyền |
| Fleet telemetry | Số liệu gộp của cả đội agent |
| Headless | Chạy không giao diện, `claude -p` |
| Managed settings | Cấu hình tổ chức, người dùng không ghi đè |
| Merge gating | Có quyền chặn merge |
| Shadow mode | Nhận xét nhưng chưa ảnh hưởng merge |
| Worktree | Thư mục làm việc riêng của cùng repo |
