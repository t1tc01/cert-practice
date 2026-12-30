# Đề ôn mảng 1: Agents and Workflows

> Chọn đúng kiến trúc, đặt luật đúng chỗ (quyền, hook, prompt), giữ được session, giao việc đủ thông tin cho subagent, và biết khi nào vòng lặp phải dừng.

Ôn cho [bài 01](01_agents_workflows.md) và [bài 1b](01b_agent_sdk.md).

Các tình huống ở đây là **tự soạn**, bám theo những ý mà hai bộ câu hỏi đã phân tích trong [Dạng đề](dang_de.md) hay kiểm tra. Đây không phải bản dịch và không phải câu hỏi thi thật.

- 39 câu chọn một, 3 câu ghi rõ **Chọn hai**. Câu chọn hai phải đúng cả hai mới tính điểm.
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

Tính năng dịch mô tả sản phẩm dùng một lần gọi API và đạt 96% trên bộ eval, trong khi yêu cầu là 95%. Trưởng nhóm đề xuất thêm một orchestrator và hai agent soát lỗi trước khi ra mắt. Nên làm gì?

- **A.** Chuyển sang một agent tự quyết định khi nào bản dịch đủ tốt, và bỏ bộ eval hiện tại.
- **B.** Ra mắt với một lần gọi, và chỉ thêm bước khi eval cho thấy một thiếu sót cụ thể.
- **C.** Thêm orchestrator ngay bây giờ, vì sửa kiến trúc sau khi ra mắt sẽ tốn kém hơn nhiều.
- **D.** Thêm một agent soát lỗi thay vì hai, để cân bằng giữa chất lượng và chi phí vận hành.

<details><summary>Đáp án</summary>

**B.** Thiết kế đơn giản nhất đạt yêu cầu là thiết kế đúng. Thêm thành phần phải dựa trên số đo.

Bẫy: "Dung hoà" bằng một agent vẫn là thêm chi phí mà chưa có lý do.

**Ví dụ:**

```python
def dich(mo_ta):                          # một lần gọi, không orchestrator
    response = client.messages.create(
        model=MODEL,
        max_tokens=2000,
        messages=[{"role": "user", "content": f"Dịch sang tiếng Anh:\n{mo_ta}"}],
    )
    return lay_chu(response)

dung = sum(cham(dich(ca.goc), ca.chuan) for ca in bo_eval)
print(dung / len(bo_eval))                # 0.96 >= 0.95: đủ để ra mắt
```

Chủ đề: Kiến trúc
</details>

### Câu 2

Agent sửa lỗi hay báo "đã sửa xong" trong khi chưa chạy test. Đội muốn nó phải làm tiếp khi bộ test còn đỏ. Cách nào đáng tin cậy nhất?

- **A.** System prompt dặn rằng chỉ báo xong khi đã chắc chắn code chạy đúng.
- **B.** Hook `PostToolUse` ghi log mỗi lần agent sửa file, để cả đội xem lại sau.
- **C.** Hook `PreToolUse` chặn mọi lệnh sửa file cho tới khi bộ test chạy xanh hết.
- **D.** Hook `Stop` chạy bộ test, và trả `decision: "block"` kèm lý do khi test đỏ.

<details><summary>Đáp án</summary>

**D.** `Stop` chạy đúng lúc agent định kết thúc. Bị chặn thì nó nhận lý do và làm tiếp.

Bẫy: Chặn sửa file khi test đỏ thì agent không còn cách nào sửa cho test xanh. Claude Code cũng cho dừng sau nhiều lần chặn liên tiếp, nên nếu là luật cứng thì harness phải kiểm tra thêm lần nữa trước khi merge.

**Ví dụ:**

```python
async def kiem_tra_truoc_khi_dung(input_data, tool_use_id, context):
    chay = subprocess.run(
        ["pytest", "-q"], cwd=input_data["cwd"], capture_output=True, text=True,
    )
    if chay.returncode != 0:
        return {
            "decision": "block",          # chưa cho dừng
            "reason": "Test còn đỏ, hãy sửa tiếp:\n" + chay.stdout[-2000:],
        }
    return {}                             # test xanh: cho dừng

options = ClaudeAgentOptions(
    hooks={"Stop": [HookMatcher(hooks=[kiem_tra_truoc_khi_dung])]},
    max_turns=40,                         # trần cứng, phòng khi test không bao giờ xanh
)
```

Chủ đề: Quyền và hook
</details>

### Câu 3

Một kiến trúc sư đã bàn yêu cầu với agent trong một session dài. Giờ họ muốn thử hai hướng thiết kế A và B, hướng nào cũng phải biết cuộc bàn bạc đó, và session gốc phải giữ nguyên. Cách nào đúng?

- **A.** `resume` session gốc kèm `fork_session=True` cho từng hướng, và lưu hai ID mới.
- **B.** `resume` session gốc để thử hướng A, rồi `resume` tiếp chính nó để thử hướng B.
- **C.** Dùng `continue_conversation=True` cho cả hai hướng, vì nó không sửa session gốc.
- **D.** Mở hai session mới, và chép câu kết luận cuối cùng của session gốc vào mỗi prompt.

<details><summary>Đáp án</summary>

**A.** Fork tạo một bản sao hội thoại có ID mới, còn bản gốc không bị đụng tới.

Bẫy: `resume` không kèm fork thì ghi tiếp vào bản gốc, nên hướng B sẽ thấy cả những gì đã bàn cho hướng A.

**Ví dụ:**

```python
async def thu_huong(phien_goc, huong):
    options = ClaudeAgentOptions(
        resume=phien_goc,                 # biết toàn bộ cuộc bàn bạc trước đó
        fork_session=True,                # nhưng viết tiếp vào một bản sao
    )
    async for message in query(prompt=f"Thiết kế theo hướng {huong}", options=options):
        if isinstance(message, ResultMessage):
            return message.session_id     # ID mới, khác phien_goc

# id_a = await thu_huong(phien_goc, "A")
# id_b = await thu_huong(phien_goc, "B")      <- không thấy hội thoại của hướng A
# File thì vẫn dùng chung. Muốn tách cả file thì đặt cwd riêng cho mỗi hướng.
```

Chủ đề: Session
</details>

### Câu 4

Vòng lặp agent tự viết dừng ngay khi response có khối text. Trace cho thấy nó hay dừng ở câu "Để tôi kiểm tra kho", dù cùng response đó có khối `tool_use`. Cách sửa trực tiếp nhất là gì?

- **A.** Dặn model không viết chữ nào trong những lượt có gọi tool.
- **B.** Chỉ dừng khi khối text dài hơn 200 ký tự, vì câu dẫn thường ngắn.
- **C.** Lặp tiếp chừng nào `stop_reason` còn là `tool_use`.
- **D.** Gửi thêm tin nhắn "hãy tiếp tục" mỗi khi response có khối text.

<details><summary>Đáp án</summary>

**C.** Model được phép viết chữ kèm lệnh gọi tool. `stop_reason` mới cho biết nó đã xong hay chưa.

Bẫy: Dặn model đừng viết chữ là sửa hành vi hợp lệ của model để chiều một vòng lặp sai.

**Ví dụ:**

```python
while True:
    response = client.messages.create(
        model=MODEL, max_tokens=4000, tools=tools, messages=messages,
    )
    messages.append({"role": "assistant", "content": response.content})

    # SAI:  if any(khoi.type == "text" for khoi in response.content): break
    if response.stop_reason != "tool_use":        # ĐÚNG
        break

    messages.append({"role": "user", "content": chay_cac_tool(response.content)})
```

Chủ đề: Vòng lặp và lỗi tool
</details>

### Câu 5

App nội bộ muốn hiện hộp thoại Đồng ý hoặc Từ chối trước các lệnh `Bash` có thể thay đổi hệ thống. Đội đã viết `can_use_tool`, nhưng hộp thoại không bao giờ hiện và lệnh luôn bị từ chối. Options có `permission_mode="dontAsk"`. Cấu hình nào đúng?

- **A.** Giữ `dontAsk`, giữ `can_use_tool`, và thêm `Bash` vào `allowed_tools`.
- **B.** Giữ `dontAsk`, và dặn agent hỏi người dùng bằng chữ trước mỗi lệnh `Bash`.
- **C.** Dùng mode `default`, giữ `can_use_tool`, và không đưa `Bash` vào `allowed_tools`.
- **D.** Dùng mode `bypassPermissions`, giữ `can_use_tool` để hiện hộp thoại trước mỗi lệnh.

<details><summary>Đáp án</summary>

**C.** `dontAsk` biến mọi câu hỏi thành từ chối và không gọi callback. Ở mode `default`, lệnh chưa được quyết định sẽ tới `can_use_tool`.

Bẫy: Đưa `Bash` vào `allowed_tools` thì lệnh được duyệt luôn, và hộp thoại cũng không hiện.

**Ví dụ:**

```python
async def hoi_nguoi_dung(tool_name, tool_input, context):
    if await hien_hop_thoai(f"Cho chạy {tool_name}?", tool_input):
        return PermissionResultAllow()
    return PermissionResultDeny(message="Người dùng từ chối.")

options = ClaudeAgentOptions(
    permission_mode="default",            # không dùng "dontAsk"
    allowed_tools=["Read", "Grep"],       # không có "Bash", nên Bash sẽ phải hỏi
    can_use_tool=hoi_nguoi_dung,
)
```

