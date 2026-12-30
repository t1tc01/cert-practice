# Đề ôn mảng 8: Tools and MCP

> Viết tool để Claude gọi đúng, biết tool chạy ở đâu và với tới được gì, chọn đúng MCP primitive, và không nhầm giữa hoãn nạp với cấm.

Ôn cho [bài 08](08_tools_mcp.md), cùng vài ý ở [bài 02](02_applications_integration.md) và [bài 03](03_claude_code.md).

Các tình huống ở đây là **tự soạn**, bám theo những ý mà bộ câu hỏi luyện mảng này hay kiểm tra. Đây không phải bản dịch và không phải câu hỏi thi thật.

- 44 câu chọn một, 6 câu ghi rõ **Chọn hai**. Câu chọn hai phải đúng cả hai mới tính điểm.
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

MCP server chỉ chạy stdio, cài cùng máy với backend. Đội muốn dùng các tool của nó qua Messages API mà không mở gì ra internet. Cách nào ít việc nhất?

- **A.** Chép tay tên, mô tả và schema của từng tool vào mảng `tools` rồi tự viết hàm.
- **B.** Dùng `code_execution` để Claude khởi động server stdio trong container.
- **C.** Khai server trong `mcp_servers` với `url` là `http://localhost:8000`.
- **D.** Backend làm MCP client và dùng hàm có sẵn của SDK để chuyển thành client tool.

<details><summary>Đáp án</summary>

**D.** Kết nối nằm trọn trong máy bạn. SDK lo phần chuyển đổi, và danh sách tool luôn lấy từ server.

Bẫy: Chép tay thì server đổi tool là bản chép sai.

**Ví dụ:**

```python
from anthropic import AsyncAnthropic
from anthropic.lib.tools.mcp import async_mcp_tool
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

async def hoi(cau_hoi: str) -> Any:
    may_chu = StdioServerParameters(command="python", args=["kho_server.py"])
    async with stdio_client(may_chu) as (doc, ghi):
        async with ClientSession(doc, ghi) as phien:
            await phien.initialize()
            ds = await phien.list_tools()
            runner = AsyncAnthropic().beta.messages.tool_runner(
                model=MODEL, max_tokens=4000,
                messages=[{"role": "user", "content": cau_hoi}],
                tools=[async_mcp_tool(t, phien) for t in ds.tools],
            )
            return await runner.until_done()
```

Chủ đề: Connector và mạng nội bộ
</details>

### Câu 2

Đội 40 người ở ba văn phòng cần dùng chung một MCP server tra tồn kho, và mỗi người chỉ được thấy kho của mình. Chọn gì?

- **A.** Streamable HTTP, mỗi người đăng nhập qua OAuth.
- **B.** stdio trên một máy chủ, mọi người mở terminal vào đó.
- **C.** Streamable HTTP với một API key chung cho cả ba văn phòng.
- **D.** stdio, cài server trên từng máy với cùng một API key.

<details><summary>Đáp án</summary>

**A.** Dùng chung từ xa thì cần HTTP. Phân quyền theo người thì server phải biết ai đang gọi.

Bẫy: Key chung thì server thấy ai cũng như nhau, không chia kho được.

**Ví dụ:**

```json
{
  "mcpServers": {
    "ton-kho": {
      "type": "http",
      "url": "https://mcp.example.com/ton-kho"
    }
  }
}
```

Chủ đề: Transport và bảo mật
</details>

### Câu 3

Log cho thấy tool `them_khach` có lúc nhận thiếu trường `so_dien_thoai`, có lúc nhận `tuoi` là chữ. Claude luôn chọn đúng tool. Cách chữa trực tiếp nhất?

- **A.** Bật `strict: true` và khai đúng `required` cùng kiểu của từng trường.
- **B.** Viết mô tả tool dài hơn, thêm phần nói khi nào không nên dùng tool này.
- **C.** Đổi `tool_choice` sang `any` để mỗi lượt đều có một lệnh gọi tool.
- **D.** Tách thành hai tool: một tool nhận tên, một tool nhận các trường còn lại.

<details><summary>Đáp án</summary>

**A.** Thiếu trường và sai kiểu là lỗi **hình dạng**, đúng việc của `strict`.

Bẫy: Mô tả dài hơn giúp chọn đúng tool, mà ở đây tool đã được chọn đúng.

**Ví dụ:**

```python
{
    "name": "them_khach",
    "description": "Thêm một khách mới. ...",
    "strict": True,
    "input_schema": {
        "type": "object",
        "properties": {
            "ten": {"type": "string"},
            "so_dien_thoai": {"type": "string"},
            "tuoi": {"type": "integer"},
        },
        "required": ["ten", "so_dien_thoai", "tuoi"],
        "additionalProperties": False,
    },
}
```

Chủ đề: Tham số và schema
</details>

### Câu 4

Phòng gym có MCP server. Huấn luyện viên muốn tự bấm "Lập giáo án 8 tuần" và điền tên học viên, dùng được cả trong Claude Code lẫn app chat. Claude không được tự khởi động. Khai thành gì?

- **A.** Resource chứa mẫu giáo án để Claude đọc khi thấy cần.
- **B.** MCP prompt có tham số tên học viên.
- **C.** Tool có mô tả "chỉ gọi khi huấn luyện viên yêu cầu".
- **D.** Skill trong `.claude/skills` của từng huấn luyện viên.

<details><summary>Đáp án</summary>

**B.** Prompt là primitive do **người dùng** khởi động, và mọi client hỗ trợ prompt đều hiện nó ra.

Bẫy: Mô tả chỉ là lời dặn. Đã là tool thì model vẫn tự gọi được.

**Ví dụ:**

```python
from mcp.server.mcpserver import MCPServer

server = MCPServer("phong-gym")

@server.prompt(title="Lập giáo án 8 tuần")
def giao_an(ten_hoc_vien: str) -> str:
    """Huấn luyện viên tự chọn từ menu của client."""
    return (f"Lập giáo án 8 tuần cho {ten_hoc_vien}. "
            "Tra hồ sơ sức khoẻ trước, rồi chia theo tuần, mỗi tuần 3 buổi.")
```

Chủ đề: Tool, resource, prompt, elicitation
</details>

### Câu 5

Nhà nghiên cứu tải lên file CSV 40 MB số liệu khí tượng, muốn Claude tính tương quan và vẽ biểu đồ. Không có dữ liệu nào khác cần tới. Đội không muốn tự dựng sandbox. Dùng gì?

- **A.** Dán toàn bộ CSV vào prompt rồi nhờ Claude tính nhẩm và mô tả biểu đồ.
- **B.** Tool `bash` của Anthropic, vì nó chạy sẵn trong hạ tầng của Anthropic.
- **C.** MCP connector trỏ tới một server local trên máy của nhà nghiên cứu.
- **D.** Files API cùng `container_upload`, và server tool `code_execution`.

<details><summary>Đáp án</summary>

**D.** `code_execution` là sandbox Anthropic chạy sẵn, và file được đưa vào container.

Bẫy: `bash` có schema của Anthropic nhưng **code của bạn** phải chạy lệnh.

**Ví dụ:**

```python
tep = client.files.upload(file=Path("khi_tuong.csv"))

response = client.messages.create(
    model=MODEL, max_tokens=8000,
    tools=[{"type": "code_execution_20250825", "name": "code_execution"}],
    messages=[{"role": "user", "content": [
        {"type": "text", "text": "Tính tương quan nhiệt độ và độ ẩm, rồi vẽ biểu đồ."},
        {"type": "container_upload", "file_id": tep.id},
    ]}],
)
# stop_reason là "pause_turn" thì gửi lại hội thoại để Claude làm tiếp
```

Chủ đề: Nơi chạy tool
</details>

### Câu 6

Skill trên API tạo báo giá du lịch. Script bên trong gọi dịch vụ tỷ giá, chạy tốt trong Claude Code nhưng lỗi mạng khi chạy qua API. Sửa thế nào?

- **A.** Khai thêm thư viện HTTP trong Skill để container cài khi chạy.
- **B.** Ghi sẵn tỷ giá hôm nay vào file tham khảo của Skill.
- **C.** Tải lại Skill lên claude.ai để nó tự đồng bộ sang API.
- **D.** App lấy tỷ giá bằng client tool, Skill lo phần lập báo giá.

<details><summary>Đáp án</summary>

**D.** Container trên API không có mạng. Trong Claude Code thì script chạy trên máy bạn nên gọi được.

Bẫy: Tải Skill lên claude.ai không đưa nó sang API, và container cũng không cài thêm thư viện lúc chạy.

**Ví dụ:**

```python
response = client.messages.create(
    model=MODEL, max_tokens=8000, messages=messages,
    container={"skills": [{"type": "custom", "skill_id": SKILL_ID, "version": "latest"}]},
    tools=[
        {"type": "code_execution_20250825", "name": "code_execution"},     # chạy Skill
        {"name": "lay_ty_gia",                                             # app chạy, có mạng
         "description": "Tỷ giá mới nhất của một loại tiền so với VND.",
         "input_schema": {"type": "object", "properties": {"tien": {"type": "string"}},
                          "required": ["tien"]}},
    ],
)
```

Chủ đề: Chọn cơ chế
</details>

### Câu 7

Kế toán hỏi: "Trong 80 chi nhánh, chi nhánh nào vượt ngân sách?" Claude gọi `lay_chi_phi` 80 lần, mỗi kết quả vài nghìn dòng, và hết context giữa chừng. Cách nào hợp nhất?

- **A.** Đặt `disable_parallel_tool_use` để các kết quả vào context từng cái một.
- **B.** Chia thành 80 hội thoại riêng rồi dán 80 câu trả lời vào một hội thoại mới.
- **C.** Cho phép gọi `lay_chi_phi` từ code execution, để code cộng dồn và lọc.
- **D.** Bật `strict: true` cho `lay_chi_phi` để kết quả trả về ngắn và đều hơn.

