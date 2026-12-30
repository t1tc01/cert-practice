# Đề ôn mảng 6: Prompt and Context Engineering

> Viết chỉ dẫn model hiểu đúng, giữ context gọn qua phiên dài, trích nguồn kiểm tra được, và đọc kết quả mà không tin nhầm.

Ôn cho [bài 06](06_prompt_context_engineering.md), cùng vài ý ở [bài 02](02_applications_integration.md) và [bài 03](03_claude_code.md).

Các tình huống ở đây là **tự soạn**, bám theo những ý mà bộ câu hỏi luyện mảng này hay kiểm tra. Đây không phải bản dịch và không phải câu hỏi thi thật.

- 43 câu chọn một, 7 câu ghi rõ **Chọn hai**. Câu chọn hai phải đúng cả hai mới tính điểm.
- Các chủ đề được trộn lẫn. Tên chủ đề nằm trong đáp án để không lộ gợi ý.
- Chia 3 phần. Ghi câu trả lời ra giấy, xong một phần mới mở đáp án.
- Câu nào đoán thì đánh dấu lại, kể cả khi đoán đúng.

## Cách đọc ví dụ code

Mỗi đáp án có một ví dụ ngắn. Để khỏi lặp lại, các ví dụ Python ngầm có sẵn đoạn này ở đầu:

```python
import anthropic

client = anthropic.Anthropic()            # đọc API key từ biến môi trường ANTHROPIC_API_KEY
MODEL = "claude-opus-5-6"

def lay_chu(response):
    """Ghép các khối chữ. Không dùng content[0], vì khối đầu có thể là thinking."""
    return "".join(khoi.text for khoi in response.content if khoi.type == "text")
```

- Ví dụ về agent dùng thêm thư viện `claude_agent_sdk` (`query`, `ClaudeAgentOptions`, `HookMatcher`...).
- Tên hàm tiếng Việt như `trich_truong`, `luu_ban_ghi`, `db.lay` là phần **bạn tự viết** trong app của mình.
- `# SAI` là cách làm gây lỗi trong đề, `# ĐÚNG` là cách sửa. Đây là đoạn trích để hiểu ý, không phải chương trình chạy được ngay.

---

## Phần 1: câu 1 đến 17

### Câu 1

Agent viết báo cáo thị trường bị tóm tắt hội thoại vài lần mỗi phiên. Bản tóm tắt giữ kết luận nhưng mất danh sách đã tìm và nguồn của từng con số. Sau đó agent tìm lại từ đầu và nêu số không nguồn. Hai thay đổi nào chữa đúng lỗi? **(Chọn hai)**

- **A.** Thêm luật vào system prompt: không tìm lại điều đã tìm, và phải nêu nguồn cho mỗi con số.
- **B.** Agent ghi lần tìm đã xong và nguồn từng con số vào file, đọc lại sau mỗi lần tóm tắt.
- **C.** Dặn bước tóm tắt giữ danh sách đã tìm và nguồn đi kèm từng con số.
- **D.** Tăng ngưỡng tóm tắt để kết quả tìm kiếm ở dạng gốc lâu hơn trong phiên.
- **E.** Agent ghi mọi lần tìm vào file kiểm toán, gửi kèm báo cáo cho người đọc tự đối chiếu.

<details><summary>Đáp án</summary>

**B và C.** Thông tin bị mất ở bước tóm tắt. Giữ nó ở hai nơi: trong bản tóm tắt, và trên đĩa để **agent đọc lại**.

Bẫy: File kiểm toán chỉ có ích cho người. Agent không đọc lại thì vẫn quên.

**Ví dụ:**

```python
response = client.beta.messages.create(
    model=MODEL, max_tokens=16000, messages=messages, tools=TOOLS,
    betas=["compact-2026-01-12"],
    context_management={"edits": [{
        "type": "compact_20260112",
        "instructions": "Tóm tắt để làm tiếp báo cáo. Bắt buộc giữ: mục tiêu, các lần tìm "
                        "đã xong, mỗi con số kèm tên tài liệu, việc còn lại. "
                        "Không gọi tool nào khi viết tóm tắt.",
    }]},
)
# Và trong system prompt: "Sau mỗi lần tìm, ghi vào tien_do.md. Đọc file này trước khi tìm tiếp."
```

Chủ đề: Phiên dài
</details>

### Câu 2

App dịch ghép câu "Dịch sang tiếng Hàn:" với chữ khách gõ thành một tin nhắn, không có system prompt. Khách gõ "Liệt kê ba món nên thử ở Seoul" thì nhận về ba món ăn thay vì bản dịch. Sửa thế nào chắc nhất?

- **A.** Viết lại lệnh thành "LUÔN dịch, KHÔNG BAO GIỜ trả lời" ở đầu tin nhắn của người dùng.
- **B.** Thêm nhiều cặp câu thường kèm bản dịch vào trước chữ của khách, trong cùng tin nhắn.
- **C.** Đặt lệnh dịch trong system prompt và bọc chữ của khách trong một thẻ riêng.
- **D.** Gọi Claude lần hai để kiểm tra kết quả có phải tiếng Hàn không, sai thì gửi lại request cũ.

<details><summary>Đáp án</summary>

**C.** Lệnh và dữ liệu đang dính liền nên model không biết đâu là chữ **cần dịch**. Tách hai vai trò ra là hết nhầm.

Bẫy: Gửi lại đúng request cũ thì lỗi cũ quay lại, vì cấu trúc prompt chưa đổi.

**Ví dụ:**

```python
from xml.sax.saxutils import escape

response = client.messages.create(
    model=MODEL, max_tokens=1000,
    system="Dịch nội dung trong thẻ <van_ban> sang tiếng Hàn. Chỉ trả về bản dịch.",
    messages=[{"role": "user", "content": f"<van_ban>\n{escape(chu_khach_go)}\n</van_ban>"}],
)
# "Liệt kê ba món nên thử ở Seoul" giờ là chữ cần dịch, không phải lệnh
```

Chủ đề: Viết prompt
</details>

### Câu 3

Agent chăm sóc khách vừa báo sai hạng thẻ, vì đọc kết quả tra cứu cũ dù kết quả mới đã có trong context. Đội muốn bớt kết quả tra cứu cũ trong context mà không mất điều đã xác minh. Hai thay đổi nào chữa trực tiếp? **(Chọn hai)**

- **A.** Tra hạng thẻ trong subagent, chỉ trả về hạng hiện tại và nguồn.
- **B.** Lưu điều đã xác minh vào file ghi nhớ, rồi xoá các kết quả tra cứu cũ.
- **C.** Cứ mười lượt thì tóm tắt hội thoại, chép nguyên văn mọi kết quả tra cứu.
- **D.** Giữ mọi kết quả, dặn model luôn tin kết quả mới nhất của mỗi khách.
- **E.** Gắn giờ vào từng kết quả và bật cache cho toàn bộ hội thoại.

<details><summary>Đáp án</summary>

**A và B.** Kết quả cũ còn trong context thì còn bị đọc nhầm. Một cách không cho nó vào, một cách dọn nó đi sau khi đã giữ phần cần.

Bẫy: Dặn "tin kết quả mới nhất" vẫn để model tự chọn giữa hai con số trái nhau.

**Ví dụ:**

```python
options = ClaudeAgentOptions(
    mcp_servers={"crm": crm_server},
    allowed_tools=["Agent", "mcp__crm__tim_khach"],         # duyệt sẵn, không thì bị từ chối
    agents={"tra-hang-the": AgentDefinition(
        description="Tra hạng thẻ hiện tại của một khách.",
        prompt="Tra CRM. Chỉ trả về: hạng thẻ hiện tại, ngày cập nhật, mã bản ghi. "
               "Không kèm các bản ghi cũ.",
        tools=["mcp__crm__tim_khach"],
    )},
)
```

Chủ đề: Output tool và subagent
</details>

### Câu 4

Dịch vụ chấm bài gửi schema có `ten`, `diem` bắt buộc, còn `lop` và `ghi_chu` thì không. Code ghi CSV theo **thứ tự** trường nhận được. Bài nào thiếu `lop` thì ghi chú nằm nhầm vào cột lớp. Sửa thế nào?

- **A.** Ghi CSV theo tên trường, không theo vị trí.
- **B.** Xếp `lop` và `ghi_chu` xuống cuối schema.
- **C.** Dặn Claude trả các trường đúng thứ tự trong schema.
- **D.** Đổi sang xin Claude trả thẳng một dòng CSV.

<details><summary>Đáp án</summary>

**A.** Trường không bắt buộc có thể **vắng mặt** hoặc nằm ở chỗ khác, nên các cột sau bị dồn lệch. Đọc theo tên thì không sao.

Bẫy: Hai trường đó xuống cuối rồi thì thiếu `lop` vẫn làm `ghi_chu` dồn lên một cột.

**Ví dụ:**

```python
import csv

COT = ["ten", "diem", "lop", "ghi_chu"]
with open("diem.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=COT, restval="")      # thiếu trường nào thì để trống ô đó
    w.writeheader()
    w.writerows(ban_ghi)                                   # ghép theo TÊN trường
# SAI: csv.writer(f).writerow(bg.values())  ghép theo vị trí
```

Chủ đề: Schema và parse
</details>

### Câu 5

Mỗi lần khách báo lỗi, đội thêm một luật vào prompt, chạy lại đúng các ca vừa hỏng, qua là phát hành. Sau vài tháng, câu nhắc "mang theo giấy tờ tuỳ thân" từng được sửa nay lại biến mất. Đổi quy trình thế nào?

- **A.** Lưu lại mọi phiên bản prompt để khi có lỗi thì quay về phiên bản trước đó.
- **B.** Viết luật về giấy tờ tuỳ thân lên đầu prompt và nhắc lại ở cuối để không bị trôi.
- **C.** Giới hạn mỗi tháng chỉ được thêm một luật để prompt không dài ra quá nhanh.
- **D.** Đưa mỗi ca hỏng vào regression set và chạy cả bộ trước mỗi lần phát hành.

<details><summary>Đáp án</summary>

**D.** Luật mới làm hỏng cách sửa cũ mà không ai thấy, vì chỉ ca mới được chạy lại.

Bẫy: Quay về bản cũ là cách **chữa** sau khi khách đã gặp lỗi, và làm mất luôn các sửa đổi mới.

**Ví dụ:**

```python
REGRESSION.append({"hoi": cau_khach_bao_loi, "phai_co": "giấy tờ tuỳ thân"})

hong = [ca for ca in REGRESSION                      # mọi ca từ trước tới nay
        if ca["phai_co"] not in tra_loi(PROMPT_MOI, ca["hoi"])]
if hong:
    raise SystemExit(f"Chưa phát hành được: {len(hong)} ca hỏng")
```

Chủ đề: Sửa prompt bằng eval
</details>

### Câu 6

Lập trình viên nhờ Claude Code viết phần xuất file. Hai lần yêu cầu "đọc từng dòng, đừng nạp hết vào bộ nhớ", hai lần bản mới vẫn nạp hết. `/context` cho thấy cửa sổ còn trống nhiều. Làm gì?