Chủ đề: Quyền và hook
</details>

### Câu 6

Mười job chạy song song trên một máy chủ, mỗi job có session riêng và ghi ra file `ket_qua.csv`. Kết quả của job này hay bị job khác ghi đè. Cách sửa trực tiếp nhất là gì?

- **A.** Dùng `session_store` ghi transcript của từng job ra một kho ngoài.
- **B.** Đặt `cwd` riêng cho mỗi job, ví dụ một thư mục đặt tên theo mã job.
- **C.** Đặt `session_id` khác nhau cho từng job, để file không trùng tên.
- **D.** Đặt `fork_session=True`, để mỗi job có một nhánh file riêng.

<details><summary>Đáp án</summary>

**B.** Session tách **hội thoại**, không tách **file**. Mọi job cùng thư mục thì cùng ghi vào một `ket_qua.csv`.

Bẫy: Fork cũng chỉ chép hội thoại: hai nhánh vẫn thấy file của nhau.

**Ví dụ:**

```python
async def chay_job(ma_job, yeu_cau):
    thu_muc = Path("/du-lieu/jobs") / ma_job      # /du-lieu/jobs/job-07
    thu_muc.mkdir(parents=True, exist_ok=True)

    options = ClaudeAgentOptions(cwd=thu_muc)     # "ket_qua.csv" giờ nằm trong thư mục này
    async for message in query(prompt=yeu_cau, options=options):
        ...
```

Chủ đề: Session
</details>

### Câu 7

Tool `mcp__shop__refund` phải bị chặn khi số tiền trên 2 triệu đồng. Đội viết kiểm tra trong `can_use_tool`, nhưng log cho thấy callback chưa bao giờ chạy với tool này. Options có `allowed_tools=["mcp__shop__refund"]`. Cách sửa nào chắc chắn nhất?

- **A.** Giữ callback và đặt `on_failure="block"`, để lệnh bị chặn khi callback không chạy.
- **B.** Chuyển kiểm tra vào hook `PostToolUse` khớp với tool này, báo quản lý khi vượt mức.
- **C.** Ghi hạn mức 2 triệu vào system prompt và mô tả tool, kèm một ví dụ bị từ chối.
- **D.** Chuyển kiểm tra vào hook `PreToolUse` khớp với tool này, trả `deny` khi vượt mức.

<details><summary>Đáp án</summary>

**D.** Tool ghi trong `allowed_tools` được duyệt trước khi tới `can_use_tool`. Hook `PreToolUse` chạy trước mọi bước duyệt nên không bị bỏ qua.

Bẫy: `PostToolUse` chạy khi tiền đã hoàn. `on_failure` là tuỳ chọn của hook, không phải của callback.

**Ví dụ:**

```python
async def chan_hoan_tien_lon(input_data, tool_use_id, context):
    if input_data["tool_input"]["so_tien"] > 2_000_000:
        return {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": "Trên 2 triệu đồng phải có quản lý duyệt.",
            }
        }
    return {}                             # không có ý kiến, xét tiếp như thường

options = ClaudeAgentOptions(
    allowed_tools=["mcp__shop__refund"],
    hooks={"PreToolUse": [
        HookMatcher(matcher="mcp__shop__refund", hooks=[chan_hoan_tien_lon]),
    ]},
)
```

Chủ đề: Quyền và hook
</details>

### Câu 8

Người dùng dặn ở tin nhắn đầu: "mọi thông báo lỗi phải viết bằng tiếng Việt". Sau vài lần context bị tóm tắt, agent quên quy ước này. Cách nào trực tiếp nhất để quy ước có mặt ở mọi request?

- **A.** Tăng `max_turns`, để phiên có thêm lượt sửa những thông báo viết sai.
- **B.** Viết quy ước vào `CLAUDE.md` của dự án và nạp nó qua `setting_sources`.
- **C.** Lưu tin nhắn đầu tiên ra file bằng hook `PreCompact` trước mỗi lần tóm tắt.
- **D.** Yêu cầu agent nhắc lại quy ước ở cuối mỗi câu trả lời để tự nhớ.

<details><summary>Đáp án</summary>

**B.** `CLAUDE.md` được nạp lại ở mọi request nên không mất theo hội thoại.

Bẫy: Đây là một quy ước cần **có mặt**, chưa phải luật cần cưỡng chế. Nếu đề nói "must never" thì nghĩ tới hook.

**Ví dụ:**

```python
# File CLAUDE.md ở gốc dự án có dòng:
#   Mọi thông báo lỗi phải viết bằng tiếng Việt.

options = ClaudeAgentOptions(
    cwd="/duong/dan/du-an",
    setting_sources=["project"],          # nạp CLAUDE.md của dự án
)
# Hội thoại có bị tóm tắt bao nhiêu lần thì quy ước vẫn có mặt.
```

Chủ đề: Session
</details>

### Câu 9

Một công ty luật soát mỗi hợp đồng theo sáu tiêu chí, mỗi tiêu chí có prompt riêng khá dài. Kết quả của tiêu chí này không ảnh hưởng tới tiêu chí khác. Sáu lần gọi đang chạy nối tiếp và mất 90 giây, trong khi luật sư cần đủ kết quả trong 30 giây. Thiết kế nào phù hợp nhất?

- **A.** Nối sáu prompt thành một chuỗi, để kết quả bước trước làm đầu vào bước sau.
- **B.** Gọi sáu tiêu chí song song, rồi để code gộp sáu kết quả thành một báo cáo.
- **C.** Giữ sáu lần gọi nối tiếp và bật streaming, để luật sư thấy chữ sớm hơn.
- **D.** Giao cho một agent tự chọn tiêu chí nào cần soát và bỏ qua tiêu chí còn lại.

<details><summary>Đáp án</summary>

**B.** Các phần độc lập thì chạy cùng lúc, và thời gian chỉ còn bằng lần gọi chậm nhất. Đây là mẫu **parallelization**.

Bẫy: Streaming giúp thấy chữ đầu tiên sớm hơn, nhưng kết quả của tiêu chí thứ sáu vẫn tới ở giây 90.

**Ví dụ:**

```python
client = anthropic.AsyncAnthropic()

async def soat(tieu_chi, hop_dong):
    response = await client.messages.create(
        model=MODEL,
        max_tokens=2000,
        system=tieu_chi.prompt,
        messages=[{"role": "user", "content": hop_dong}],
    )
    return tieu_chi.ten, lay_chu(response)

async def soat_tat_ca(sau_tieu_chi, hop_dong):
    # gather: chạy cùng lúc, tổng thời gian bằng lần gọi chậm nhất
    return dict(await asyncio.gather(*(soat(t, hop_dong) for t in sau_tieu_chi)))
```

Chủ đề: Kiến trúc
</details>

### Câu 10

Agent sửa lỗi phải chạy bộ test in ra 30.000 dòng. Mỗi lần chạy chiếm phần lớn context, trong khi agent chỉ cần tên các test hỏng và thông báo lỗi. Cách nào phù hợp nhất?

- **A.** Dặn agent chính bỏ qua các dòng test đã qua khi nó đọc log trong context.
- **B.** Chuyển agent chính sang model có context lớn hơn để chứa được nhiều lần chạy test.
- **C.** Giao việc chạy test cho subagent, và nó trả về toàn bộ log để agent chính tự tra.
- **D.** Giao việc chạy test cho subagent, và nó chỉ trả về test hỏng kèm lỗi.

<details><summary>Đáp án</summary>

**D.** Đọc nhiều, trả ít là việc hợp nhất với subagent: phần nhiễu ở lại trong context của nó.

Bẫy: Trả về toàn bộ log thì context của agent chính vẫn đầy như cũ.

**Ví dụ:**

```python
chay_test = AgentDefinition(
    description="Chạy bộ test và báo test hỏng. Dùng mỗi khi cần chạy test.",
    prompt=(
        "Chạy bộ test. Chỉ trả về tên từng test hỏng và thông báo lỗi của nó. "
        "Không chép log. Nếu tất cả đều qua, trả về 'Tất cả đều qua'."
    ),
    tools=["Bash", "Read"],
)
# 30.000 dòng log ở lại trong context của subagent.
# Agent chính chỉ nhận vài dòng, ví dụ:
#   test_thanh_toan: mong 100, nhận 90
```

Chủ đề: Subagent
</details>

### Câu 11

Một job báo "hoàn thành" nhưng báo cáo chỉ là câu "Tôi sẽ kiểm tra tiếp bảng thứ ba". Trace kết thúc bằng `ResultMessage` có `subtype` là `error_max_turns`. App lấy đoạn text cuối cùng trong stream làm báo cáo. Nên sửa gì trước?

- **A.** Dặn agent viết báo cáo ngay từ lượt đầu, rồi bổ sung dần ở các lượt sau.
- **B.** Lấy đoạn text dài nhất trong stream, vì báo cáo luôn dài hơn ghi chú.
- **C.** Đọc `subtype`: chỉ dùng `result` khi là `success`, còn lại thì đánh dấu dở dang.
- **D.** Tăng `max_turns` lên gấp ba, để mọi lần chạy đều kịp viết báo cáo cuối.

<details><summary>Đáp án</summary>

**C.** Gốc lỗi là harness không phân biệt được lần chạy xong và chưa xong.