<details><summary>Đáp án</summary>

**C.** Claude viết một vòng lặp gọi tool. Kết quả thô ở lại trong container, chỉ danh sách vượt ngân sách vào context.

Bẫy: Gọi lần lượt thì vẫn đủ 80 kết quả vào context, chỉ chậm hơn.

**Ví dụ:**

```python
tools = [
    {"type": "code_execution_20260120", "name": "code_execution"},
    {
        "name": "lay_chi_phi",
        "description": "Chi phí một chi nhánh trong quý. "
                       "Trả JSON: danh sách {ngay, khoan, so_tien}, và ngan_sach.",
        "input_schema": {"type": "object", "properties": {"ma_cn": {"type": "string"}},
                         "required": ["ma_cn"]},
        "allowed_callers": ["code_execution_20260120"],
    },
]
# Claude tự viết, chạy trong container:
#   for ma in ds: kq = json.loads(await lay_chi_phi({"ma_cn": ma})); ...
#   print(vuot_ngan_sach)        ← chỉ dòng này vào context
```

Chủ đề: Nhiều tool
</details>

### Câu 8

Agent của công ty in ấn nối với hệ thống đơn hàng và hệ thống nhân sự. Cả hai đều có tool tên `tim_kiem`. Claude hay tìm khách hàng trong hồ sơ nhân viên. Thay đổi nào hợp nhất?

- **A.** Gộp hai hệ thống vào một tool `tim_kiem` trả luôn kết quả của cả hai bên.
- **B.** Đổi tên thành `donhang_tim_kiem` và `nhansu_tim_kiem`, mô tả ghi rõ phạm vi từng cái.
- **C.** Chuyển sang model lớn hơn để nó phân biệt được hai tool từ ngữ cảnh của câu hỏi.
- **D.** Đặt `tool_choice` là `any` để Claude luôn phải tìm kiếm trước khi trả lời khách.

<details><summary>Đáp án</summary>

**B.** Tiền tố theo dịch vụ làm ranh giới lộ ra ngay ở cái tên.

Bẫy: Trả cả hai bên thì hồ sơ nhân viên vẫn lọt vào câu trả lời cho khách.

**Ví dụ:**

```text
SAI:   tim_kiem                 "Tìm kiếm"
       tim_kiem                 "Tìm kiếm trong hệ thống"

ĐÚNG:  donhang_tim_kiem         "Tìm ĐƠN HÀNG và KHÁCH HÀNG theo tên, số điện thoại..."
       nhansu_tim_kiem          "Tìm NHÂN VIÊN của công ty. Không có thông tin khách hàng."
```

Chủ đề: Mô tả và ranh giới tool
</details>

### Câu 9

Response có một block `tool_use` cho `tao_hoa_don`, và `stop_reason` là `max_tokens`. Tham số chỉ có 3 trong 12 dòng hàng. App nên làm gì?

- **A.** Trả `tool_result` ghi "thành công" để vòng lặp đi tiếp.
- **B.** Chạy tool với 3 dòng hàng, rồi hỏi Claude 9 dòng còn lại sau.
- **C.** Không chạy tool, gửi lại request với `max_tokens` cao hơn.
- **D.** Tự điền các dòng thiếu từ hoá đơn gần nhất của khách.

<details><summary>Đáp án</summary>

**C.** Lệnh gọi bị cắt ngang nên tham số không đầy đủ. Gốc lỗi là trần token, nên đây là ca hiếm mà tăng trần là đúng.

Bẫy: Chạy với 3 dòng là tạo ra một hoá đơn thật bị thiếu hàng.

**Ví dụ:**

```python
def goi(max_tokens: int):
    return client.messages.create(
        model=MODEL, max_tokens=max_tokens, tools=tools, messages=messages,
    )

response = goi(2000)
if response.stop_reason == "max_tokens":        # tham số có thể bị cắt: đừng chạy tool
    response = goi(8000)

if response.stop_reason == "tool_use":
    chay_tool(response)
else:
    bao_nguoi_phu_trach(response.stop_reason)
```

Chủ đề: Kết quả và lỗi
</details>

### Câu 10

Agent cần đọc số tồn từ database chỉ mở trong mạng công ty. Một bạn đề nghị bật `code_execution` để Claude tự viết script truy vấn. Vì sao không được?

- **A.** Sandbox tới được database, nhưng mỗi truy vấn phải có người bấm duyệt.
- **B.** Sandbox không gọi được ra mạng, nên không tới được database.
- **C.** Sandbox chỉ mở mạng khi request có `authorization_token` của database.
- **D.** Sandbox chỉ chạy được JavaScript, còn driver database cần Python.

<details><summary>Đáp án</summary>

**B.** Phải khai một client tool: code của bạn đứng trong mạng công ty, chạy truy vấn, rồi trả kết quả.

Bẫy: Không có tham số nào mở internet cho container này.

**Ví dụ:**

```text
code_execution:   Claude ──► container của Anthropic ──✗── database nội bộ
                                 (không có mạng)

client tool:      Claude ──► tool_use ──► code của bạn ──► database nội bộ
                                          (đứng trong mạng công ty)
```

Chủ đề: Nơi chạy tool
</details>

### Câu 11

Agent SDK nối MCP server tên `khohang` có hai tool `xem_ton` và `sua_ton`. Agent chạy ban đêm, không có người bấm duyệt, và chỉ được xem. Phiên đã đặt `permission_mode="dontAsk"`, tức là tool chưa duyệt sẵn thì bị từ chối. `allowed_tools` nên ghi gì?

- **A.** `mcp__khohang__xem_ton`
- **B.** `khohang.xem_ton`
- **C.** `xem_ton`
- **D.** `mcp__khohang__*`

<details><summary>Đáp án</summary>

**A.** Tên đầy đủ có dạng `mcp__<server>__<tool>`. Chỉ duyệt sẵn đúng tool cần. Riêng `allowed_tools` thì chỉ **duyệt sẵn**, không cấm phần còn lại: `dontAsk` mới từ chối chúng.

Bẫy: Dấu `*` duyệt sẵn luôn cả `sua_ton`.

**Ví dụ:**

```python
options = ClaudeAgentOptions(
    mcp_servers={"khohang": {"type": "http", "url": "https://mcp.example.com/kho"}},
    allowed_tools=["mcp__khohang__xem_ton"],            # chạy ngay, không hỏi
    disallowed_tools=["mcp__khohang__sua_ton"],         # chặn hẳn
    permission_mode="dontAsk",                          # thứ chưa duyệt thì từ chối
)
```

Chủ đề: MCP trong Claude Code
</details>

### Câu 12

Backend dùng MCP connector với server ở `https://mcp.kho.noibo`, tên miền chỉ có trong mạng công ty. Request báo không kết nối được. Đội định thêm `authorization_token`. Nhận xét nào đúng?

- **A.** Không cần: chỉ việc đổi `https` thành `http` là được.
- **B.** Không giúp gì: Anthropic không tới được địa chỉ đó.
- **C.** Đúng hướng, nhưng phải kèm `strict: true` cho mọi tool.
- **D.** Đúng hướng: token cho phép Anthropic đi vào mạng công ty.

<details><summary>Đáp án</summary>

**B.** Đây là chuyện **đường đi**, không phải quyền. Cần tự làm MCP client trong backend, hoặc dùng MCP tunnel.

Bẫy: Connector chỉ nhận URL bắt đầu bằng `https://`.

**Ví dụ:**

```text
Connector:         Anthropic ──✗──► mcp.kho.noibo        không có đường vào

App làm client:    backend của bạn ──► mcp.kho.noibo     cùng mạng nội bộ
                   backend của bạn ──► Messages API      gửi tool dưới dạng client tool

MCP tunnel:        mạng của bạn ──► (kết nối ĐI RA) ──► Anthropic
```

Chủ đề: Connector và mạng nội bộ
</details>

### Câu 13

Tool đặt hoa bật `strict: true`, có `so_bo` kiểu `integer`. Đôi khi Claude gửi `0` hoặc `5000`, trong khi tiệm chỉ nhận từ 1 tới 50 bó. Chặn ở đâu?

- **A.** Trong schema: thêm `minimum: 1` và `maximum: 50` cạnh `strict: true`.
- **B.** Trong system prompt: viết hoa câu "KHÔNG BAO GIỜ đặt quá 50 bó".
- **C.** Trong hàm xử lý: ngoài 1–50 thì trả `is_error` kèm khoảng cho phép.
- **D.** Sau khi đặt xong: quét đơn mỗi tối và huỷ những đơn có số lượng lạ.

<details><summary>Đáp án</summary>

**C.** Khoảng giá trị là việc của code. Trả lỗi kèm khoảng cho phép thì Claude tự sửa được ở lượt sau.

Bẫy: `strict` không hỗ trợ `minimum` và `maximum`: request bị trả 400.

**Ví dụ:**

```python
def dat_hoa(tham_so: dict[str, Any]) -> dict[str, Any]:
    so_bo = tham_so["so_bo"]
    if not 1 <= so_bo <= 50:
        return {
            "is_error": True,
            "content": f"so_bo = {so_bo} không hợp lệ. Tiệm nhận từ 1 tới 50 bó. "
                       "Hãy hỏi lại khách số lượng.",
        }
    return {"content": f"Đã đặt {so_bo} bó, mã đơn {tao_don(so_bo)}"}
```

Chủ đề: Tham số và schema
</details>

### Câu 14