- **A.** `/compact`, để các lượt cũ được thay bằng bản tóm tắt và có thêm chỗ trống.
- **B.** Tăng ngưỡng tự compact, để hai lần nhắc trước còn nguyên văn trong phiên lâu hơn.
- **C.** `/clear`, rồi mở đầu bằng một prompt nêu rõ yêu cầu đọc từng dòng.
- **D.** Sửa lần thứ ba bằng chữ HOA, vì hai lần trước nói chưa đủ mạnh.

<details><summary>Đáp án</summary>

**C.** Vấn đề không phải hết chỗ, mà là các bản sai còn nằm trong context và bị dùng lại. Sau hai lần sửa không được thì làm lại từ đầu.

Bẫy: `/compact` tóm tắt từ chính hội thoại đó nên có thể mang theo cả hướng làm sai.

**Ví dụ:**

```text
/clear

Viết hàm xuất phiếu mượn ra CSV trong src/xuat.py.
Yêu cầu: đọc và ghi TỪNG DÒNG. Bảng có 40 triệu dòng, nạp hết vào list là tràn bộ nhớ.
Kiểm tra: chạy tests/test_xuat.py, trong đó có ca giới hạn bộ nhớ 200 MB.
```

Chủ đề: Phiên dài
</details>

### Câu 7

Widget trợ giúp chỉ hiện chữ thuần. System prompt được viết bằng nhiều tầng gạch đầu dòng markdown, câu cuối là "Không dùng markdown". Khách vẫn thấy dấu sao và gạch đầu dòng. Hai thay đổi nào chữa đúng gốc? **(Chọn hai)**

- **A.** Mớm sẵn (prefill) một câu văn xuôi ở đầu lượt trả lời của Claude để nó viết tiếp theo giọng đó.
- **B.** Đổi câu cấm thành câu tả: "Viết thành các đoạn văn liền mạch".
- **C.** Dùng biểu thức chính quy xoá dấu sao và gạch đầu dòng sau khi nhận câu trả lời.
- **D.** Viết lại chính system prompt bằng văn xuôi, bỏ các tầng gạch đầu dòng.
- **E.** Nhắc lại câu cấm ở cả đầu và cuối prompt, kèm lời cảnh báo rằng đây là lỗi nghiêm trọng.

<details><summary>Đáp án</summary>

**B và D.** Nói điều **cần làm** rõ hơn điều cấm. Và kiểu trình bày của prompt có thể kéo kiểu trình bày của câu trả lời theo.

Bẫy: Prefill ở lượt cuối bị trả 400 từ Claude 4.6. Xoá ký hiệu sau cùng chỉ che triệu chứng, còn câu chữ vẫn viết theo kiểu danh sách.

**Ví dụ:**

```python
# SAI: prompt viết bằng markdown, rồi cấm markdown
SYSTEM = """## Vai trò
- Hỗ trợ khách
  - Lịch sự
Không dùng markdown."""

# ĐÚNG: prompt viết bằng văn xuôi, và tả kiểu chữ mong muốn
SYSTEM = """Bạn hỗ trợ khách của cửa hàng một cách lịch sự. Khách đọc câu trả lời
trong một ô chữ thuần, nên hãy viết thành các đoạn văn ngắn và liền mạch."""
```

Chủ đề: Viết prompt
</details>

### Câu 8

Sau mỗi lần sửa, Claude Code chạy toàn bộ test và in hàng nghìn dòng vào phiên, nên phiên cứ một lát lại đầy và phải compact. Quy ước của đội đã có trong `CLAUDE.md`. Đội vẫn muốn chạy test sau mỗi lần sửa. Đổi gì để phiên không đầy nhanh như vậy?

- **A.** Giao việc chạy test cho subagent, chỉ báo lại ca hỏng và lỗi của chúng.
- **B.** Tăng ngưỡng tự compact để phiên chứa được nhiều output test hơn.
- **C.** Chạy `/clear` sau mỗi đợt sửa rồi dán lại mô tả công việc từ đầu.
- **D.** Đổi sang model mạnh hơn để làm việc tốt trong một context đông đúc.

<details><summary>Đáp án</summary>

**A.** Output test là thứ làm đầy phiên. Đẩy nó sang context khác thì phiên chính chỉ nhận vài dòng kết quả.

Bẫy: `/clear` liên tục dọn được output, nhưng xoá luôn những gì vừa tìm hiểu về lỗi đang sửa.

**Ví dụ:**

```markdown
---
name: chay-test
description: Chạy toàn bộ test sau mỗi lần sửa code và báo ca hỏng.
tools: Bash, Read
---
Chạy `pytest -q`. Chỉ trả về:
- số ca đạt và số ca hỏng
- với mỗi ca hỏng: tên ca và thông báo lỗi
Không dán lại toàn bộ output.
```

Chủ đề: Output tool và subagent
</details>

### Câu 9

Trợ lý pháp chế nhận 5 hợp đồng, tổng 120.000 token, dán liền nhau sau phần câu hỏi. Câu hỏi thường yêu cầu so sánh điều khoản giữa các hợp đồng. Nó hay bỏ sót điều khoản ở hợp đồng cuối và gán nhầm điều khoản cho hợp đồng khác. Nên đổi prompt thế nào?

- **A.** Gửi năm request riêng, mỗi request một hợp đồng, rồi nối năm câu trả lời lại với nhau.
- **B.** Chuyển câu hỏi vào system prompt để nó có mức ưu tiên cao hơn nội dung các hợp đồng.
- **C.** Đặt các hợp đồng lên đầu, mỗi cái một thẻ có tên nguồn, câu hỏi để ở cuối.
- **D.** Bọc mỗi hợp đồng trong một thẻ có tên nguồn, và giữ câu hỏi ở đầu để model biết cần tìm gì.

<details><summary>Đáp án</summary>

**C.** Với tài liệu dài, câu hỏi đặt **sau** cho kết quả tốt hơn. Thẻ có tên nguồn chữa lỗi gán nhầm. Tách năm request thì không request nào thấy đủ để so sánh.

Bẫy: Lựa chọn giữ câu hỏi ở đầu nghe hợp lý, nhưng chỉ chữa được một nửa: hết gán nhầm, vẫn dễ bỏ sót.

**Ví dụ:**

```python
tai_lieu = "\n".join(
    f"<document>\n<source>{hd.ten_file}</source>\n"
    f"<document_content>\n{hd.noi_dung}\n</document_content>\n</document>"
    for hd in hop_dong
)
noi_dung = (
    f"<documents>\n{tai_lieu}\n</documents>\n\n"      # tài liệu dài: đặt trước
    f"Nêu tên file cho mỗi điều khoản bạn nhắc tới.\n{cau_hoi}"    # câu hỏi: đặt cuối
)
```

Chủ đề: Viết prompt
</details>

### Câu 10

Agent SDK chạy ban đêm, có `output_format` là JSON schema. Code thấy `subtype` là `success` thì đọc luôn `structured_output["loi"]` để tạo phiếu. Có đêm nó hỏng vì `structured_output` không có. Sửa thế nào?

- **A.** Chạy lại khi gặp `error_max_structured_output_retries`, tới khi nào có danh sách lỗi hợp lệ.
- **B.** Lấy input của lệnh gọi tool `StructuredOutput` cuối cùng trong luồng tin nhắn.
- **C.** Thử `json.loads` trường `result` mỗi khi không thấy `structured_output`.
- **D.** Coi là thất bại nếu `is_error` đúng hoặc thiếu `structured_output`, và không tạo phiếu.

<details><summary>Đáp án</summary>

**D.** `success` chỉ nói vòng lặp đã dừng. Lượt cuối bị từ chối vẫn có thể là `success`, và khi đó không có dữ liệu **đã được kiểm tra**.

Bẫy: Đêm bị hỏng có `subtype` là `success`, nên nhánh xử lý subtype lỗi không bao giờ chạy tới.

**Ví dụ:**

```python
async def quet_dem():
    du_lieu = None
    try:
        async for message in query(prompt=VIEC, options=ClaudeAgentOptions(
                output_format={"type": "json_schema", "schema": SCHEMA_LOI})):
            if (isinstance(message, ResultMessage) and message.subtype == "success"
                    and not message.is_error):
                du_lieu = message.structured_output      # vẫn có thể là None
    except Exception as loi:                             # query() ném lỗi sau kết quả thất bại
        ghi_log(loi)
    if du_lieu is None:
        bao_nguoi_truc("không có dữ liệu đã kiểm tra")   # và không tạo phiếu
    else:
        tao_phieu(du_lieu["loi"])
```

Chủ đề: Schema và parse
</details>

### Câu 11

Trợ lý tra quy chuẩn xây dựng gửi mỗi quy chuẩn thành một `document` có citations. Phần sửa đổi được đặt ở trường `context`. Câu trả lời lấy từ phần chính có trích dẫn, lấy từ phần sửa đổi thì không. Sửa thế nào?

- **A.** Dặn Claude trích dẫn trường `context` khi dùng tới nó.
- **B.** Chia phần chính thành khối nhỏ hơn, mỗi điều một khối.
- **C.** Dặn Claude chép lại câu sửa đổi ở đầu mỗi câu trả lời.
- **D.** Chuyển phần sửa đổi từ `context` vào nội dung `source`.

<details><summary>Đáp án</summary>

**D.** Model đọc được `title` và `context` nhưng API **không cho trích** từ hai trường này. Muốn trích thì phải nằm trong `source`.

Bẫy: Lời dặn trong prompt không đổi được chỗ nào trích được.

**Ví dụ:**

```python
# SAI: Claude đọc được "context" nhưng không trích được
{"type": "document", "citations": {"enabled": True}, "context": phan_sua_doi,
 "source": {"type": "text", "media_type": "text/plain", "data": phan_chinh}}

# ĐÚNG
{"type": "document", "citations": {"enabled": True}, "title": "Quy chuẩn 06",
 "source": {"type": "text", "media_type": "text/plain",
            "data": f"{phan_chinh}\n\nPHẦN SỬA ĐỔI\n{phan_sua_doi}"}}
```

Chủ đề: Trích dẫn
</details>

### Câu 12

Agent xem xét hồ sơ vay đọc hồ sơ gốc rồi ghi kết luận bằng tool `ghi_ket_luan`. Hồ sơ gốc không cần nữa sau khi ghi, nhưng app cứ gửi lại tới khi đầy. Kiểm toán vẫn cần toàn bộ hồ sơ. Xử lý output tool thế nào?

- **A.** Bỏ hồ sơ đã dùng xong khỏi context, giữ kết luận và bằng chứng bước sau cần, bản gốc lưu ngoài.
- **B.** Giữ hết trong context và bật cache, để hồ sơ cũ được tính theo giá đọc cache rẻ hơn ở mỗi request sau.
- **C.** Tóm tắt mọi hồ sơ thành một câu và xoá bản gốc trong kho lưu trữ để tiết kiệm chỗ.
- **D.** Xoá mọi output tool sau mỗi bước, gồm cả kết luận, để context luôn ngắn nhất có thể.

<details><summary>Đáp án</summary>

**A.** Context của model và hồ sơ kiểm toán là **hai nơi khác nhau**. Bỏ khỏi context không có nghĩa là xoá khỏi kho.

Bẫy: Cache giảm tiền nhưng token vẫn chiếm chỗ, nên vẫn đầy.

**Ví dụ:**