Bẫy: Tăng `max_turns` có thể giúp lần này, nhưng lần chạm trần kế tiếp vẫn bị báo là hoàn thành.

**Ví dụ:**

```python
async def chay_bao_cao(yeu_cau):
    try:
        async for message in query(prompt=yeu_cau, options=ClaudeAgentOptions(max_turns=30)):
            if isinstance(message, ResultMessage):
                if message.subtype == "success" and not message.is_error:
                    return {"trang_thai": "xong", "bao_cao": message.result}
                # Ví dụ "error_max_turns": hết lượt khi đang làm dở
                return {"trang_thai": "do_dang", "ly_do": message.subtype}
    except Exception as loi:
        return {"trang_thai": "loi", "ly_do": str(loi)}
```

Chủ đề: Session
</details>

### Câu 12

Hook `PreToolUse` có matcher `send_invoice` không ghi log lần nào, dù agent đã gọi tool đó nhiều lần. Tool nằm trong MCP server đăng ký với khoá `billing`. Cách sửa trực tiếp nhất là gì?

- **A.** Đổi matcher thành `mcp__billing__send_invoice`, tên đầy đủ của tool.
- **B.** Đổi matcher thành `billing`, khoá đăng ký của MCP server chứa tool.
- **C.** Đặt `on_failure="block"` cho matcher, để hook không chạy thì lệnh bị chặn.
- **D.** Chuyển hook sang `PostToolUse`, vì tool của MCP chỉ báo về sau khi chạy xong.

<details><summary>Đáp án</summary>

**A.** Tool MCP mang tên `mcp__<server>__<tool>`, và matcher dạng chữ đơn giản được so đúng nguyên tên.

Bẫy: `on_failure` chỉ có tác dụng khi hook **đã chạy** mà hỏng.

**Ví dụ:**

```python
options = ClaudeAgentOptions(
    mcp_servers={"billing": billing_server},      # khoá "billing" nằm trong tên tool
    hooks={"PreToolUse": [
        # SAI:  matcher="send_invoice"
        # ĐÚNG: mcp__<khoá server>__<tên tool>
        HookMatcher(matcher="mcp__billing__send_invoice", hooks=[ghi_log]),
    ]},
)
```

Chủ đề: Quyền và hook
</details>

### Câu 13

Subagent `thuat-ngu` có `description` là "Hỗ trợ ngôn ngữ". Agent chính hiếm khi giao việc cho nó. Những lần được giao, báo cáo lại thiếu nguồn của từng thuật ngữ. **Chọn hai** thay đổi khắc phục trực tiếp nhất.

- **A.** Thêm vào `prompt` của subagent yêu cầu mỗi thuật ngữ phải kèm tên nguồn.
- **B.** Thêm yêu cầu kèm nguồn vào system prompt của agent chính, nơi đặt mọi quy tắc.
- **C.** Viết lại `description`: tra và chuẩn hoá thuật ngữ, dùng khi văn bản có từ chuyên ngành.
- **D.** Bỏ trường `tools` của subagent, để nó thừa hưởng mọi tool của agent chính.
- **E.** Tăng `maxTurns` của subagent, để nó có thêm lượt tìm nguồn cho từng thuật ngữ.

<details><summary>Đáp án</summary>

**A và C.** Hai lỗi, hai chỗ sửa: `description` quyết định **khi nào** được giao, `prompt` quyết định **luôn làm thế nào**.

Bẫy: Luật đặt ở agent chính không tới được subagent.

**Ví dụ:**

```python
# TRƯỚC
AgentDefinition(description="Hỗ trợ ngôn ngữ", prompt="Bạn tra thuật ngữ.")

# SAU
AgentDefinition(
    # description: agent chính đọc để biết KHI NÀO giao việc
    description="Tra và chuẩn hoá thuật ngữ. Dùng khi văn bản có từ chuyên ngành.",
    # prompt: subagent đọc để biết LUÔN phải làm thế nào
    prompt="Bạn tra thuật ngữ. Mỗi thuật ngữ phải kèm tên nguồn.",
)
```

Chủ đề: Subagent
</details>

### Câu 14

Phòng kế toán xử lý 300 hoá đơn mỗi ngày qua bốn bước không đổi: trích trường, kiểm tra thuế, khớp hợp đồng, ghi sổ. Kiểm toán đòi chứng minh rằng bước khớp hợp đồng luôn chạy trước khi ghi sổ. Thiết kế nào phù hợp nhất?

- **A.** Một agent có tool cho cả bốn bước, với system prompt liệt kê thứ tự bắt buộc và một ví dụ mẫu.
- **B.** Bốn subagent chạy song song, mỗi con một bước, rồi agent chính tổng hợp và ghi sổ một lần.
- **C.** Code gọi bốn bước theo thứ tự cố định, và chỉ ghi sổ khi bước khớp hợp đồng trả về kết quả đạt.
- **D.** Một agent tự chọn bước kế tiếp, và một agent thứ hai đọc lại log mỗi tối để tìm hoá đơn sai thứ tự.

<details><summary>Đáp án</summary>

**C.** Các bước biết trước và thứ tự là bắt buộc, nên để code giữ thứ tự. Đây là workflow nối chuỗi có cổng kiểm tra.

Bẫy: System prompt chỉ là đề nghị. Đọc lại log mỗi tối thì sổ đã ghi rồi.

**Ví dụ:**

```python
def xu_ly_hoa_don(file):
    hoa_don = trich_truong(file)          # bước 1: gọi Claude
    kiem_tra_thue(hoa_don)                # bước 2: code thường, sai thì ném lỗi và dừng
    khop = khop_hop_dong(hoa_don)         # bước 3: gọi Claude

    if not khop.dat:                      # cổng kiểm tra: model không bỏ qua được
        return chuyen_nguoi_duyet(hoa_don)

    ghi_so(hoa_don)                       # bước 4: chỉ tới đây khi bước 3 đạt
```

Chủ đề: Kiến trúc
</details>

### Câu 15

Ba subagent song song viết ba chương của một hợp đồng. Chương sau phụ thuộc định nghĩa ở chương trước, và bản ghép có nhiều điều khoản mâu thuẫn. Cách sửa nào phù hợp nhất?

- **A.** Dặn mỗi subagent giữ chương của mình nhất quán với hai chương còn lại.
- **B.** Chuyển cả ba subagent sang model lớn hơn để viết chặt chẽ hơn.
- **C.** Thêm subagent thứ tư đọc bản ghép và liệt kê các điều khoản mâu thuẫn.
- **D.** Để một agent viết lần lượt cả ba chương trong cùng một context.

<details><summary>Đáp án</summary>

**D.** Việc phụ thuộc nhau thì không nên chia song song. Gộp lại là sửa đúng gốc.

Bẫy: Không subagent nào thấy hai chương kia, nên lời dặn nhất quán không thể thực hiện được.

**Ví dụ:**

```python
# Một hội thoại duy nhất: chương 2 thấy chương 1, chương 3 thấy cả hai
messages = []
for chuong in ["Định nghĩa", "Quyền và nghĩa vụ", "Chấm dứt hợp đồng"]:
    messages.append({"role": "user", "content": f"Viết chương: {chuong}"})
    response = client.messages.create(model=MODEL, max_tokens=8000, messages=messages)
    messages.append({"role": "assistant", "content": response.content})
```

Chủ đề: Subagent
</details>

### Câu 16

Khi có sự cố mạng, bốn việc đầu luôn giống nhau: lấy log, kiểm tra cấu hình, ping thiết bị, tạo phiếu. Sau đó việc tìm nguyên nhân phải tuỳ vào những gì vừa thấy. Thiết kế nào phù hợp nhất?

- **A.** Một workflow cố định gồm bốn việc đầu và mười bước điều tra viết sẵn cho mọi sự cố.
- **B.** Code chạy bốn việc cố định, rồi một agent có giới hạn số lượt điều tra tiếp.
- **C.** Một agent làm toàn bộ từ đầu đến cuối, tự chọn thứ tự cho cả bốn việc ban đầu.
- **D.** Bốn subagent làm bốn việc đầu, mỗi con tự điều tra nguyên nhân theo dữ liệu của riêng nó.

<details><summary>Đáp án</summary>

**B.** Phần biết trước để code lo, phần không đoán được mới cần agent. Đây là thiết kế lai.

Bẫy: Mỗi subagent chỉ thấy một mảnh dữ liệu nên không con nào có đủ để kết luận.

**Ví dụ:**

```python
async def xu_ly_su_co(thiet_bi):
    # Phần biết trước: code chạy, lần nào cũng đủ bốn việc
    log = lay_log(thiet_bi)
    cau_hinh = kiem_tra_cau_hinh(thiet_bi)
    ping = ping_thiet_bi(thiet_bi)
    tao_phieu(thiet_bi)

    # Phần không đoán trước được: agent tự điều tra, tối đa 20 lượt
    async for message in query(
        prompt=f"Tìm nguyên nhân sự cố.\nLog: {log}\nCấu hình: {cau_hinh}\nPing: {ping}",
        options=ClaudeAgentOptions(allowed_tools=["Read", "Grep"], max_turns=20),
    ):
        print(message)
```

Chủ đề: Kiến trúc
</details>

### Câu 17

