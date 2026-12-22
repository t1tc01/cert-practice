# Domain 3: Cấu hình Claude Code và quy trình (20%)

> Hỏi hai câu cho mọi chỉ dẫn: **ai cần nó?** (mình tôi hay cả đội) và **khi nào cần nó?** (luôn luôn, theo file, hay khi gọi).

Nền cần có: [Developer Foundations mảng 3](../../claude_certified_developer_foundations/theory/03_claude_code.md). Thực hành: [lab 5](../lab_offline/README.md).

## 1. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **CLAUDE.md** | File chỉ dẫn được nạp vào context mỗi phiên |
| **Rules** | File chỉ dẫn theo chủ đề trong `.claude/rules/`, có thể chỉ nạp theo đường dẫn |
| **Skill** | Gói chỉ dẫn nạp khi cần, nằm trong `SKILL.md` |
| **Slash command** | Lệnh `/ten` chạy một prompt soạn sẵn |
| **Frontmatter** | Khối YAML giữa hai dòng `---` ở đầu file |
| **Plan mode** | Chế độ khảo sát và lập kế hoạch, chưa sửa file |
| **Explore subagent** | Subagent dựng sẵn để tìm và đọc code, trả về tóm tắt |
| **Headless / print mode** | Chạy một prompt rồi thoát, không chờ người: `claude -p` |

## 2. Thứ bậc CLAUDE.md (3.1)

| Cấp | Vị trí | Ai nhận |
|---|---|---|
| User | `~/.claude/CLAUDE.md` | Chỉ mình bạn, mọi dự án |
| Project | `./CLAUDE.md` hoặc `./.claude/CLAUDE.md` | Cả đội, qua git |
| Thư mục con | `packages/api/CLAUDE.md` | Ai làm việc với file trong thư mục đó |

Các file được **ghép lại**, không thay thế nhau. (Sản phẩm còn có cấp do tổ chức quản lý và `CLAUDE.local.md` cá nhân cho từng dự án.)

- **Người mới vào đội không nhận được quy ước?** Gần như chắc chắn nó nằm ở cấp user của ai đó.
- **File quá dài?** Tách: `@docs/testing.md` để import, hoặc chia thành `.claude/rules/testing.md`, `deployment.md`... Import chỉ giúp sắp xếp, nội dung vẫn vào context; muốn tiết kiệm token thì dùng rule có `paths`.
- **Monorepo:** CLAUDE.md của mỗi package import đúng các chuẩn mà package đó cần.
- **Mỗi phiên một kiểu?** Gõ `/memory` để xem file nào đang được nạp.
- CLAUDE.md là **chỉ dẫn**, không cưỡng chế. Bắt buộc thì dùng hook hoặc quyền.

## 3. Rule theo đường dẫn (3.3)

```markdown
---
paths: ["**/*.test.tsx", "**/*.test.ts"]
---
Dùng Testing Library. Không snapshot cho component có trạng thái.
```

| Quy ước áp dụng cho | Dùng |
|---|---|
| Mọi file trong repo | CLAUDE.md gốc |
| Đúng một thư mục | CLAUDE.md thư mục con, hoặc rule |
| Một **loại file nằm rải rác** | Rule với glob |
| Một quy trình gọi theo yêu cầu | Skill |

Rule không có `paths` thì luôn được nạp.

## 4. Command và skill (3.2)

| | Cả đội (git) | Cá nhân |
|---|---|---|
| Command | `.claude/commands/review.md` | `~/.claude/commands/` |
| Skill | `.claude/skills/review/SKILL.md` | `~/.claude/skills/` |

Sản phẩm hiện tại đã gộp command vào skill; thư mục `commands/` vẫn chạy và vẫn là đáp án đúng trong đề.

| Frontmatter | Tác dụng |
|---|---|
| `context: fork` | Chạy trong subagent riêng, output dài không tràn vào hội thoại chính |
| `allowed-tools` | Tool dùng trong skill (xem ghi chú) |
| `argument-hint` | Gợi ý tham số khi người dùng gõ lệnh |

> **Đề và sản phẩm khác nhau.** Exam guide mô tả `allowed-tools` như cách **giới hạn** tool trong lúc skill chạy. Theo tài liệu hiện tại, nó chỉ **duyệt sẵn** các tool đó; tool khác vẫn gọi được theo quyền thường. Muốn chặn thật thì dùng `disallowed-tools` hoặc luật deny.

