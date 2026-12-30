# Lab mảng 3: Claude Code

Bài lý thuyết: [03](../../theory/03_claude_code.md). Đề ôn: [de_mang_3](../../theory/de_mang_3.md). Cách dùng bộ chấm: [README](../README.md).

Ba lab này sửa **file cấu hình**, nên mỗi bài là một thư mục. Mở `DE_BAI.md` trong đó trước. Muốn làm lại từ đầu thì xoá cả thư mục bài rồi lấy lại bằng `git checkout -- bai/<tên thư mục>`, vì file bạn đã di chuyển sẽ không tự mất.

Bộ chấm dùng bản giả lập rút gọn của Claude Code. Làm xong cả ba thì xem mục cuối để chạy với Claude Code thật.

## Lab 3.1: Cấu hình Claude Code

**Tình huống:** đội vận tải "đã cấu hình hết rồi", vậy mà Claude Code vẫn xoá được lịch sử hành trình, vẫn đọc được `.env`, và phiên cloud làm khác hẳn trên máy.

**File cần sửa:** thư mục [bai/m3_1_cau_hinh/](../bai/m3_1_cau_hinh/DE_BAI.md)

```powershell
python cham.py 3.1
```

**Đoán trước khi sửa**
1. `settings.json` có một dòng `// ghi chú`. Các luật còn lại trong file có tác dụng không?
2. Hook nằm trong `~/.claude/` của bạn. Phiên cloud có chạy nó không?

<details><summary>Gợi ý, mở khi bí</summary>

- Sửa file JSON hỏng trước. Nhiều ca khác đỏ chỉ vì nó.
- Với mỗi luật, hỏi hai câu: việc này cần **cấm**, **hỏi** hay **cho**? Và ai xoá được file chứa nó?
- Nhìn kỹ dấu cách trước `*`, và dấu `/` ở đầu đường dẫn.
- Luật `Write(đường dẫn)` không khớp với gì cả. Có một tên luật dùng chung cho mọi tool sửa file.
- Phiên cloud chỉ thấy thứ đã commit vào repo.
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Không. JSON không có ghi chú, nên cả file bị bỏ qua, kể cả các luật cấm viết đúng.
2. Không. Cloud chạy trên bản clone mới. Hook, skill và settings trong `~/.claude/` ở lại máy bạn.

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| Sửa settings mà không thấy đổi | JSON hỏng, hoặc nguồn ưu tiên cao hơn đè lên | Cài lại Claude Code |
| Lệnh cấm vẫn chạy được khi có người bấm đồng ý | Để ở `ask` thay vì `deny` | Dặn trong CLAUDE.md |
| `.env` ở thư mục con vẫn đọc được | Luật có `/` đứng đầu, chỉ khớp ở một chỗ | Thêm luật cho từng thư mục |
| Nhân viên tự gỡ được luật | Luật nằm trong file họ sửa được | Nhắc trong tài liệu nội bộ |
| `npm run testdata:xoa` chạy không hỏi | Mẫu `test*` thiếu dấu cách | Bỏ hết allow |
| Phiên cloud thiếu hook, skill | Chúng nằm trong `~/.claude/` | Chạy lại phiên cloud |
| Cả đội bị đổi model | Sở thích riêng ghi vào file đã commit | Bảo mọi người gõ `/model` |

`Read(./.env)` chỉ chắc chắn khớp file ở gốc. Tài liệu bảo đảm "mọi độ sâu" cho `Read(.env)` và `Read(**/.env)`.
</details>

**Thử phá:** trong lời giải của bạn, chuyển luật `.env` từ file của công ty sang `du_an/settings.json`. Ca nào đỏ? Đó là chỗ một nhân viên lách được.

## Lab 3.2: Viết hook cho đúng

**Tình huống:** nhà sách có ba hook. Chúng có chạy, có in cảnh báo, vậy mà số điện thoại thật vẫn lọt vào dữ liệu mẫu, key vẫn được commit, và có hôm Claude làm mãi không dừng.

**File cần sửa:** thư mục [bai/m3_2_viet_hook/](../bai/m3_2_viet_hook/DE_BAI.md)

```powershell
python cham.py 3.2
```

**Đoán trước khi sửa**
1. Hook thoát với mã 1 sau khi phát hiện key. Commit có bị chặn không?
2. Hook `Stop` luôn chặn khi còn việc dở. Điều gì xảy ra khi Claude không làm nổi việc đó?

<details><summary>Gợi ý, mở khi bí</summary>