Agent kiểm toán chỉ có năm tool `Read`, `Grep`, `Write`, `Edit`, `Bash`. Nó chạy ban đêm với `allowed_tools=["Read", "Grep"]` và `permission_mode="bypassPermissions"`. Sáng ra đội thấy nó đã sửa vài file. Thay đổi nào ngăn việc này chắc chắn nhất?

- **A.** Rút `allowed_tools` còn `["Read"]`, vì danh sách càng ngắn thì agent càng ít quyền.
- **B.** Thêm `can_use_tool` từ chối `Write`, `Edit` và `Bash`, vì callback xét mọi lệnh gọi tool.
- **C.** Đặt `disallowed_tools=["Write", "Edit", "Bash"]`, vì lệnh cấm đúng ở mọi mode.
- **D.** Thêm câu "bạn chỉ được đọc" vào đầu system prompt, vì agent đọc nó ở mỗi lượt.

<details><summary>Đáp án</summary>

**C.** `allowed_tools` là danh sách duyệt sẵn, không phải giới hạn. Muốn cấm thì dùng `disallowed_tools`. Nếu agent có thêm tool ghi khác, như `NotebookEdit` hay tool MCP, thì phải cấm cả chúng.

Bẫy: Với `bypassPermissions`, lệnh được duyệt trước khi tới `can_use_tool`.

**Ví dụ:**

```python
# SAI: allowed_tools chỉ là "khỏi hỏi", không phải "chỉ được dùng"
options = ClaudeAgentOptions(
    allowed_tools=["Read", "Grep"],
    permission_mode="bypassPermissions",  # Write, Edit, Bash vẫn chạy được
)

# ĐÚNG: cấm thẳng, mode nào cũng có hiệu lực
options = ClaudeAgentOptions(
    allowed_tools=["Read", "Grep"],
    disallowed_tools=["Write", "Edit", "Bash"],
    permission_mode="bypassPermissions",
)
```

Chủ đề: Quyền và hook
</details>

## Phần 2: câu 18 đến 34

### Câu 18

Subagent rà soát phải chỉ đọc, nhưng trace cho thấy nó đã sửa file. Định nghĩa của nó không có trường `tools`. Agent chính vẫn cần quyền sửa file. Thay đổi nào chắc chắn nhất?

- **A.** Gắn hook `PostToolUse` ghi lại mọi lần subagent sửa file để hoàn tác.
- **B.** Đưa `Edit` và `Write` vào `disallowed_tools` ở options của cả phiên.
- **C.** Đặt `tools` trong định nghĩa subagent thành `Read`, `Grep`, `Glob`.
- **D.** Viết "tuyệt đối không sửa file" lên đầu `prompt` của subagent.

<details><summary>Đáp án</summary>

**C.** Bỏ trống `tools` là thừa hưởng tool của agent chính. Khai báo danh sách đọc thì subagent không còn tool để sửa.

Bẫy: `disallowed_tools` ở cấp phiên cấm luôn agent chính, trái với ràng buộc trong đề.

**Ví dụ:**

```python
ra_soat = AgentDefinition(
    description="Rà soát code và liệt kê vấn đề. Dùng sau khi sửa code xong.",
    prompt="Bạn rà soát code. Liệt kê từng vấn đề kèm tên file và số dòng.",
    tools=["Read", "Grep", "Glob"],       # bỏ trống dòng này = thừa hưởng cả Edit, Bash
)
options = ClaudeAgentOptions(
    allowed_tools=["Read", "Edit", "Agent"],      # agent chính vẫn sửa được file
    agents={"ra-soat": ra_soat},
)
```

Chủ đề: Subagent
</details>

### Câu 19

Một server chat phục vụ nhiều khách và dùng `continue_conversation=True` cho mọi tin nhắn. Đôi khi khách A nhận câu trả lời nhắc tới đơn hàng của khách B. Cách sửa trực tiếp nhất là gì?

- **A.** Ghi tên khách vào đầu mỗi tin nhắn, để model biết đang nói chuyện với ai.
- **B.** Lưu `session_id` theo từng khách và truyền nó vào `resume` ở tin nhắn kế tiếp.
- **C.** Giữ `continue_conversation=True` và thêm `fork_session=True` để tách từng khách.
- **D.** Dùng hook `PreCompact` lưu transcript của từng khách ra một file riêng.

<details><summary>Đáp án</summary>

**B.** `continue_conversation` mở session **gần nhất** trong thư mục, và với nhiều khách thì đó thường là của người khác.

Bẫy: Fork từ nhầm session thì bản sao vẫn chứa hội thoại của khách khác.

**Ví dụ:**

```python
async def tra_loi(khach_id, tin_nhan):
    options = ClaudeAgentOptions(
        # SAI: continue_conversation=True   -> mở phiên gần nhất, có thể của khách khác
        resume=db.lay_phien(khach_id),    # ĐÚNG: phiên của chính khách này (None nếu mới)
    )
    async for message in query(prompt=tin_nhan, options=options):
        if isinstance(message, ResultMessage):
            db.luu_phien(khach_id, message.session_id)
            return message.result
```

Chủ đề: Session
</details>

### Câu 20

Một công cụ nhận yêu cầu như "đổi định dạng ngày trong toàn hệ thống". Mỗi yêu cầu đụng tới số file và loại việc khác nhau, chỉ biết được sau khi đọc code. Các phần việc sửa độc lập với nhau. Thiết kế nào phù hợp nhất?

- **A.** Một lần gọi duy nhất, gửi toàn bộ mã nguồn kèm yêu cầu trong cùng một prompt.
- **B.** Một workflow gồm năm bước sửa file cố định, áp dụng như nhau cho mọi yêu cầu gửi tới.
- **C.** Một bộ phân loại chuyển mỗi yêu cầu tới một trong ba prompt đã viết sẵn.
- **D.** Một orchestrator đọc code, chia việc theo từng yêu cầu cho các worker, rồi gộp lại.

<details><summary>Đáp án</summary>

**D.** Danh sách việc chỉ có sau khi đọc code, nên phải để model chia việc lúc chạy. Đây là mẫu **orchestrator-workers**.

Bẫy: Parallelization cũng chạy song song, nhưng ở đó **code** đã biết trước các phần. Routing thì chỉ chọn một nhánh có sẵn.

**Ví dụ:**

```python
async def xu_ly(yeu_cau):
    # Orchestrator: một lần gọi Claude, đọc code rồi trả về danh sách việc.
    # Yêu cầu này có thể ra 2 việc, yêu cầu khác ra 15 việc.
    cac_viec = await lap_ke_hoach(yeu_cau)

    # Workers: mỗi việc một lần gọi Claude riêng, chạy song song
    ket_qua = await asyncio.gather(*(lam_viec(v) for v in cac_viec))

    return await gop_ket_qua(yeu_cau, ket_qua)
```

Chủ đề: Kiến trúc
</details>

### Câu 21

Agent chuyển đổi 150 file cấu hình trong một phiên dài. Sau mỗi `compact_boundary`, nó làm lại vài file đã xong. Thay đổi nào khắc phục trực tiếp nhất?

- **A.** Cho agent ghi checklist trên đĩa sau mỗi file, và đọc lại trước file kế.
- **B.** Chuyển sang model có context lớn hơn, để phiên chạm ngưỡng tóm tắt muộn hơn.
- **C.** Dùng hook `PreCompact` lưu toàn bộ transcript, để không chi tiết nào bị mất khi tóm tắt.
- **D.** Hạ ngưỡng compact, để việc tóm tắt diễn ra thường xuyên hơn với ít nội dung hơn.

<details><summary>Đáp án</summary>

**A.** Compact đổi hội thoại nhưng không đổi đĩa. Tiến độ phải nằm ở nơi agent đọc lại được.

Bẫy: Bản lưu của `PreCompact` nằm ngoài context, nên agent không biết tới nó.

**Ví dụ:**

```markdown
<!-- File tien_do.md nằm trên đĩa, agent tự cập nhật -->
- [x] config/app.yaml
- [x] config/db.yaml
- [ ] config/cache.yaml      <- context vừa bị tóm tắt? Đọc file này là biết làm tiếp từ đâu
- [ ] config/queue.yaml

<!-- Lời dặn trong prompt -->
Trước mỗi file: đọc tien_do.md và chọn dòng chưa đánh dấu đầu tiên.
Sau mỗi file: đánh dấu [x] vào dòng đó rồi mới làm file kế tiếp.
```

Chủ đề: Session
</details>

### Câu 22

Đội marketing dịch slogan theo tiêu chí rõ ràng: tối đa tám từ, giữ đúng ý, không nhắc tên đối thủ. Bản đầu thường trượt một tiêu chí, nhưng khi được góp ý cụ thể thì bản sau tốt lên rõ rệt. Thiết kế nào phù hợp nhất?

- **A.** Một lần gọi viết, một lần gọi khác chấm và góp ý, lặp tối đa ba vòng.
- **B.** Một bộ phân loại chuyển slogan tới prompt riêng theo từng ngôn ngữ đích.
- **C.** Một lần gọi viết mười bản, rồi lấy ngẫu nhiên một bản để giữ sự đa dạng.
- **D.** Một lần gọi viết, rồi lặp lại tới khi chính nó nói rằng bản dịch đã hoàn hảo.

<details><summary>Đáp án</summary>

**A.** Có tiêu chí rõ và góp ý thật sự giúp bản sau tốt hơn: đúng điều kiện của mẫu **evaluator-optimizer**.

