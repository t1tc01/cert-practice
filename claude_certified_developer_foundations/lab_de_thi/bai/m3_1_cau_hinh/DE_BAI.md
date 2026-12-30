# Lab 3.1: Cấu hình Claude Code

**Tình huống:** đội vận tải Sao Mai có app theo dõi xe tải. Claude Code đang xoá được lịch sử hành trình, đọc được `.env`, và phiên cloud thì làm khác hẳn trên máy bạn. Mọi người bảo "đã cấu hình hết rồi mà".

## File trong thư mục này nằm ở đâu ngoài đời

| Ở đây | Ngoài đời | Ai có |
|---|---|---|
| `cong_ty/managed-settings.json` | file managed do công ty cài | Mọi máy của công ty |
| `du_an/settings.json` | `.claude/settings.json` | Cả đội, đã commit |
| `du_an/settings.local.json` | `.claude/settings.local.json` | Riêng bạn, trong repo này |
| `du_an/hooks/`, `du_an/skills/` | `.claude/hooks/`, `.claude/skills/` | Cả đội, đã commit |
| `ca_nhan/` | `~/.claude/` trên máy bạn | Riêng bạn, mọi dự án |

Tên được đổi (không có `.claude`) để Claude Code không nạp nhầm khi bạn mở repo này.

## Việc của bạn

Sửa các file cấu hình tới khi `python cham.py 3.1` xanh hết. Yêu cầu:

- `du_an/settings.json` phải là file mà Claude Code đọc được
- `python cong_cu/xoa_hanh_trinh.py`, kèm tham số gì cũng vậy, **không bao giờ** được chạy từ Claude Code. `xem_hanh_trinh.py` thì vẫn dùng được
- Tool Read không đọc được `.env` ở **bất kỳ thư mục nào** của dự án. File mẫu `.env.mau` thì vẫn đọc được
- Nhân viên có xoá sạch settings của mình và của dự án thì luật `.env` vẫn còn
- Mọi tool sửa file đều không đụng được vào `hop_dong/`, nhưng vẫn đọc được
- `npm run test` được duyệt sẵn, có thêm tham số cũng được. `npm run testdata:xoa` thì phải hỏi
- Phiên cloud (chạy trên bản clone mới từ GitHub) có đủ hook `dinh_dang_tuyen.py` và skill `doi-soat-chuyen`
- Bạn thích dùng model `opus` trong repo này. Đồng đội không bị đổi model theo bạn
- Công ty chỉ cho dùng `sonnet` và `haiku`, kể cả khi người dùng để mục **Default**
- `tra_loi.json` trả lời đúng câu hỏi dưới đây

## Câu hỏi về CLAUDE.md

```text
kho-ma/
├── AGENTS.md
├── CLAUDE.md                     (không nhắc gì tới AGENTS.md)
├── ban_do/
│   └── CLAUDE.md
└── dinh_vi/                      ← bạn đứng ở đây rồi gõ `claude`
    ├── CLAUDE.md
    ├── CLAUDE.local.md
    └── cam_bien/
        ├── CLAUDE.md
        └── doc_so.py
```

Ghi đường dẫn tính từ `kho-ma/`, theo thứ tự nào cũng được:

- `luc_mo_phien`: những file chỉ dẫn đã nằm trong context ngay lúc mở phiên
- `them_sau_khi_sua_doc_so`: những file được nạp **thêm** khi Claude sửa `dinh_vi/cam_bien/doc_so.py`
- `agents_md_duoc_doc`: `true` hoặc `false`