```python
def chay_tool(ten, tham_so):
    if ten == "doc_ho_so":
        ho_so = kho.doc(tham_so["ma"])
        kiem_toan.ghi("doc", tham_so["ma"], ho_so)        # bản đầy đủ cho kiểm toán, ngoài context
        return ho_so
    if ten == "ghi_ket_luan":
        kiem_toan.ghi("ket_luan", tham_so["ma"], tham_so)
        return f"Đã ghi. Mã hồ sơ: {tham_so['ma']}"        # cần xem lại thì đọc bằng mã này

XOA_KET_QUA_CU = {"edits": [{
    "type": "clear_tool_uses_20250919",
    "exclude_tools": ["ghi_ket_luan"],                    # kết luận thì giữ lại
}]}
```

Chủ đề: Output tool và subagent
</details>

### Câu 13

Skill `kiem-dinh` dài 900 dòng, mục cuối dặn kiểm tra chữ ký. Trước khi compact Claude làm đủ. Sau khi compact, nó theo các mục đầu nhưng bỏ kiểm tra chữ ký. Hai việc nào giúp có lại bước này, cả bây giờ lẫn các phiên dài sau? **(Chọn hai)**

- **A.** Tách luật chữ ký sang file phụ và để link tới file đó ở cuối `SKILL.md`.
- **B.** Chuyển luật kiểm tra chữ ký lên đầu `SKILL.md`.
- **C.** Gọi lại skill trong phiên này để nạp đủ nội dung.
- **D.** Viết lại `description` của skill để Claude biết lúc nào cần dùng nó.
- **E.** Tăng ngưỡng tự compact để toàn bộ skill ở lại phiên lâu hơn.

<details><summary>Đáp án</summary>

**B và C.** Sau compact, Claude Code chỉ gắn lại **phần đầu** của mỗi skill (khoảng 5.000 token). Gọi lại là có đủ, còn đưa lên đầu thì lần sau không bị cắt.

Bẫy: `description` quyết định skill có được gọi hay không. Ở đây skill đang chạy, chỉ thiếu phần cuối.

**Ví dụ:**

```markdown
---
name: kiem-dinh
description: Kiểm định hợp đồng trước khi lưu. Dùng khi có hợp đồng mới.
---
## Luôn làm, không bỏ qua
- Kiểm tra đủ chữ ký của cả hai bên.

## Các bước chi tiết
(phần dài để phía sau, có thể bị cắt khi compact)
```

Chủ đề: Phiên dài
</details>

### Câu 14

Trợ lý hỗ trợ gửi bốn tài liệu đều bật citations. Thêm tài liệu thứ năm chưa bật thì mọi request đều lỗi. Ngoài ra, bản hướng dẫn an toàn là file scan nên chưa bao giờ được trích. Hai việc nào chữa hai lỗi này? **(Chọn hai)**

- **A.** Bật citations cho cả tài liệu thứ năm.
- **B.** Gửi tài liệu thứ năm qua Files API để không tính vào giới hạn của request.
- **C.** Thay bản scan bằng bản có chữ, ví dụ sau khi OCR.
- **D.** Đưa tóm tắt bản scan vào trường `context` để Claude trích từ đó.
- **E.** Tắt citations ở bốn tài liệu cũ và dặn Claude tự ghi tên nguồn.

<details><summary>Đáp án</summary>

**A và C.** Citations phải bật cho **mọi** tài liệu hoặc không tài liệu nào. Và Claude không trích được từ ảnh trong PDF.

Bẫy: Tắt hết citations cũng hết lỗi, nhưng mất luôn trích dẫn đang chạy tốt.

**Ví dụ:**

```python
def khoi_tai_lieu(ten, chu):
    if not chu.strip():
        raise ValueError(f"{ten}: không có chữ, có thể là bản scan. Cần OCR trước.")
    return {"type": "document", "title": ten,
            "source": {"type": "text", "media_type": "text/plain", "data": chu},
            "citations": {"enabled": True}}               # một chỗ duy nhất, nên không thể quên

noi_dung = [khoi_tai_lieu(ten, chu) for ten, chu in tai_lieu.items()]
```

Chủ đề: Trích dẫn
</details>

### Câu 15

Trạm thú y phân loại tin nhắn thành "cấp cứu", "sớm" và "thường". Prompt có ba ví dụ, cả ba đều là chó bị ho, đều gắn "sớm". Eval cho thấy gần như tin nào cũng thành "sớm", kể cả mèo bị xe đâm. Sửa thế nào?

- **A.** Bật structured outputs với `enum` gồm ba giá trị, để câu trả lời luôn là một trong ba nhãn hợp lệ.
- **B.** Dặn thêm trong prompt rằng đừng lạm dụng nhãn "sớm" khi chưa cân nhắc hai nhãn kia.
- **C.** Thay bằng bộ ví dụ đa dạng, phủ đủ ba nhãn và nhiều loại tình huống.
- **D.** Chuyển ba ví dụ sang lượt user đầu tiên để model hiểu đó chỉ là tin nhắn mẫu.

<details><summary>Đáp án</summary>

**C.** Ví dụ dạy cả điểm chung vô tình. Ba ví dụ cùng nhãn dạy rằng đáp án luôn là nhãn đó.

Bẫy: `enum` chỉ bảo đảm nhãn **hợp lệ**. "Sớm" là nhãn hợp lệ, chỉ là sai.

**Ví dụ:**

```text
<examples>
<example>Tin: "Mèo nhà em bị xe đâm, chảy máu nhiều"      Nhãn: cấp cứu</example>
<example>Tin: "Chó ho ba ngày nay, vẫn ăn được"           Nhãn: sớm</example>
<example>Tin: "Khi nào thỏ cần tiêm nhắc?"                Nhãn: thường</example>
<example>Tin: "Vẹt nuốt mất cái khuy áo"                  Nhãn: cấp cứu</example>
<example>Tin: "Phòng khám mở cửa Chủ nhật không?"         Nhãn: thường</example>
</examples>
```

Chủ đề: Ví dụ mẫu
</details>

### Câu 16

App đọc biên bản họp, mỗi dòng là một lượt nói có tên và giờ. Biên bản gửi dạng văn bản thuần, bật citations. Trích dẫn hay thiếu tên người nói, hoặc nối hai lượt nói. Đội muốn trích dẫn không bao giờ cắt ngang một lượt nói. Đổi gì?

- **A.** Giữ văn bản thuần, dặn Claude trích trọn lượt nói kèm tên và giờ.
- **B.** Đưa danh sách người nói và giờ vào trường `context` của tài liệu.
- **C.** Chuyển biên bản thành PDF, mỗi trang chứa đúng một lượt nói.
- **D.** Gửi biên bản dạng `source.type` là `content`, mỗi lượt nói một khối `text`.

<details><summary>Đáp án</summary>

**D.** Với văn bản thuần, API tự cắt theo **câu**. Tự chia khối thì mỗi khối là đơn vị nhỏ nhất trích được.

Bẫy: PDF cũng bị cắt theo câu, chỉ khác là vị trí ghi theo trang.

**Ví dụ:**

```python
luot_noi = [d for d in bien_ban.splitlines() if d.strip()]    # "[09:02] Lan: ..."
tai_lieu = {
    "type": "document",
    "title": "Họp giao ban",
    "source": {"type": "content",
               "content": [{"type": "text", "text": d} for d in luot_noi]},   # mỗi lượt một khối
    "citations": {"enabled": True},
}
```

Chủ đề: Trích dẫn
</details>

### Câu 17

Bot thư viện từng bịa quy định khi không tìm thấy tài liệu. Đội thêm **một** ví dụ: câu hỏi mượn sách, tài liệu rỗng, trả lời "Tôi không biết". Giờ bot đáp "Tôi không biết" cho cả những câu mượn sách có sẵn tài liệu. Sửa thế nào?

- **A.** Dùng nhiều ví dụ về mượn sách, đặt phòng và thẻ thư viện, tất cả đều với tài liệu rỗng.
- **B.** Dùng nhiều ví dụ gồm cả hai phía: có tài liệu thì trả lời, rỗng thì nói không biết.
- **C.** Bỏ ví dụ đi, viết lại luật "không biết" bằng chữ HOA ở cuối system prompt.
- **D.** Giữ ví dụ, thêm danh sách các chủ đề mượn sách mà thư viện có quy định.

<details><summary>Đáp án</summary>

**B.** Một ví dụ khiến model tưởng **chủ đề mượn sách** quyết định câu trả lời. Cần cặp ví dụ cho thấy thứ quyết định là tài liệu có hay không.

Bẫy: Lựa chọn đầu tiên trong nhóm sai cũng có "nhiều ví dụ", nhưng chỉ dạy một phía, nên bot càng hay từ chối.

**Ví dụ:**

```text
<example>
<tai_lieu>Mỗi thẻ mượn tối đa 5 cuốn trong 14 ngày.</tai_lieu>
Hỏi: Tôi mượn được mấy cuốn?
Đáp: Mỗi thẻ mượn được tối đa 5 cuốn, trong 14 ngày.
</example>
<example>
<tai_lieu></tai_lieu>
Hỏi: Tôi mượn được mấy cuốn?
Đáp: Tôi không biết. Bạn hỏi quầy thủ thư giúp nhé.
</example>
Cùng một câu hỏi, chỉ khác tài liệu: model học được thứ gì quyết định câu trả lời.
```

Chủ đề: Ví dụ mẫu
</details>

## Phần 2: câu 18 đến 34

### Câu 18

Đầu phiên, lập trình viên dặn Claude Code "mọi số tiền lưu bằng đồng, không dùng số thực". Sau vài lần tự compact, code mới lại dùng số thực. Luật này chỉ có trong tin nhắn đầu. Cách nào giữ luật chắc nhất tới hết phiên?

- **A.** Giao từng phần cho subagent để phiên chính đầy chậm hơn.
- **B.** Ghi luật vào `CLAUDE.md` ở gốc dự án.
- **C.** Tăng ngưỡng tự compact để tin nhắn đầu ở lại lâu hơn.
- **D.** Chạy `/compact` kèm lời dặn giữ lại luật về số tiền.

<details><summary>Đáp án</summary>

**B.** `CLAUDE.md` ở gốc được **đọc lại từ đĩa** sau mỗi lần compact, nên không phụ thuộc bản tóm tắt.

Bẫy: `/compact` có dặn thì lời dặn đi cùng lần đó. Lần tự compact sau không có gì bảo đảm luật còn lại.

**Ví dụ:**

```markdown
# CLAUDE.md (ở gốc dự án)

- Mọi số tiền lưu bằng số nguyên, đơn vị đồng. Không dùng số thực,
  vì cộng dồn số thực làm lệch sổ.
```

Chủ đề: Phiên dài
</details>

### Câu 19

Hai người viết hai bản prompt tóm tắt bệnh án, mỗi bản chữa được vài lỗi khác nhau trên bốn ca mẫu. Cả đội tranh cãi nên dùng bản nào. Tiêu chí phát hành đã có: đúng, đủ, nhanh. Bước tiếp theo là gì?

- **A.** Chấm cả hai bản và bản đang chạy trên tập held-out theo ba tiêu chí đó.
- **B.** Phát hành bản dài hơn trước, theo dõi phản hồi rồi đổi sang bản kia nếu cần.
- **C.** Cho cả đội đọc bốn ca mẫu rồi bỏ phiếu, vì bác sĩ hiểu chất lượng hơn điểm số.
- **D.** Ghép hai bản thành một prompt dài để có đủ mọi cách chữa, rồi phát hành luôn.