Sáu app của công ty bảo hiểm (chat, IDE, nội bộ…) đều cần tra hợp đồng **và** đều phải theo cùng một cách soạn thư từ chối bồi thường. Kết hợp nào hợp nhất?

- **A.** Chỉ dùng Skill, trong đó có script gọi thẳng API hợp đồng từ container.
- **B.** Custom tool trong từng app, chép cách soạn thư vào mô tả của tool.
- **C.** Một system prompt chung chứa cách soạn thư và danh sách hợp đồng xuất mỗi đêm.
- **D.** MCP server cho tra hợp đồng, Skill cho cách soạn thư.

<details><summary>Đáp án</summary>

**D.** Kết nối và cách làm là hai nhu cầu khác nhau, mỗi thứ có cơ chế riêng.

Bẫy: Danh sách xuất mỗi đêm luôn cũ hơn thực tế, và làm mọi request phình to.

**Ví dụ:**

```text
MCP server "hop-dong"       tra_hop_dong, tra_dieu_khoan      ← đội dữ liệu bảo trì
Skill "thu-tu-choi"         giọng văn, 6 mục bắt buộc, mẫu    ← đội pháp chế bảo trì

Claude:  Skill nói CẦN nêu điều khoản nào  →  gọi MCP để LẤY điều khoản  →  soạn thư
```

Chủ đề: Chọn cơ chế
</details>

### Câu 15

Agent chạy trong pipeline của xưởng phần mềm, cần sửa file trong repo nằm trên máy build. Đội đang tự viết tool `ap_dung_ban_va` và Claude hay sinh bản vá sai định dạng. Thử gì trước?

- **A.** Dùng `web_fetch` để Claude tải từng file về rồi trả lại bản đã sửa.
- **B.** Giữ tool cũ và thêm mười ví dụ bản vá dài vào system prompt.
- **C.** Dùng `code_execution`, để Anthropic mở repo trên máy build và sửa hộ.
- **D.** Dùng tool `text_editor` của Anthropic, code của đội thực thi trên repo.

<details><summary>Đáp án</summary>

**D.** Claude đã được huấn luyện với đúng schema này. Việc sửa vẫn chạy trên máy của bạn, nên nó thấy repo.

Bẫy: `code_execution` chạy trong container của Anthropic, không thấy ổ đĩa máy build.

**Ví dụ:**

```python
tools = [{"type": "text_editor_20250728", "name": "str_replace_based_edit_tool"}]

# Lệnh "str_replace". Trả (nội dung, is_error) để đưa vào tool_result
def thay_chu(tham_so: dict[str, str], goc: Path) -> tuple[str, bool]:
    p = (goc / tham_so["path"].lstrip("/")).resolve()
    if not p.is_relative_to(goc.resolve()):                    # không cho thoát khỏi repo
        return "Lỗi: đường dẫn nằm ngoài repo.", True
    noi_dung = p.read_text(encoding="utf-8")
    so_lan = noi_dung.count(tham_so["old_str"])
    if so_lan != 1:
        return f"Lỗi: tìm thấy {so_lan} chỗ khớp, cần đúng 1. Hãy gửi đoạn dài hơn.", True
    p.write_text(noi_dung.replace(tham_so["old_str"], tham_so["new_str"]), encoding="utf-8")
    return "Đã sửa.", False
```

Chủ đề: Nơi chạy tool
</details>

### Câu 16

Xưởng gỗ có quy trình kiểm tra bản vẽ 15 bước, tuần dùng một hai lần. Không cần dữ liệu ngoài. Đội đang để cả 15 bước trong `CLAUDE.md`. Chuyển đi đâu?

- **A.** Một hook `PreToolUse` in ra 15 bước.
- **B.** Một MCP server có tool `lay_quy_trinh`.
- **C.** Một Skill, mô tả ghi rõ khi nào dùng.
- **D.** Một output style tên "Kiểm tra bản vẽ".

<details><summary>Đáp án</summary>

**C.** Quy trình thỉnh thoảng mới dùng thì để trong Skill. Thân bài chỉ được nạp khi cần.

Bẫy: Output style áp dụng cho **mọi** câu trả lời, kể cả lúc không kiểm tra bản vẽ.

**Ví dụ:**

```markdown
---
name: kiem-tra-ban-ve
description: Kiểm tra bản vẽ gỗ trước khi cắt. Dùng khi có bản vẽ mới hoặc khi được
  hỏi "bản vẽ này cắt được chưa".
---
1. Đối chiếu kích thước tổng với đơn đặt hàng
2. Kiểm tra chiều vân gỗ ở từng tấm
...
15. Ghi kết quả vào phiếu kiểm tra
```

Chủ đề: Chọn cơ chế
</details>

### Câu 17

MCP server nhận token từ client rồi dùng chính token đó gọi API kế toán phía sau. Server không kiểm tra token được cấp cho ai. Hai thay đổi nào đúng? **(Chọn hai)**

- **A.** Kéo dài hạn của token để ít phải kiểm tra hơn.
- **B.** Ghi token vào log để biết ai đã gọi API kế toán.
- **C.** Mã hoá token trước khi chuyển tiếp để API kế toán giải mã.
- **D.** Xin một token riêng khi gọi API kế toán.
- **E.** Chỉ nhận token được cấp cho chính MCP server này.

<details><summary>Đáp án</summary>

**D và E.** Chuyển tiếp token (*token passthrough*) bị cấm. Mỗi dịch vụ cần token cấp cho đúng nó.

Bẫy: Mã hoá không đổi việc token được cấp cho nơi khác.

**Ví dụ:**

```python
SERVER_NAY = "https://mcp.example.com/ke-toan"

def xu_ly(token_cua_client: str, ky: str) -> Any:
    thong_tin = xac_minh_chu_ky(token_cua_client)       # sai chữ ký, hết hạn: trả 401
    aud = thong_tin["aud"]                              # có thể là một chuỗi hoặc một list
    if SERVER_NAY not in ([aud] if isinstance(aud, str) else aud):
        raise PermissionError("Token cấp cho dịch vụ khác")        # tầng HTTP đổi thành 401

    # SAI:  goi_api_ke_toan(ky, token=token_cua_client)
    token_rieng = xin_token(cho="api-ke-toan", thay_mat=thong_tin["sub"])
    return goi_api_ke_toan(ky, token=token_rieng)
```

Chủ đề: Transport và bảo mật
</details>

## Phần 2: câu 18 đến 34

### Câu 18

Tool MCP xuất nhật ký thiết bị trả rất dài, và Claude Code lưu kết quả ra file thay vì đưa vào hội thoại. Câu hỏi thường chỉ cần lỗi trong ngày. Sửa thế nào tốt nhất?

- **A.** Thêm tham số lọc theo ngày và mức lỗi cho tool, có phân trang.
- **B.** Dặn Claude chỉ đọc phần lỗi sau khi nhận đủ nhật ký.
- **C.** Chuyển sang model có cửa sổ lớn hơn để đọc hết nhật ký.
- **D.** Tăng `MAX_MCP_OUTPUT_TOKENS` lên mức đủ chứa cả nhật ký.

<details><summary>Đáp án</summary>

**A.** Lọc ở tool thì phần không cần không bao giờ rời server.

Bẫy: Nâng trần chưa chắc đã hết: kết quả quá dài vẫn bị lưu ra file. Mà ở đây cũng chỉ cần lỗi trong ngày.

**Ví dụ:**

```python
def xuat_nhat_ky(ma_tb: str, ngay: str, muc: str = "loi", trang: int = 1) -> str:
    dong = db.nhat_ky(ma_tb, ngay=ngay, muc=muc)        # lọc ngay ở database
    dau = (trang - 1) * 50
    return json.dumps({
        "tong_so_dong": len(dong),
        "dong": dong[dau:dau + 50],
        "trang_sau": trang + 1 if dau + 50 < len(dong) else None,
    }, ensure_ascii=False)
```

Chủ đề: MCP trong Claude Code
</details>

### Câu 19

Cửa hàng nội thất dùng MCP connector. Tool `chot_don` nằm trong server. Yêu cầu: khách phải bấm "Xác nhận" thì đơn mới được tạo. Backend của app cũng gọi được API tạo đơn. Làm thế nào?

- **A.** Dặn Claude luôn hỏi khách trước khi gọi `chot_don`.
- **B.** Tắt `chot_don` trong connector và khai nó thành client tool của app.
- **C.** Thêm trường `da_xac_nhan` bắt buộc vào schema của `chot_don`.
- **D.** Khi thấy block `mcp_tool_use` của `chot_don` thì hiện nút Xác nhận.

<details><summary>Đáp án</summary>

**B.** Client tool dừng lại ở app. App hiện nút, khách bấm thì code mới gọi hệ thống đơn hàng.

Bẫy: Thấy `mcp_tool_use` thì server đã chạy rồi. Còn `da_xac_nhan` là do **model** điền.

**Ví dụ:**

```python
tools = [
    {"type": "mcp_toolset", "mcp_server_name": "noi-that",
     "configs": {"chot_don": {"enabled": False}}},          # server không tự chốt được nữa
    {"name": "yeu_cau_chot_don",
     "description": "Đưa đơn cho khách xác nhận. Đơn CHƯA được tạo cho tới khi khách bấm nút.",
     "input_schema": {"type": "object", "properties": {"ma_gio": {"type": "string"}},
                      "required": ["ma_gio"]}},
]

def khi_co_tool_use(block: Any, khach: Any) -> str:
    if hien_nut_xac_nhan(khach, block.input["ma_gio"]):     # chờ khách bấm
        return tao_don(khach, block.input["ma_gio"])
    return "Khách chưa đồng ý, đơn chưa được tạo."
```

Chủ đề: Connector và mạng nội bộ
</details>

### Câu 20