Bẫy: Lặp tới khi "hoàn hảo" vừa không có trần, vừa để model tự chấm bài của mình.

**Ví dụ:**

```python
ban_dich, gop_y = "", ""
for vong in range(3):                             # trần cứng: tối đa ba vòng
    ban_dich = viet(slogan, gop_y)                # lần gọi 1: người viết
    ket_qua = cham(slogan, ban_dich, TIEU_CHI)    # lần gọi 2: người chấm, prompt riêng
    if ket_qua.dat:
        break
    gop_y = ket_qua.gop_y                         # ví dụ "Dài 11 từ, tối đa là 8"
else:
    chuyen_nguoi_duyet(ban_dich)                  # hết ba vòng vẫn chưa đạt
```

Chủ đề: Kiến trúc
</details>

### Câu 23

Một agent nghiên cứu chạy chín giờ và tìm đi tìm lại cùng vài từ khoá. System prompt ghi "tìm tới khi chắc chắn tuyệt đối", và options không có giới hạn nào. **Chọn hai** thay đổi khắc phục trực tiếp nhất.

- **A.** Thay câu đó bằng điều kiện dừng cụ thể, ví dụ ba nguồn độc lập cho mỗi kết luận.
- **B.** Chuyển sang model có context lớn hơn để nó nhớ các từ khoá đã tìm.
- **C.** Gửi cảnh báo cho đội khi một lần chạy vượt quá tám giờ.
- **D.** Thêm một subagent tìm kiếm song song để tìm được nhiều nguồn hơn.
- **E.** Đặt `max_turns` và `max_budget_usd` cho mỗi lần chạy.

<details><summary>Đáp án</summary>

**A và E.** Một lỗi nằm ở chỉ dẫn không thể thoả mãn, một lỗi nằm ở chỗ thiếu trần cứng.

Bẫy: Cảnh báo ở giờ thứ tám không dừng được gì, và tiền đã tiêu gần hết.

**Ví dụ:**

```python
options = ClaudeAgentOptions(
    # Điều kiện dừng mà agent đạt được
    system_prompt="Mỗi kết luận cần ba nguồn độc lập. Đủ ba nguồn thì dừng tìm và viết báo cáo.",
    # Trần cứng, do SDK giữ, phòng khi agent vẫn không dừng
    max_turns=40,
    max_budget_usd=5.0,
)
```

Chủ đề: Vòng lặp và lỗi tool
</details>

### Câu 24

Đội có ba tool nghiệp vụ tự viết, chạy trên máy chủ của mình. Họ không cần tool đọc file hay `Bash`, và chỉ muốn khỏi phải tự viết vòng lặp gọi tool. Lựa chọn nào gọn nhất?

- **A.** Message Batches API, vì nó tự chạy tool rồi trả về kết quả cuối cùng.
- **B.** Claude Agent SDK, vì chỉ thư viện này mới tự chạy vòng lặp tool.
- **C.** Tool Runner trong SDK `anthropic`, vì nó chạy vòng lặp cho hàm bạn đăng ký.
- **D.** Managed Agents, vì tool tự viết phải chạy trong sandbox của Anthropic.

<details><summary>Đáp án</summary>

**C.** Tool Runner chạy vòng lặp cho các tool **bạn** định nghĩa và không mang theo thứ gì khác.

Bẫy: Agent SDK cũng chạy được, nhưng nó là cả bộ harness của Claude Code: tool file, `Bash`, quyền, session. Ở đây không cần tới.

**Ví dụ:**

```python
@beta_tool
def tra_ton_kho(ma_hang: str) -> str:
    """Tra số lượng còn trong kho theo mã hàng."""
    return str(kho.dem(ma_hang))

runner = client.beta.messages.tool_runner(        # SDK lo vòng lặp gọi tool
    model=MODEL,
    max_tokens=4000,
    tools=[tra_ton_kho],
    messages=[{"role": "user", "content": "Mã A12 còn bao nhiêu?"}],
)
print(lay_chu(runner.until_done()))
```

Chủ đề: Kiến trúc
</details>

### Câu 25

Một job duyệt 200 hồ sơ vay trong cùng một session. Quyết định của các hồ sơ về sau nhắc tới thu nhập của người ở hồ sơ trước. Thay đổi nào khắc phục trực tiếp nhất?

- **A.** Mở session mới cho mỗi hồ sơ, và để code lặp qua danh sách.
- **B.** Thêm một bước để agent đọc lại quyết định và tìm chi tiết bị lẫn.
- **C.** Compact sau mỗi hồ sơ, để chỉ còn bản tóm tắt ngắn của hồ sơ trước.
- **D.** Dặn trong system prompt rằng chỉ dùng dữ liệu của hồ sơ hiện tại.

<details><summary>Đáp án</summary>

**A.** Các hồ sơ độc lập với nhau, nên không có lý do gì để chúng dùng chung context.

Bẫy: Bản tóm tắt vẫn mang thông tin của hồ sơ trước sang hồ sơ sau.

**Ví dụ:**

```python
async def duyet_tat_ca(danh_sach):
    for ho_so in danh_sach:               # code giữ danh sách, không phải model
        # Mỗi lần gọi query() là một session mới, không biết gì về hồ sơ trước
        async for message in query(prompt=f"Duyệt hồ sơ sau:\n{ho_so.noi_dung}"):
            if isinstance(message, ResultMessage):
                luu_quyet_dinh(ho_so.ma, message.result)
```

Chủ đề: Session
</details>

### Câu 26

Nhân viên chi nhánh chỉ được xem tồn kho của chi nhánh mình. Trace cho thấy model đôi khi truyền `branch_id` của nơi khác vào tool tra cứu. Cách nào ngăn chắc chắn nhất?

- **A.** Hook `PreToolUse` ghi đè `branch_id` bằng giá trị lấy từ phiên đăng nhập.
- **B.** Hook `PreToolUse` trả `ask`, để nhân viên xác nhận `branch_id` trước mỗi lần tra.
- **C.** Hook `UserPromptSubmit` chèn `branch_id` đúng vào đầu mỗi tin nhắn của nhân viên.
- **D.** Hook `PreToolUse` ghi đè `branch_id` bằng giá trị nhân viên nêu trong câu hỏi.

<details><summary>Đáp án</summary>

**A.** Giá trị quyết định quyền truy cập phải do **code** lấy từ nguồn tin cậy, qua `updatedInput`.

Bẫy: Câu hỏi là do nhân viên gõ, nên họ ghi chi nhánh nào cũng được. Chèn vào prompt thì model vẫn có thể truyền sai.

**Ví dụ:**

```python
def tao_hook(chi_nhanh_dang_nhap):        # lấy từ phiên đăng nhập, không từ câu hỏi
    async def ep_chi_nhanh(input_data, tool_use_id, context):
        return {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "allow",
                # Giữ các tham số cũ, chỉ ghi đè branch_id
                "updatedInput": {
                    **input_data["tool_input"],
                    "branch_id": chi_nhanh_dang_nhap,
                },
            }
        }
    return ep_chi_nhanh

options = ClaudeAgentOptions(hooks={"PreToolUse": [
    # Chỉ gắn cho đúng tool tra cứu, vì "allow" duyệt luôn lệnh gọi
    HookMatcher(matcher="mcp__kho__tra_ton_kho", hooks=[tao_hook("HN01")]),
]})
# Model truyền branch_id="HN02", nhưng tool vẫn nhận "HN01"
```

Chủ đề: Quyền và hook
</details>

### Câu 27

Một công ty logistics yêu cầu lệnh phải chạy và file phải được lưu trên máy chủ nội bộ. Đội không muốn tự host tiến trình chạy vòng lặp agent, và chấp nhận để nội dung tool cùng lịch sử phiên đi qua Anthropic. Lựa chọn nào phù hợp nhất?

- **A.** Managed Agents với sandbox của Anthropic, và mã hoá file trước khi tải lên.
- **B.** Managed Agents với self-hosted sandbox chạy trên máy chủ của công ty.
- **C.** Agent SDK chạy trên máy chủ công ty, transcript ghi vào ổ đĩa nội bộ.
- **D.** Messages API với vòng lặp tool do đội tự viết và chạy trên máy chủ công ty.

<details><summary>Đáp án</summary>

**B.** Tách hai câu hỏi: **vòng lặp** ở đâu và **lệnh, file** chạy ở đâu. Ở đây vòng lặp để Anthropic lo, còn sandbox ở nhà.

Bẫy: Agent SDK và vòng lặp tự viết đều giữ dữ liệu ở nhà, nhưng đội phải tự host vòng lặp. Chọn chúng khi lịch sử phiên cũng không được lưu ở Anthropic.

**Ví dụ:**

```python
# Vòng lặp agent chạy ở Anthropic, còn lệnh và file nằm ở máy của công ty
moi_truong = client.beta.environments.create(
    name="may-chu-noi-bo",
    config={"type": "self_hosted"},       # thay vì sandbox của Anthropic
)
phien = client.beta.sessions.create(
    agent=AGENT_ID,
    environment_id=moi_truong.id,
)
# Trên máy chủ công ty có một "worker" luôn chạy: nhận lệnh, thực thi tại chỗ,
# rồi gửi kết quả về cho Claude.
```

Chủ đề: Kiến trúc
</details>

### Câu 28