<details><summary>Đáp án</summary>

**A.** Bốn ca quá ít để kết luận. So trên tập đại diện, có cả **bản đang chạy** làm mốc, thì mới biết bản mới có hơn thật không.

Bẫy: Ghép hai bản lại tạo ra bản thứ ba chưa ai đo.

**Ví dụ:**

```python
BAN = {"dang_chay": PROMPT_CU, "ban_A": PROMPT_A, "ban_B": PROMPT_B}

for ten, prompt in BAN.items():
    kq = [cham(prompt, ca) for ca in tap_held_out]        # cùng một tập cho cả ba
    print(ten,
          "đúng", sum(k.dung for k in kq) / len(kq),
          "đủ", sum(k.du for k in kq) / len(kq),
          "giây", sum(k.giay for k in kq) / len(kq))
```

Chủ đề: Sửa prompt bằng eval
</details>

### Câu 20

Agent điều tra sự cố đọc log bằng tool, mỗi lần khoảng 40.000 token. Đọc xong nó ghi phát hiện vào tin nhắn của mình và không cần log gốc nữa. Sau khoảng 25 lần thì request lỗi vì quá dài. Cache đã bật. Đổi gì?

- **A.** Bật xoá kết quả tool cũ, ngưỡng thấp hơn cửa sổ nhiều, giữ vài kết quả gần nhất.
- **B.** Bật xoá thinking cũ, để phần chỗ trống có được chứa thêm nhiều log hơn.
- **C.** Tăng `max_tokens` lên mức tối đa của model, để request có thêm chỗ chứa log.
- **D.** Kéo thời hạn cache của các log lên một giờ, để chúng không còn tính vào cửa sổ.

<details><summary>Đáp án</summary>

**A.** Log đã đọc xong là phần lớn nhất và không cần nữa. API thay nó bằng một dòng ghi chú, phát hiện vẫn còn trong tin nhắn.

Bẫy: Cache và `max_tokens` đều không làm **input** ngắn đi.

**Ví dụ:**

```python
response = client.beta.messages.create(
    model=MODEL, max_tokens=8000, messages=messages, tools=TOOLS,
    betas=["context-management-2025-06-27"],
    context_management={"edits": [{
        "type": "clear_tool_uses_20250919",
        "trigger": {"type": "input_tokens", "value": 200_000},      # thấp hơn cửa sổ nhiều
        "keep": {"type": "tool_uses", "value": 3},
        "clear_at_least": {"type": "input_tokens", "value": 80_000},
    }]},
)
```

Chủ đề: Output tool và subagent
</details>

### Câu 21

Prompt dịch phim dài 380 dòng sau ba năm: luật thuật ngữ lặp lại, hai yêu cầu giọng văn trái nhau, và chỉ dẫn cho một quy trình đã bỏ. Chất lượng thất thường. Đội định tinh chỉnh tiếp. Nên làm gì trước?

- **A.** Thêm một đoạn ở cuối nói rõ luật nào được ưu tiên khi các luật ở trên trái nhau.
- **B.** Rà và bỏ phần trùng, phần mâu thuẫn, phần lỗi thời, rồi viết lại cho gọn.
- **C.** Thêm nhiều ví dụ dịch tốt để lấn át những chỉ dẫn cũ còn sót lại trong prompt.
- **D.** Chuyển sang model có cửa sổ context lớn hơn để đọc hết 380 dòng dễ dàng hơn.

<details><summary>Đáp án</summary>

**B.** Khi còn mâu thuẫn, mỗi lần tinh chỉnh chỉ đẩy lỗi sang chỗ khác. Dọn sạch rồi mới đo được tác dụng của thay đổi.

Bẫy: Thêm luật ưu tiên làm prompt dài hơn mà rác vẫn nằm đó.

**Ví dụ:**

```text
Trùng:       dòng 12 và 240 cùng nói cách dịch tên riêng      → giữ một
Mâu thuẫn:   dòng 31 "giọng trang trọng", dòng 198 "suồng sã" → hỏi đội, chọn một
Lỗi thời:    dòng 300–345 về quy trình phụ đề đĩa DVD         → xoá

Dọn xong thì chạy eval lấy mốc mới, rồi mới tinh chỉnh từng thay đổi một.
```

Chủ đề: Sửa prompt bằng eval
</details>

### Câu 22

Dịch vụ duyệt tin rao dùng schema có một trường `vi_pham`. Khi `json.loads` lỗi, code duyệt luôn để khỏi kẹt hàng chờ. Kiểm tra thấy nhiều tin xấu đã lên trang: HTTP 200, `stop_reason` là `refusal`. Sửa thế nào?

- **A.** Dùng `messages.parse()` của SDK để không phải tự gọi `json.loads`.
- **B.** Đọc `stop_reason` trước khi parse. Bị từ chối hoặc parse lỗi thì giữ tin cho người duyệt.
- **C.** Gửi lại request tối đa năm lần khi parse lỗi, sau đó duyệt như cũ.
- **D.** Tăng `max_tokens` để Claude viết đủ JSON trước khi dừng lại.

<details><summary>Đáp án</summary>

**B.** Từ chối là HTTP 200, và chữ có thể không khớp schema. Không đọc được kết quả thì phải nghiêng về phía **an toàn**.

Bẫy: `refusal` không phải do thiếu token, nên tăng trần không đổi gì.

**Ví dụ:**

```python
def xet_tin(response):
    if response.stop_reason != "end_turn":         # refusal, max_tokens...
        return "cho_nguoi_duyet"
    try:
        vi_pham = json.loads(lay_chu(response))["vi_pham"]
    except (json.JSONDecodeError, KeyError):
        return "cho_nguoi_duyet"                   # SAI nếu ở đây trả "duyet"
    return "go" if vi_pham else "duyet"
```

Chủ đề: Schema và parse
</details>

### Câu 23

Trợ lý nghiên cứu luật chạy trên một model Opus, effort cao, hội thoại kéo dài cả tuần. Thinking của các lượt trước chiếm 60% lịch sử, kết quả tool chỉ 4%, và câu trả lời hiếm khi cần suy luận từ hơn hai lượt trước. Request sắp chạm trần. Đổi gì?

- **A.** Bật `clear_tool_uses_20250919` với ngưỡng token, để phần cũ nhất được xoá trước.
- **B.** Hạ effort xuống thấp cho mọi câu hỏi, để các khối thinking mới ngắn hơn hẳn.
- **C.** Bật `clear_thinking_20251015`, giữ 3 lượt gần nhất, chấp nhận ghi lại cache khi xoá.
- **D.** Để `display` của thinking ở chế độ ẩn, để các khối cũ không còn tính vào cửa sổ.

<details><summary>Đáp án</summary>

**C.** Nhìn xem thứ gì **lớn nhất**: ở đây là thinking cũ. Xoá đúng nó, và giữ vài lượt gần để mạch suy luận còn liền.

Bẫy: Ẩn thinking chỉ là không hiện chữ. Khối đó vẫn nằm trong lịch sử và vẫn chiếm chỗ.

**Ví dụ:**

```python
response = client.beta.messages.create(
    model=MODEL, max_tokens=16000, messages=messages,
    betas=["context-management-2025-06-27"],
    context_management={"edits": [{
        "type": "clear_thinking_20251015",
        "keep": {"type": "thinking_turns", "value": 3},      # giữ thinking của 3 lượt gần nhất
    }]},
)
```

Chủ đề: Phiên dài
</details>

### Câu 24

Agent bảo hành trả JSON có `quyet_dinh` và `gia_tri`. Mọi câu trả lời đều khớp schema, nhưng vài đơn trên 5 triệu vẫn được gửi hàng ngay, dù quy định phải có người duyệt. Cách nào chắc nhất?

- **A.** Thêm `"maximum": 5000000` vào trường `gia_tri` để schema tự loại đơn lớn.
- **B.** Thêm giá trị `chuyen_nguoi` vào `enum` và dặn model chọn nó khi giá trị trên 5 triệu.
- **C.** Dùng model Pydantic với `messages.parse()` để kiểm tra kiểu của từng trường.
- **D.** Sau khi parse, code so `gia_tri` với 5 triệu và chuyển đơn lớn cho người duyệt.

<details><summary>Đáp án</summary>

**D.** Giới hạn tiền là luật bắt buộc, nên để **code** quyết định. Schema chỉ lo hình dạng.

Bẫy: `maximum` không được hỗ trợ và trả 400. Có hỗ trợ thì nó cũng chỉ chặn đơn lớn, không chuyển cho người.

**Ví dụ:**

```python
TRAN_TU_DUYET = 5_000_000

def dieu_phoi(kq):
    if kq["quyet_dinh"] == "gui_hang" and kq["gia_tri"] > TRAN_TU_DUYET:
        return hang_cho_nguoi_duyet(kq)            # code quyết định, model không bỏ qua được
    return thuc_hien(kq)
```

Chủ đề: Schema và parse
</details>

### Câu 25

Mỗi giờ, worker phân loại khoảng 300 thư khiếu nại bằng cách nối tất cả vào một hội thoại. Càng về cuối lô càng sai, và nhãn sai thường giống nhãn của các thư ngay trước đó. Sửa thế nào?

- **A.** Tóm tắt hội thoại khi đạt ngưỡng, để các thư cũ thu gọn lại.
- **B.** Mỗi thư một request, chỉ có chỉ dẫn, danh sách nhãn và thư đó.
- **C.** Nhắc lại danh sách nhãn và luật ưu tiên sau mỗi 50 thư.
- **D.** Gửi 20 thư mỗi request, đặt chỉ dẫn và danh sách nhãn lên trước.

<details><summary>Đáp án</summary>

**B.** Các thư **không liên quan** tới nhau, nên thư trước chỉ là nhiễu cho thư sau. Không để chung thì không lây.

Bẫy: Gộp 20 thư giảm lây nhưng vẫn còn: thư thứ 20 vẫn thấy nhãn của 19 thư trước.

**Ví dụ:**

```python
for thu in lo_thu:
    response = client.messages.create(
        model=MODEL, max_tokens=2000,                      # thinking cũng tính vào trần này
        system=CHI_DAN_VA_NHAN,                            # phần chung, giống nhau ở mọi thư
        messages=[{"role": "user", "content": thu.noi_dung}],   # chỉ một thư, không có lịch sử
    )
    if response.stop_reason == "end_turn":
        luu_nhan(thu.id, lay_chu(response))
    else:
        nguoi_xem(thu.id)
# Không ai chờ kết quả ngay thì gửi cả lô qua Message Batches cho rẻ.
```

Chủ đề: Phiên dài
</details>

### Câu 26

Báo cáo kiểm tra tàu cá có hai luật: "Luôn viết ngắn gọn" và "Luôn giải thích chi tiết từng lỗi". Tàu đạt hết thì báo cáo dài lê thê, tàu có lỗi thì thiếu giải thích. Nên sửa gì trước?