Trong Claude Code, trưởng nhóm muốn: trước khi Claude dừng, phải **xét** xem câu trả lời đã bao quát mọi yêu cầu trong đề bài chưa. Việc này không viết thành lệnh shell được. Dùng gì?

- **A.** Skill `kiem-tra` có mô tả "dùng trước khi kết thúc".
- **B.** Hook `Stop` có `type: "prompt"`.
- **C.** Hook `PostToolUse` ghi lại mọi lệnh đã chạy.
- **D.** Output style dặn Claude tự kiểm tra trước khi dừng.

<details><summary>Đáp án</summary>

**B.** Hook chạy mỗi khi Claude định dừng, và một model khác đưa ra phán đoán. Chưa đủ thì Claude nhận lý do và làm tiếp.

Bẫy: Output style và Skill đều trông vào việc Claude nhớ làm theo.

**Ví dụ:**

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "prompt",
            "prompt": "Câu trả lời đã bao quát MỌI yêu cầu chưa? Thiếu thì trả ok: false và nêu rõ."
          }
        ]
      }
    ]
  }
}
```

Chủ đề: Chọn cơ chế
</details>

### Câu 21

Mười lập trình viên cùng một repo đều cần MCP server xem log triển khai. Mỗi người có token riêng. Cài thế nào?

- **A.** Phạm vi `project`, `.mcp.json` tham chiếu token qua `${LOG_TOKEN}`.
- **B.** Phạm vi `local`, rồi nhắc từng người tự gõ lại lệnh cài đặt.
- **C.** Phạm vi `user`, để server có mặt trong mọi repo của từng người.
- **D.** Phạm vi `project`, `.mcp.json` ghi sẵn một token chung cho cả đội.

<details><summary>Đáp án</summary>

**A.** `.mcp.json` đi theo git nên ai cũng có server. Token thì mỗi người đặt trong biến môi trường của mình.

Bẫy: Token chung trong git là lộ bí mật, và không biết ai đã làm gì.

**Ví dụ:**

```json
{
  "mcpServers": {
    "log-trien-khai": {
      "type": "http",
      "url": "https://mcp.example.com/logs",
      "headers": {"Authorization": "Bearer ${LOG_TOKEN}"}
    }
  }
}
```

Chủ đề: MCP trong Claude Code
</details>

### Câu 22

Trợ lý nối bốn hệ thống, tổng cộng 180 tool. Mỗi request tốn 60.000 token định nghĩa, và Claude hay chọn nhầm. Mỗi câu hỏi thường chỉ cần 2–3 tool. Làm gì?

- **A.** Dùng tool search, đặt `defer_loading` cho phần lớn tool.
- **B.** Chuyển sang model có cửa sổ context lớn hơn.
- **C.** Tăng effort lên `max` để Claude so sánh kỹ từng tool.
- **D.** Cache cả 180 định nghĩa để Claude chọn đúng hơn.

<details><summary>Đáp án</summary>

**A.** Claude chỉ nạp vài tool khớp với câu hỏi, nên vừa bớt token vừa dễ chọn.

Bẫy: Cache làm phần định nghĩa rẻ hơn nhưng model vẫn phải chọn giữa 180 tool.

**Ví dụ:**

```python
HAY_DUNG = {"jira_tim_ve", "wiki_tim_trang", "lich_xem_tuan"}

tools = [{"type": "tool_search_tool_bm25_20251119", "name": "tool_search_tool_bm25"}]
for t in tat_ca_tool:                                   # 180 định nghĩa
    tools.append(t if t["name"] in HAY_DUNG else {**t, "defer_loading": True})

SYSTEM = "Bạn tìm được tool cho: jira_ (vé), wiki_ (tài liệu), lich_ (lịch), kho_ (tồn kho)."
```

Chủ đề: Nhiều tool
</details>

### Câu 23

Claude Code gọi bốn tool tra cứu của một MCP server trong cùng một lượt nhưng chạy lần lượt, rất chậm. Bốn tool này không ghi gì. Sửa gì ở server?

- **A.** Gắn `defer_loading` để tool được nạp nhanh hơn.
- **B.** Bật `strict: true` để Claude khỏi phải kiểm tra tham số.
- **C.** Khai `idempotentHint: true` để chúng được chạy cùng lúc.
- **D.** Khai `readOnlyHint: true` cho bốn tool đó.

<details><summary>Đáp án</summary>

**D.** Không khai gì thì tool bị coi là có thể thay đổi dữ liệu. Khai chỉ đọc thì Claude Code chạy song song được.

Bẫy: `idempotentHint` nói về việc **gọi lại** có an toàn không, không phải chạy song song.

**Ví dụ:**

```python
from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

server = MCPServer("tra-cuu")

@server.tool(annotations=ToolAnnotations(read_only_hint=True))
def tra_gia(ma_hang: str) -> str:
    """Tra giá niêm yết của một mã hàng. Chỉ đọc."""
    return gia_niem_yet(ma_hang)
```

Chủ đề: MCP trong Claude Code
</details>

### Câu 24

Tool trả lịch trực dạng `{"nv": "a81f-7c02", "ca": "9e11"}`. Claude viết báo cáo hay ghép nhầm người với ca. Sửa thế nào?

- **A.** Dán bảng 400 mã nhân viên vào system prompt để Claude tự đối chiếu.
- **B.** Rút mã còn 4 ký tự đầu để Claude dễ chép lại hơn.
- **C.** Tool tra sẵn ra tên người và tên ca, vẫn giữ mã khi bước sau cần.
- **D.** Yêu cầu Claude đọc lại báo cáo và tự kiểm tra từng mã.

<details><summary>Đáp án</summary>

**C.** Claude làm việc với tên dễ hiểu chắc hơn nhiều so với chuỗi ký tự vô nghĩa.

Bẫy: Cắt ngắn mã có thể làm hai người trùng mã nhau.

**Ví dụ:**

```python
def xem_lich_truc(ngay: str) -> str:
    ket_qua = [
        {"nhan_vien": ten_nv[dong["nv"]], "ma_nv": dong["nv"], "ca": ten_ca[dong["ca"]]}
        for dong in db.lich_truc(ngay)
    ]
    return json.dumps(ket_qua, ensure_ascii=False)

# [{"nhan_vien": "Lê Hoa", "ma_nv": "a81f-7c02", "ca": "Đêm 22h–6h"}]
```

Chủ đề: Kết quả và lỗi
</details>

### Câu 25

Trợ lý thư viện có `tim_sach` (mô tả: "Tìm sách") và `tim_ban_sao` (mô tả: "Tìm bản sao sách"). Bạn đọc hỏi "Cuốn này còn trên kệ không?" thì Claude hay gọi `tim_sach`, tool chỉ trả thông tin xuất bản. Sửa gì trước?

- **A.** Viết lại hai mô tả: tool trả về gì, dùng khi nào, và khi nào phải dùng tool kia.
- **B.** Cho code gọi cả hai tool ở mọi câu hỏi rồi đưa hai kết quả cho Claude tự chọn.
- **C.** Bật `strict: true` cho cả hai tool để Claude gọi đúng tool ứng với câu hỏi của bạn đọc.
- **D.** Thêm `input_examples` cho `tim_ban_sao` để Claude thấy một mã sách hợp lệ trông thế nào.

<details><summary>Đáp án</summary>

**A.** Claude chọn tool dựa vào tên, mô tả và schema. Hai mô tả gần như giống nhau thì nó phải đoán.

Bẫy: `strict` và `input_examples` chỉ giúp điền **tham số** cho đúng, sau khi tool đã được chọn.

**Ví dụ:**

```python
tools = [
    {"name": "tim_sach",
     "description": "Tra thông tin xuất bản: tác giả, năm, tóm tắt. Dùng khi bạn đọc hỏi VỀ "
                    "nội dung sách. KHÔNG biết sách còn trên kệ hay không: dùng tim_ban_sao.",
     "input_schema": {"type": "object", "properties": {"ten": {"type": "string"}},
                      "required": ["ten"]}},
    {"name": "tim_ban_sao",
     "description": "Tra các bản sao của MỘT cuốn: ở kệ nào, đang có ai mượn, ngày trả. "
                    "Dùng khi bạn đọc hỏi còn sách không, lấy ở đâu.",
     "input_schema": {"type": "object", "properties": {"ma_sach": {"type": "string"}},
                      "required": ["ma_sach"]}},
]
```

Chủ đề: Mô tả và ranh giới tool
</details>

### Câu 26

MCP server đặt sân bóng cần người dùng nhập **số thẻ thanh toán** giữa lúc tool đang chạy. Làm thế nào đúng đặc tả?

- **A.** Thêm tham số `so_the` vào `inputSchema` của tool đặt sân.
- **B.** Elicitation kiểu URL, đưa người dùng tới trang thanh toán.
- **C.** Trả lỗi `isError` nhờ Claude hỏi số thẻ trong khung chat.
- **D.** Elicitation kiểu form, với trường số thẻ là `string` có `maxLength`.

<details><summary>Đáp án</summary>

**B.** Bí mật không được đi qua client hay vào hội thoại. Kiểu URL đưa người dùng ra một trang riêng.

Bẫy: Đặc tả cấm dùng form cho mật khẩu, khoá và thông tin thanh toán.

**Ví dụ:**

```json
{
  "method": "elicitation/create",
  "params": {
    "mode": "url",
    "message": "Mở trang thanh toán để giữ sân 5, 19h thứ Sáu.",
    "url": "https://thanhtoan.example.com/phien/8c1f"
  }
}
```

Chủ đề: Tool, resource, prompt, elicitation
</details>

### Câu 27

Đội cho agent hỗ trợ dùng MCP server của một hãng vận chuyển qua connector. Chỉ được tra cứu. Tháng trước hãng thêm tool `huy_van_don` và agent đã gọi nó. Cấu hình nào ngăn được cả những tool hãng sẽ thêm sau này?

- **A.** Bật hết, rồi tắt riêng `huy_van_don` trong `configs`.
- **B.** `default_config` tắt hết, rồi bật riêng các tool tra cứu.
- **C.** Đặt `defer_loading` cho mọi tool có chữ "huỷ".
- **D.** Ghi trong system prompt danh sách tool bị cấm dùng.

<details><summary>Đáp án</summary>

**B.** Danh sách cho phép thì tool mới tự động bị tắt.

Bẫy: Tắt riêng `huy_van_don` chỉ xử lý được tool đã biết. Lần sau hãng thêm tool khác thì lại lọt.

**Ví dụ:**

```python
{
    "type": "mcp_toolset",
    "mcp_server_name": "van-chuyen",
    "default_config": {"enabled": False},           # tool mới của hãng: tự động tắt
    "configs": {
        "tra_van_don": {"enabled": True},
        "tra_buu_cuc": {"enabled": True},
    },
}
```

Chủ đề: Connector và mạng nội bộ
</details>

### Câu 28

MCP server của bảo tàng cần cung cấp: nội dung quy chế tham quan theo từng năm, để app đính kèm làm tham khảo. Không có hành động nào. Nên khai là gì?

- **A.** Elicitation hỏi người dùng muốn năm nào.
- **B.** Prompt `/quy-che` chứa toàn văn các năm.
- **C.** Tool `lay_quy_che` có tham số `nam`.
- **D.** Resource template, ví dụ `quyche://{nam}`.

