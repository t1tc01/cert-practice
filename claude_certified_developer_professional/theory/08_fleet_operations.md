# Domain 8: Vận hành đội agent lập trình (10%)

> Khi agent viết code nhanh hơn người đọc, nút thắt chuyển sang **kiểm chứng**. Domain này là về giữ cho kiểm chứng đi trước.

Nền cần có: [Foundations mảng 3](../../claude_certified_developer_foundations/theory/03_claude_code.md). Thực hành: [lab 10](../lab_offline/README.md).

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **Git worktree** | Thư mục làm việc thứ hai của cùng một repo, trên nhánh riêng |
| **Fleet** | Nhiều agent chạy cùng lúc |
| **Fleet telemetry** | Số liệu gộp của cả đội: tỷ lệ xong, retry, xung đột, chi phí |
| **Headless** | Chạy không giao diện: `claude -p` |
| **Shadow mode** | Công cụ chạy và ghi nhận xét, nhưng chưa ảnh hưởng tới merge |
| **Merge gating** | Có quyền chặn merge |
| **Escalation** | Chuyển cho người khi vượt thẩm quyền hoặc bị kẹt |
| **Managed settings** | Cấu hình do tổ chức áp, người dùng không ghi đè được |

## 2. Agent song song

### Chia việc
Chia theo **module hoặc file**, giao diện giữa các phần được chốt trước. Chia theo tầng ("người thêm API, người thêm log") khiến ai cũng sửa cùng file.

1. Làm trước phần chung (schema, interface), merge.
2. Mỗi agent một worktree, một nhánh, một vùng file.
3. Chốt sẵn thứ tự merge và ai xử lý xung đột.
4. **Bước tích hợp**: sau khi gộp chạy lại toàn bộ test. Từng nhánh xanh không đảm bảo gộp lại xanh.

```powershell
claude --worktree module-order
```
Lệnh tạo `.claude/worktrees/module-order/` trên nhánh `worktree-module-order`. Subagent tự cô lập bằng `isolation: worktree` trong frontmatter. File bị gitignore như `.env` không tự có trong worktree mới: liệt kê trong `.worktreeinclude`. Worktree cô lập **file**, không cô lập database, cổng mạng hay dịch vụ dùng chung.

### Đọc fleet telemetry
| Mẫu | Nguyên nhân có thể |
|---|---|
| Xung đột tập trung ở vài file | Chia việc chồng chéo |
| Một loại tác vụ retry nhiều | Mô tả thiếu, thiếu tool |
| Test qua ở nhánh, hỏng khi gộp | Thiếu bước tích hợp, giao diện chưa chốt |
| PR chờ review ngày càng lâu | Song song quá mức năng lực review |

Thêm agent khi review đã nghẽn chỉ làm dài hàng đợi.

## 3. Kiểm chứng và AI code review

Xếp từ rẻ và chắc tới đắt: type check → lint → test → static analysis → AI review → người. Lớp trước lọc bớt cho lớp sau.

### Lộ trình cho AI review
1. **Shadow**: AI nhận xét, chưa ảnh hưởng merge.
2. Đối chiếu với người, đo **precision** (báo có đúng không) và **recall** (có bỏ sót không) **theo nhóm rủi ro**.
3. Đạt ngưỡng ở nhóm nào thì cho chặn ở nhóm đó.
4. Tiếp tục theo dõi false positive: review ồn sẽ bị bỏ qua, kể cả lúc nó đúng.

**Người vẫn duyệt** auth, thanh toán, migration, hạ tầng. Độ sâu review theo **rủi ro**, không theo số dòng.

**Độc lập:** agent viết code không được là người kiểm chứng duy nhất. Nó mang theo cùng giả định sai. Dùng phiên mới, context sạch, và test mà agent viết code không được tự nới lỏng.

Tính năng Code Review của Claude chỉ đăng nhận xét, tự nó không duyệt hay chặn PR (check run kết thúc ở trạng thái trung lập). Muốn chặn phải tự thiết kế ở tầng branch protection hoặc CI. File hướng dẫn `REVIEW.md` được đọc từ nhánh gốc, nên PR không tự sửa luật review cho mình.

## 4. Agent không giám sát

| Kiểu | Ví dụ | Điều kiện dừng |
|---|---|---|
| Theo mục tiêu | "Nâng coverage module X lên 80%" | Đạt mục tiêu, hoặc hết ngân sách |
| Theo lịch | Dọn dependency mỗi tuần | Xong một lượt |
| Theo sự kiện | CI hỏng thì điều tra | Có PR đề xuất, hoặc escalate |