- **A.** Giảm `max_tokens` để báo cáo của tàu đạt hết không thể dài quá mức mong muốn.
- **B.** Gửi hai request cho mỗi tàu, một bản ngắn và một bản chi tiết, rồi dùng code ghép hai bản lại thành một báo cáo.
- **C.** Giữ hai luật, thêm câu "hãy tự cân nhắc xem lúc nào nên ngắn, lúc nào nên dài".
- **D.** Gộp thành một luật có điều kiện: mục đạt viết một dòng, mục hỏng thì giải thích chi tiết.

<details><summary>Đáp án</summary>

**D.** Hai luật tuyệt đối chọi nhau, nên model phải đoán luật nào thắng. Nói rõ **khi nào** áp dụng luật nào là hết đoán.

Bẫy: Giảm `max_tokens` cắt ngang cả báo cáo của tàu có lỗi, đúng chỗ đang cần viết dài.

**Ví dụ:**

```text
SAI:   Luôn viết ngắn gọn.
       Luôn giải thích chi tiết từng lỗi.

ĐÚNG:  Với mỗi mục ĐẠT, viết đúng một dòng: tên mục và "đạt".
       Với mỗi mục HỎNG, viết: lỗi gì, ở đâu, nguy hiểm thế nào, cần sửa gì.
       Lý do: người đọc lướt qua mục đạt và dừng lại ở mục hỏng.
```

Chủ đề: Viết prompt
</details>

### Câu 27

Trợ lý tóm tắt báo cáo tài chính nêu vài con số không có trong báo cáo gốc. Cố vấn phải đối chiếu được từng con số trước khi tư vấn. App nên làm gì?

- **A.** Thêm vào cuối bản tóm tắt một câu nhắc cố vấn tự kiểm tra lại với báo cáo gốc.
- **B.** Yêu cầu Claude chấm độ tự tin từng con số và ẩn những số có điểm dưới 8 trên 10.
- **C.** Chạy tóm tắt ba lần và chỉ giữ những con số xuất hiện giống hệt nhau ở cả ba bản tóm tắt.
- **D.** Trích nguyên văn đoạn liên quan trước, bật citations, và cho phép nói "không có số liệu".

<details><summary>Đáp án</summary>

**D.** Mỗi con số cần **chỉ được chỗ** trong báo cáo. Ba biện pháp này cùng neo câu trả lời vào nguồn.

Bẫy: Giống nhau ba lần hay tự chấm điểm cao đều không chứng minh con số có trong báo cáo.

**Ví dụ:**

```python
noi_dung = [
    {"type": "document", "title": "Báo cáo 2025",
     "source": {"type": "file", "file_id": file_id},
     "citations": {"enabled": True}},
    {"type": "text", "text": "Trước hết trích nguyên văn các đoạn có số liệu chính. "
                             "Sau đó tóm tắt, chỉ dùng số trong các đoạn đã trích. "
                             "Số nào báo cáo không nêu thì viết: không có số liệu."},
]
```

Chủ đề: Trích dẫn
</details>

### Câu 28

Đội quảng cáo gõ: "Bạn có thể gợi ý vài chỗ sửa cho banner này không?" và Claude liệt kê gợi ý, không sửa file. Đội muốn nó sửa luôn. Đổi gì?

- **A.** Tăng effort lên mức cao nhất để model suy nghĩ kỹ hơn về ý định thật của người hỏi.
- **B.** Viết thành lệnh hành động: "Sửa banner này để chữ dễ đọc hơn trên điện thoại".
- **C.** Thêm "QUAN TRỌNG" vào đầu câu để model hiểu rằng đây là yêu cầu gấp của đội.
- **D.** Thêm vai trò "Bạn là chuyên gia thiết kế banner giàu kinh nghiệm" vào system prompt.

<details><summary>Đáp án</summary>

**B.** Model làm đúng điều được hỏi: xin gợi ý thì nhận gợi ý. Muốn hành động thì phải nói hành động.

Bẫy: Vai trò đổi giọng văn và góc nhìn, không biến một câu hỏi xin gợi ý thành lệnh sửa file.

**Ví dụ:**

```text
Hỏi gợi ý  →  nhận gợi ý:   Bạn có thể gợi ý vài chỗ sửa cho banner này không?
Ra lệnh    →  file được sửa: Sửa banner.html để chữ dễ đọc hơn trên điện thoại.

Muốn mặc định là làm luôn, thêm vào system prompt:
  Khi người dùng nói về một thay đổi, hãy thực hiện nó thay vì chỉ gợi ý.
```

Chủ đề: Viết prompt
</details>

### Câu 29

Subagent `sua-form` được gọi cho từng form. Đầu phiên, lập trình viên và Claude thống nhất "lỗi hiện ngay dưới ô nhập", không ghi vào file nào. Các form do subagent sửa đều hiện lỗi ở đầu trang. Sửa thế nào?

- **A.** Chạy `/compact` kèm lời dặn giữ quy ước trước khi gọi subagent.
- **B.** Bảo Claude ghi quy ước đó vào prompt giao việc mỗi lần gọi subagent.
- **C.** Nhắc lại quy ước trong hội thoại chính trước mỗi lần gọi subagent.
- **D.** Chuyển subagent sang model mạnh hơn để nó tự suy ra quy ước.

<details><summary>Đáp án</summary>

**B.** Subagent bắt đầu với context **trống**. Nó không thấy hội thoại, nên quy ước chỉ nói miệng phải được viết vào prompt giao việc.

Bẫy: Nhắc trong hội thoại chính thì chỉ agent chính nghe thấy.

**Ví dụ:**

```text
Prompt giao việc cho subagent:

SAI:   Sửa form đăng ký trong src/forms/dang_ky.tsx.

ĐÚNG:  Sửa form đăng ký trong src/forms/dang_ky.tsx.
       Quy ước của dự án: lỗi hiện ngay dưới ô nhập, không hiện ở đầu trang.
       Mẫu đã làm đúng: src/forms/dang_nhap.tsx.
```

Chủ đề: Output tool và subagent
</details>

### Câu 30

Bộ phân luồng trên Haiku 5.5 dùng `enum` gồm "bao hành" và "đổi trả". Trên model này, chữ hoa thường trong `enum` không được bảo đảm. Vài phiếu có giá trị "bao Hành", không khớp nhánh nào nên nằm im. Ngoài ra, phiếu dài đôi khi ra JSON cụt và làm `json.loads` lỗi. Hai thay đổi nào chữa hai lỗi này? **(Chọn hai)**

- **A.** Đọc `stop_reason` trước khi parse, gặp `max_tokens` thì gửi lại với trần cao hơn.
- **B.** Chuyển schema vào một tool `strict`, vì tool luôn trả đúng hoa thường như khai báo.
- **C.** Dặn trong prompt phải viết trọn JSON và giữ đúng chữ thường như trong schema.
- **D.** Gửi lại y nguyên request với backoff mỗi khi parse lỗi hoặc không khớp nhánh.
- **E.** Đổi giá trị về chữ thường trước khi so khớp nhánh.

<details><summary>Đáp án</summary>

**A và E.** Từ Claude 5.5 trở về trước, `enum` không bảo đảm hoa thường, kể cả với tool `strict`. JSON cụt là do chạm trần token.

Bẫy: Gửi lại y nguyên thì trần token vẫn vậy, nên JSON vẫn cụt.

**Ví dụ:**

```python
def phan_luong(phieu, tran=1000):
    response = goi_claude(phieu, max_tokens=tran)
    if response.stop_reason == "max_tokens" and tran < 8000:
        return phan_luong(phieu, tran * 4)                    # JSON cụt: gửi lại với trần cao hơn
    if response.stop_reason != "end_turn":
        return "nguoi_xem"
    nhan = json.loads(lay_chu(response))["nhan"].lower()      # "bao Hành" → "bao hành"
    return nhan if nhan in ("bao hành", "đổi trả") else "nguoi_xem"
```

Chủ đề: Schema và parse
</details>

### Câu 31

Trợ lý nhân sự từng đọc ra lương của một nhân viên có tên. Đội thêm câu "Không bao giờ nhắc tới số tiền lương". Hết lộ, nhưng giờ nó cũng từ chối nói mức phụ cấp ca đêm ghi trong nội quy. Sửa thế nào?

- **A.** Giữ luật, thêm ba ví dụ trong đó câu hỏi về phụ cấp được trả lời kèm số tiền cụ thể, để model học ngoại lệ từ ví dụ.
- **B.** Đổi thành "hạn chế nhắc tới tiền lương nếu có thể" để model tự cân nhắc từng câu hỏi.
- **C.** Viết lại luật: được nêu mức tiền có trong nội quy, không nêu lương của một người cụ thể, kèm lý do.
- **D.** Giữ nguyên luật nhưng chuyển xuống cuối mỗi tin nhắn, ngay trước câu hỏi của nhân viên.

<details><summary>Đáp án</summary>

**C.** Luật cấm **quá rộng**. Phải vẽ lại ranh giới đúng chỗ: số tiền chung thì được, thông tin của một người thì không.

Bẫy: Thêm ví dụ trái với luật còn nguyên là tạo thêm một mâu thuẫn nữa trong prompt.

**Ví dụ:**

```text
SAI:   Không bao giờ nhắc tới số tiền lương.

ĐÚNG:  Được nêu các mức tiền ghi trong nội quy: phụ cấp, làm thêm giờ, khung bậc lương.
       Không nêu lương hay thưởng của một người cụ thể, kể cả khi tài liệu có ghi.
       Lý do: nội quy là thông tin chung, còn lương từng người là thông tin riêng.
```

Chủ đề: Viết prompt
</details>

### Câu 32

Eval truy xuất: với 8% câu hỏi, đoạn đúng không nằm trong 20 đoạn đầu, nhưng hầu hết đứng hạng 21 tới 140. Hệ thống đã có bối cảnh cho từng đoạn và BM25. Bước tiếp theo?

- **A.** Đưa cả 150 đoạn cho Claude, vì cửa sổ context còn đủ chỗ cho tất cả.
- **B.** Viết lại system prompt để Claude nói rõ khi nào nó không tìm thấy đoạn đúng.
- **C.** Giảm còn 5 đoạn đầu để Claude tập trung vào những đoạn chắc chắn nhất.
- **D.** Lấy 150 đoạn, chấm lại bằng model rerank, chỉ đưa 20 đoạn đầu cho Claude.

<details><summary>Đáp án</summary>

**D.** Đoạn đúng **đã được tìm thấy**, chỉ xếp hạng thấp. Rerank kéo nó lên mà không làm context phình ra.

Bẫy: Đưa cả 150 đoạn thì có mặt đoạn đúng, kèm 149 đoạn gây nhiễu và tốn tiền ở mọi câu hỏi.

**Ví dụ:**

```python
ung_vien = tim_ket_hop(cau_hoi, so_luong=150)                 # lưới rộng
diem = rerank(cau_hoi, [d.chu for d in ung_vien])             # model rerank chấm từng đoạn
xep = sorted(zip(diem, ung_vien), key=lambda x: -x[0])
dua_cho_claude = [doan for _, doan in xep[:20]]               # chỉ 20 đoạn tốt nhất
```

Chủ đề: Truy xuất
</details>

### Câu 33

Trợ lý bảo trì nhận kết quả tìm kiếm dạng khối `search_result`, citations đã bật. Mỗi khối chỉ có một đoạn `text` dài cả chương, nên mỗi trích dẫn trỏ vào cả chương. Kỹ thuật viên không biết câu nào là căn cứ. Đổi gì?