<details><summary>Đáp án</summary>

**D.** Dữ liệu chỉ để đọc, do app đính kèm, có nhiều bản cùng kiểu: đúng là resource template.

Bẫy: Khai thành tool thì model quyết định khi nào đọc, trong khi đề nói app là bên đính kèm.

**Ví dụ:**

```python
from mcp.server.mcpserver import MCPServer

server = MCPServer("bao-tang")

@server.resource("quyche://{nam}", mime_type="text/markdown")
def quy_che(nam: str) -> str:
    """Quy chế tham quan của một năm."""
    if not re.fullmatch(r"20\d\d", nam):
        raise ValueError("Năm phải có dạng 20xx")
    return Path(f"quy_che/{nam}.md").read_text(encoding="utf-8")
```

Chủ đề: Tool, resource, prompt, elicitation
</details>

### Câu 29

Việc nào **không** hợp với programmatic tool calling?

- **A.** Tra 40 mã hàng cùng lúc rồi trả về những mã sắp hết hạn.
- **B.** Lấy 30 bảng số liệu lớn và chỉ giữ lại tổng của từng bảng.
- **C.** Kiểm tra trạng thái của 60 máy bơm rồi lấy những máy đang hỏng.
- **D.** Mỗi bước phải đọc kỹ kết quả trước rồi mới nghĩ ra bước sau.

<details><summary>Đáp án</summary>

**D.** Nếu bước nào cũng cần model suy nghĩ thì đoạn code không bỏ được lượt gọi model nào, chỉ thêm phần khởi động container.

Bẫy: Ba việc còn lại đều là lặp nhiều mục rồi lọc, đúng thế mạnh của cách này.

**Ví dụ:**

```text
Hợp:         for may in 60 máy: lấy trạng thái → lọc máy hỏng → in danh sách
             (code quyết định được, không cần model ở giữa)

Không hợp:   đọc log lỗi → NGHĨ xem nên xem file nào → đọc file → NGHĨ tiếp...
             (bước nào cũng quay lại model, nên gọi tool thường là đủ)
```

Chủ đề: Nhiều tool
</details>

### Câu 30

Tool tìm tài liệu trả cả trang dài. Có câu hỏi chỉ cần tiêu đề, có câu cần thêm mã để gọi tool tiếp theo. Đội không muốn làm hai tool gần giống nhau. Nên làm gì?

- **A.** Luôn trả bản đầy đủ, vì thiếu dữ liệu thì tệ hơn thừa dữ liệu.
- **B.** Chọn ngẫu nhiên một trong hai kiểu rồi đo xem kiểu nào ít lỗi.
- **C.** Thêm tham số `response_format` với hai giá trị `concise` và `detailed`.
- **D.** Trả bản ngắn trong giờ cao điểm và bản đầy đủ khi hệ thống rảnh.

<details><summary>Đáp án</summary>

**C.** Claude biết bước tiếp theo cần gì, nên để nó chọn mức chi tiết cho từng lần gọi.

Bẫy: Luôn trả đầy đủ thì mọi câu hỏi đơn giản đều phải trả tiền cho phần không dùng.

**Ví dụ:**

```python
properties["response_format"] = {
    "type": "string",
    "enum": ["concise", "detailed"],
    "description": "'concise': chỉ tiêu đề và tóm tắt một dòng. "
                   "'detailed': thêm mã tài liệu và mã thư mục. "
                   "Chọn 'detailed' khi cần mã để gọi tool khác.",
}
```

Chủ đề: Kết quả và lỗi
</details>

### Câu 31

Tool ghi nhận cân nặng tôm khai `khoi_luong` là chuỗi. Claude gửi lúc "12kg", lúc "12.000 g", lúc "mười hai ký". Đội đã bật `strict: true` mà vẫn vậy. Sửa thế nào?

- **A.** Đổi `khoi_luong` sang kiểu số và ghi đơn vị trong mô tả tham số.
- **B.** Giữ kiểu chuỗi và viết hàm đọc mọi cách ghi mà đội từng gặp trong log.
- **C.** Bỏ `strict` đi, vì chế độ này làm Claude viết chuỗi tuỳ ý hơn.
- **D.** Dặn trong system prompt rằng khối lượng phải viết thống nhất theo một kiểu.

<details><summary>Đáp án</summary>

**A.** Ba giá trị đó **đều là chuỗi hợp lệ**, nên `strict` cho qua. Đổi kiểu thì những cách viết đó không còn hợp lệ.

Bẫy: Hàm đọc chỉ xử lý được những kiểu đã gặp. Lần sau gặp "1 tạ 2" là hỏng.

**Ví dụ:**

```python
# SAI: "12kg", "12.000 g", "mười hai ký" đều là chuỗi hợp lệ
properties = {"khoi_luong": {"type": "string"}}

# ĐÚNG: chỉ còn một cách viết
properties = {
    "khoi_luong_kg": {"type": "number", "description": "Khối lượng, đơn vị KILÔGAM. Ví dụ 12.5"},
}
```

Chủ đề: Tham số và schema
</details>

### Câu 32

Đội muốn giảm token nên định rút mô tả của mười tool xuống mỗi tool một câu. Tool được gọi rất thường xuyên, và nội dung định nghĩa hiếm khi đổi. Cách nào giảm tiền mà không làm Claude chọn nhầm nhiều hơn?

- **A.** Rút ngắn mô tả, rồi bù lại bằng cách tăng effort cho mọi request.
- **B.** Chuyển mô tả đầy đủ sang trang wiki nội bộ và ghi đường dẫn trong tool.
- **C.** Giữ mô tả đầy đủ và cache phần `tools`.
- **D.** Bỏ mô tả của tham số vì tên tham số đã nói lên ý nghĩa.

<details><summary>Đáp án</summary>

**C.** Mô tả là phần quan trọng nhất để dùng tool đúng. Cache làm phần lặp lại rẻ hơn mà không bớt chữ nào.

Bẫy: Claude chỉ thấy những gì nằm trong request. Đường dẫn tới wiki không mang nội dung trang đó theo.

**Ví dụ:**

```python
tools[-1]["cache_control"] = {"type": "ephemeral"}      # cache từ đầu tới hết phần tools

response = client.messages.create(
    model=MODEL, max_tokens=2000, tools=tools, messages=messages,
)
print(response.usage.cache_creation_input_tokens)       # lần đầu: lớn hơn 0
print(response.usage.cache_read_input_tokens)           # các lần sau: lớn hơn 0
```

Chủ đề: Mô tả và ranh giới tool
</details>

### Câu 33

MCP server mới viết xong, nối vào Claude Code thì tool lúc chạy lúc không. Đội chưa biết lỗi ở server hay ở cách Claude gọi. Bước đầu tiên nên làm gì?

- **A.** Đổi model trong Claude Code sang bản mạnh hơn rồi so sánh.
- **B.** Gọi thử từng tool bằng MCP Inspector, với cả input đúng và sai.
- **C.** Viết lại mô tả của mọi tool rồi thử lại trong Claude Code.
- **D.** Chuyển server từ stdio sang HTTP để kết nối ổn định hơn.

<details><summary>Đáp án</summary>

**B.** Inspector gọi thẳng server, không có Claude ở giữa, nên tách được lỗi server khỏi lỗi chọn tool.

Bẫy: Sửa mô tả khi chưa biết lỗi ở đâu là đoán.

**Ví dụ:**

```bash
npx @modelcontextprotocol/inspector python kho_server.py
# Trong trang Inspector: tab Tools → chọn tool → điền tham số → Execute Tool
# Thử ba kiểu: tham số đúng, tham số sai, và mã không tồn tại
```

Chủ đề: MCP trong Claude Code
</details>

### Câu 34

Chatbot đọc email khách gửi vào, rồi dùng tool `bash` để mở file đính kèm. Đội lo một email độc sẽ dụ Claude chạy lệnh khác. Thay đổi nào giảm rủi ro nhiều nhất?

- **A.** Giữ `bash` và dặn trong system prompt là không nghe theo chữ trong email.
- **B.** Đổi `bash` thành tool tự khai có một tham số `lenh` kiểu chuỗi.
- **C.** Giữ `bash` và chặn những lệnh có `rm`, `curl` hay `wget` ở đầu câu.
- **D.** Bỏ `bash`, thay bằng một tool chỉ đọc file đính kèm của email đang xử lý.

