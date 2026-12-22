# Domain 7: Năng suất và hỗ trợ đội phát triển (8%)

> Một workflow chạy tốt ở một đội chưa phải là một workflow cho cả công ty. Khác biệt nằm ở **phiên bản, chủ sở hữu, và thứ được khoá từ trung tâm**.

Nền cần có: [Architect Foundations domain 3](../../claude_certified_architect_foundations/theory/03_claude_code.md) và [Developer Professional domain 8](../../claude_certified_developer_professional/theory/08_fleet_operations.md). Thực hành: [lab 12](../lab_offline/README.md).

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **Plugin** | Gói chứa skill, hook, subagent, command, cấu hình MCP để cài một lần |
| **Marketplace** | Danh mục plugin mà tổ chức cho phép cài |
| **Managed settings** | Cấu hình do quản trị áp, người dùng không ghi đè được |
| **Permission mode** | Mức tự động mặc định của phiên: hỏi, tự sửa, chỉ lập kế hoạch... |
| **Deny / ask / allow rule** | Luật cho từng tool: chặn / luôn hỏi / tự cho |
| **PreToolUse hook** | Code của bạn chạy trước mỗi lần gọi tool, chặn được |
| **Headless** | Chạy không người ngồi trước máy: `claude -p` |
| **Named owner** | Một người cụ thể chịu trách nhiệm, không phải "cả đội" |

## 2. Đóng gói và phân phối

```
đội A chứng minh  ──►  plugin có phiên bản  ──►  marketplace nội bộ  ──►  nhóm nhỏ  ──►  toàn công ty
```
Plugin có manifest ở `.claude-plugin/plugin.json`, marketplace có `.claude-plugin/marketplace.json`.

| Khoá từ trung tâm | Để đội tự quyết |
|---|---|
| Deny rule cho secret, lệnh phá huỷ | Quy ước code trong CLAUDE.md của đội |
| Hook guardrail | Skill riêng của đội |
| Danh sách marketplace, MCP server được dùng | Chọn plugin trong danh sách đó |
| Giới hạn model, chi tiêu | Cách chia việc |

Quy tắc phân chia: thứ giữ cho workflow **an toàn khi không ai trông** thì khoá ở trung tâm.

| Mục tiêu | Khoá trong managed settings |
|---|---|
| Chỉ cho marketplace trong danh sách | `strictKnownMarketplaces` |
| Bắt buộc hoặc cấm một plugin | `enabledPlugins` |
| Chỉ hook của tổ chức chạy | `allowManagedHooksOnly` |
| Chỉ luật quyền của tổ chức có hiệu lực | `allowManagedPermissionRulesOnly` |
| Giới hạn model được chọn | `availableModels` |
| Tắt mode auto / bypass | `permissions.disableAutoMode`, `permissions.disableBypassPermissionsMode` (giá trị `"disable"`) |

**Cách làm sai:** chép cấu hình vào 200 repo (200 bản trôi dạt), hoặc phát hành plugin không phiên bản, không chủ, không cách quay lui.

## 3. Permission mode

| Mode | Tự chạy | Dùng khi |
|---|---|---|
| `default` | Đọc file; việc khác thì hỏi | Làm việc nhạy cảm, có người ngồi đó |
| `acceptEdits` | Thêm sửa file và lệnh file thông dụng trong thư mục làm việc | Người theo dõi sát, xem diff sau |
| `plan` | Đọc và lập kế hoạch, chưa sửa cho tới khi duyệt | Khảo sát, thay đổi lớn |
| `auto` | Gần như mọi thứ, có một classifier xét việc rủi ro | Giảm số lần hỏi; **không** phải bảo đảm an toàn |
| `dontAsk` | Chỉ thứ đã duyệt sẵn; còn lại **chặn**, không hỏi | **CI, chạy không người** |
| `bypassPermissions` | Gần như mọi thứ, không hỏi | Chỉ trong container hoặc VM cô lập |

- **Deny rule thắng ở mọi mode**, kể cả `bypassPermissions`.
- `plan` không phải khoá cứng. Cần chắc chắn chỉ đọc thì dùng deny rule.
- `dontAsk` an toàn đúng bằng danh sách allow của bạn.
- Quy tắc bắt buộc thì dùng hook hoặc deny, không dùng câu chữ trong CLAUDE.md.

Mẫu cho CI:
```bash
claude -p "Chạy test, tóm tắt lỗi" --permission-mode dontAsk \
  --allowedTools "Read,Grep,Bash(npm test *)" --max-turns 20 --output-format json
```

**Subagent** cũng theo quyền tối thiểu: agent review chỉ cần đọc, không cần Write, không cần credential triển khai.

## 4. Trách nhiệm với code do AI viết

| Nguyên tắc | Nghĩa là |
|---|---|
| **Có một tác giả là người** | Tên một người trên mỗi PR, giải thích được code làm gì và vì sao |
| **Cùng tiêu chuẩn** | Không nới cho "PR nhỏ do AI viết", không siết vô cớ |
| **Cổng tự động là bắt buộc** | Test, lint, eval phải qua |
| **Không tự duyệt** | AI không duyệt hay merge thay đổi của chính nó |
| **AI review là thêm vào** | Không thay phán đoán của người |

Checklist trước khi merge: đúng yêu cầu, bảo mật, bảo trì được, và **người chịu trách nhiệm hiểu nó**. "Test xanh" chỉ trả lời được ý đầu, và chỉ một phần.

## 5. Ví dụ giải đề

> *Đội nền tảng có một workflow dọn dependency, chạy hằng đêm bằng `bypassPermissions` trên máy build có secret production. Họ muốn cả công ty dùng. Sửa gì trước?*

<details><summary>Lời giải</summary>

Đổi sang **`dontAsk` với danh sách allow hẹp**, đưa ra khỏi máy có secret, thêm hook chặn. Rồi mới đóng thành plugin có phiên bản và chủ sở hữu, phát qua marketplace, guardrail nằm trong managed settings. Nhân rộng trước rồi siết sau là nhân rộng rủi ro.
</details>

## Tự kiểm tra
1. Dev than bị hỏi quyền quá nhiều và đề nghị `bypassPermissions` cho cả đội. Đề xuất thay thế?
2. PR do agent viết, agent khác duyệt, test xanh, merge tự động. Lỗi quản trị nào?
3. Bản cập nhật plugin làm hỏng 30 đội cùng lúc. Quy trình thiếu gì?

<details><summary>Đáp án</summary>

1. Allow rule cho các lệnh lặp lại an toàn, `acceptEdits` cho sửa file, giữ deny rule. Tắt bypass bằng managed settings.
2. Không có người nào chịu trách nhiệm. Cần một tác giả là người, hiểu và duyệt thay đổi.
3. Ghim phiên bản, phát cho nhóm nhỏ trước, và cách rollback.
</details>

Tiếp theo: [Luyện tập](luyen_tap.md)