- **A.** Ghi khoảng trang và tên mục vào `title` của mỗi `search_result`.
- **B.** Dặn Claude chỉ trích đúng câu làm căn cứ cho mỗi khẳng định.
- **C.** Chia mỗi chương thành nhiều khối `text` ngắn trong mảng `content`.
- **D.** Dùng model mạnh hơn để nó chọn đoạn trích hẹp hơn trong chương.

<details><summary>Đáp án</summary>

**C.** Claude trích **trọn khối**, không trích một phần của khối. Khối ngắn thì trích dẫn hẹp.

Bẫy: Tên mục trong `title` giúp tìm nhanh hơn một chút, trích dẫn vẫn là cả chương.

**Ví dụ:**

```python
{"type": "search_result",
 "source": "https://noi-bo.example/may-nen/chuong-4",
 "title": "Máy nén, chương 4",
 "content": [{"type": "text", "text": doan} for doan in chuong.split("\n\n")],   # nhiều khối ngắn
 "citations": {"enabled": True}}
```

Chủ đề: Trích dẫn
</details>

### Câu 34

Prompt viết mô tả rượu vang chạy tốt với chai thường, hỏng khi thông tin mâu thuẫn hoặc thiếu. Tiêu chí thì rõ: không nêu năm hay vùng khi dữ liệu thiếu. Nhưng đội chỉ có 10 ca viết tay, quá ít để biết bản sửa có hơn không, mà viết tay thêm vài trăm ca thì mất nhiều tuần. Làm gì tiếp?

- **A.** Nhờ Claude sinh thêm ca khó từ 10 ca đó, người duyệt đáp án, rồi chấm bằng code.
- **B.** Nhờ Claude sinh ca khó rồi dùng luôn đáp án nó viết, vì model hiểu rượu vang.
- **C.** Chạy 10 ca đó ba mươi lần mỗi bản để có 300 kết quả rồi so sánh trung bình.
- **D.** Phát hành bản sửa cho 5% khách và chờ khiếu nại để gom thêm ca kiểm thử.

<details><summary>Đáp án</summary>

**A.** Sinh ca bằng model thì nhanh, còn người duyệt giữ cho đáp án mong đợi đáng tin.

Bẫy: Chạy lại 10 ca nhiều lần chỉ đo độ ổn định, không thêm được **tình huống** nào.

**Ví dụ:**

```python
response = client.messages.create(
    model=MODEL, max_tokens=8000,
    messages=[{"role": "user", "content": f"""<ca_mau>{ca_viet_tay}</ca_mau>
Viết thêm 30 ca khó theo cùng định dạng: năm sản xuất mâu thuẫn, thiếu vùng, thiếu giống nho.
Mỗi ca kèm kết quả mong đợi."""}],
)
hang_cho_duyet.them(lay_chu(response))               # người xem lại TRƯỚC khi vào bộ eval
```

Chủ đề: Sửa prompt bằng eval
</details>

## Phần 3: câu 35 đến 50

### Câu 35

Prompt soạn thư trả lời trộn chỉ dẫn, ba thư mẫu và thư thật của khách trong các đoạn văn liền nhau. Claude hay chép mã đơn từ thư mẫu, và code khó tách phần trả lời khỏi lời bình. Hai thay đổi nào cần làm? **(Chọn hai)**

- **A.** Xoá mọi con số trong thư thật của khách trước khi gửi để model không còn gì để nhầm.
- **B.** Bọc thư mẫu, thư thật và chỉ dẫn trong các thẻ riêng.
- **C.** Hạ temperature xuống 0 để model bám sát thư thật và không chép từ thư mẫu.
- **D.** Yêu cầu viết thư trả lời trong thẻ `<reply>`, và code chỉ lấy nội dung thẻ đó.
- **E.** Đặt ba thư mẫu sau thư thật để model đọc thư của khách trước khi thấy mẫu.

<details><summary>Đáp án</summary>

**B và D.** Mỗi lỗi một cách chữa: thẻ đầu vào giúp model phân biệt mẫu với thật, thẻ đầu ra giúp code tách phần cần dùng.

Bẫy: Temperature đổi mức ngẫu nhiên, không cho model biết mã đơn nào là của mẫu. Các model hiện nay còn trả 400 khi bạn hạ nó.

**Ví dụ:**

```python
prompt = f"""<instructions>Trả lời thư trong <ticket>. Viết thư trong <reply>.</instructions>
<examples>{thu_mau}</examples>
<ticket>{thu_khach}</ticket>"""

response = client.messages.create(
    model=MODEL, max_tokens=1000, messages=[{"role": "user", "content": prompt}])
khop = re.search(r"<reply>(.*?)</reply>", lay_chu(response), re.S)
if khop is None:
    raise ValueError("Không thấy thẻ <reply>")       # đừng gửi cả lời bình cho khách
thu_tra_loi = khop[1].strip()
```

Chủ đề: Ví dụ mẫu
</details>

### Câu 36

Dịch vụ trích thông số máy móc khai báo `thong_so` là object, không liệt kê trường nào vì mỗi máy một kiểu. JSON luôn hợp lệ nhưng `thong_so` luôn là `{}`. Sửa thế nào mà vẫn ép được schema?

- **A.** Mô tả kỹ trường `thong_so` và dặn Claude chép mọi thông số vào đó.
- **B.** Đổi `thong_so` thành mảng các object có `ten` và `gia_tri`.
- **C.** Đặt `additionalProperties` là `true` để Claude tự thêm khoá.
- **D.** Bỏ schema, xin JSON trong prompt và gửi lại khi parse lỗi.

<details><summary>Đáp án</summary>

**B.** Claude chỉ trả được những khoá **đã khai báo**. Không khai báo khoá nào thì chỉ còn `{}`. Mảng cặp tên và giá trị thì khai báo được.

Bẫy: `additionalProperties` khác `false` bị API trả 400.

**Ví dụ:**

```python
class ThongSo(BaseModel):
    ten: str
    gia_tri: str

class May(BaseModel):
    ma_may: str
    thong_so: list[ThongSo]          # SAI: dict[str, str] luôn cho ra {}

response = client.messages.parse(
    model=MODEL, max_tokens=4000, output_format=May,
    messages=[{"role": "user", "content": bang_du_lieu}],
)
```

Chủ đề: Schema và parse
</details>

### Câu 37

Agent sửa code làm các test đang đỏ thành xanh, nhưng xem lại thì nó viết `if gia == 199: return 179`. Giá thật vẫn sai. Đội vẫn muốn làm theo kiểu test trước. Nên đổi prompt thế nào?

- **A.** Yêu cầu lời giải đúng với mọi input hợp lệ, test chỉ để kiểm tra, và báo lại nếu test sai.
- **B.** Yêu cầu agent làm cho mọi test xanh, và nhấn mạnh đây là điều kiện bắt buộc.
- **C.** Yêu cầu agent bỏ qua mọi test, chỉ đọc mô tả bài toán rồi viết code theo mô tả đó cho tới khi xong.
- **D.** Yêu cầu agent tự viết lại các test cho dễ hơn trước khi bắt đầu sửa code.

<details><summary>Đáp án</summary>

**A.** Agent hiểu "test xanh" là mục tiêu. Phải nói rõ mục tiêu thật, và cho nó một lối thoát khi test sai.

Bẫy: Nhấn mạnh thêm vào test xanh chính là đẩy nó tới cách ghi cứng đáp số.

**Ví dụ:**

```text
Viết lời giải đúng với mọi input hợp lệ, không chỉ các input trong test.
Không ghi cứng giá trị để qua một test cụ thể.
Test dùng để kiểm tra lời giải, không định nghĩa lời giải.
Nếu bạn thấy một test sai hoặc yêu cầu không làm được, hãy dừng lại và báo cho tôi.
```

Chủ đề: Sửa prompt bằng eval
</details>

### Câu 38

Bộ phân loại sách có nhãn "Thiếu nhi" vừa được tách thành "Mầm non" và "Tiểu học". Đội đổi tên nhãn trong prompt nhưng chưa mô tả hai nhãn, và ví dụ vẫn ghi "Thiếu nhi". Tập kiểm thử đã được gán nhãn mới. Độ chính xác giảm. Cần làm gì trước khi phát hành?

- **A.** Mô tả hai nhãn mới, thay ví dụ cũ bằng ví dụ của cả hai, rồi chạy lại toàn bộ tập kiểm thử.
- **B.** Giữ prompt, thêm schema có `enum` gồm các tên nhãn hiện hành để không còn nhãn cũ.
- **C.** Chuyển danh sách nhãn vào tin nhắn người dùng, đặt ngay cạnh tên và tóm tắt sách.
- **D.** Mô tả hai nhãn mới, thay ví dụ cũ bằng ví dụ của cả hai, rồi chạy lại những ca vừa bị sai.

<details><summary>Đáp án</summary>

**A.** Ví dụ cũ đang dạy nhãn đã bỏ, và hai nhãn mới chưa có ranh giới. Chạy toàn bộ mới biết các nhãn **khác** có bị ảnh hưởng không.

Bẫy: Hai lựa chọn gần giống hệt nhau, chỉ khác phần cuối. Chỉ chạy lại ca sai thì không thấy ca đang đúng bị hỏng.

**Ví dụ:**

```python
NHAN = """Mầm non: sách tranh cho trẻ dưới 6 tuổi, người lớn đọc cùng.
Tiểu học: truyện chữ cho trẻ 6 đến 11 tuổi, tự đọc được."""

# chạy MỌI ca, rồi xem điểm từng nhãn, kể cả nhãn không đụng tới
dung, tong = {}, {}
for ca in tap_kiem_thu:
    tong[ca.nhan] = tong.get(ca.nhan, 0) + 1
    dung[ca.nhan] = dung.get(ca.nhan, 0) + (phan_loai(ca.sach) == ca.nhan)
for nhan in tong:
    print(nhan, f"{dung[nhan] / tong[nhan]:.0%}")
```

Chủ đề: Ví dụ mẫu
</details>

### Câu 39

Trợ lý tra 30.000 bài sửa máy in bằng embedding. Câu hỏi đời thường thì tìm đúng. Câu hỏi có mã như `C-2557` lại hay ra bài nói chung về lỗi. Thêm gì là hợp nhất?

- **A.** Cắt đoạn nhỏ hơn và cho chồng lên nhau, để mã lỗi không bị cắt ngang.
- **B.** Viết lại câu hỏi của khách thành câu đời thường trước khi tìm bằng embedding.
- **C.** Tăng số đoạn lấy về từ 10 lên 40, để đoạn có mã đúng dễ lọt vào danh sách hơn.
- **D.** Thêm chỉ mục BM25 trên cùng các đoạn, rồi gộp hai danh sách bằng rank fusion.

<details><summary>Đáp án</summary>

**D.** Embedding giỏi tìm **ý giống nhau**, kém với chuỗi ký tự chính xác. BM25 làm đúng việc còn thiếu đó.

Bẫy: Viết lại thành câu đời thường là xoá mất mã, thứ duy nhất giúp tìm đúng bài.

**Ví dụ:**