<details><summary>Đáp án</summary>

**D.** Tool hẹp thì có bị dụ cũng không làm được việc khác. Quyền không tồn tại thì không lạm dụng được.

Bẫy: Danh sách lệnh cấm luôn sót. Tool có tham số `lenh` vẫn là `bash` dưới tên khác.

**Ví dụ:**

```python
def doc_dinh_kem(ten_tep: str, email_id: str) -> str:
    # email_id do code giữ, Claude không chọn được email khác
    cac_tep = kho_email.dinh_kem(email_id)
    if ten_tep not in cac_tep:
        return f"Email này không có tệp '{ten_tep}'. Các tệp: {', '.join(cac_tep)}"
    return trich_chu(cac_tep[ten_tep])          # chỉ đọc, không chạy lệnh nào
```

Chủ đề: Nơi chạy tool
</details>

## Phần 3: câu 35 đến 50

### Câu 35

MCP server chạy local bằng stdio. Lập trình viên thêm `print("Đã nối database")`. Client báo lỗi đọc JSON. Sửa thế nào?

- **A.** Ghi log ra stderr thay vì stdout.
- **B.** Bọc dòng log thành một object JSON rồi in ra stdout.
- **C.** Tăng thời gian chờ khởi động của client lên 60 giây.
- **D.** Chuyển sang HTTP vì stdio không cho server ghi log.

<details><summary>Đáp án</summary>

**A.** Với stdio, stdout chỉ dành cho thông điệp giao thức.

Bẫy: Object JSON tuỳ ý vẫn không phải thông điệp JSON-RPC, nên vẫn làm hỏng luồng.

**Ví dụ:**

```python
import sys

print("Đã nối database")                        # SAI: chen vào luồng giao thức
print("Đã nối database", file=sys.stderr)       # ĐÚNG

import logging
logging.basicConfig(stream=sys.stderr, level=logging.INFO)     # hoặc dùng logging
logging.info("Đã nối database")
```

Chủ đề: Transport và bảo mật
</details>

### Câu 36

Phiên chat đêm dùng MCP connector với token OAuth hết hạn sau 60 phút. Sau giờ đầu, tool lịch hẹn bắt đầu lỗi xác thực. Sửa thế nào?

- **A.** Bỏ `authorization_token`, vì phiên đã đăng nhập một lần rồi.
- **B.** Gửi lại cả request khi lỗi, vì API sẽ tự xin token mới cho lần sau.
- **C.** Dặn Claude xin người dùng dán token mới vào khung chat.
- **D.** App làm mới token trước khi hết hạn và gửi token mới ở request sau.

<details><summary>Đáp án</summary>

**D.** Token do app quản lý từ đầu tới cuối. API chỉ dùng cái bạn gửi.

Bẫy: Gửi lại cả request có thể đặt lịch hẹn hai lần, nếu lần trước tool đã chạy.

**Ví dụ:**

```python
def token_con_han(phien: Any) -> str:
    if phien.het_han - time.time() < 300:                   # còn dưới 5 phút
        moi = doi_refresh_token(phien.refresh_token)        # gọi authorization server
        phien.luu(moi)
    return phien.access_token

mcp_servers = [{
    "type": "url", "name": "lich-hen", "url": "https://mcp.example.com/lich-hen",
    "authorization_token": token_con_han(phien),            # tính lại trước MỖI request
}]
```

Chủ đề: Connector và mạng nội bộ
</details>

### Câu 37

Tool `xem_bang_luong(ma_nv)` trên MCP server trả lương của bất kỳ mã nào. Client đã ẩn tool này với nhân viên thường. Vẫn có người xem được lương sếp. Chỗ nào phải sửa?

- **A.** Server so quyền của người đang đăng nhập với `ma_nv` ở mỗi lần gọi.
- **B.** Client ẩn thêm tên tool khỏi danh sách và đổi tên thành chuỗi khó đoán.
- **C.** Mô tả tool ghi rõ rằng chỉ phòng nhân sự mới được dùng tool này.
- **D.** Schema thêm trường `ly_do` bắt buộc để Claude phải nêu lý do khi xem.

<details><summary>Đáp án</summary>

**A.** Server là nơi giữ dữ liệu nên phải tự kiểm tra, dựa trên danh tính trong token.

Bẫy: Client khác vẫn nối vào server được, và không theo quy định ẩn tool của client này.

**Ví dụ:**

```python
# Đây là kết quả thô của MCP. Dùng @server.tool() của SDK Python thì raise ToolError(...).
def xem_bang_luong(ma_nv: str, nguoi_goi: Any) -> dict[str, Any]:
    # nguoi_goi lấy từ token đã xác minh, không lấy từ tham số của tool
    duoc_xem = nguoi_goi.ma_nv == ma_nv or "nhan-su" in nguoi_goi.vai_tro
    if not duoc_xem:
        return {"isError": True, "content": [
            {"type": "text", "text": "Bạn chỉ xem được bảng lương của chính mình."}]}
    return {"content": [{"type": "text", "text": bang_luong(ma_nv)}]}
```

Chủ đề: Transport và bảo mật
</details>

### Câu 38

Đội đặt `defer_loading: true` cho **tất cả** 60 tool, kể cả tool tìm kiếm, và gắn `cache_control` vào tool cuối cùng. Request bị từ chối. Hai điều nào phải sửa? **(Chọn hai)**

- **A.** Đổi `tool_choice` sang `any` để Claude buộc phải tìm tool.
- **B.** Giảm xuống dưới 50 tool, vì tool search chỉ nhận tối đa 50 tool.
- **C.** Bỏ mô tả của các tool hoãn nạp để chúng nhẹ hơn khi tìm.
- **D.** Giữ ít nhất một tool không hoãn nạp, thường là chính tool tìm kiếm.
- **E.** Gắn `cache_control` vào một tool không có `defer_loading`.

<details><summary>Đáp án</summary>

**D và E.** Phải còn một tool nạp sẵn để Claude bắt đầu tìm. Và một tool không được vừa hoãn nạp vừa đánh dấu cache.

Bẫy: Tool search dò theo tên và mô tả, nên bỏ mô tả thì tìm không ra.

**Ví dụ:**

```python
tools = [
    # tool tìm kiếm: KHÔNG hoãn nạp
    {"type": "tool_search_tool_regex_20251119", "name": "tool_search_tool_regex"},
    # tool hay dùng: nạp sẵn, và đặt dấu cache ở đây
    {**tool_tra_don, "cache_control": {"type": "ephemeral"}},
    # phần còn lại: hoãn nạp, không có cache_control
    *[{**t, "defer_loading": True} for t in tool_it_dung],
]
```

Chủ đề: Nhiều tool
</details>

### Câu 39

Trợ lý lễ tân của **một** app khách sạn cần tra phòng trống trong database của app. Không app nào khác dùng tới. Chọn gì?

- **A.** Tool `web_search` giới hạn ở tên miền của khách sạn.
- **B.** Một custom tool ngay trong code của app.
- **C.** Một MCP server HTTP riêng, có OAuth và lịch phát hành riêng.
- **D.** Một Skill có script nối database, chạy trên API.

<details><summary>Đáp án</summary>

**B.** Một app dùng thì hàm trong app là đủ. MCP có ích khi nhiều app cùng cần.

Bẫy: Skill trên API chạy trong container không có mạng, nên không nối database được.

**Ví dụ:**

```python
@beta_tool
def phong_trong(ngay_den: str, so_dem: int) -> str:
    """Tra phòng còn trống của khách sạn.

    Args:
        ngay_den: Ngày nhận phòng, dạng YYYY-MM-DD.
        so_dem: Số đêm ở.
    """
    return json.dumps(db.phong_trong(ngay_den, so_dem), ensure_ascii=False)
```

Chủ đề: Chọn cơ chế
</details>

### Câu 40

Tool `hoan_ve_phim` nhận `ma_giao_dich` và `so_tien` do Claude điền. Có lần khách nói "vé tôi 300 nghìn" và Claude hoàn 300.000đ cho vé 90.000đ. Lần khác, khách đưa mã giao dịch của **người khác** mà vẫn được hoàn. Hai thay đổi nào chữa tận gốc? **(Chọn hai)**

- **A.** Bật `strict: true` để `so_tien` luôn là một số nguyên hợp lệ.
- **B.** Bỏ `so_tien` khỏi schema, code lấy số tiền từ giao dịch.
- **C.** Code kiểm tra giao dịch thuộc về khách đang đăng nhập trước khi hoàn.
- **D.** Thêm trường `ly_do` để Claude giải thích vì sao hoàn số tiền đó.
- **E.** Ghi trong mô tả rằng `so_tien` không được lớn hơn giá vé trên hoá đơn.

<details><summary>Đáp án</summary>

**B và C.** Thứ hệ thống tra được thì đừng hỏi model. Và mã giao dịch vẫn do model điền, nên phải kiểm tra nó là của ai.

Bẫy: 300000 là số nguyên hợp lệ. `strict` ép hình dạng, không biết giá vé.

**Ví dụ:**

```python
# schema chỉ còn {"ma_giao_dich": "string"}
def hoan_ve_phim(ma_giao_dich: str, khach_id: str) -> dict[str, Any]:
    # khach_id lấy từ phiên đăng nhập, KHÔNG lấy từ input của Claude
    gd = db.tim_giao_dich(ma_giao_dich)
    if gd is None or gd.khach_id != khach_id:
        return {"is_error": True, "content": "Không có giao dịch này trong tài khoản của khách."}
    cong_thanh_toan.hoan(gd.ma, so_tien=gd.so_tien)      # số tiền từ bản ghi
    return {"content": f"Đã hoàn {gd.so_tien} đồng cho giao dịch {gd.ma}."}
```