- **Skill hay CLAUDE.md?** Chuẩn áp dụng mọi lúc → CLAUDE.md. Quy trình cho một loại việc → skill.
- Muốn biến thể riêng của skill chung: tạo bản cá nhân với **tên khác**, để không ảnh hưởng đồng đội.
- `context: fork` hợp với phân tích codebase, brainstorm: đọc nhiều, chỉ cần kết luận.

## 5. Plan mode hay làm luôn (3.4)

| Dấu hiệu | Chọn |
|---|---|
| Nhiều hướng hợp lý, quyết định kiến trúc, hàng chục file | **Plan mode** |
| Lỗi một file, stack trace rõ; thêm một phép kiểm tra | **Làm luôn** |
| Khảo sát sinh nhiều output dài | **Explore subagent**, giữ context chính gọn |

Kết hợp được: lập kế hoạch cho việc chuyển thư viện, duyệt, rồi thực hiện trực tiếp. Độ phức tạp **đã nêu trong đề** thì đừng chọn "cứ làm, vướng mới chuyển sang plan".

## 6. Tinh chỉnh qua nhiều vòng (3.5)

| Tình huống | Kỹ thuật |
|---|---|
| Mô tả bằng lời, mỗi lần ra một kiểu | 2–3 cặp **input/output cụ thể** |
| Hành vi kiểm tra được | **Viết test trước**, đưa lại đúng lỗi test |
| Lĩnh vực lạ, sợ sót | **Phỏng vấn**: để Claude hỏi bạn trước khi làm |
| Nhiều lỗi **ảnh hưởng lẫn nhau** | Nêu hết trong một message |
| Nhiều lỗi **độc lập** | Sửa lần lượt |

## 7. Claude Code trong CI/CD (3.6)

```bash
claude -p "Review diff này theo tiêu chí trong CLAUDE.md" \
  --output-format json --json-schema "$(cat findings.schema.json)"
```

| Nhu cầu | Cách làm |
|---|---|
| Job không treo chờ người | `-p` (`--print`) |
| Kết quả để máy đăng thành comment | `--output-format json` với `--json-schema` |
| Biết chuẩn test, fixture, tiêu chí review | Ghi vào CLAUDE.md |
| Push thêm commit mà không lặp comment cũ | Đưa phát hiện lần trước vào, yêu cầu chỉ báo cái **mới** hoặc **chưa sửa** |
| Không sinh test trùng | Đưa file test hiện có vào context |
| Review khách quan | **Phiên riêng**, không dùng phiên đã viết code |

Khi chạy không người trông, đặt thêm trần: `--max-turns`, `--max-budget-usd`.

Vì sao phiên viết code review kém: nó còn giữ lý lẽ của chính mình, nên ít nghi ngờ các quyết định đó.

## 8. Ví dụ giải đề

> *Lệnh `/analyze-deps` của đội in ra hàng nghìn dòng. Sau khi chạy, Claude trả lời kém hẳn về việc đang làm. Sửa thế nào?*

<details><summary>Lời giải</summary>

Đặt **`context: fork`** cho skill: nó chạy trong context riêng và chỉ trả tóm tắt. `/clear` sau mỗi lần chạy thì mất luôn việc đang làm. Chuyển nội dung sang CLAUDE.md làm nó được nạp **mọi lúc**, còn tệ hơn.
</details>

## Tự kiểm tra
1. Quy ước cho file Terraform, nằm trong một thư mục `terraform/`. Quy ước cho file test, nằm khắp nơi. Đặt ở đâu?
2. CI chạy `claude "..."` bị treo. Thiếu gì? Muốn kết quả máy đọc được thì thêm gì?
3. Sửa hai lỗi: một ở định dạng ngày, một ở màu nút. Gửi chung hay riêng?

<details><summary>Đáp án</summary>

1. Terraform: CLAUDE.md trong thư mục đó, hoặc rule `terraform/**/*`. Test: rule với `**/*.test.*`, vì CLAUDE.md gắn với thư mục.
2. `-p`. Thêm `--output-format json` và `--json-schema`.
3. Độc lập nên sửa lần lượt. Gửi chung khi cách sửa cái này ảnh hưởng cái kia.
</details>

Tiếp theo: [Domain 4](04_prompt_structured_output.md)