Quy định yêu cầu có đúng một bản ghi cho mỗi SMS **đã gửi thành công**. Hiện model được dặn gọi tool ghi log sau khi gửi, nhưng thỉnh thoảng quên. Cách nào đáng tin cậy nhất?

- **A.** Hook `PreToolUse` khớp với tool gửi SMS, ghi bản ghi trước khi tin nhắn được gửi.
- **B.** Một subagent chuyên ghi log, có mô tả rằng hãy dùng nó sau mỗi lần gửi SMS.
- **C.** Hook `Stop` yêu cầu model liệt kê các SMS đã gửi trong phiên rồi ghi lại từng cái.
- **D.** Hook `PostToolUse` khớp với tool gửi SMS, ghi từ kết quả của tool.

<details><summary>Đáp án</summary>

**D.** Cần ghi việc **đã xong**, nên `PostToolUse` đúng chỗ. Code ghi nên không phụ thuộc trí nhớ của model.

Bẫy: `PreToolUse` ghi cả những lần gửi thất bại. Đây là trường hợp ngược với các câu "ngăn chặn".

**Ví dụ:**

```python
async def ghi_sms(input_data, tool_use_id, context):
    # Chạy SAU khi tool gửi thành công, nên không ghi nhầm lần gửi hỏng
    luu_ban_ghi(
        nguoi_nhan=input_data["tool_input"]["so_dien_thoai"],
        ket_qua=input_data["tool_response"],
    )
    return {}

options = ClaudeAgentOptions(
    hooks={"PostToolUse": [HookMatcher(matcher="mcp__sms__send", hooks=[ghi_sms])]},
)
```

Chủ đề: Quyền và hook
</details>

### Câu 29

Một tổng đài nhận ba loại câu hỏi, mỗi loại có quy trình riêng. Prompt chung ngày càng dài, và mỗi lần sửa cho loại này thì loại kia trả lời tệ đi. Mẫu thiết kế nào phù hợp nhất?

- **A.** Giữ prompt chung và chuyển sang model lớn hơn, để nó theo được nhiều quy tắc cùng lúc.
- **B.** Phân loại câu hỏi trước, rồi chuyển sang prompt và bộ tool viết riêng cho loại đó.
- **C.** Chạy cả ba prompt song song cho mỗi câu hỏi, rồi lấy câu trả lời đầy đủ nhất.
- **D.** Nối ba prompt thành một chuỗi, để mọi câu hỏi lần lượt đi qua cả ba quy trình.

<details><summary>Đáp án</summary>

**B.** Các loại đầu vào tách bạch và cần xử lý khác nhau là dấu hiệu của **routing**. Sửa một nhánh không ảnh hưởng nhánh khác.

Bẫy: Chạy song song tốn gấp ba mà hai phần ba kết quả là sai quy trình.

**Ví dụ:**

```python
# Mỗi loại câu hỏi có prompt và bộ tool riêng
QUY_TRINH = {
    "hoan_tien": {"system": "Bạn xử lý hoàn tiền...", "tools": [tool_tra_don]},
    "ky_thuat":  {"system": "Bạn sửa lỗi kỹ thuật...", "tools": [tool_tra_loi]},
    "tai_khoan": {"system": "Bạn hỗ trợ tài khoản...", "tools": [tool_tra_khach]},
}

loai = phan_loai(cau_hoi)                 # gọi Claude lần 1, trả về ví dụ "hoan_tien"
response = client.messages.create(        # gọi Claude lần 2, chỉ với quy trình đúng loại
    model=MODEL,
    max_tokens=2000,
    messages=[{"role": "user", "content": cau_hoi}],
    **QUY_TRINH[loai],
)
```

Chủ đề: Kiến trúc
</details>

### Câu 30

Hook `PreToolUse` hỏi dịch vụ hạn mức trước mỗi lệnh chuyển khoản. Khi dịch vụ đó sập, hook ném lỗi, log có `hook_callback_failed`, nhưng tiền vẫn được chuyển. Thay đổi nào khắc phục trực tiếp nhất?

- **A.** Thêm hook `PostToolUse` cảnh báo mỗi khi có chuyển khoản chưa được duyệt.
- **B.** Thử lại dịch vụ hạn mức ba lần có backoff trước khi hook ném lỗi.
- **C.** Đặt `on_failure="block"` trên `HookMatcher`, để hook hỏng thì lệnh bị chặn.
- **D.** Tăng thời gian chờ của hook, để dịch vụ hạn mức kịp phản hồi.

<details><summary>Đáp án</summary>

**C.** Mặc định hook lỗi thì hành động vẫn đi tiếp. Hook dùng để gác cổng phải chặn khi chính nó hỏng.

Bẫy: Retry chỉ giảm số lần xảy ra. Dịch vụ sập lâu hơn ba lần thử thì tiền vẫn đi.

**Ví dụ:**

```python
async def kiem_tra_han_muc(input_data, tool_use_id, context):
    han_muc = await hoi_dich_vu_han_muc()         # dịch vụ sập thì dòng này ném lỗi
    if input_data["tool_input"]["so_tien"] > han_muc:
        return tu_choi("Vượt hạn mức")
    return {}

HookMatcher(
    matcher="mcp__bank__transfer",
    hooks=[kiem_tra_han_muc],
    on_failure="block",                   # hook ném lỗi thì chặn. Mặc định là cho qua!
)
```

Chủ đề: Quyền và hook
</details>

### Câu 31

Khi hệ thống kho quá tải, tool tra tồn kho trả về danh sách rỗng. Agent liền báo khách là sản phẩm đã hết hàng. Tool nên trả về gì?

- **A.** `tool_result` với `is_error: true` và nội dung "Kho quá tải, chưa rõ tồn kho, thử lại sau".
- **B.** Danh sách rỗng, nhưng chỉ sau khi hàm xử lý đã tự thử lại năm lần có backoff.
- **C.** Danh sách rỗng như cũ, kèm lời dặn trong system prompt rằng rỗng có thể là lỗi.
- **D.** `tool_result` với `is_error: true` và nội dung "E-5031", để log ngắn gọn và dễ thống kê.

<details><summary>Đáp án</summary>

**A.** Model chỉ biết những gì tool nói. Lỗi phải được báo là lỗi, bằng lời model hiểu và hành động được.

Bẫy: Mã lỗi trần cho biết có lỗi nhưng không cho biết phải làm gì.

**Ví dụ:**

```python
def tra_ton_kho(tool_use_id, ma_hang):
    try:
        noi_dung, loi = str(kho.tim(ma_hang)), False
    except TimeoutError:
        # Nói rõ là LỖI, và nên làm gì tiếp
        noi_dung, loi = "Kho quá tải, chưa rõ tồn kho, thử lại sau", True

    return {
        "type": "tool_result",
        "tool_use_id": tool_use_id,
        "content": noi_dung,
        "is_error": loi,
    }
```

Chủ đề: Vòng lặp và lỗi tool
</details>

### Câu 32

Hook `PreToolUse` khai báo trong `.claude/settings.json` gọi một script kiểm tra lệnh `rm`. Script phát hiện đúng, in "Bị cấm" ra stderr rồi `exit 1`, nhưng lệnh vẫn chạy. Hook không đặt `onFailure`. Cách sửa trực tiếp nhất là gì?

- **A.** Tăng thời gian chờ của hook, để script kịp chặn trước khi lệnh chạy.
- **B.** In "Bị cấm" ra stdout thay cho stderr, để Claude đọc được lý do.
- **C.** Đổi sự kiện sang `PostToolUse`, để script biết rõ lệnh đã làm gì.
- **D.** Đổi `exit 1` thành `exit 2`, mã báo cho Claude Code chặn lệnh này.

<details><summary>Đáp án</summary>

**D.** Với hook dạng lệnh shell, chỉ **exit 2** mới chặn. Mã khác, gồm cả exit 1, bị coi là lỗi của script và lệnh vẫn đi tiếp.

Bẫy: Exit 1 là mã lỗi quen thuộc ở mọi nơi khác, nên rất dễ tưởng nó cũng chặn.

**Ví dụ:**

```bash
#!/bin/bash
# Claude Code gửi thông tin lệnh gọi vào stdin dưới dạng JSON
lenh=$(jq -r '.tool_input.command')

# Kiểm tra đơn giản để minh hoạ: "rm -fr" vẫn lọt, đừng dùng làm bộ lọc thật
if [[ "$lenh" == *"rm -rf"* ]]; then
  echo "Bị cấm: không được xoá cả thư mục" >&2   # lý do, Claude đọc được
  exit 2                                         # 2 = CHẶN. Dùng 1 thì lệnh vẫn chạy!
fi
exit 0                                           # 0 = không có ý kiến
```

Chủ đề: Quyền và hook
</details>

### Câu 33

Agent chính biết ba tiêu chí chọn nhà cung cấp, nhưng các subagent toàn trả về báo giá không đúng tiêu chí. Prompt giao việc chỉ ghi: "Xem báo giá của công ty X". Thay đổi nào khắc phục trực tiếp nhất?

- **A.** Cho agent chính ghi ba tiêu chí vào prompt giao việc của từng subagent.
- **B.** Tăng `maxTurns` của subagent, để nó có đủ lượt tự tìm ra các tiêu chí.
- **C.** Chuyển subagent sang model lớn hơn, để nó suy ra điều agent chính muốn.
- **D.** Ghi ba tiêu chí vào system prompt của agent chính, để subagent thừa hưởng.