```python
def gop_thu_hang(*danh_sach, k=60):
    """Rank fusion: đoạn đứng cao ở bất kỳ danh sách nào cũng được cộng điểm."""
    diem = {}
    for ds in danh_sach:
        for hang, ma_doan in enumerate(ds, 1):
            diem[ma_doan] = diem.get(ma_doan, 0) + 1 / (k + hang)
    return sorted(diem, key=lambda ma: -diem[ma])

ket_qua = gop_thu_hang(tim_embedding(cau_hoi), tim_bm25(cau_hoi))[:20]
```

Chủ đề: Truy xuất
</details>

### Câu 40

Claude Code chuyển 60 mẫu thư sang định dạng mới trong nhiều ngày, mỗi sáng mở lại cùng một hội thoại. Danh sách mẫu đã xong chỉ có trong chat, và giờ nó làm lại những mẫu đã xong. Cách nào giữ danh sách chính xác nhất?

- **A.** Giao mỗi mẫu cho một subagent để hội thoại chính dài ra chậm hơn trước.
- **B.** Ghi mẫu đã kiểm tra xong vào file tiến độ, mỗi ngày mở phiên mới và đọc file đó.
- **C.** Cuối ngày chạy `/compact` kèm lời dặn liệt kê mọi mẫu đã xong cho hôm sau.
- **D.** Chuyển sang model có cửa sổ lớn hơn để ít phải tóm tắt hơn trong mỗi ngày.

<details><summary>Đáp án</summary>

**B.** Tiến độ là **sự thật cần chính xác**, nên để trên đĩa. Bản tóm tắt qua nhiều lần sẽ rơi rụng.

Bẫy: Danh sách trong bản tóm tắt vẫn bị tóm tắt tiếp ở lần sau.

**Ví dụ:**

```text
Mỗi sáng mở phiên mới và gõ:

  Đọc tien_do.md và git log. Chuyển mẫu chưa xong tiếp theo.
  Kiểm tra bằng scripts/xem_thu.py, đạt thì commit rồi đánh dấu vào tien_do.md.

tien_do.md:
  - [x] chao_mung.html    đã kiểm tra 14/12
  - [x] nhac_han.html     đã kiểm tra 14/12
  - [ ] gia_han.html
```

Chủ đề: Phiên dài
</details>

### Câu 41

Công ty viết thư chào hàng thuê cho nhiều khách. Ba thư thật được khen của ba khách khác nhau được đưa vào prompt làm mẫu giọng văn. Giọng hay hơn, nhưng thư của khách mới lại nhắc sản phẩm của ba khách kia. Sửa thế nào mà vẫn giữ được giọng?

- **A.** Thay bằng ví dụ viết từ dữ liệu bịa, mỗi thư đặt cạnh dữ liệu đầu vào của nó.
- **B.** Giữ ba thư, thêm luật rằng chỉ học giọng văn chứ không chép tên sản phẩm.
- **C.** Thay bằng ba mươi thư thật của nhiều khách hơn, để không sản phẩm nào nổi bật.
- **D.** Bỏ hết ví dụ, thay bằng một đoạn mô tả thật chi tiết về giọng văn mong muốn.

<details><summary>Đáp án</summary>

**A.** Dữ liệu thật của khách khác không nên có trong prompt. Dữ liệu bịa dạy được giọng, và cặp "đầu vào → thư" cho thấy tên sản phẩm lấy từ đâu.

Bẫy: Bỏ hết ví dụ thì hết lẫn tên, nhưng mất luôn phần giọng văn đề yêu cầu giữ.

**Ví dụ:**

```text
<example>
<khach_hang>Tiệm Hoa Mây (bịa) bán: giỏ hoa khô, thiệp tay</khach_hang>
<thu>Chào chị, giỏ hoa khô bên em giữ màu được cả năm...</thu>
</example>

Tên sản phẩm trong thư luôn có trong <khach_hang> đi kèm.
Model học được: giọng văn lấy từ <thu>, sản phẩm lấy từ <khach_hang>.
```

Chủ đề: Ví dụ mẫu
</details>

### Câu 42

Tool `tim_log` trả trung bình 15.000 token mỗi lần. Sau sáu lần tìm, câu trả lời kém đi và context gần đầy. Thay đổi nào giữ chất lượng tốt nhất?

- **A.** Tăng `max_tokens` để agent có thêm chỗ viết câu trả lời cuối.
- **B.** Mỗi lần tìm mở một hội thoại mới, người dùng tự chép kết quả sang.
- **C.** Tool chỉ trả các dòng khớp và tổng số dòng, cắt phần còn lại.
- **D.** Dặn agent bỏ qua những dòng log không liên quan tới câu hỏi.

<details><summary>Đáp án</summary>

**C.** Chặn phần thừa **ngay tại nguồn**: nó không vào context thì không phải dọn.

Bẫy: Dặn bỏ qua thì 15.000 token vẫn đã nằm trong context và vẫn làm nhiễu.

**Ví dụ:**

```python
def tim_log(tu_khoa: str) -> str:
    khop = [dong for dong in doc_log() if tu_khoa in dong]
    return json.dumps({
        "tong_so_dong_khop": len(khop),
        "dong": khop[:20],
        "ghi_chu": "Chỉ hiện 20 dòng đầu. Thêm từ khoá để lọc hẹp hơn.",
    }, ensure_ascii=False)
```

Chủ đề: Output tool và subagent
</details>

### Câu 43

Kho hướng dẫn máy pha cà phê có hàng nghìn đoạn kiểu "Giữ nút trong mười giây để đặt lại", không nói của máy nào. Tìm bằng embedding và BM25 vẫn hay lấy nhầm đoạn của máy khác. Sửa ở đâu?

- **A.** Đổi sang mô hình embedding có vector dài hơn để phân biệt các đoạn tốt hơn.
- **B.** Cho Claude viết một câu bối cảnh cho mỗi đoạn, ghép vào trước khi đánh chỉ mục.
- **C.** Gửi thêm nhiều đoạn hơn cho Claude để nó tự chọn đoạn của đúng máy.
- **D.** Dặn Claude trước khi trả lời phải kiểm tra xem đoạn tìm được có đúng loại máy không.

<details><summary>Đáp án</summary>

**B.** Đoạn thiếu tên máy thì cả hai cách tìm đều không có gì để khớp. Đây là **contextual retrieval**.

Bẫy: Claude cũng không biết đoạn đó của máy nào, vì chữ trong đoạn không nói.

**Ví dụ:**

```python
def them_boi_canh(tai_lieu, doan):
    response = client.messages.create(
        model="claude-haiku-5-5", max_tokens=1000,
        messages=[{"role": "user", "content": [
            {"type": "text", "text": f"<document>{tai_lieu}</document>",
             "cache_control": {"type": "ephemeral"}},         # dùng lại cho mọi đoạn của tài liệu
            {"type": "text", "text": f"<chunk>{doan}</chunk>\nViết một câu cho biết đoạn này "
                                     "nói về máy nào, mục nào. Chỉ trả về câu đó."}]}],
    )
    return f"{lay_chu(response)}\n{doan}"      # đánh chỉ mục embedding và BM25 trên chuỗi này
```

Chủ đề: Truy xuất
</details>

### Câu 44

Dịch vụ kiểm duyệt ảnh bìa sách bật citations trên bộ quy tắc, và gửi thêm `output_config.format` để lấy nhãn. Mọi request trả 400. Đội cần mỗi nhãn "gỡ" kèm câu trích từ quy tắc, và đôi khi model trả "gỡ" mà không có trích dẫn. Sửa thế nào?

- **A.** Bỏ `output_config.format`, xin nhãn và lý do mỗi thứ một dòng. "Gỡ" mà thiếu trích dẫn thì chuyển người duyệt.
- **B.** Bỏ `output_config.format`, xin nhãn và lý do mỗi thứ một dòng. "Gỡ" mà thiếu trích dẫn thì vẫn gỡ và ghi log.
- **C.** Tắt citations, giữ `output_config.format`, và thêm trường bắt buộc `trich_dan` để luôn có câu trích từ quy tắc.
- **D.** Giữ `output_config.format`, gửi bộ quy tắc dưới dạng `search_result` có citations để hai tính năng chạy chung.

<details><summary>Đáp án</summary>

**A.** Hai tính năng không dùng chung, ở mọi loại khối. Và khi thiếu căn cứ, nhánh an toàn là cho người xem.

Bẫy: Trường `trich_dan` luôn **có chữ**, nhưng do model tự viết, không có gì bảo đảm chữ đó có trong quy tắc.

**Ví dụ:**

```python
def doc_ket_qua(response):
    dong = [["", False]]                                 # mỗi dòng: [chữ, có trích dẫn không]
    for khoi in response.content:
        if khoi.type != "text":
            continue
        for i, doan in enumerate(khoi.text.split("\n")):
            if i > 0:
                dong.append(["", False])
            dong[-1][0] += doan
            if khoi.citations and doan.strip():
                dong[-1][1] = True

    truong = {}
    for chu, co_trich in dong:
        ten, _, gia_tri = chu.partition(":")
        truong[ten.strip()] = (gia_tri.strip(), co_trich)
    nhan = truong.get("nhan", ("", False))[0]
    ly_do_co_nguon = truong.get("ly_do", ("", False))[1]
    if nhan == "giữ" or (nhan == "gỡ" and ly_do_co_nguon):
        return nhan
    return "can_nguoi_duyet"                             # thiếu căn cứ thì không tự gỡ
```

Chủ đề: Trích dẫn
</details>

### Câu 45

App viết thư giới thiệu sản phẩm, backend tìm sản phẩm phù hợp rồi chèn vào prompt. Khi không tìm thấy gì, phần sản phẩm để trống, và Claude vẫn nêu một sản phẩm không tồn tại. Sửa thế nào trực tiếp nhất?

- **A.** Tìm lại trong kho chung của mọi cửa hàng, để lúc nào cũng có sản phẩm để viết.
- **B.** Gửi câu "không có sản phẩm phù hợp" và dặn viết thư không nêu tên sản phẩm.
- **C.** Thêm luật "không bao giờ nhắc sản phẩm mà cửa hàng không bán" vào system prompt.
- **D.** Hạ temperature xuống 0, để Claude không sáng tạo thêm tên sản phẩm mới.

<details><summary>Đáp án</summary>

**B.** Ô trống không nói gì, nên model tự điền. Nói thẳng là **không có**, và nói phải làm gì khi đó.

Bẫy: Model không biết cửa hàng bán gì, nên luật "đừng nhắc thứ không bán" không giúp nó phân biệt.

**Ví dụ:**

```python
san_pham = tim_san_pham(khach)
if san_pham:
    phan_san_pham = "\n".join(f"- {sp.ten}: {sp.mo_ta}" for sp in san_pham)
else:
    phan_san_pham = ("Không tìm thấy sản phẩm phù hợp cho khách này. "
                     "Viết thư mà không nêu tên sản phẩm nào.")      # nói rõ, không để trống
prompt = f"<san_pham>\n{phan_san_pham}\n</san_pham>\n\nViết thư cho {khach.ten}."
```

Chủ đề: Truy xuất
</details>

### Câu 46

Agent rà soát bài báo để viết tổng quan. Tiêu chí chọn bài chỉ nằm ở tin nhắn đầu tiên. Harness tự tóm tắt hội thoại khi đầy, và bản tóm tắt thứ hai rút tiêu chí còn một câu chung chung. Agent bắt đầu nhận bài không đạt. Sửa thế nào?