Chủ đề: Tham số và schema
</details>

### Câu 41

Hai câu nào đúng về server tool như `web_search`? **(Chọn hai)**

- **A.** App phải viết hàm xử lý rồi mới bật được tool này.
- **B.** Anthropic chạy tool, app không phải tự gửi `tool_result` cho nó.
- **C.** Nó chạy trên máy của bạn nên dùng được VPN công ty.
- **D.** Có thể thêm `input_examples` để Claude tìm kiếm đúng kiểu hơn.
- **E.** Nó không đọc được trang chỉ mở trong mạng nội bộ của bạn.

<details><summary>Đáp án</summary>

**B và E.** Server tool chạy ở phía Anthropic: tiện vì khỏi viết code, nhưng chỉ thấy internet công khai.

Bẫy: `input_examples` chỉ dùng cho client tool.

**Ví dụ:**

```python
response = client.messages.create(
    model=MODEL, max_tokens=4000,
    tools=[{"type": "web_search_20260318", "name": "web_search", "max_uses": 3}],
    messages=[{"role": "user", "content": "Tuần này có bão nào vào Biển Đông không?"}],
)
for b in response.content:
    print(b.type)       # server_tool_use, web_search_tool_result, text...
# Kết quả đã nằm sẵn trong response, không có tool_use nào chờ bạn trả lời
```

Chủ đề: Nơi chạy tool
</details>

### Câu 42

MCP server chạy trên laptop, lắng nghe HTTP ở `0.0.0.0:8000` và không xem header `Origin`. Lập trình viên mở một trang web lạ, và trang đó gọi được tool. Một máy khác cùng wifi cũng gọi được. Hai việc nào cần làm? **(Chọn hai)**

- **A.** Đổi cổng 8000 sang một số khó đoán hơn.
- **B.** Chỉ lắng nghe ở `127.0.0.1`.
- **C.** Dặn Claude không gọi tool khi có trang web lạ.
- **D.** Từ chối request có `Origin` không hợp lệ.
- **E.** Khai `readOnlyHint: true` cho mọi tool.

<details><summary>Đáp án</summary>

**B và D.** Kiểm tra `Origin` là thứ chặn trang web lạ, vì trang đó chạy trong trình duyệt **trên chính máy này**. Lắng nghe ở `127.0.0.1` đóng nốt đường vào từ máy khác trong mạng.

Bẫy: Trang web gọi thẳng vào server, không đi qua Claude, nên dặn Claude là vô ích.

**Ví dụ:**

```python
CHO_PHEP = {"http://localhost:6274", "http://127.0.0.1:6274"}

def kiem_tra_origin(headers: dict[str, str]) -> int:
    origin = headers.get("origin")
    if origin is not None and origin not in CHO_PHEP:
        return 403
    return 200

DIA_CHI = ("127.0.0.1", 8000)       # không phải ("0.0.0.0", 8000)
```

Chủ đề: Transport và bảo mật
</details>

### Câu 43

Tool `xem_ho_so_hoc_vien` trả 140 trường mỗi học viên. Claude chỉ cần tên, lớp và học phí còn thiếu. Context đầy rất nhanh. Cách nào tốt nhất?

- **A.** Cắt kết quả ở 1.000 token đầu rồi ghi chú là đã cắt.
- **B.** Giữ đủ 140 trường và dặn Claude bỏ qua phần không cần.
- **C.** Cho tool chỉ trả ba trường đó, kèm mã học viên.
- **D.** Cache kết quả của tool để các trường thừa rẻ hơn.

<details><summary>Đáp án</summary>

**C.** Lọc ngay tại tool thì phần thừa không bao giờ vào context.

Bẫy: Cắt theo độ dài có thể mất đúng trường học phí nếu nó nằm ở cuối.

**Ví dụ:**

```python
def xem_hoc_vien(ma: str) -> str:
    hv = db.hoc_vien(ma)                        # 140 trường, ở lại trong code
    gon = {
        "ma": hv["ma"],                         # giữ mã để gọi tool sau
        "ten": hv["ten"],
        "lop": hv["lop"],
        "hoc_phi_con_thieu": hv["hoc_phi"] - hv["da_dong"],
    }
    return json.dumps(gon, ensure_ascii=False)  # chỉ 4 trường vào context
```

Chủ đề: Kết quả và lỗi
</details>

### Câu 44

Dashboard đính kèm resource `bang://gia-vang` từ MCP server. Giá đổi vài lần mỗi giờ. Đội không muốn app tải lại mỗi 10 giây. Server và app đều hỗ trợ thông báo của MCP. Dùng gì?

- **A.** Tăng thời gian chờ của kết nối để server giữ dữ liệu lâu hơn.
- **B.** Đăng ký theo dõi resource đó, nhận thông báo khi nội dung đổi.
- **C.** Thông báo `list_changed`, vì nó báo khi nội dung một resource đổi.
- **D.** Đổi resource thành prompt để người dùng tự chạy lại khi cần.

<details><summary>Đáp án</summary>

**B.** Server có hỗ trợ `subscribe` sẽ gửi `notifications/resources/updated` cho đúng URI đó.

Bẫy: `list_changed` chỉ báo **danh sách** resource thay đổi, không phải nội dung.

**Ví dụ:**

```json
{
  "jsonrpc": "2.0",
  "method": "notifications/resources/updated",
  "params": {
    "_meta": {"io.modelcontextprotocol/subscriptionId": 4},
    "uri": "bang://gia-vang"
  }
}
```

Chủ đề: Tool, resource, prompt, elicitation
</details>

### Câu 45

Tool `dat_san` của sân cầu lông có 9 tham số, vài cái chỉ có nghĩa khi đi cùng nhau (thuê vợt thì phải có số lượng vợt). Claude chọn đúng tool, đúng kiểu dữ liệu, nhưng hay kết hợp sai. Thêm gì?

- **A.** Vài input **sai** trong `input_examples`, để Claude biết cách kết hợp nào phải tránh.
- **B.** `tool_choice` trỏ thẳng vào `dat_san`, để Claude tập trung hơn vào tool này.
- **C.** `input_examples` với vài lượt đặt đúng, có cả lượt thuê vợt và lượt không.
- **D.** Tool search với `defer_loading`, để Claude chỉ đọc định nghĩa khi cần đặt sân.

<details><summary>Đáp án</summary>

**C.** Schema nói từng trường kiểu gì, còn ví dụ cho thấy các trường **đi với nhau** thế nào.

Bẫy: Ví dụ trong `input_examples` phải hợp lệ theo schema. Ví dụ sai thường bị trả 400.

**Ví dụ:**

```python
dat_san["input_examples"] = [
    # không thuê vợt: bỏ hẳn hai trường về vợt
    {"san": "S3", "gio_bat_dau": "2027-01-08T18:00", "so_gio": 1},
    # có thuê vợt: phải đi kèm số lượng
    {"san": "S1", "gio_bat_dau": "2027-01-09T07:00", "so_gio": 2,
     "thue_vot": True, "so_luong_vot": 4},
]
```

Chủ đề: Tham số và schema
</details>

### Câu 46

Một agent đặt vé xe khách có năm tool: `dat_ve`, `doi_ve`, `huy_ve`, `giu_cho`, `nha_cho`. Cả năm nhận gần như cùng tham số và cùng làm trên một vé. Claude hay lẫn giữa chúng. Nên thiết kế lại thế nào?

- **A.** Bỏ hết mô tả của năm tool để Claude chỉ dựa vào tên, đỡ bị câu chữ gây nhiễu.
- **B.** Đổi tên thành `ve_1` tới `ve_5` cho ngắn, và ghi bảng tra tên trong system prompt.
- **C.** Gộp thành một tool `ve_xe` có tham số `hanh_dong` kiểu `enum`.
- **D.** Giữ năm tool, xếp tool hay dùng nhất lên đầu mảng `tools` để Claude thấy nó trước.

<details><summary>Đáp án</summary>

**C.** Các thao tác trên cùng một đối tượng nên nằm trong ít tool hơn, mỗi tool làm được nhiều hơn. Ít lựa chọn thì ít nhầm.

Bẫy: Thứ tự trong mảng `tools` không phải cách để nói tool nào nên dùng.

**Ví dụ:**

```python
{
    "name": "ve_xe",
    "description": "Làm một thao tác trên vé xe. 'giu' giữ chỗ 15 phút, 'dat' đặt và thu tiền, "
                   "'doi' đổi giờ, 'huy' huỷ vé đã đặt, 'nha' bỏ chỗ đang giữ. "
                   "Chỉ dùng khi khách đã chọn chuyến. Tìm chuyến thì dùng tim_chuyen.",
    "input_schema": {
        "type": "object",
        "properties": {
            "hanh_dong": {"type": "string", "enum": ["giu", "dat", "doi", "huy", "nha"]},
            "ma_ve": {"type": "string", "description": "Mã vé, ví dụ 'XK-20931'"},
            "gio_moi": {"type": "string", "description": "Chỉ cần khi hanh_dong là 'doi'"},
        },
        "required": ["hanh_dong", "ma_ve"],
    },
}
```

Chủ đề: Mô tả và ranh giới tool
</details>

### Câu 47

Tool `dat_phong_hop` thiếu số người dự. Server muốn hỏi ngay người dùng rồi làm tiếp. Hai điều nào đúng về elicitation kiểu form? **(Chọn hai)**