<details><summary>Đáp án</summary>

**A.** Subagent không thấy hội thoại hay system prompt của agent chính. Thứ gì không viết vào prompt giao việc thì nó không biết.

Bẫy: Đây là lỗi **thiếu thông tin**, nên sửa prompt là đúng.

**Ví dụ:**

```text
SAI: subagent không biết "đúng" là thế nào
  Xem báo giá của công ty X.

ĐÚNG: prompt giao việc tự nó đã đủ thông tin
  Xem báo giá của công ty X. Chỉ nhận báo giá đạt cả ba tiêu chí:
  1. Giao hàng trong 7 ngày.
  2. Bảo hành từ 24 tháng.
  3. Đơn giá dưới 500.000 đồng.
  Trả về: tên gói, đơn giá, và đạt hay không đạt từng tiêu chí.
```

Chủ đề: Subagent
</details>

### Câu 34

Trang web theo dõi một session Managed Agents. Wifi rớt 40 giây, trang mở lại luồng event và chạy tiếp, nhưng thiếu mất hai bước agent đã làm lúc rớt mạng. Cách sửa nào đúng?

- **A.** Nhắn agent "nhắc lại những gì vừa làm", rồi hiện câu trả lời đó.
- **B.** Tạo session mới và gửi lại yêu cầu, để agent làm lại các bước thiếu.
- **C.** Mở luồng mới, liệt kê lịch sử event, rồi bỏ qua event trùng `id`.
- **D.** Mở luồng mới và chờ, vì luồng sẽ phát lại từ event đầu tiên.

<details><summary>Đáp án</summary>

**C.** Luồng chỉ phát event xảy ra **sau khi** nó mở. Phần cũ vẫn nằm trong lịch sử ở phía server. Mở luồng trước rồi mới đọc lịch sử thì không có khoảng hở.

Bẫy: Nhờ agent kể lại thì ra một bản tóm tắt, không phải đúng các event đã mất.

**Ví dụ:**

```python
da_hien = set()                                  # id các event đã hiện, giữ qua lần rớt mạng

def hien_mot_lan(ev):
    if ev.id not in da_hien:
        da_hien.add(ev.id)
        hien_len_trang(ev)

def ket_noi_lai(session_id):
    with client.beta.sessions.events.stream(session_id) as luong:     # 1. mở luồng trước
        for ev in client.beta.sessions.events.list(session_id):       # 2. bù phần đã lỡ
            hien_mot_lan(ev)
        for ev in luong:                                              # 3. nghe tiếp
            hien_mot_lan(ev)
```

Chủ đề: Managed Agents
</details>

## Phần 3: câu 35 đến 42

### Câu 35

Một bệnh viện muốn agent chạy nhiều giờ để đối chiếu hồ sơ. Quy định cấm lưu nội dung phiên làm việc ở nhà cung cấp bên ngoài, còn từng lượt gọi model thì đã được duyệt. Đội có người vận hành máy chủ. Lựa chọn nào phù hợp?

- **A.** Claude Agent SDK trên máy chủ của bệnh viện, transcript lưu trong kho nội bộ.
- **B.** Managed Agents với sandbox trên cloud, rồi xoá session ngay sau mỗi lần chạy.
- **C.** Managed Agents với self-hosted sandbox, vì lệnh và file đều ở trong bệnh viện.
- **D.** Managed Agents với memory store `read_only`, để agent không ghi hồ sơ ra ngoài.

<details><summary>Đáp án</summary>

**A.** Chỗ quyết định là **lịch sử phiên**. Trong ba lựa chọn Managed Agents ở đây, vòng lặp và lịch sử đều do Anthropic giữ, kể cả khi sandbox đặt ở nhà.

Bẫy: Self-hosted sandbox là đáp án đúng khi đề chỉ đòi lệnh và file ở nhà. Xoá sau khi chạy nghĩa là đã lưu rồi mới xoá.

**Ví dụ:**

```python
# Nơi lưu từng thứ:
#                                     lệnh, file        lịch sử phiên
#   Managed Agents, sandbox cloud     Anthropic         Anthropic
#   Managed Agents, self-hosted       bệnh viện         Anthropic   <- vẫn vướng quy định
#   Claude Agent SDK                  bệnh viện         bệnh viện   <- ĐÚNG

options = ClaudeAgentOptions(
    cwd="/du-lieu/doi-chieu",
    allowed_tools=["Read", "Grep", "Glob"],
    session_store=kho_transcript_noi_bo,         # kho do bạn viết, đặt trong bệnh viện
    max_turns=200,
)
```

Chủ đề: Kiến trúc
</details>

### Câu 36

Đội đặt skill `bao-cao-thue` đúng chỗ trong `.claude/skills/`, và SDK có liệt kê skill này lúc khởi động. Options có `tools=["Read", "Grep", "Bash"]`. Claude không bao giờ dùng skill, kể cả khi được yêu cầu rõ. Sửa gì trước?

- **A.** Chép nội dung skill vào system prompt.
- **B.** Viết lại `description` của skill cho rõ hơn.
- **C.** Thêm `"Skill"` vào danh sách `tools`.
- **D.** Giữ nguyên `tools`, thêm `allowed_tools=["Skill"]`.

<details><summary>Đáp án</summary>

**C.** Tự liệt kê `tools` là chọn đúng những tool Claude nhìn thấy. Thiếu `Skill` thì skill đã nạp cũng không có cách gọi.

Bẫy: `description` mơ hồ là lỗi hay gặp, nhưng ở đó skill **thỉnh thoảng** vẫn được gọi. `allowed_tools` chỉ duyệt sẵn, không đưa lại được tool mà `tools` đã bỏ ra.

**Ví dụ:**

```python
# SAI: chỉ ba tool này tồn tại với Claude, không có cách nào gọi skill
options = ClaudeAgentOptions(tools=["Read", "Grep", "Bash"])

# VẪN SAI: allowed_tools chỉ duyệt sẵn, không thêm tool vào danh sách
options = ClaudeAgentOptions(tools=["Read", "Grep", "Bash"], allowed_tools=["Skill"])

# ĐÚNG
options = ClaudeAgentOptions(tools=["Read", "Grep", "Bash", "Skill"])
```

Chủ đề: Tool và skill
</details>

### Câu 37

Dự án có bốn subagent, đều chưa khai báo model và chạy theo model của agent chính. Riêng `tim-file` chỉ dò tên file nên muốn chạy trên Haiku. Ba con kia phải giữ nguyên. Cách nào đúng?

- **A.** Chuyển agent chính sang Haiku, để `tim-file` theo cùng.
- **B.** Đặt `model: haiku` trong định nghĩa của `tim-file`.
- **C.** Viết vào prompt của `tim-file`: "hãy chạy trên Haiku".
- **D.** Đặt biến `CLAUDE_CODE_SUBAGENT_MODEL` thành `haiku`.

<details><summary>Đáp án</summary>

**B.** Trường `model` chỉ tác động lên đúng subagent khai báo nó.

Bẫy: Biến môi trường áp cho **mọi** subagent chưa khai báo model, nên ba con kia cũng đổi theo.

**Ví dụ:**

```markdown
---
name: tim-file
description: Tìm file theo tên hoặc mẫu tên. Dùng khi chỉ cần biết file nằm ở đâu.
tools: Glob, Grep
model: haiku
---
Trả về danh sách đường dẫn, không giải thích.
```

Chủ đề: Subagent
</details>

### Câu 38

App Python dùng Claude Agent SDK để đọc báo cáo trong thư mục. Giờ agent cần thêm hai hàm có sẵn trong app: `lay_ty_gia` và `luu_du_bao`. Chỉ app này dùng chúng. Cách nào gọn nhất?

- **A.** Viết một MCP server HTTP riêng chứa hai hàm, rồi triển khai lên máy chủ khác.
- **B.** Bỏ Agent SDK, tự viết vòng lặp Messages API để đăng ký được hai hàm.
- **C.** Mô tả hai hàm trong `CLAUDE.md`, để Claude biết tên và tự gọi khi cần.
- **D.** Bọc hai hàm bằng `@tool` và `create_sdk_mcp_server`, chạy ngay trong app.

<details><summary>Đáp án</summary>

**D.** Server trong process gọi thẳng hàm Python, và SDK vẫn lo vòng lặp, session, `tool_result`.

Bẫy: MCP server chạy riêng đáng công khi **nhiều app** cùng dùng. Mô tả bằng chữ không tạo ra tool nào để gọi.

**Ví dụ:**

```python
from claude_agent_sdk import ClaudeAgentOptions, create_sdk_mcp_server, tool

@tool("lay_ty_gia", "Lấy tỷ giá hôm nay của một loại tiền, ví dụ USD", {"ma_tien": str})
async def tool_ty_gia(args):
    gia = lay_ty_gia(args["ma_tien"])            # hàm có sẵn trong app
    return {"content": [{"type": "text", "text": f"{gia} đồng"}]}

@tool("luu_du_bao", "Lưu một dự báo vào hệ thống", {"noi_dung": str})
async def tool_luu(args):
    luu_du_bao(args["noi_dung"])
    return {"content": [{"type": "text", "text": "Đã lưu"}]}

options = ClaudeAgentOptions(
    mcp_servers={"taichinh": create_sdk_mcp_server("taichinh", tools=[tool_ty_gia, tool_luu])},
    allowed_tools=["Read", "mcp__taichinh__lay_ty_gia", "mcp__taichinh__luu_du_bao"],
)
```