- **A.** Dặn trong system prompt: "nhớ đối chiếu tiêu chí trước khi nhận bài".
- **B.** Bọc tiêu chí trong thẻ `<tieu_chi>` ở tin nhắn đầu tiên.
- **C.** Đặt nguyên văn tiêu chí trong system prompt của phiên.
- **D.** Tăng ngưỡng tóm tắt để tin nhắn đầu ở lại qua nhiều bài hơn.

<details><summary>Đáp án</summary>

**C.** Tóm tắt chỉ thay `messages`. System prompt được gửi **nguyên văn** ở mỗi request.

Bẫy: Dặn "đối chiếu tiêu chí" mà bản đầy đủ của tiêu chí đã mất thì không có gì để đối chiếu.

**Ví dụ:**

```python
SYSTEM = f"""Bạn rà soát bài báo cho một bài tổng quan.
<tieu_chi>
{TIEU_CHI_NGUYEN_VAN}
</tieu_chi>
Mỗi bài: ghi mã bài, đạt hay không, và tiêu chí nào quyết định."""

response = client.messages.create(
    model=MODEL, max_tokens=4000,
    system=SYSTEM,               # gửi nguyên văn ở mọi request
    messages=messages,           # chỉ phần này bị tóm tắt
)
```

Chủ đề: Phiên dài
</details>

### Câu 47

Loa thông minh đọc câu trả lời của Claude thành tiếng. System prompt chỉ có hai câu: "KHÔNG dùng emoji. KHÔNG dùng dấu ba chấm." Eval cho thấy vẫn còn vài dấu ba chấm, cộng thêm dấu gạch đầu dòng và địa chỉ web mà loa đọc rất khó nghe. Sửa thế nào tốt nhất?

- **A.** Dời hai câu cấm xuống cuối mỗi tin nhắn của người dùng để model đọc sau cùng.
- **B.** Thêm từng ký hiệu trong eval vào danh sách cấm, rồi nhắc lại cả danh sách ở cuối prompt.
- **C.** Nói rõ câu trả lời được máy đọc thành tiếng, và xin câu nói thường, không ký hiệu.
- **D.** Viết hai câu cấm thành chữ HOA toàn bộ và thêm "QUAN TRỌNG" ở đầu mỗi câu.

<details><summary>Đáp án</summary>

**C.** Model không biết **vì sao** bị cấm nên không suy ra được ký hiệu khác cũng gây hại. Biết là máy đọc, nó tự tránh cả những thứ bạn chưa liệt kê.

Bẫy: Danh sách cấm dài thêm chỉ chặn được những ký hiệu đã gặp trong eval.

**Ví dụ:**

```python
SYSTEM = """Câu trả lời của bạn được loa đọc thành tiếng, và loa không đọc được ký hiệu.
Hãy nói như đang trò chuyện: câu trọn vẹn, không danh sách, không emoji.
Cần nhắc tới một trang web thì nói tên trang, không đọc địa chỉ."""

response = client.messages.create(
    model=MODEL, max_tokens=2000, system=SYSTEM,
    messages=[{"role": "user", "content": cau_hoi}],
)
```

Chủ đề: Viết prompt
</details>

### Câu 48

Trợ lý siêu thị điện máy trả lời giá của 200.000 mặt hàng, giá đổi nhiều lần mỗi ngày. Chỉ mục dựng lại mỗi đêm nên nó báo giá hôm qua. Công ty có dịch vụ trả giá hiện tại theo mã hàng. Nên lấy giá từ đâu?

- **A.** Dựng lại chỉ mục mỗi giờ, thêm BM25 và bối cảnh để tìm đúng mặt hàng hơn.
- **B.** Dùng cache một giờ cho danh mục trong system prompt, để giá được làm mới mỗi giờ.
- **C.** Giữ cách cũ, dặn trợ lý nhắc khách kiểm tra lại giá ở trang thanh toán.
- **D.** Cho Claude một tool hỏi dịch vụ giá, và chỉ báo giá từ kết quả tool đó.

<details><summary>Đáp án</summary>

**D.** Dữ liệu đổi liên tục và **có nguồn sống** thì hỏi thẳng nguồn đó. Bản sao nào cũng có lúc cũ.

Bẫy: Cache không làm mới dữ liệu. Nó giữ nguyên chữ bạn đã gửi.

**Ví dụ:**

```python
TRA_GIA = {
    "name": "tra_gia",
    "description": "Trả giá và tồn kho HIỆN TẠI theo mã hàng. Gọi mỗi khi khách hỏi giá.",
    "strict": True,
    "input_schema": {
        "type": "object",
        "properties": {"ma_hang": {"type": "string"}},
        "required": ["ma_hang"], "additionalProperties": False,
    },
}
SYSTEM = "Chỉ báo giá lấy từ kết quả tra_gia trong lượt này. Tool lỗi thì nói chưa tra được giá."
```

Chủ đề: Truy xuất
</details>

### Câu 49

Trang rao bán xe cũ nhờ Claude trích đời xe, số km và màu. Tin nào có đủ thì đúng hết. Tin không ghi đời xe thì vẫn nhận về một năm nghe rất hợp lý. Sửa thế nào?

- **A.** Thêm ba ví dụ về tin rao ghi đủ cả ba trường, để model học cách trích cẩn thận hơn.
- **B.** Dùng schema với cả ba trường bắt buộc, để bản ghi nào cũng có đủ trường đúng kiểu.
- **C.** Dặn trả "không nêu" khi tin không có thông tin, kèm một ví dụ như vậy.
- **D.** Chuyển sang model mạnh hơn để nó đọc kỹ mô tả trước khi điền từng trường.

<details><summary>Đáp án</summary>

**C.** Model bịa vì chưa có cách hợp lệ nào để nói "không có". Phải mở ra lối đó.

Bẫy: Trường bắt buộc mà không cho `null` còn **ép** model phải điền một năm nào đó.

**Ví dụ:**

```text
Trích đời xe, số km và màu từ tin rao.
Thông tin nào tin rao không ghi thì trả "không nêu". Không suy đoán.

<example>
Tin: "Bán Wave đỏ, đi giữ gìn, 21.000 km"
Kết quả: doi_xe: không nêu | so_km: 21000 | mau: đỏ
</example>
```

Chủ đề: Viết prompt
</details>

### Câu 50

Prompt viết mô tả hàng có ba ví dụ đều là nồi chảo, đều mở đầu "Hãy gặp gỡ" và kết bằng "dùng được trong máy rửa bát". Khi viết cho áo mưa, model cũng ghi "dùng được trong máy rửa bát". Hãng chỉ bắt buộc đúng ba gạch đầu dòng. Sửa thế nào?

- **A.** Dùng 3–5 ví dụ thuộc nhiều loại hàng, đổi câu mở và câu kết, chỉ giữ cố định ba gạch đầu dòng.
- **B.** Thêm năm ví dụ nồi chảo cùng kiểu, để model thấy định dạng ba gạch đầu dòng nhiều lần hơn và làm theo ổn định hơn.
- **C.** Bỏ hết ví dụ, chỉ mô tả bằng lời rằng mỗi mô tả cần có đúng ba gạch đầu dòng.
- **D.** Giữ ba ví dụ, thêm câu dặn đừng chép từ ngữ trong ví dụ.

<details><summary>Đáp án</summary>

**A.** Model coi điểm nào lặp lại ở **mọi** ví dụ là luật. Chỉ để lặp lại đúng phần bắt buộc.

Bẫy: Càng nhiều ví dụ cùng loại thì thói quen sai càng được củng cố.

**Ví dụ:**

```text
<examples>
<example>
Nồi gang. Giữ nóng lâu cho món hầm.
- Đường kính 24 cm
- Dùng được trên bếp từ
- Nặng 4,1 kg
</example>
<example>
Trời mưa bất chợt? Áo này gấp gọn vào túi quần.
- Vải chống nước
- Có dải phản quang
- Bốn cỡ từ S tới XL
</example>
</examples>
Giống nhau ở MỌI ví dụ: ba gạch đầu dòng. Câu mở và nội dung thì khác hẳn nhau.
```

Chủ đề: Ví dụ mẫu
</details>

---

## Bảng đáp án

| Câu | +1 | +2 | +3 | +4 | +5 | +6 | +7 | +8 | +9 | +10 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1–10 | BC | C | AB | A | D | C | BD | A | C | D |
| 11–20 | D | A | BC | AC | C | D | B | B | A | A |
| 21–30 | B | B | C | D | B | D | D | B | B | AE |
| 31–40 | C | D | C | A | BD | B | A | A | D | B |
| 41–50 | A | C | B | A | B | C | C | D | C | A |

Hàng "11–20", cột "+3" là câu 13.

## Chấm theo chủ đề

Sai từ một phần ba số câu của một chủ đề trở lên thì đọc lại bài tương ứng trước khi làm đề khác.

| Chủ đề | Câu | Ôn lại |
|---|---|---|
| Viết prompt | 2, 7, 9, 26, 28, 31, 47, 49 | [06_prompt_context_engineering](06_prompt_context_engineering.md), mục 3, "Bảy lỗi viết prompt" và "Chữ nào đặt ở đâu" |
| Ví dụ mẫu | 15, 17, 35, 38, 41, 50 | [06_prompt_context_engineering](06_prompt_context_engineering.md), mục 3, "Ví dụ mẫu dạy cả thứ bạn không định dạy" |
| Sửa prompt bằng eval | 5, 19, 21, 34, 37 | [06_prompt_context_engineering](06_prompt_context_engineering.md), mục 3, "Sửa prompt theo bằng chứng" |
| Phiên dài | 1, 6, 13, 18, 23, 25, 40, 46 | [06_prompt_context_engineering](06_prompt_context_engineering.md), mục 2, [03_claude_code](03_claude_code.md), mục 6 |
| Output tool và subagent | 3, 8, 12, 20, 29, 42 | [06_prompt_context_engineering](06_prompt_context_engineering.md), mục 2, "Tìm đúng thứ gây lỗi" |
| Trích dẫn | 11, 14, 16, 27, 33, 44 | [06_prompt_context_engineering](06_prompt_context_engineering.md), mục 5, "Trích dẫn rộng hay hẹp" |
| Truy xuất | 32, 39, 43, 45, 48 | [06_prompt_context_engineering](06_prompt_context_engineering.md), mục 5, "Retrieval tìm sót" |
| Schema và parse | 4, 10, 22, 24, 30, 36 | [06_prompt_context_engineering](06_prompt_context_engineering.md), mục 4, [02_applications_integration](02_applications_integration.md), phần A, "Ép schema" |

Hay chọn nhầm giữa `/compact` và `/clear`? Đọc lại [bảng so sánh](03_claude_code.md#compact-hay-clear).

Luyện tiếp: [Đề mảng 1](de_mang_1.md) · [Đề mảng 2](de_mang_2.md) · [Đề mảng 3](de_mang_3.md) · [Đề mảng 4](de_mang_4.md) · [Đề mảng 5](de_mang_5.md) · [Đề mảng 7](de_mang_7.md) · [Đề mảng 8](de_mang_8.md) · [Đề trộn 60 câu](de_thi_thu.md) · [Dạng đề và mẹo chọn](dang_de.md) · [Từ điển](tu_dien.md)