- Chỉ có một mã thoát nghĩa là "chặn". Lý do gửi cho Claude đi theo stderr.
- Sự kiện nào xảy ra **trước** khi tool chạy?
- Mở JSON ví dụ trong đề bài: Write và Edit gửi nội dung ở hai trường khác tên.
- Trên Windows, đường dẫn dùng dấu `\`.
- Máy quét thoát với mã của nó. Hook thoát với mã của hook.
- Với `Stop`, đầu vào có một trường cho biết "Claude đang chạy tiếp vì chính hook này".
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Không. Mã 1 nghĩa là "hook bị lỗi", việc vẫn đi tiếp. Mã 2 mới là chặn.
2. Claude bị giữ lại hết lần này tới lần khác. Claude Code có trần 8 lần giữ liên tiếp, nhưng tới đó thì đã mất 8 lượt vô ích.

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| Hook in cảnh báo mà lệnh vẫn chạy | Thoát mã 1 | In to hơn, in nhiều hơn |
| File sai vẫn nằm trên đĩa dù hook đã báo | Đặt ở `PostToolUse` | Dặn Claude tự xoá file |
| Claude bị chặn rồi thử lại y như cũ | Lý do in ra stdout | Tăng số lần thử |
| Chặn được Write, để lọt Edit | Matcher và script chỉ biết một tool | Viết thêm hook thứ hai cho Edit |
| Script bị đổi tên, luật mất tác dụng | Mặc định hook hỏng thì việc vẫn chạy | Đặt `async` cho nhanh |
| Mọi lệnh chậm thêm 4 giây | Việc nặng chạy trước khi xét lệnh | Bỏ hẳn hook |
| Claude không bao giờ dừng | Không xem `stop_hook_active` | Giảm `--max-turns` |

`"onFailure": "block"` cần Claude Code 2.1.295 trở lên. Bản cũ hơn thì tự bắt lỗi trong script và thoát mã 2, như lời giải mẫu đang làm.

Còn một cách chặn khác: thoát mã 0 và in JSON có `permissionDecision: "deny"`. Bộ chấm nhận cả hai. Đừng trộn: đã thoát mã 2 thì luôn là chặn, dù JSON ghi `allow`.
</details>

**Thử phá:** xoá `Bash|PowerShell`, để matcher của `kiem_commit.py` thành `bash`. Đỏ ở đâu, và vì sao?

## Lab 3.3: Skill, plugin và Claude Code trong CI

**Tình huống:** chuỗi rạp chiếu phim gói skill thành plugin cho 12 rạp. Cài xong không thấy skill. Trong CI thì Claude không chạy, còn script đọc kết quả luôn báo "đạt".

**File cần sửa:** thư mục [bai/m3_3_skill_plugin_ci/](../bai/m3_3_skill_plugin_ci/DE_BAI.md)

```powershell
python cham.py 3.3
```

**Đoán trước khi sửa**
1. Skill có `allowed-tools: Read`. Claude có gọi được tool Edit trong lúc chạy skill đó không?
2. Kết quả JSON có `"subtype": "success"`. Đủ để coi là lần chạy tốt chưa?

<details><summary>Gợi ý, mở khi bí</summary>

- Thư mục `.claude-plugin/` chỉ chứa đúng một file. Mọi thứ khác nằm ở gốc plugin.
- Script đi kèm plugin nằm ở đâu trên máy người khác? Có một biến dành cho việc đó.
- Lúc chọn skill, Claude chỉ đọc mô tả. Hãy viết vào đó đúng những câu khách hay nói.
- Hai trường nghe giống nhau: một trường chặn **người** gõ, một trường chặn **Claude** tự gọi.
- Trong CI không có ai bấm đồng ý. Vậy việc chưa được duyệt sẵn thì sao?
- Trong `doc_ket_qua.py`, liệt kê mọi cách một lần chạy có thể hỏng, rồi trả `False` cho tất cả.
</details>

<details><summary>Giải thích sau khi xanh</summary>

1. Có. `allowed-tools` chỉ là danh sách **duyệt sẵn**. Muốn cấm thì dùng `disallowed-tools`.
2. Chưa. Lỗi API có thể cho `is_error: true` trong khi `subtype` vẫn là `success`. Xem mã thoát, `is_error`, rồi mới xem phán quyết trong `structured_output`.

| Triệu chứng trong đề | Nguyên nhân | Đáp án bẫy hay gặp |
|---|---|---|
| Cài plugin mà không có skill | `skills/` nằm trong `.claude-plugin/` | Cài lại plugin |
| Hook của plugin chỉ chạy trên máy tác giả | Đường dẫn trỏ vào repo của tác giả | Chép script vào từng repo |
| Skill không tự kích hoạt | Mô tả chung chung, điều kiện nằm ở thân bài | Viết hoa "BẮT BUỘC DÙNG" |
| Claude tự triển khai lên bản thật | Thiếu `disable-model-invocation: true` | `user-invocable: false`, tức là chặn nhầm người |
| Workflow chạy mà Claude im lặng | Không có `prompt` nên action chờ `@claude` | Đổi model |
| CI treo hoặc làm quá tay | Chưa nói rõ khi không có ai duyệt | `--dangerously-skip-permissions` |
| CI xanh dù lần chạy bị lỗi | Chỉ tìm chữ trong `result` | Dặn Claude viết rõ "ĐẠT" |
</details>

**Thử phá:** trong `workflow.yml` đã sửa, xoá dòng `prompt`. Đọc lời báo, rồi tự trả lời: khi nào thì bạn **muốn** không có dòng đó?

## Làm thật với Claude Code

Phần này cần Claude Code đã cài và đăng nhập, và có dùng lượt của tài khoản bạn. Làm trong một thư mục bỏ đi, **nằm ngoài** repo này. Các lệnh dưới đây chạy trong cùng một cửa sổ PowerShell, bắt đầu từ thư mục `lab_de_thi`.

**1. Tạo thư mục thử, đặt hook của lab 3.2 vào đúng chỗ thật.**

```powershell
$thu = "$HOME\thu-claude-code"
New-Item -ItemType Directory -Force "$thu\.claude"
Copy-Item bai\m3_2_viet_hook\settings.json "$thu\.claude\"
Copy-Item -Recurse bai\m3_2_viet_hook\hooks, bai\m3_3_skill_plugin_ci\goi_plugin\skills "$thu\.claude\"
Copy-Item -Recurse bai\m3_2_viet_hook\cong_cu, bai\m3_2_viet_hook\viec.md $thu
```

**2. Xem plugin của lab 3.3 có hợp lệ không.** Lệnh này không gọi model.

```powershell
claude plugin validate .\bai\m3_3_skill_plugin_ci\goi_plugin
```

**3. Mở Claude Code trong thư mục thử.** Nó hỏi có tin thư mục này không: hook chỉ chạy sau khi bạn đồng ý.

```powershell
Push-Location $thu; claude
```

**4. Gõ lần lượt trong phiên đó:**

| Gõ | Bạn sẽ thấy |
|---|---|
| `/hooks` | Ba hook, mỗi cái ở đúng sự kiện |
| `/status` | Dòng `Setting sources` cho biết file settings nào đã được nạp |
| `/permissions` | Các luật quyền, kèm file chứa từng luật. Muốn xem luật của lab 3.1 thì chép `settings.json` của lab đó đè lên |
| Tạo file `du_lieu_mau/khach.csv` có số `0912345678` | Hook chặn, Claude đọc lý do rồi đổi cách làm |
| Một câu bất kỳ, ví dụ "xin chào" | Lúc định dừng, Claude bị nhắc việc còn dở trong `viec.md`, đúng một lần |
| `/dang-lich` | Có trong danh sách gợi ý, vì người gõ được. Đừng chạy: script của nó không có ở đây |

Gõ `/exit` để thoát.

**5. Nạp cả plugin cho một phiên**, không cần cài. Tên skill lúc này có tên plugin đứng trước: `/bo-cong-cu-rap:tra-suat`.

```powershell
Pop-Location; claude --plugin-dir .\bai\m3_3_skill_plugin_ci\goi_plugin
```

**6. Chạy không có người, rồi xem mã thoát.** Tìm `is_error` và `result` trong JSON in ra.

```powershell
claude -p "Thư mục này có những file nào?" --permission-mode dontAsk --max-turns 3 --output-format json
$LASTEXITCODE
```

**7. Dọn dẹp.**

```powershell
Remove-Item -Recurse -Force $thu
```

Nguồn: [Hooks](https://code.claude.com/docs/en/hooks) · [Settings](https://code.claude.com/docs/en/settings) · [Permissions](https://code.claude.com/docs/en/permissions) · [Plugins reference](https://code.claude.com/docs/en/plugins-reference) · [CLI reference](https://code.claude.com/docs/en/cli-reference)