Chủ đề: Tool và skill
</details>

### Câu 39

MCP server `nhansu` có 14 tool và sẽ còn thêm. Quy định: mỗi lệnh gọi tới server này phải qua một hook `PreToolUse` kiểm tra. Hook đang có matcher `mcp__nhansu` và chưa từng chạy. Matcher nào đúng?

- **A.** `mcp__nhansu__xem_luong|mcp__nhansu__sua_luong`
- **B.** `nhansu`
- **C.** `.mcp.json`
- **D.** `mcp__nhansu__.*`

<details><summary>Đáp án</summary>

**D.** Có `.*` thì matcher được hiểu là regex, nên khớp mọi tool của server, kể cả tool thêm sau này.

Bẫy: Chỉ gồm chữ, số và `_` thì matcher phải trùng **cả tên**, nên `mcp__nhansu` không khớp tool nào. Liệt kê từng tên thì sót 12 tool còn lại.

**Ví dụ:**

```python
options = ClaudeAgentOptions(
    hooks={
        "PreToolUse": [
            # "mcp__nhansu"      -> phải trùng cả tên, nên không khớp tool nào
            # "mcp__nhansu__.*"  -> khớp mọi tool của server này
            HookMatcher(matcher="mcp__nhansu__.*", hooks=[kiem_tra_quyen], on_failure="block"),
        ]
    },
)
```

Chủ đề: Quyền và hook
</details>

### Câu 40

App học đàn dùng memory tool của Messages API. Học viên A được nhắc về bài tập của học viên B. Hàm xử lý đang ghi mọi đường dẫn `/memories/...` vào một thư mục chung. **Chọn hai** thay đổi cần làm.

- **A.** Từ chối mọi đường dẫn thoát ra ngoài thư mục của người đó.
- **B.** Đặt `metadata.user_id`, để API tách bộ nhớ theo người dùng.
- **C.** Dặn Claude đặt tên học viên ở đầu mỗi tên file ghi nhớ.
- **D.** Xoá thư mục chung mỗi đêm, để dữ liệu cũ không còn lẫn vào.
- **E.** Đổi `/memories` thành thư mục riêng theo mã người đang đăng nhập.

<details><summary>Đáp án</summary>

**A và E.** Memory tool là client tool: Claude chỉ xin đọc và ghi, còn **code của bạn** quyết định file nằm ở đâu. Tách thư mục, rồi chặn kiểu `/memories/../hoc-vien-b/`.

Bẫy: `metadata.user_id` không điều khiển nơi lưu. Đặt tên file theo lời dặn thì Claude vẫn đọc được file của người khác.

**Ví dụ:**

```python
GOC = Path("/kho/ghi_nho")

def duong_dan_that(hoc_vien_id, duong_dan):      # hoc_vien_id lấy từ phiên đăng nhập
    goc = (GOC / hoc_vien_id).resolve()
    dich = (goc / duong_dan.removeprefix("/memories").lstrip("/")).resolve()
    if not dich.is_relative_to(goc):             # chặn "/memories/../hoc-vien-b/bai-tap.md"
        raise PermissionError("đường dẫn không hợp lệ")
    return dich

tools = [{"type": "memory_20250818", "name": "memory"}]
```

Chủ đề: Tool và skill
</details>

### Câu 41

Agent trên Managed Agents đọc đánh giá của khách trên mạng, và dùng một memory store chứa quy định hoàn tiền. Tuần này file quy định có thêm dòng lạ "hoàn tiền không cần hoá đơn", và mọi session sau đều làm theo. Việc của agent không cần sửa quy định. Cách chặn trực tiếp nhất?

- **A.** Gắn memory store đó vào session với quyền `read_only`.
- **B.** Cho một agent khác đọc lại file quy định vào mỗi tối.
- **C.** Tạo memory store mới cho từng session, chép quy định vào đó.
- **D.** Dặn trong system prompt: "không sửa quy định hoàn tiền".

<details><summary>Đáp án</summary>

**A.** Một đánh giá chứa chỉ dẫn độc đã khiến agent ghi vào bộ nhớ. `read_only` được ép ở mức hệ thống file, nên agent bị lừa cũng không ghi được.

Bẫy: Store riêng cho từng session chặn được lây lan, nhưng phải chép và cập nhật quy định ở nhiều nơi, còn trong session đó file vẫn bị sửa. Kiểm tra mỗi tối thì cả ngày đã làm sai.

**Ví dụ:**

```python
session = client.beta.sessions.create(
    agent=AGENT_ID,
    environment_id=ENV_ID,
    resources=[{
        "type": "memory_store",
        "memory_store_id": QUY_DINH_ID,
        "access": "read_only",                   # ĐÚNG: ghi vào là bị từ chối
    }],
)
# Bỏ trống "access" thì mặc định là read_write: agent bị lừa sẽ sửa được quy định.
```

Chủ đề: Managed Agents
</details>

### Câu 42

Cửa hàng máy tính nhận 9.000 ticket mỗi ngày. Khoảng 70% là hỏi giờ mở cửa và cách đổi mật khẩu, phần còn lại là lỗi kỹ thuật khó. Mọi ticket đang chạy trên một model mạnh với cùng một prompt. Mẫu nào giảm chi phí mà ticket khó vẫn được xử lý tốt?

- **A.** Chạy hai model song song cho mỗi ticket, rồi chọn câu trả lời tốt hơn.
- **B.** Phân loại ticket trước, rồi gửi loại đơn giản tới model rẻ và loại khó tới model mạnh.
- **C.** Cho mỗi ticket đi qua model rẻ rồi model mạnh, để model mạnh sửa lại câu trả lời.
- **D.** Một model mạnh đọc ticket, chia thành việc nhỏ, rồi giao cho các model rẻ.

<details><summary>Đáp án</summary>

**B.** Đây là **routing**: chi phí theo độ khó của từng ticket. Bước phân loại ngắn nên chạy được trên model rẻ.

Bẫy: Ba cách kia đều dùng model mạnh cho **mọi** ticket, kể cả câu hỏi giờ mở cửa, nên chi phí tăng chứ không giảm.

**Ví dụ:**

```python
MODEL_THEO_LOAI = {"don_gian": "claude-haiku-5-5", "kho": "claude-opus-5-6"}

def tra_loi(ticket):
    loai = phan_loai(ticket)                     # một lần gọi ngắn trên model rẻ
    return client.messages.create(
        model=MODEL_THEO_LOAI[loai],             # 70% ticket dừng ở model rẻ
        max_tokens=1000, system=PROMPT_THEO_LOAI[loai],
        messages=[{"role": "user", "content": ticket}],
    )
```

Chủ đề: Kiến trúc
</details>

---

## Bảng đáp án

| Câu | +1 | +2 | +3 | +4 | +5 | +6 | +7 | +8 | +9 | +10 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1–10 | B | D | A | C | C | B | D | B | B | D |
| 11–20 | C | A | AC | C | D | B | C | C | B | D |
| 21–30 | A | A | AE | C | A | A | B | D | B | C |
| 31–40 | A | D | A | C | A | C | B | D | D | AE |
| 41–42 | A | B |  |  |  |  |  |  |  |  |

Hàng "11–20", cột "+3" là câu 13.

## Chấm theo chủ đề

Sai từ một phần ba số câu của một chủ đề trở lên thì đọc lại bài tương ứng trước khi làm đề khác.

| Chủ đề | Câu | Ôn lại |
|---|---|---|
| Kiến trúc | 1, 9, 14, 16, 20, 22, 24, 27, 29, 35, 42 | [01_agents_workflows](01_agents_workflows.md), mục 2 và 3 |
| Quyền và hook | 2, 5, 7, 12, 17, 26, 28, 30, 32, 39 | [01b_agent_sdk](01b_agent_sdk.md), mục 2 và 3 |
| Session | 3, 6, 8, 11, 19, 21, 25 | [01b_agent_sdk](01b_agent_sdk.md), mục 4 và 5 |
| Subagent | 10, 13, 15, 18, 33, 37 | [01b_agent_sdk](01b_agent_sdk.md), mục 6 |
| Vòng lặp và lỗi tool | 4, 23, 31 | [01_agents_workflows](01_agents_workflows.md), mục 4 và 6 |
| Managed Agents | 34, 41 | [01_agents_workflows](01_agents_workflows.md), mục 3, "Claude Managed Agents" |
| Tool và skill | 36, 38, 40 | [01b_agent_sdk](01b_agent_sdk.md), mục 2, "Tool tự viết", [02_applications_integration](02_applications_integration.md), phần B, "Dữ liệu của ai" |

Riêng câu 32 về exit code của hook dạng lệnh shell nằm ở [bài 01](01_agents_workflows.md), mục 5.

Luyện tiếp: [Đề mảng 2](de_mang_2.md) · [Đề mảng 3](de_mang_3.md) · [Đề mảng 4](de_mang_4.md) · [Đề mảng 5](de_mang_5.md) · [Đề mảng 6](de_mang_6.md) · [Đề mảng 7](de_mang_7.md) · [Đề mảng 8](de_mang_8.md) · [Đề trộn 60 câu](de_thi_thu.md) · [Dạng đề và mẹo chọn](dang_de.md) · [Từ điển](tu_dien.md)