### Khung an toàn
| Cần có | Trong Claude Code |
|---|---|
| Trần lượt và tiền | `--max-turns`, `--max-budget-usd` (ước tính phía client, có thể vượt nhẹ) |
| Quyền hẹp | `--allowedTools`, `--permission-mode dontAsk` |
| Kết quả máy đọc được | `--output-format json`; xem `is_error` trước |
| Nối lại sau crash | `--resume <session-id>` + checkpoint tiến độ ra ngoài |
| Cô lập | Container hoặc sandbox, credential riêng |
| Định nghĩa "xong" | Kiểm tra được bằng lệnh, ví dụ test qua |

**Thông báo** khi xong **và** khi bất thường. Im lặng không được hiểu là thành công.

**Escalate** khi: thiếu quyền, bước không đảo ngược, bằng chứng mâu thuẫn, hoặc thử cùng cách hai lần không xong. Không để agent tự tìm đường vòng.

**CI hỏng:** agent thu thập log, tìm commit nghi ngờ, mở **pull request** đề xuất. Không push thẳng `main`, không tắt test cho xanh. Log CI và nội dung PR từ fork là **input không tin cậy**, nên job đó không được giữ secret production.

## 5. Cấu hình toàn tổ chức

### Ai quyết định cái gì
| Tầng | Dùng cho |
|---|---|
| **Managed settings** | Chính sách: deny rule, allowlist MCP, telemetry, hook bắt buộc |
| Project settings | Quy ước của repo |
| User settings | Sở thích cá nhân |

Managed đứng trên cả tham số dòng lệnh. Có thể phát từ máy chủ claude.ai (gói Team, Enterprise) hoặc qua MDM và file trên máy.

### Khoá cho đúng
| Mục tiêu | Khoá |
|---|---|
| Chỉ luật quyền của tổ chức có hiệu lực | `allowManagedPermissionRulesOnly` |
| Chỉ hook của tổ chức chạy | `allowManagedHooksOnly` |
| Người dùng không nới allowlist MCP | `allowManagedMcpServersOnly` + `allowedMcpServers` |
| Áp đúng bộ MCP server cố định | `managed-mcp.json` |

**Bẫy MCP:**
- Có `allowedMcpServers` mà thiếu `allowManagedMcpServersOnly` thì người dùng thêm được vào danh sách trong settings của họ.
- Allowlist theo `serverName` chỉ là nhãn, không phải kiểm soát bảo mật. Dùng `serverUrl` hoặc `serverCommand`.
- Denylist thắng allowlist.

### Gateway, telemetry, chia sẻ
- **Gateway** (`ANTHROPIC_BASE_URL`) gom auth, log, chi phí. Xem yêu cầu ở [Domain 2](02_integration_reliability.md).
- **OpenTelemetry**: `claude_code.cost.usage`, `claude_code.token.usage`, `claude_code.code_edit_tool.decision`... cho biết mức dùng, chi phí, tỷ lệ chấp nhận. Số dòng code không đo giá trị.
- **Skill, prompt, MCP server dùng chung** chạy với quyền của rất nhiều người, nên cần chủ sở hữu, review, phiên bản, eval và cách gỡ. Đối xử như thư viện nội bộ.
- Rollout cấu hình theo nhóm nhỏ trước. Một deny rule sai chặn cả công ty.

## 6. Ví dụ giải đề

> *AI review có precision 82%, recall 75% trên toàn bộ PR. Đội muốn cho chặn merge mọi PR. Riêng PR về auth: precision 40%, recall 40%. Quyết định?*

<details><summary>Lời giải</summary>

**Cho chặn ở nhóm rủi ro thường nếu nhóm đó đạt ngưỡng; auth giữ shadow và người duyệt.** Số gộp che cả hai chiều: nhóm thường tốt hơn, nhóm auth tệ hơn nhiều. Bỏ hẳn AI review thì lãng phí phần tốt; hạ ngưỡng cho auth thì đúng chỗ nguy hiểm nhất lại lỏng nhất.
</details>

## Tự kiểm tra
1. Tám agent, tám nhánh xanh, gộp lại hỏng build. Thiếu gì?
2. Agent đêm báo exit code 0 nhưng không có PR. Thiết kế thiếu gì?
3. Nhân viên tự thêm được MCP server lạ dù công ty có allowlist. Vì sao?

<details><summary>Đáp án</summary>

1. Bước tích hợp chạy toàn bộ test sau mỗi lần merge, và giao diện chốt trước.
2. Định nghĩa "xong" kiểm tra được (có PR, test qua) và thông báo khi bất thường.
3. Thiếu `allowManagedMcpServersOnly`, hoặc allowlist khớp theo tên.
</details>

Tiếp theo: [Luyện tập](luyen_tap.md)