- **A.** Server gửi một schema phẳng để client dựng form.
- **B.** Mọi client đều phải hỗ trợ nên server không cần kiểm tra trước.
- **C.** Câu hỏi được gửi cho Claude, và Claude tự điền thay người dùng.
- **D.** Schema có thể lồng nhiều tầng object để thu cả đơn hàng.
- **E.** Người dùng có thể từ chối hoặc đóng form, và server phải xử lý được.

<details><summary>Đáp án</summary>

**A và E.** Form chỉ nhận trường đơn giản, và có ba kiểu trả lời: `accept`, `decline`, `cancel`.

Bẫy: Client phải khai là có hỗ trợ elicitation thì server mới được dùng.

**Ví dụ:**

```python
# Phần server làm sau khi nhận câu trả lời của người dùng, trả kết quả thô của MCP
def xu_ly(tra_loi: dict[str, Any]) -> dict[str, Any]:
    if tra_loi["action"] == "accept":
        so_nguoi = tra_loi["content"]["so_nguoi"]
        return {"content": [{"type": "text", "text": dat_phong(so_nguoi)}]}
    # "decline": bấm từ chối.  "cancel": đóng form
    return {"content": [{"type": "text", "text": "Người dùng không cung cấp, chưa đặt phòng."}]}
```

Chủ đề: Tool, resource, prompt, elicitation
</details>

### Câu 48

Tool `tra_benh_an_thu_y` lỗi kết nối thì trả `[]`. Claude nói với bác sĩ: "Con chó này chưa từng khám ở đây." Sửa ở đâu?

- **A.** Ở tool: lỗi kết nối thì trả `is_error: true` kèm câu "chưa tra được".
- **B.** Ở system prompt: dặn Claude luôn nghi ngờ khi danh sách trả về rỗng.
- **C.** Ở vòng lặp: gặp danh sách rỗng thì gọi lại tool thêm ba lần cho chắc.
- **D.** Ở mô tả tool: ghi rằng danh sách rỗng có thể là do hệ thống đang lỗi.

<details><summary>Đáp án</summary>

**A.** "Không có bệnh án" và "không tra được" là hai chuyện khác nhau. Tool đã trộn chúng làm một, nên Claude không có cách nào phân biệt.

Bẫy: Gọi lại ba lần mà hệ thống vẫn sập thì vẫn ra `[]`, và Claude vẫn kết luận sai.

**Ví dụ:**

```python
def tra_benh_an(ma_thu: str) -> dict[str, Any]:
    try:
        ds = db.benh_an(ma_thu)
    except ConnectionError:
        # KHÔNG trả [] ở đây
        return {"is_error": True,
                "content": "Không nối được kho bệnh án, CHƯA tra được. Hãy báo bác sĩ thử lại sau."}
    if not ds:
        return {"content": f"Đã tra xong: thú {ma_thu} không có bệnh án nào."}
    return {"content": json.dumps(ds, ensure_ascii=False)}
```

Chủ đề: Kết quả và lỗi
</details>

### Câu 49

App bảo trì thang máy khai đủ tool `xem_lich_bao_tri`, `tool_choice` để mặc định `auto`. Kỹ thuật viên hỏi "Thang B2 bảo trì khi nào?", Claude trả lời chung chung và **không gọi tool nào**. Mô tả tool đã rõ. Sửa thế nào nhẹ nhất?

- **A.** Tăng `max_tokens` để Claude có đủ chỗ vừa suy nghĩ vừa viết lệnh gọi tool.
- **B.** Bật `strict: true` để API buộc Claude gọi tool mỗi khi câu hỏi có tên thang máy.
- **C.** Dặn trong system prompt: câu hỏi về lịch của một thang thì tra tool trước khi trả lời.
- **D.** Thêm `cache_control` vào định nghĩa tool để Claude luôn nhớ rằng nó có tool này.

<details><summary>Đáp án</summary>

**C.** Với `auto`, Claude tự cân nhắc có cần tool không. System prompt là chỗ để kéo ranh giới đó.

Bẫy: `strict` chỉ ép tham số khớp schema khi tool **đã được gọi**.

**Ví dụ:**

```python
SYSTEM = """Bạn hỗ trợ kỹ thuật viên thang máy.
Khi câu hỏi nói tới lịch của một thang cụ thể, hãy tra xem_lich_bao_tri trước khi trả lời.
Câu hỏi chung về quy trình thì trả lời thẳng, không cần tra."""

response = client.messages.create(
    model=MODEL, max_tokens=2000, system=SYSTEM, tools=tools, messages=messages,
)
da_goi_tool = any(b.type == "tool_use" for b in response.content)   # theo dõi trong eval
```

Chủ đề: Mô tả và ranh giới tool
</details>

### Câu 50

Để agent không xoá dữ liệu, đội đặt `defer_loading: true` cho tool `xoa_ban_ghi`. Tuần sau vẫn có bản ghi bị xoá. Vì sao?

- **A.** `defer_loading` chỉ chặn được khi đi cùng `strict: true`.
- **B.** `defer_loading` cần vài ngày để có hiệu lực trên mọi request.
- **C.** Tool search bỏ qua `defer_loading` khi câu hỏi có chữ "xoá".
- **D.** Tool chỉ được nạp muộn hơn, Claude vẫn tìm ra và gọi được.

<details><summary>Đáp án</summary>

**D.** Đây là cách tiết kiệm context, không phải phân quyền. Muốn cấm thì bỏ tool khỏi request.

Bẫy: `strict` chỉ lo hình dạng tham số, không liên quan tới quyền.

**Ví dụ:**

```python
# SAI: vẫn tìm ra và gọi được
tools = [tool_tim, {**xoa_ban_ghi, "defer_loading": True}]

# ĐÚNG: agent này không có tool xoá
tools = [tool_tim, xem_ban_ghi]

# Và code cũng từ chối, phòng khi có tên lạ
def chay(ten: str, tham_so: dict[str, Any]) -> Any:
    if ten not in {"xem_ban_ghi"}:
        return {"is_error": True, "content": f"Không có tool {ten}."}
    return xem(**tham_so)
```

Chủ đề: Nhiều tool
</details>

---

## Bảng đáp án

| Câu | +1 | +2 | +3 | +4 | +5 | +6 | +7 | +8 | +9 | +10 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1–10 | D | A | A | B | D | D | C | B | C | B |
| 11–20 | A | B | C | D | D | C | DE | A | B | B |
| 21–30 | A | A | D | C | A | B | B | D | D | C |
| 31–40 | A | C | B | D | A | D | A | DE | B | BC |
| 41–50 | BE | BD | C | B | C | C | AE | A | C | D |

Hàng "11–20", cột "+3" là câu 13.

## Chấm theo chủ đề

Sai từ một phần ba số câu của một chủ đề trở lên thì đọc lại bài tương ứng trước khi làm đề khác.

| Chủ đề | Câu | Ôn lại |
|---|---|---|
| Mô tả và ranh giới tool | 8, 25, 32, 46, 49 | [08_tools_mcp](08_tools_mcp.md), mục 2, "Đừng cắt mô tả" và "Quá nhiều tool" |
| Tham số và schema | 3, 13, 31, 40, 45 | [08_tools_mcp](08_tools_mcp.md), mục 2, "Thêm ví dụ tham số" và "Tham số: chọn kiểu đúng" |
| Kết quả và lỗi | 9, 24, 30, 43, 48 | [08_tools_mcp](08_tools_mcp.md), mục 2, từ "Định hình kết quả", và mục 3 "Hai loại lỗi", [02_applications_integration](02_applications_integration.md), phần A, "`tool_use` bị cắt ngang" |
| Nơi chạy tool | 5, 10, 15, 34, 41 | [08_tools_mcp](08_tools_mcp.md), mục 2, "Tool chạy ở đâu" |
| Nhiều tool | 7, 22, 29, 38, 50 | [08_tools_mcp](08_tools_mcp.md), mục 2, "Quá nhiều tool" và "Để Claude gọi tool bằng code" |
| Tool, resource, prompt, elicitation | 4, 26, 28, 44, 47 | [08_tools_mcp](08_tools_mcp.md), mục 3, từ "Ba primitive" đến "Elicitation" |
| Transport và bảo mật | 2, 17, 35, 37, 42 | [08_tools_mcp](08_tools_mcp.md), mục 3, từ "Chọn transport" đến "MCP server từ xa", và "Quyền kiểm tra ở server" |
| Connector và mạng nội bộ | 1, 12, 19, 27, 36 | [08_tools_mcp](08_tools_mcp.md), mục 3, "MCP connector" và "Server nằm trong mạng nội bộ" |
| MCP trong Claude Code | 11, 18, 21, 23, 33 | [08_tools_mcp](08_tools_mcp.md), mục 3, "Cấu hình trong Claude Code", "Kiểm thử", "Annotation", [01b_agent_sdk](01b_agent_sdk.md), mục 2 |
| Chọn cơ chế | 6, 14, 16, 20, 39 | [08_tools_mcp](08_tools_mcp.md), mục 4, [03_claude_code](03_claude_code.md), mục 7 |

Hay sai ở chỗ "tool này có tới được hệ thống không"? Đọc lại [bảng ba nhóm tool](08_tools_mcp.md#tool-chạy-ở-đâu-ba-nhóm) và [mẹo riêng của mảng](dang_de.md#riêng-bộ-5-tool-và-mcp).

Luyện tiếp: [Đề mảng 1](de_mang_1.md) · [Đề mảng 2](de_mang_2.md) · [Đề mảng 3](de_mang_3.md) · [Đề mảng 4](de_mang_4.md) · [Đề mảng 5](de_mang_5.md) · [Đề mảng 6](de_mang_6.md) · [Đề mảng 7](de_mang_7.md) · [Đề trộn 60 câu](de_thi_thu.md) · [Dạng đề và mẹo chọn](dang_de.md) · [Từ điển](tu_dien.md)
