# Đề ôn mảng 5: Model Selection and Optimization

> Đếm token cho đúng, vặn đúng núm thinking và effort, chọn tier bằng eval, đổi model không gãy, và tìm ra phần nào của hoá đơn đáng cắt.

Ôn cho [bài 05](05_model_selection_optimization.md), cùng vài ý về SDK, batch và file ở [bài 02](02_applications_integration.md).

Các tình huống ở đây là **tự soạn**, bám theo những ý mà bộ câu hỏi luyện mảng này hay kiểm tra. Đây không phải bản dịch và không phải câu hỏi thi thật.

- 42 câu chọn một, 18 câu ghi rõ **Chọn hai**. Câu chọn hai phải đúng cả hai mới tính điểm.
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

## Phần 1: câu 1 đến 20

### Câu 1

Đội muốn thử một tham số API vừa ra mắt. SDK Python đang ghim bản cũ nên báo lỗi vì không biết tham số đó. Lịch nâng SDK là ba tuần nữa. Nên thử thế nào?

- **A.** Đổi header `anthropic-version` sang ngày hôm nay, để SDK cũ nhận ra tham số mới.
- **B.** Truyền qua `extra_body` ở môi trường thử, cho tới khi nâng SDK.
- **C.** Sửa thẳng file trong thư mục cài SDK, rồi commit thư mục đó cho cả đội dùng chung.
- **D.** Viết tên và giá trị của tham số vào system prompt.

<details><summary>Đáp án</summary>

**B.** `extra_body` thêm trường vào thân request mà SDK không cần biết trước.

Bẫy: Tham số API nằm trong thân request. Viết vào prompt thì API không đọc.

**Ví dụ:**

```python
response = client.messages.create(
    model=MODEL,
    max_tokens=1000,
    messages=messages,
    extra_body={"tham_so_moi": "gia_tri"},     # SDK cũ gửi nguyên trường này đi
)
```

Chủ đề: SDK và HTTP
</details>

### Câu 2

Mỗi tuần, một agent chạy Opus đọc 600 thư bạn đọc, gán chủ đề cho từng thư, rồi viết một bài tổng hợp. Bước gán chủ đề tốn 85% token. Eval cho thấy Haiku gán đúng ngang Opus, nhưng viết bài kém hơn. Thay đổi nào giảm chi phí nhiều nhất mà không giảm chất lượng bài?

- **A.** Giao bước viết bài cho Haiku, và giữ Opus cho bước đọc thư.
- **B.** Giữ Opus cho cả hai bước, và hạ effort xuống mức `low`.
- **C.** Chuyển cả hai bước sang Sonnet, để lấy mức giá nằm ở giữa hai tier.
- **D.** Giao bước gán chủ đề cho Haiku, và giữ Opus cho bước viết bài.

<details><summary>Đáp án</summary>

**D.** Bước tốn token nhất lại là bước dễ. Eval đã cho biết Haiku đủ sức ở đó.

Bẫy: Sonnet cho cả hai bước vừa đắt hơn ở bước dễ, vừa chưa được đo ở bước viết.

**Ví dụ:**

```python
nhan = [gan_chu_de(thu, model="claude-haiku-5-5") for thu in thu_ban_doc]    # 85% token, việc dễ
bai = viet_tong_hop(thu_ban_doc, nhan, model="claude-opus-5-6")              # 15% token, việc khó
```

Chủ đề: Chọn tier
</details>

### Câu 3

Trợ lý đọc sổ bảo trì tàu chạy Haiku 4.5 được đổi sang Haiku 5.5. Prompt dài từ 70.000 đến 130.000 token, phần lớn đọc từ cache. Nhiều request bị tính đơn giá cao hơn dự kiến. Giải thích nào đúng?

- **A.** Một request vượt ngưỡng thì cả hội thoại bị tính lại theo giá cao, gồm cả các lượt trước.
- **B.** Prompt trên 100.000 token bị tính giá cao cho cả request, và token từ cache vẫn được đếm.
- **C.** Mọi model Claude đều tăng giá khi prompt trên 100.000 token, nên đổi model cũng như nhau.
- **D.** Token đọc từ cache được trừ ra trước, nên phần giá cao là do output vượt một ngưỡng riêng.

<details><summary>Đáp án</summary>

**B.** Độ dài prompt gồm mọi token input, kể cả đọc và ghi cache. Mỗi request được xét riêng.

Bẫy: Đây là quy tắc riêng của Haiku 5.5. Các model 1M khác giữ một đơn giá.

**Ví dụ:**

```python
u = response.usage
do_dai = (u.input_tokens + (u.cache_read_input_tokens or 0)
          + (u.cache_creation_input_tokens or 0))

# 8.000 token mới + 110.000 token đọc từ cache = 118.000 -> cả request theo bảng giá cao
bang_gia = GIA_TREN_100K if do_dai > 100_000 else GIA_THUONG
```

Chủ đề: Chi phí và hoá đơn
</details>

### Câu 4

Vườn ươm dùng Claude phân loại bệnh lá. Cùng một request gửi lại, khoảng 3% lần ra nhãn khác. Một dev nghi SDK đã sửa request. Bước tiếp theo nào hợp lý nhất?

- **A.** Truyền `seed` cố định cho mọi request, để nhãn không đổi.
- **B.** Đổi API key giữa các lần gọi, vì API nhớ những nhãn trước đó theo từng key.
- **C.** Đo tỷ lệ nhất quán trên tập có nhãn, rồi thêm ví dụ cho ca khó.
- **D.** Bật prompt caching, để prefix đã lưu buộc model sinh lại đúng nhãn lần trước.

<details><summary>Đáp án</summary>

**C.** Model lấy mẫu từng token theo xác suất. Khi hai nhãn đều hợp lý, request giống hệt nhau vẫn có thể rẽ hai hướng.

Bẫy: Messages API không có `seed`, không nhớ gì giữa các lần gọi, và cache không đụng tới việc sinh chữ.

**Ví dụ:**

```python
from collections import Counter

for ca in tap_co_nhan:
    nhan = Counter(phan_loai(ca["anh"]) for _ in range(10))
    ty_le = nhan.most_common(1)[0][1] / 10
    if ty_le < 0.9:                            # ca này nằm giữa hai nhãn
        print(ca["ma"], nhan)                  # ví dụ: {'nam_la': 6, 'thieu_sat': 4}
```

Chủ đề: Sampling và độ ổn định
</details>

### Câu 5

Agent hỗ trợ bảo hành chạy Sonnet. Đa số ca xong sau vài bước. Thỉnh thoảng có ca điều khoản mâu thuẫn, và điều đó chỉ lộ ra giữa chừng. Đội muốn xử lý ca khó tốt hơn mà không đổi model cho mọi ca. Cách nào phù hợp nhất?

- **A.** Thêm dần ví dụ điều khoản vào system prompt, cho tới khi mọi ca khó đều đạt yêu cầu.
- **B.** Chuyển cả agent sang tier cao nhất, để ca nào cũng có được khả năng suy luận tốt nhất.
- **C.** Chia ngẫu nhiên các ca cho hai tier, rồi so điểm hài lòng trung bình sau một tháng chạy thử.
- **D.** Thêm advisor tool với một model tier cao, rồi đo chi phí và chất lượng ca khó bằng eval.

<details><summary>Đáp án</summary>

**D.** Advisor tool để model rẻ làm việc và **tự hỏi** model mạnh khi gặp chỗ khó. Hợp với ca khó không đoán trước được.

Bẫy: Nếu nhận ra ca khó ngay từ đầu thì routing cũng hợp. Ở đây nó chỉ lộ ra giữa chừng.

**Ví dụ:**

```python
response = client.beta.messages.create(
    model="claude-sonnet-5-6",                 # làm phần lớn công việc
    max_tokens=4000,
    betas=["advisor-tool-2026-03-01"],
    tools=[
        *TOOLS,
        {"type": "advisor_20260301", "name": "advisor", "model": "claude-opus-5-6"},
    ],
    messages=messages,
)
```

Chủ đề: Chọn tier
</details>

### Câu 6

Đội chuyển dịch vụ viết phiếu bảo trì từ Haiku 4.5 sang Opus 5.6. Request hiện tại có prefill `{` và `temperature` là 0,3. Hai thay đổi nào **bắt buộc** để request không bị từ chối? **(Chọn hai)**

- **A.** Thêm ngày vào sau ID model, vì ID không có ngày sẽ tự trôi sang bản mới.
- **B.** Bỏ `temperature`, và viết yêu cầu về văn phong vào prompt.
- **C.** Bỏ prefill, và dùng structured outputs để giữ định dạng.
- **D.** Nâng `anthropic-version`, vì mỗi model cần một phiên bản API riêng.
- **E.** Bỏ mọi `cache_control`, vì model mới không còn hỗ trợ prompt caching.

<details><summary>Đáp án</summary>

**B và C.** Prefill bị bỏ từ 4.6, tham số sampling từ 4.7. Cả hai đều trả 400.

Bẫy: `anthropic-version` là phiên bản API, không gắn với model. Từ 4.6, ID không có ngày đã là bản cố định.

**Ví dụ:**

```python
response = client.messages.create(
    model="claude-opus-5-6",
    max_tokens=2000,
    # BỎ:  temperature=0.3
    # BỎ:  {"role": "assistant", "content": "{"} ở cuối messages
    output_config={"format": {"type": "json_schema", "schema": SCHEMA_PHIEU}},
    messages=[{"role": "user", "content": mo_ta_su_co}],
)
```

Chủ đề: Chuyển model
</details>

### Câu 7

Agent đặt lịch sửa điều hoà chuyển từ Opus sang Sonnet để tiết kiệm, nhưng hoá đơn lại tăng. Trace cho thấy Sonnet cần nhiều lượt hơn, và nhiều cuộc phải chạy lại. Nên so hai tier bằng con số nào?

- **A.** Giá mỗi token của từng tier, nhân với số token trung bình của một lượt.
- **B.** Tiền trung bình của một request trong tháng.
- **C.** Số lượt trung bình của một cuộc, vì tier nào ít lượt hơn thì rẻ hơn.
- **D.** Tổng tiền của mọi lần chạy, chia cho số lịch đặt thành công.

<details><summary>Đáp án</summary>

**D.** Thứ bạn mua là một lịch đặt xong. Lượt thừa và cuộc chạy lại đều là tiền bỏ ra cho kết quả đó.

Bẫy: Tiền mỗi request nhỏ hơn thật, nhưng nó giấu mất việc phải gọi nhiều request hơn.

**Ví dụ:**

```python
def tien_moi_lich(cac_lan_chay):
    tong_tien = sum(r["tien"] for r in cac_lan_chay)          # gồm cả lần hỏng và chạy lại
    thanh_cong = sum(r["dat_xong"] for r in cac_lan_chay)
    return tong_tien / thanh_cong

# Sonnet: 100 lần x 0,03 USD, xong 50  -> 0,060 USD mỗi lịch
# Opus:   100 lần x 0,05 USD, xong 95  -> 0,053 USD mỗi lịch
```

Chủ đề: Chọn tier
</details>

### Câu 8

Trợ lý tra quy định an toàn bếp chuyển từ Opus 5 sang Opus 5.6, không ghi effort ở cả hai. Câu trả lời bắt đầu thiếu ý, và token thinking giảm. Đội có bộ câu hỏi đã chấm. Cách nào khôi phục chất lượng chắc chắn nhất?

- **A.** Ghi rõ effort, chạy bộ câu hỏi ở vài mức, rồi chọn mức khớp với chất lượng cũ.
- **B.** Tăng `max_tokens`, để model mới có thêm chỗ suy nghĩ trước khi viết câu trả lời.
- **C.** Thêm câu "hãy suy nghĩ thật kỹ" vào system prompt, rồi đọc thử vài câu trả lời.
- **D.** Quay về Opus 5, và ở lại đó cho tới ngày model này ngừng hoạt động.

<details><summary>Đáp án</summary>

**A.** Mặc định của Opus 5 là `high`, của Opus 5.6 là `medium`. Không ghi effort nghĩa là đã âm thầm hạ một bậc.

Bẫy: Không có dấu hiệu bị cắt, nên `max_tokens` không phải nguyên nhân.

**Ví dụ:**

```python
# Không ghi effort:  Opus 5 -> high,  Opus 5.6 -> medium
for muc in ["medium", "high", "xhigh"]:
    print(muc, cham_bo_cau_hoi(model="claude-opus-5-6", effort=muc))

# Chọn mức thấp nhất đạt điểm cũ, rồi ghi thẳng vào cấu hình
CAU_HINH = {"model": "claude-opus-5-6", "output_config": {"effort": "high"}}
```

Chủ đề: Chuyển model
</details>

### Câu 9

Trường nghề gửi cùng một file PDF giáo trình, mã hoá base64, trong mọi request. Payload sắp chạm giới hạn kích thước. Giáo trình mỗi năm mới đổi một lần. Cách nào giải quyết đúng vấn đề?

- **A.** Tải PDF lên một lần bằng Files API, rồi dùng `file_id` trong mỗi request.
- **B.** Đặt breakpoint sau PDF, để các request sau không cần gửi kèm file nữa.
- **C.** Nén PDF bằng zip rồi mới mã hoá, và dặn model tự giải nén khi đọc.
- **D.** Gửi qua Message Batches, vì request trong batch không bị giới hạn kích thước.

<details><summary>Đáp án</summary>

**A.** Vấn đề là **kích thước payload**. `file_id` thay hàng megabyte bằng một chuỗi ngắn.

Bẫy: Cache giảm tiền xử lý, nhưng request vẫn phải gửi đủ nội dung. Batch cũng có giới hạn kích thước.

**Ví dụ:**

```python
tai_len = client.files.upload(file=Path("giao_trinh.pdf"))     # một lần mỗi năm

response = client.messages.create(
    model=MODEL, max_tokens=1000,
    messages=[{"role": "user", "content": [
        {"type": "document", "source": {"type": "file", "file_id": tai_len.id}},
        {"type": "text", "text": cau_hoi},
    ]}],
)
```

Chủ đề: SDK và HTTP
</details>

### Câu 10

Hoá đơn tháng cao hơn dự báo 35%. Bảng dự báo không tính cache, batch và server tool. Giám đốc muốn biết phần nào gây ra chênh lệch trước khi chỉnh bất cứ thứ gì. Nên làm gì?

- **A.** Đếm token của vài prompt mẫu bằng `count_tokens`, rồi nhân với số request để có một bản dự báo mới.
- **B.** Lấy số liệu từ Usage and Cost API, tách theo workspace, model và loại token.
- **C.** Chia số ký tự của prompt cho bốn, phần chênh còn lại thì gửi ticket báo là lỗi tính tiền của hệ thống.
- **D.** Hạ `max_tokens` của mọi dịch vụ xuống một phần ba, rồi xem hoá đơn tháng sau giảm được bao nhiêu.

<details><summary>Đáp án</summary>

**B.** Câu hỏi là **phần nào** lệch, nên cần số liệu đã dùng thật, tách theo đúng những loại mà dự báo bỏ quên.

Bẫy: `count_tokens` chỉ đếm input. Nó không cho biết gì về output, cache hay server tool. Tài liệu nay giới thiệu thêm bản mới là Usage and Cost Analytics API (beta), nhưng cách làm vẫn vậy: tách số liệu trước.

**Ví dụ:**

```bash
curl -G "https://api.anthropic.com/v1/organizations/usage_report/messages" \
  -H "x-api-key: $ANTHROPIC_ADMIN_KEY" \
  -H "anthropic-version: 2023-06-01" \
  --data-urlencode "starting_at=2026-12-01T00:00:00Z" \
  --data-urlencode "bucket_width=1d" \
  --data-urlencode "group_by[]=workspace_id" \
  --data-urlencode "group_by[]=model"
```

Chủ đề: Chi phí và hoá đơn
</details>

### Câu 11

Toà soạn có các subagent đi tìm nguồn tin. Để tiết kiệm, đội hạ effort của chúng xuống `low`. Từ đó mỗi subagent chỉ tìm 3 lần thay vì 9, và bỏ sót nguồn gốc, dù câu trả lời vẫn trôi chảy. Nên làm gì?

- **A.** Tăng effort của subagent một bậc, rồi dùng eval tìm mức thấp nhất vẫn giữ đủ nguồn.
- **B.** Tăng `max_tokens` của subagent, vì `low` đặt trần token làm việc tìm kiếm bị cắt ngang.
- **C.** Giữ `low` và cho tool trả nhiều kết quả hơn mỗi lần, để bù cho số lượt tìm bị thiếu.
- **D.** Giữ `low` và thêm `budget_tokens`, để subagent nghĩ nhiều hơn mà vẫn ít tốn output.

<details><summary>Đáp án</summary>

**A.** Effort thấp làm model **gọi tool ít hơn**, không chỉ nghĩ ít hơn. Số lần tìm giảm đúng lúc effort giảm.

Bẫy: Effort không phải trần token. Không có gì bị cắt ở đây: model tự chọn dừng sớm.

**Ví dụ:**

```python
for muc in ["low", "medium", "high"]:
    lan_chay = [tim_nguon(cau, effort=muc) for cau in bo_cau_hoi]
    print(
        muc,
        sum(r["so_lan_tim"] for r in lan_chay) / len(lan_chay),
        sum(r["du_nguon_goc"] for r in lan_chay) / len(lan_chay),
    )
# Chọn mức THẤP NHẤT mà cột cuối vẫn đạt yêu cầu
```

Chủ đề: Thinking và effort
</details>

### Câu 12

App học đàn dùng automatic caching. Code tóm tắt lịch sử khi `usage.input_tokens` của lượt trước gần bằng cửa sổ. Buổi học dài vẫn lỗi 400 vì prompt quá dài, và vài lượt ngay trước đó bị cắt vì đầy cửa sổ. Hai thay đổi nào sửa đúng phép kiểm tra? **(Chọn hai)**

- **A.** Cộng thêm `max_tokens` của lượt tới, rồi mới so tổng đó với kích thước cửa sổ.
- **B.** Kéo TTL lên 1 giờ, để phần lịch sử đã cache không còn tính vào cửa sổ.
- **C.** Đợi lỗi 400 xuất hiện rồi gửi lại nguyên request, vì lúc đó cache đã nóng.
- **D.** Cộng thêm `cache_read_input_tokens` và `cache_creation_input_tokens` vào tổng input.
- **E.** Tắt prompt caching, vì token đọc từ cache chiếm chỗ gấp đôi token thường.

<details><summary>Đáp án</summary>

**A và D.** Khi có cache, `input_tokens` chỉ là phần nằm **sau** breakpoint cuối. Và cửa sổ chứa cả output, nên phải chừa chỗ cho câu trả lời.

Bẫy: Hai lỗi, mỗi đáp án chữa một lỗi: đếm thiếu input, và quên chỗ cho output.

**Ví dụ:**

```python
u = response.usage
tong_input = (
    u.input_tokens                             # chỉ là phần sau breakpoint cuối
    + (u.cache_read_input_tokens or 0)
    + (u.cache_creation_input_tokens or 0)
)
if tong_input + MAX_TOKENS > 0.9 * CUA_SO:     # chừa chỗ cho câu trả lời tiếp theo
    messages = tom_tat_lich_su(messages)
```

Chủ đề: Ngân sách token
</details>

### Câu 13

Mỗi đêm, cửa hàng hoa dùng Message Batches soạn 40.000 lời chúc. Output chiếm phần lớn chi phí, một nửa trong đó là thinking. Mỗi response có ba bản nháp kèm lời giải thích, nhưng app chỉ lưu bản đầu. Hai thay đổi nào giảm chi phí trực tiếp nhất mà lời chúc vẫn đầy đủ? **(Chọn hai)**

- **A.** Hạ `max_tokens` xuống đúng độ dài của một bản nháp.
- **B.** Hạ effort, rồi kiểm tra lại trên tập lời chúc đã chấm điểm.
- **C.** Sửa prompt để chỉ viết một bản, không kèm lời giải thích.
- **D.** Đặt `display: "omitted"`, để không trả tiền cho thinking.
- **E.** Đặt breakpoint sau phần hướng dẫn dùng chung cho mọi lời chúc.

<details><summary>Đáp án</summary>

**B và C.** Output có hai phần, mỗi phần có một núm riêng: chữ thừa do prompt đòi, thinking do effort quyết định.

Bẫy: Hạ `max_tokens` không làm model viết ít đi, chỉ cắt ngang bản đầu tiên. Cache chỉ giảm tiền **input**.

**Ví dụ:**

```python
params = {
    "model": MODEL,
    "max_tokens": 3000,                        # giữ đủ rộng, đây không phải chỗ tiết kiệm
    "output_config": {"effort": "low"},        # bớt thinking
    "messages": [{
        "role": "user",
        # SAI:  "Viết ba bản nháp và giải thích..."
        "content": f"Viết MỘT lời chúc cho {khach}. Chỉ trả về lời chúc, không giải thích.",
    }],
}
```

Chủ đề: Chi phí và hoá đơn
</details>

### Câu 14

Quán ăn cho Claude viết đoạn giới thiệu món. Bếp trưởng duyệt một đoạn, nhưng lần sau khách mở trang thì chữ lại khác, dù model và công thức không đổi. Thay đổi nào chắc chắn nhất để giữ đúng đoạn đã duyệt?

- **A.** Đặt breakpoint sau công thức, để những lần sau lấy lại đoạn giới thiệu từ cache.
- **B.** Dặn model viết lại đúng từng chữ như lần trước, và nhắc lại yêu cầu ở cuối prompt.
- **C.** Lưu đoạn đã duyệt cùng món ăn và phục vụ bản đó, chỉ sinh lại khi công thức đổi.
- **D.** Ghim ID model và giữ nguyên prompt, để cùng một món luôn cho ra cùng một đoạn.

<details><summary>Đáp án</summary>

**C.** Cần đúng câu chữ thì đừng sinh lại. Một dòng trong database làm được điều không thiết lập nào của model hứa được.

Bẫy: Prompt caching lưu phần **đọc prompt**, không lưu câu trả lời.

**Ví dụ:**

```python
def doan_gioi_thieu(mon):
    khoa = (mon["id"], mon["phien_ban_cong_thuc"])
    da_duyet = db.lay(khoa)
    if da_duyet:
        return da_duyet                        # đúng từng chữ, không tốn token
    gui_cho_bep_truong_duyet(khoa, sinh_doan(mon))
    return MAU_TAM_THOI
```

Chủ đề: Sampling và độ ổn định
</details>

### Câu 15

Một dev đang chỉnh effort để giảm chi phí. Hai phát biểu nào đúng? **(Chọn hai)**

- **A.** Muốn có trần cứng thì dùng `max_tokens`, vì effort chỉ là gợi ý.
- **B.** Effort chỉ có tác dụng khi request có trường `thinking`.
- **C.** Effort ảnh hưởng tới mọi token output, gồm cả số lần gọi tool, không riêng thinking.
- **D.** `adaptive` là mức effort cao nhất, nằm trên `max`.
- **E.** Effort `low` tắt hẳn thinking, nên có thể đặt `max_tokens` sát độ dài câu trả lời.

<details><summary>Đáp án</summary>

**A và C.** Effort vừa **rộng** (chạm mọi token output) vừa **mềm** (không đảm bảo con số nào).

Bẫy: `adaptive` là giá trị của `thinking`, không phải của effort. Ở `low`, model vẫn có thể nghĩ khi gặp câu khó.

**Ví dụ:**

```python
response = client.messages.create(
    model=MODEL,
    max_tokens=4000,                           # trần cứng: chạm là bị cắt
    thinking={"type": "adaptive"},             # "adaptive" nằm ở đây
    output_config={"effort": "low"},           # low | medium | high | xhigh | max
    messages=messages,
)
```

Chủ đề: Thinking và effort
</details>

### Câu 16

Bộ test của app soạn thư mời so từng chữ với thư mẫu nên hay trượt, dù thư viết đúng. Dev đặt `temperature=0` thì mọi request trả 400. Hai thay đổi nào làm bộ test đáng tin? **(Chọn hai)**

- **A.** Gửi lại tới khi có hai output trùng nhau, rồi lấy bản đó để so.
- **B.** Bỏ hẳn `temperature` khỏi request.
- **C.** Chấm theo tiêu chí, như đủ ngày giờ và dưới 120 chữ, và chạy mỗi ca vài lần.
- **D.** Đổi sang `top_p=0`, vì tham số này có tác dụng tương tự mà không bị chặn.
- **E.** Cập nhật thư mẫu theo output mới nhất mỗi khi test trượt.

<details><summary>Đáp án</summary>

**B và C.** Lỗi 400 đến từ tham số sampling. Lỗi trượt oan đến từ cách so chuỗi. Hai lỗi, hai cách chữa.

Bẫy: `top_p` và `top_k` bị chặn giống hệt `temperature`.

**Ví dụ:**

```python
def dat(thu):
    return "20/11" in thu and "18:00" in thu and len(thu.split()) <= 120

# SAI:  assert soan_thu(yeu_cau) == THU_MAU
ket_qua = [dat(soan_thu(yeu_cau)) for _ in range(5)]     # request không có temperature
assert sum(ket_qua) >= 4
```

Chủ đề: Sampling và độ ổn định
</details>

### Câu 17

Dịch vụ dịch phụ đề đang chạy tốt thì nhận thông báo: model đang ghim sẽ ngừng sau ba tháng, có nêu bản thay thế. Kế hoạch nào đáng tin nhất?

- **A.** Chạy bộ phụ đề đã kiểm chứng trên bản thay thế ngay, sửa prompt xong trước hạn.
- **B.** Đợi tới tuần cuối cùng mới đổi ID, vì đến lúc đó bản thay thế đã có thời gian chạy ổn định hơn.
- **C.** Đổi ID ngay hôm nay, rồi theo dõi phản hồi của khách trong một tháng.
- **D.** Viết code bắt lỗi 404, để tự chuyển sang model mới nhất trong danh sách khi model cũ bị ngừng.

<details><summary>Đáp án</summary>

**A.** Thông báo sớm là để bạn có thời gian đo và sửa. "Vẫn đang chạy" không phải lý do để chờ.

Bẫy: Đổi ngay mà không đo thì khách hàng thành người kiểm thử.

**Ví dụ:**

```python
for ma, model in [("đang dùng", MODEL_CU), ("thay thế", MODEL_MOI)]:
    kq = chay_bo_phu_de(model)                 # phụ đề đã có bản dịch được duyệt
    print(ma, kq["diem_dich"], kq["loi_dinh_dang"], kq["usd"])

# Chỉ đổi MODEL trong cấu hình khi bản thay thế đạt ngang bản đang dùng
```

Chủ đề: Chuyển model
</details>

### Câu 18

App xếp thời khoá biểu chạy effort `high` với `max_tokens` là 1.500. Với trường lớn, kết quả bị cắt, `stop_reason` là `max_tokens`, gần hết output là thinking. Eval cho thấy các trường này cần suy luận kỹ. Cách sửa trực tiếp nhất là gì?

- **A.** Tăng `max_tokens`, để đủ chỗ cho cả thinking lẫn thời khoá biểu.
- **B.** Đặt `display: "omitted"`, để phần thinking không còn bị tính vào `max_tokens`.
- **C.** Dặn trong prompt là viết thời khoá biểu ngắn gọn hơn, để không chạm trần output.
- **D.** Hạ effort xuống `low`, để thinking bớt chiếm chỗ.

<details><summary>Đáp án</summary>

**A.** Trần này chứa cả thinking và câu trả lời. Đề nói suy luận là cần thiết, nên phải nới trần.

Bẫy: Hạ effort cũng hết bị cắt, nhưng làm mất phần suy luận mà eval nói là cần. Nếu đề nói "việc đơn giản, cần nhanh" thì đáp án đảo lại.

**Ví dụ:**

```python
response = client.messages.create(
    model=MODEL,
    # SAI:  max_tokens=1500  -> thinking dùng gần hết, kết quả bị cụt
    max_tokens=16_000,                         # thinking + thời khoá biểu
    output_config={"effort": "high"},          # giữ nguyên, vì eval nói là cần
    messages=messages,
)
```

Chủ đề: Thinking và effort
</details>

### Câu 19

Mỗi bản thảo được chấm bằng 15 request gửi cùng một lúc, mỗi request một tiêu chí nằm ở cuối. System prompt mở đầu bằng giờ hiện tại tính tới giây, rồi tới bản thảo và một breakpoint. Cả 15 request đều ghi cache, không request nào đọc. Hai thay đổi nào cần làm? **(Chọn hai)**

- **A.** Dời breakpoint xuống sau tiêu chí của từng request.
- **B.** Gửi một request trước, đợi nó bắt đầu trả lời rồi gửi 14 request còn lại.
- **C.** Kéo TTL của breakpoint lên 1 giờ.
- **D.** Dời dòng giờ xuống sau breakpoint.
- **E.** Thêm một breakpoint ngay sau dòng giờ, để phần bản thảo có cache riêng.

<details><summary>Đáp án</summary>

**B và D.** Prefix phải giống hệt nhau, **và** cache phải được ghi xong trước khi request khác đọc. Thiếu một trong hai thì vẫn trượt.

Bẫy: Breakpoint thứ hai không tách cache thành từng khúc. Mỗi breakpoint lưu mọi thứ **từ đầu** tới chỗ nó.

**Ví dụ:**

```python
system = [{"type": "text", "text": HUONG_DAN + ban_thao, "cache_control": {"type": "ephemeral"}}]

async def cham(tieu_chi, da_bat_dau=None):
    hoi = [{"role": "user", "content": f"Bây giờ là {gio}. Chấm: {tieu_chi}"}]   # giờ ở SAU
    async with aclient.messages.stream(
        model=MODEL, max_tokens=800, system=system, messages=hoi
    ) as luong:
        async for _ in luong:
            if da_bat_dau:
                da_bat_dau.set()               # đã bắt đầu trả lời: cache sẵn sàng
        return await luong.get_final_message()

async def cham_het():
    san_sang = asyncio.Event()
    dau = asyncio.create_task(cham(TIEU_CHI[0], san_sang))
    await san_sang.wait()
    return [await dau, *await asyncio.gather(*(cham(t) for t in TIEU_CHI[1:]))]
```

Chủ đề: Prompt caching
</details>

### Câu 20

Văn phòng công chứng thấy `output_tokens` trung bình là 4.100, trong khi phần chữ chỉ khoảng 500 token và khối thinking trả về trống. Kế toán nghi bị tính nhầm. Trả lời nào đúng?

- **A.** `display` đang che nhầm dữ liệu. Bật thinking gốc lên thì số token sẽ khớp với phần chữ.
- **B.** Số đó gồm cả thinking bị ẩn. Muốn giảm thì hạ effort, rồi chạy lại eval.
- **C.** Token đọc từ cache bị cộng vào output. Tắt cache đi thì hai con số sẽ khớp với nhau.
- **D.** API tính đủ `max_tokens` cho mỗi request. Hạ `max_tokens` sát câu trả lời là hết chênh.

<details><summary>Đáp án</summary>

**B.** Model đã sinh ra phần thinking đó, chỉ là không hiện cho bạn. Tiền tính theo thứ đã sinh.

Bẫy: Bạn trả tiền cho token đã sinh, không phải cho trần đã đặt. Và không có thiết lập nào trả về thinking gốc.

**Ví dụ:**

```python
u = response.usage
nghi = u.output_tokens_details.thinking_tokens if u.output_tokens_details else 0
print("tổng output:", u.output_tokens)         # 4100, đây là số bị tính tiền
print("thinking:   ", nghi)                    # 3600, có thể không hiện trong response
print("phần chữ:   ", u.output_tokens - nghi)  # 500
```

Chủ đề: Thinking và effort
</details>

## Phần 2: câu 21 đến 40

### Câu 21

Mỗi đêm, hãng bảo hiểm xe đối chiếu 9.000 phiếu yêu cầu với cùng một bảng quy định 25.000 token. Code gửi từng request thường, đặt bảng quy định **sau** phiếu. Kết quả cần trước 8 giờ sáng. Hai thay đổi nào giảm chi phí nhiều nhất? **(Chọn hai)**

- **A.** Chuyển sang Message Batches, vì kết quả chỉ cần có trước giờ làm việc.
- **B.** Gửi 9.000 request trong cùng một giây, để chúng dùng chung cache của nhau.
- **C.** Đưa bảng quy định lên đầu, giữ y hệt, và đặt breakpoint ngay sau nó.
- **D.** Đặt breakpoint sau phiếu của từng khách, để phiếu cũng được đọc từ cache.
- **E.** Hạ `max_tokens` một nửa, để phần output không dùng tới không bị tính tiền.

<details><summary>Đáp án</summary>

**A và C.** Không ai chờ thì dùng batch. Khối lặp lại đứng đầu thì cache được. Hai mức giảm cộng dồn.

Bẫy: Phiếu mỗi khách một khác, nên breakpoint sau phiếu chỉ ghi mà không bao giờ đọc.

**Ví dụ:**

```python
def request(phieu):
    return {
        "custom_id": phieu["ma"],
        "params": {
            "model": MODEL, "max_tokens": 1000,
            "system": [{"type": "text", "text": BANG_QUY_DINH,             # đứng đầu, y hệt nhau
                        "cache_control": {"type": "ephemeral", "ttl": "1h"}}],
            "messages": [{"role": "user", "content": phieu["noi_dung"]}],  # phần đổi ở sau
        },
    }

batch = client.messages.batches.create(requests=[request(p) for p in danh_sach])
```

Chủ đề: Batch
</details>

### Câu 22

Kiosk tra giờ phà đọc câu trả lời ở `content[1]`. Câu hỏi phức tạp thì đúng, câu ngắn như "mấy giờ có chuyến cuối" thì lỗi. Response lỗi chỉ có một khối chữ. Cách sửa nào đáng tin nhất?

- **A.** Tăng effort lên `high`, để lượt nào cũng có khối thinking đứng trước.
- **B.** Đọc `content[0]` khi câu hỏi ngắn, và đọc `content[1]` khi câu hỏi dài hơn.
- **C.** Lọc các khối có `type` là `text`, dù có khối thinking đứng trước hay không.
- **D.** Dặn trong prompt là luôn suy nghĩ trước, để vị trí các khối không đổi.

<details><summary>Đáp án</summary>

**C.** Adaptive thinking được phép bỏ qua thinking với câu dễ, nên vị trí khối không cố định.

Bẫy: Ép model nghĩ ở mọi câu vừa tốn tiền vừa không đảm bảo.

**Ví dụ:**

```python
# Câu khó:  content = [thinking, text]
# Câu dễ:   content = [text]            -> content[1] không tồn tại

# SAI:  tra_loi = response.content[1].text
tra_loi = "".join(k.text for k in response.content if k.type == "text")
```

Chủ đề: Thinking và effort
</details>

### Câu 23

Một batch 6.000 phiếu khảo sát bị huỷ sau 15 phút. Script thấy `processing_status` là `canceling` thì đánh dấu mọi phiếu là mất. Đội muốn lấy lại phần đã xong. Script nên làm gì?

- **A.** Gửi lại toàn bộ 6.000 phiếu ngay, vì request trùng sẽ được trả từ cache mà không tính tiền.
- **B.** Đợi đủ 24 giờ mới đọc, vì kết quả chỉ mở khi hết hạn xử lý.
- **C.** Đợi `processing_status` thành `ended`, rồi đọc kết quả của những phiếu đã xong.
- **D.** Giữ cách đánh dấu này, vì batch đã huỷ không trả về kết quả của bất kỳ request nào.

<details><summary>Đáp án</summary>

**C.** `canceling` là trạng thái trung gian. Phiếu xong trước lúc huỷ vẫn có kết quả, và vẫn tính tiền.

Bẫy: API không lưu câu trả lời cũ để trả lại cho request trùng.

**Ví dụ:**

```python
client.messages.batches.cancel(ma_batch)
while client.messages.batches.retrieve(ma_batch).processing_status != "ended":
    time.sleep(30)                             # "canceling" chưa phải là xong

for dong in client.messages.batches.results(ma_batch):
    if dong.result.type == "succeeded":
        luu(dong.custom_id, dong.result.message)
```

Chủ đề: Batch
</details>

### Câu 24

Thư viện tóm tắt các tập kỷ yếu rất dày. Bản tóm tắt của tập dày nhất đứt giữa chừng, `stop_reason` là `model_context_window_exceeded`, output mới 2.100 token trong khi `max_tokens` là 30.000. Cách sửa trực tiếp nhất là gì?

- **A.** Chia tập kỷ yếu thành nhiều request, rồi gộp các bản tóm tắt lại.
- **B.** Tăng `max_tokens` lên mức cao nhất của model, để câu trả lời không bị dừng quá sớm.
- **C.** Gửi lại nguyên request, vì đây là lỗi tạm thời của máy chủ.
- **D.** Đặt TTL 1 giờ cho tập kỷ yếu, để phần đã cache nhường lại chỗ cho câu trả lời.

<details><summary>Đáp án</summary>

**A.** Input đã chiếm gần hết cửa sổ, nên output đụng trần cửa sổ chứ chưa đụng `max_tokens`. Phải bớt input.

Bẫy: Tăng `max_tokens` chỉ đúng khi `stop_reason` là `max_tokens`. Hai giá trị này trông giống nhau nhưng cách chữa ngược nhau.

**Ví dụ:**

```python
ban_tom_tat = [tom_tat(phan) for phan in chia_theo_chuong(ky_yeu)]   # mỗi phần một request
ket_qua = tom_tat("\n\n".join(ban_tom_tat))                          # gộp lại ở request cuối

# Hai kiểu cụt, hai cách chữa:
#   "max_tokens"                     -> tăng max_tokens
#   "model_context_window_exceeded"  -> bớt input, như ở trên
```

Chủ đề: Ngân sách token
</details>

### Câu 25

Bạn soát chi phí một app và ghép mỗi phát hiện với một cách xử lý. Hai cặp nào ghép đúng? **(Chọn hai)**

- **A.** Cùng một sổ tay 15.000 token đi kèm mọi câu hỏi → prompt caching.
- **B.** Agent đọc lại cùng một tài liệu ở mỗi lượt chat → Message Batches.
- **C.** Việc chạy lúc 3 giờ sáng, hôm sau mới có người đọc → hạ tier model.
- **D.** Báo cáo dài 900 chữ, màn hình chỉ hiện 100 chữ → yêu cầu output ngắn lại.
- **E.** Chia email thành hai nhóm bằng model đắt nhất → prompt caching.

<details><summary>Đáp án</summary>

**A và D.** Hỏi hai câu cho mỗi dòng: token loại nào đang phí, và có ai chờ không.

Bẫy: Ba cặp sai thật ra là: batch, prompt caching, và hạ tier.

**Ví dụ:**

```python
def goi_y(phat_hien):
    if phat_hien["output_khong_ai_doc"]:
        return "yêu cầu output ngắn lại"
    if phat_hien["phan_lap_lai_token"] > 5_000:
        return "prompt caching" if phat_hien["co_nguoi_cho"] else "prompt caching + batch"
    if not phat_hien["co_nguoi_cho"]:
        return "batch"
    return "thử tier nhỏ hơn bằng eval"
```

Chủ đề: Chi phí và hoá đơn
</details>

### Câu 26

Trung tâm bảo hành xe đạp có hai bản prompt chẩn đoán lỗi. Mỗi bản đều đẹp trong buổi demo, và cùng một ca đôi khi cho kết luận khác nhau. Cách so sánh nào phù hợp nhất?

- **A.** Nhờ một thợ giỏi xem câu trả lời đầu tiên của mỗi ca, và chọn bản hợp ý thợ hơn.
- **B.** Cố định `seed` để mỗi ca chỉ còn một câu trả lời, rồi so hai bản trên lần chạy đó.
- **C.** Chạy mỗi bản đúng một lần trên toàn bộ bộ ca, rồi chọn bản có tổng điểm cao hơn.
- **D.** Chạy mỗi ca nhiều lần với cả hai bản, so tỷ lệ đạt và tỷ lệ lỗi nặng.

<details><summary>Đáp án</summary>

**D.** Output thay đổi giữa các lần chạy, nên một lần chạy có thể chỉ là may mắn. Nhiều lần chạy cho ra **tỷ lệ**.

Bẫy: Chênh vài ca trong một lần chạy có thể là nhiễu.

**Ví dụ:**

```python
def do(prompt, so_lan=5):
    diem = [cham(ca, chan_doan(prompt, ca)) for ca in bo_ca for _ in range(so_lan)]
    return {
        "dat": diem.count("dat") / len(diem),
        "loi_nang": diem.count("loi_nang") / len(diem),   # theo dõi riêng, đừng gộp vào điểm
    }

print(do(PROMPT_A), do(PROMPT_B))              # cùng bộ ca, cùng số lần
```

Chủ đề: Sampling và độ ổn định
</details>

### Câu 27

Trực tổng đài cứu hộ hỏi trên cùng một sổ tay dài, khoảng 25 phút một câu, và ngồi chờ câu trả lời. Breakpoint đặt sau sổ tay, TTL mặc định. Usage: gần như lần nào cũng ghi cache, gần như không đọc. Thay đổi nào giảm chi phí nhiều nhất?

- **A.** Đặt `ttl: "1h"` cho breakpoint sẵn có, để cache còn sống tới câu hỏi sau.
- **B.** Bỏ breakpoint đi, để không phải trả phí ghi cache ở mỗi câu hỏi nữa.
- **C.** Gửi các câu hỏi qua Message Batches, để token của sổ tay được giảm nửa giá.
- **D.** Dời breakpoint xuống sau câu hỏi, để mỗi lần cache được nhiều token hơn.

<details><summary>Đáp án</summary>

**A.** Prefix vẫn y hệt, chỉ là cache hết hạn sau 5 phút. Khoảng cách 25 phút nằm gọn trong TTL 1 giờ.

Bẫy: Batch rẻ hơn thật, nhưng có người đang **ngồi chờ** trong ca cứu hộ.

**Ví dụ:**

```python
system = [{
    "type": "text",
    "text": SO_TAY,
    "cache_control": {"type": "ephemeral", "ttl": "1h"},   # bỏ ttl thì chỉ sống 5 phút
}]
# Ghi đắt hơn (2x thay vì 1,25x), nhưng những câu sau chỉ trả giá đọc
```

Chủ đề: Prompt caching
</details>

### Câu 28

Trợ lý viết code chạy Opus có streaming. Chữ đầu tiên hiện sớm, nhưng đoạn code dài chạy ra quá chậm. Sếp cân nhắc fast mode mà sợ giảm chất lượng. Phát biểu nào đúng?

- **A.** Vẫn là model đó, chỉ sinh token nhanh hơn, và mỗi token có giá cao hơn so với chế độ thường.
- **B.** Nó chủ yếu rút ngắn thời gian tới chữ đầu tiên, còn tốc độ sinh chữ sau đó thì không đổi.
- **C.** Request được chuyển sang một model nhỏ hơn, nên câu trả lời kém hơn một chút nhưng rẻ hơn.
- **D.** Nó tắt thinking để trả lời sớm hơn, nên phải tăng effort nếu muốn giữ nguyên chất lượng.

<details><summary>Đáp án</summary>

**A.** Fast mode đổi **tốc độ sinh** và giá, không đổi model. Đúng với triệu chứng: chữ chạy ra chậm.

Bẫy: Nếu vấn đề là chữ đầu tiên ra muộn thì fast mode không phải cách chữa. Và đổi tốc độ giữa hội thoại thì mất cache.

**Ví dụ:**

```python
response = client.messages.create(
    model="claude-opus-5-5",                   # chỉ một số model có fast mode
    max_tokens=8000,
    speed="fast",                              # cùng model, nhanh hơn, giá cao hơn
    messages=messages,
)
print(response.usage.speed)                    # "fast" hoặc "standard"
```

Chủ đề: Chọn tier
</details>

### Câu 29

Xưởng may dùng Claude đọc hợp đồng. Trước khi gửi, code ước lượng số token bằng số từ nhân 1,3. Từ khi đổi sang model mới, một số hợp đồng bị trả lỗi prompt quá dài. Cách sửa nào đáng tin nhất?

- **A.** Đặt breakpoint sau phần hướng dẫn, để các token đã cache không còn chiếm chỗ trong cửa sổ.
- **B.** Đếm trọn request bằng `count_tokens` với ID model mới, rồi cộng `max_tokens`.
- **C.** Đo lại hệ số trên vài chục hợp đồng bằng model mới, rồi dùng hệ số đó cho mọi hợp đồng về sau.
- **D.** Giữ hệ số cũ và hạ `max_tokens` đi 30% để bù phần chênh.

<details><summary>Đáp án</summary>

**B.** Mỗi thế hệ model cắt chữ một kiểu, và mỗi hợp đồng lệch một mức. Chỉ có đếm bằng chính model đích mới đúng cho từng request.

Bẫy: Hệ số mới đo cẩn thận vẫn là số trung bình, nên hợp đồng nhiều bảng biểu vẫn lọt. Token đọc từ cache vẫn chiếm chỗ.

**Ví dụ:**

```python
dem = client.messages.count_tokens(          # miễn phí, đếm bằng đúng tokenizer của MODEL
    model=MODEL, system=SYSTEM, tools=TOOLS, messages=messages,
).input_tokens

# SAI:  so_token = len(hop_dong.split()) * 1.3
if dem + MAX_TOKENS > CUA_SO:                # ĐÚNG: cộng cả chỗ cho câu trả lời
    chia_nho(hop_dong)
```

Chủ đề: Ngân sách token
</details>

### Câu 30

App tư vấn thuốc bật server-side fallback: model đầu từ chối thì model khác trả lời. Ở đây model đầu thường viết được vài câu rồi mới từ chối. Báo cáo chi phí đọc `usage` ngoài cùng và nhân với giá model được gọi. Ngày có nhiều lượt từ chối, báo cáo lệch hoá đơn. Nên ghi nhận thế nào?

- **A.** Tính theo giá model được gọi, vì lượt bị từ chối luôn miễn phí.
- **B.** Cộng từng mục trong `usage.iterations`, theo giá model của mục đó.
- **C.** Tắt fallback và tự gửi lại, vì response không cho biết model nào đã trả lời.
- **D.** Giữ cách đọc `usage` ngoài cùng, vì API đã cộng sẵn token của mọi lượt vào đó.

<details><summary>Đáp án</summary>

**B.** `usage` ngoài cùng chỉ mô tả lượt được trả về. `iterations` ghi từng lượt kèm model của nó.

Bẫy: Từ chối **giữa chừng** thì vẫn bị tính tiền. Từ chối trước khi viết chữ nào thì tuỳ loại, xem `trigger.category` ở khối `fallback`.

**Ví dụ:**

```python
tong = 0.0
for luot in response.usage.iterations or []:
    gia = BANG_GIA[luot.model]                 # giá của model đã chạy lượt NÀY
    tong += luot.input_tokens * gia["input"] + luot.output_tokens * gia["output"]

ghi_so(tien=tong, model_tra_loi=response.model)
```

Chủ đề: Chi phí và hoá đơn
</details>

### Câu 31

App ôn thi lái xe gửi cả hội thoại ở mỗi lượt, với một breakpoint sau system prompt. `cache_read_input_tokens` luôn bằng đúng cỡ system prompt, còn `input_tokens` tăng dần theo từng lượt. Thay đổi nào giảm chi phí nhiều nhất mà không đổi nội dung model đọc?

- **A.** Kéo TTL của breakpoint hiện có lên 1 giờ, để cache sống lâu hơn.
- **B.** Rút gọn system prompt xuống còn một nửa, để mỗi lượt phải gửi ít token hơn trước.
- **C.** Thêm một breakpoint ở khối cuối của tin nhắn mới nhất trong mỗi request.
- **D.** Chỉ gửi năm tin nhắn gần nhất, và bỏ hẳn phần hội thoại cũ hơn.

<details><summary>Đáp án</summary>

**C.** Phần đang tăng là lịch sử, mà lịch sử nằm sau breakpoint nên trả giá đầy đủ. Cần một breakpoint cuốn theo nó.

Bẫy: System prompt đã được đọc từ cache rồi, nên tối ưu thêm ở đó không đáng bao nhiêu.

**Ví dụ:**

```python
response = client.messages.create(
    model=MODEL,
    max_tokens=1000,
    system=[{"type": "text", "text": SYSTEM, "cache_control": {"type": "ephemeral"}}],
    messages=messages,
    cache_control={"type": "ephemeral"},       # tự đặt ở khối cuối, tự dời theo hội thoại
)
```

Chủ đề: Prompt caching
</details>

### Câu 32

App giao đồ ăn gán một trong 30 nhãn cho 1,5 triệu đánh giá mỗi ngày, nhãn phải hiện trong một giây. Bản thử bằng Opus đúng 96%, nhưng mất ba giây và vượt ngân sách. Đội có sẵn 800 đánh giá đã gắn nhãn. Nên làm gì trước?

- **A.** Giữ Opus và gửi qua Message Batches mỗi đêm, để giảm nửa giá mà không mất độ chính xác.
- **B.** Chạy tập có nhãn trên Haiku, đo cả độ trễ, và dùng nó nếu đạt mức cho phép.
- **C.** Giữ Opus và hạ `max_tokens` về đúng độ dài một nhãn.
- **D.** Chuyển sang model mạnh hơn nữa, vì nó suy luận tốt hơn nên cần ít token và ra sớm hơn.

<details><summary>Đáp án</summary>

**B.** Việc đơn giản, khối lượng lớn, cần nhanh: đúng chỗ của tier nhỏ. Có tập nhãn thì đo là biết ngay.

Bẫy: Batch rẻ một nửa nhưng nhãn phải hiện trong **một giây**. Có người chờ thì loại batch.

**Ví dụ:**

```python
for model in ["claude-haiku-5-5", "claude-opus-5-6"]:
    dung, tre = 0, []
    for ca in tap_800:
        t = time.perf_counter()
        dung += gan_nhan(model, ca["chu"]) == ca["nhan"]
        tre.append(time.perf_counter() - t)
    print(model, dung / len(tap_800), sorted(tre)[int(0.95 * len(tre))])   # độ chính xác, p95
```

Chủ đề: Chọn tier
</details>

### Câu 33

Hãng tàu dùng Haiku 4.5 với `budget_tokens` là 12.000 và `max_tokens` là 6.000. Mọi request bị từ chối. Ngoài ra kế toán tính chi phí từ phần chữ hiển thị, nên luôn thấp hơn hoá đơn. Hai cách sửa nào đúng? **(Chọn hai)**

- **A.** Đổi sang `adaptive`, vì Haiku 4.5 sẽ tự chọn ngân sách thinking phù hợp.
- **B.** Đặt `max_tokens` lớn hơn `budget_tokens`, chừa thêm chỗ cho câu trả lời.
- **C.** Lấy `usage.output_tokens` để tính tiền, vì thinking cũng tính theo giá output.
- **D.** Giữ nguyên hai con số và bật streaming, để request không bị kiểm tra trước.
- **E.** Đặt `display: "summarized"`, để chỉ trả tiền cho phần tóm tắt của thinking.

<details><summary>Đáp án</summary>

**B và C.** Thinking nằm **trong** `max_tokens`, nên ngân sách thinking phải nhỏ hơn trần. Và thinking tính tiền như output, dù có hiện ra hay không.

Bẫy: Haiku 4.5 không nhận `adaptive`. `display` chỉ đổi thứ bạn nhìn thấy.

**Ví dụ:**

```python
response = client.messages.create(
    model="claude-haiku-4-5",
    max_tokens=16_000,                                       # phải LỚN HƠN budget_tokens
    thinking={"type": "enabled", "budget_tokens": 12_000},
    messages=messages,
)
tien_output = response.usage.output_tokens * GIA_OUTPUT      # đã gồm thinking
```

Chủ đề: Thinking và effort
</details>

### Câu 34

Agent quản kho đặt một breakpoint ở khối cuối của mỗi request, và thường đọc cache rất tốt. Sau những lượt thêm khoảng 30 khối chữ, gọi tool và kết quả xen kẽ, `cache_read_input_tokens` về 0 và lượng ghi tăng vọt. Cách sửa là gì?

- **A.** Chuyển sang automatic caching, để API tự dời breakpoint theo hội thoại sau mỗi lượt.
- **B.** Chỉ giữ một breakpoint sau system prompt, để vị trí của nó không bao giờ thay đổi.
- **C.** Thêm một breakpoint nữa ở khối cuối của lượt trước.
- **D.** Kéo TTL của breakpoint đang có lên 1 giờ.

<details><summary>Đáp án</summary>

**C.** Từ mỗi breakpoint, hệ thống chỉ dò ngược 20 khối để tìm cache cũ. Lượt thêm 30 khối đẩy cache cũ ra ngoài tầm dò.

Bẫy: Cache chưa hết hạn, chỉ là không được tìm thấy. Automatic caching cũng dò theo đúng luật 20 khối đó.

**Ví dụ:**

```python
def dat_breakpoint(messages, cuoi_luot_truoc):
    """Mỗi content là danh sách khối dạng dict."""
    for m in messages:
        for khoi in m["content"]:
            khoi.pop("cache_control", None)            # xoá dấu cũ, tối đa chỉ được 4
    for vi_tri in (cuoi_luot_truoc, -1):               # điểm đã ghi lần trước, và khối mới nhất
        messages[vi_tri]["content"][-1]["cache_control"] = {"type": "ephemeral"}
```

Chủ đề: Prompt caching
</details>

### Câu 35

Dịch vụ đọc phiếu nhập kho chạy Opus 5, tắt thinking và ép `tool_choice` vào tool `luu_phieu`. Đội muốn sang Opus 5.6 mà vẫn đo được chất lượng. Hai thay đổi nào cần có? **(Chọn hai)**

- **A.** Thay bằng `budget_tokens` vừa đủ cho việc trích xuất, để giữ mức chi phí như cũ.
- **B.** Giữ `tool_choice` ép tool, vì cách này được nhận khi request không bật thinking.
- **C.** Dùng `tool_choice` là `auto` với tool `strict`, và dặn trong prompt khi nào phải gọi.
- **D.** Bỏ `thinking: disabled`, ghi rõ effort, và chọn mức effort bằng bộ regression.
- **E.** Chỉ đổi ID model, vì hai model cùng dòng Opus nhận cùng một bộ tham số.

<details><summary>Đáp án</summary>

**C và D.** Hai tham số bị chặn, mỗi đáp án thay một cái. `strict` vẫn giữ được hình dạng dữ liệu.

Bẫy: Opus 5.6 từ chối cả `disabled`, `budget_tokens` lẫn ép tool, bất kể kết hợp thế nào.

**Ví dụ:**

```python
response = client.messages.create(
    model="claude-opus-5-6",
    max_tokens=4000,
    # BỎ:  thinking={"type": "disabled"}
    output_config={"effort": "low"},                  # mức đã qua bộ regression
    # BỎ:  tool_choice={"type": "tool", "name": "luu_phieu"}
    tool_choice={"type": "auto"},
    tools=[{"name": "luu_phieu", "description": MO_TA, "strict": True, "input_schema": SCHEMA}],
    system="Đọc phiếu xong thì luôn gọi luu_phieu đúng một lần.",
    messages=messages,
)
```

Chủ đề: Chuyển model
</details>

### Câu 36

Trưởng phòng giao làm tính năng gợi ý quà tặng và nói: "Cứ chọn model tốt nhất". Chưa ai nêu ngưỡng chất lượng, thời gian chờ hay ngân sách. Việc đầu tiên nên làm là gì?

- **A.** Bắt đầu bằng model đắt nhất, và chỉ xem lại lựa chọn khi có người phàn nàn về chi phí.
- **B.** Hỏi thử mỗi model vài câu về quà tặng, rồi chọn model có câu trả lời nghe hay nhất.
- **C.** Lấy model đứng đầu bảng xếp hạng công khai, vì đó là thước đo khách quan nhất hiện có.
- **D.** Hỏi rõ ngưỡng chất lượng, độ trễ và ngân sách, rồi so các model theo đúng yêu cầu đó.

<details><summary>Đáp án</summary>

**D.** "Tốt nhất" chưa có nghĩa khi chưa biết tốt theo tiêu chí nào.

Bẫy: Benchmark công khai không đo việc gợi ý quà của bạn.

**Ví dụ:**

```python
# Chốt những con số này với người giao việc TRƯỚC khi thử model
YEU_CAU = {"ty_le_goi_y_hop_ly": 0.85, "p95_giay": 2.0, "usd_moi_nghin_luot": 1.5}

def dat_yeu_cau(kq):
    return (kq["ty_le_goi_y_hop_ly"] >= YEU_CAU["ty_le_goi_y_hop_ly"]
            and kq["p95_giay"] <= YEU_CAU["p95_giay"]
            and kq["usd_moi_nghin_luot"] <= YEU_CAU["usd_moi_nghin_luot"])
```

Chủ đề: Chọn tier
</details>

### Câu 37

Trợ lý đặt tour đổi `tool_choice` theo từng giai đoạn của hội thoại để hướng Claude tới đúng tool. System prompt và tool không đổi, nhưng phần lịch sử cứ bị ghi lại vào cache. Thay đổi nào giữ cache tốt nhất?

- **A.** Viết chỉ dẫn của giai đoạn vào system prompt, và cập nhật mỗi khi chuyển bước.
- **B.** Dời breakpoint xuống tin nhắn cuối, để lịch sử được cache lại sau mỗi lần đổi.
- **C.** Đổi thứ tự tool theo từng giai đoạn, để tool đang cần dùng luôn đứng ở đầu danh sách.
- **D.** Giữ `tool_choice` cố định, và viết trong message rằng bước này nên dùng tool nào.

<details><summary>Đáp án</summary>

**D.** Đổi `tool_choice` làm mất cache phần messages. Lời dặn thêm vào cuối hội thoại thì không đụng tới prefix.

Bẫy: Đổi tool hoặc system prompt còn tệ hơn, vì chúng đứng **trước** messages. Mất ở đâu là mất từ đó trở đi.

**Ví dụ:**

```python
# SAI:  tool_choice={"type": "tool", "name": "tim_khach_san"}  -> đổi là mất cache lịch sử
messages.append({
    "role": "user",
    "content": f"{tin_khach}\n\n(Bước này: ưu tiên dùng tim_khach_san.)",
})
response = client.messages.create(
    model=MODEL, max_tokens=2000, tools=TOOLS, messages=messages,
    tool_choice={"type": "auto"},              # giống nhau ở mọi lượt
)
```

Chủ đề: Prompt caching
</details>

### Câu 38

Một đồng nghiệp muốn bỏ SDK Python và tự gọi HTTP để bớt một thư viện. Đội nhiều khả năng sẽ phải tự viết lại phần nào?

- **A.** Prompt caching, vì `cache_control` được SDK xử lý ngay trên máy của bạn.
- **B.** Xác thực, vì endpoint HTTP không nhận API key mà cần token do SDK cấp.
- **C.** Retry có backoff, kiểu dữ liệu cho request và response, và phần đọc luồng streaming.
- **D.** Tool use, vì API chỉ chấp nhận định nghĩa tool được gửi từ SDK chính thức.

<details><summary>Đáp án</summary>

**C.** SDK chỉ là lớp tiện ích bọc quanh HTTP. Mọi tính năng của API đều dùng được khi gọi thẳng.

Bẫy: Ba lựa chọn sai đều gán cho SDK thứ vốn nằm trong request HTTP.

**Ví dụ:**

```python
# Gọi thẳng vẫn được, nhưng mọi thứ dưới đây là việc của bạn
r = httpx.post(
    "https://api.anthropic.com/v1/messages",
    headers={"x-api-key": KEY, "anthropic-version": "2023-06-01"},
    json={"model": MODEL, "max_tokens": 500, "messages": messages},
    timeout=60,
)
r.raise_for_status()      # chưa có: retry, backoff, kiểu dữ liệu, đọc streaming
```

Chủ đề: SDK và HTTP
</details>

### Câu 39

Bản model mới qua hết bộ regression gồm 40 phiếu gửi hàng do dev tự viết. Lên production, nó sai nhiều ở phiếu viết tắt và phiếu ghi hai món, là hai kiểu rất phổ biến. Thay đổi nào bảo vệ lần nâng cấp sau tốt nhất?

- **A.** Xem thêm điểm benchmark công khai của bản mới.
- **B.** Lên tier cao hơn ở lần nâng cấp sau, vì nó đọc chữ viết tắt tốt hơn.
- **C.** Tăng số phiếu do dev tự viết từ 40 lên 400, theo đúng các kiểu câu đang có.
- **D.** Dựng lại bộ test từ phiếu thật gần đây, có nhãn đã kiểm tra.

<details><summary>Đáp án</summary>

**D.** Bộ test chỉ bắt được lỗi ở kiểu input mà nó có. Thiếu kiểu input thì thêm bao nhiêu ca cùng kiểu cũng vô ích.

Bẫy: 400 ca tự viết nghe nhiều, nhưng vẫn thiếu đúng hai kiểu đang hỏng.

**Ví dụ:**

```python
mau = random.sample(phieu_that_90_ngay_qua, 300)
bo_test = [{"input": p["chu"], "dung": nguoi_kiem_tra(p)} for p in mau]

# Báo điểm theo từng kiểu, để kiểu hiếm không bị điểm chung che mất
for kieu in ["day_du", "viet_tat", "hai_mon"]:
    print(kieu, do_chinh_xac([c for c in bo_test if phan_kieu(c) == kieu]))
```

Chủ đề: Chuyển model
</details>

### Câu 40

Trạm khí tượng thêm 25 tool vào request. Câu hỏi của người dùng không đổi, và Claude chưa gọi tool nào, nhưng `input_tokens` tăng mạnh. Giải thích nào đúng?

- **A.** Tool chỉ tính tiền khi được gọi, nên đây là lỗi đếm và cần mở ticket hỗ trợ.
- **B.** Tên, mô tả và schema của tool là input, cộng thêm đoạn hướng dẫn dùng tool mà API tự chèn.
- **C.** API chạy thử từng tool một lần để kiểm tra, và kết quả chạy thử được tính vào input.
- **D.** Tool được tính như output ở lượt đầu, rồi chuyển sang cột input từ lượt thứ hai.

<details><summary>Đáp án</summary>

**B.** Model phải đọc định nghĩa tool thì mới biết có tool gì. Đã đọc là input, dù có gọi hay không.

Bẫy: Ba lựa chọn sai đều bịa ra một luật tính tiền không có trong tài liệu.

**Ví dụ:**

```python
khong_tool = client.messages.count_tokens(model=MODEL, messages=messages)
co_tool = client.messages.count_tokens(model=MODEL, messages=messages, tools=TOOLS)

# Cùng một câu hỏi, chưa tool nào được gọi:
print(co_tool.input_tokens - khong_tool.input_tokens)   # số token mà 25 tool chiếm ở MỌI request
```

Chủ đề: Ngân sách token
</details>

## Phần 3: câu 41 đến 60

### Câu 41

Trường học chấm 5.000 bài luận mỗi đêm bằng request thường. Hướng dẫn chấm có bốn câu, mỗi bài luận chỉ gửi một lần, giáo viên hai ngày sau mới xem. Cách nào giảm chi phí nhiều nhất mà không đổi cách model chấm?

- **A.** Hạ effort xuống `low`, vì chấm bài là việc lặp đi lặp lại hằng đêm.
- **B.** Gửi các bài qua Message Batches, giữ nguyên prompt và model.
- **C.** Đặt breakpoint sau mỗi bài luận, để bài luận được tính theo giá đọc cache.
- **D.** Đặt breakpoint sau bốn câu hướng dẫn, vì mọi request đều có phần này.

<details><summary>Đáp án</summary>

**B.** Không ai chờ, và gần như không có phần nào lặp lại. Batch giảm nửa giá cho cả input lẫn output mà request vẫn y nguyên.

Bẫy: Bài luận không được gửi lần thứ hai, nên cache chỉ tốn thêm phí ghi. Hạ effort có thể rẻ hơn, nhưng nó đổi cách model chấm.

**Ví dụ:**

```python
batch = client.messages.batches.create(requests=[
    {
        "custom_id": bai["id"],                  # để ghép kết quả với bài
        "params": {                              # y hệt request thường, chỉ rẻ hơn một nửa
            "model": MODEL,
            "max_tokens": 2000,
            "system": HUONG_DAN_CHAM,
            "messages": [{"role": "user", "content": bai["noi_dung"]}],
        },
    }
    for bai in cac_bai_luan
])
```

Chủ đề: Batch
</details>

### Câu 42

Chatbot bán vé xem phim dùng streaming. Bảng theo dõi chi phí ghi `usage.output_tokens` đọc ở event `message_start`, và con số luôn gần bằng 0. Đội muốn số đúng mà khách vẫn thấy chữ chạy dần. Nên sửa thế nào?

- **A.** Cộng `output_tokens` của mọi event `message_delta` trong luồng lại với nhau.
- **B.** Tắt streaming, rồi đọc `usage` trong response trọn vẹn.
- **C.** Đọc `usage` ở event `message_delta` cuối cùng của luồng.
- **D.** Gom phần chữ khách nhìn thấy, rồi đếm bằng `count_tokens`.

<details><summary>Đáp án</summary>

**C.** Lúc `message_start` tới, model chưa viết gì. Số cuối cùng, gồm cả thinking, nằm ở `message_delta` cuối.

Bẫy: Số trong `message_delta` là số cộng dồn, cộng thêm lần nữa là đếm trùng. Đếm phần chữ nhìn thấy thì sót thinking.

**Ví dụ:**

```python
with client.messages.stream(model=MODEL, max_tokens=2000, messages=messages) as luong:
    for su_kien in luong:
        if su_kien.type == "text":
            hien_cho_khach(su_kien.text)
        elif su_kien.type == "message_delta":
            token_output = su_kien.usage.output_tokens    # số cộng dồn: GÁN, không cộng

ghi_chi_phi(token_output)
# Gọn hơn: luong.get_final_message().usage.output_tokens
```

Chủ đề: Chi phí và hoá đơn
</details>

### Câu 43

Công ty điện có 160.000 biên bản cần gắn nhãn trong đêm, tất cả dùng chung bảng hướng dẫn 9.000 token đặt ở đầu. Đội chọn Message Batches. Hai điều nào đúng khi thiết kế? **(Chọn hai)**

- **A.** Nên bật thêm fast mode cho batch, để chắc chắn xong trước buổi sáng.
- **B.** Phải bỏ cache, vì request trong batch không dùng được prompt caching.
- **C.** Phải chia thành nhiều batch, vì mỗi batch tối đa 100.000 request hoặc 256 MB.
- **D.** Có thể ghép kết quả theo thứ tự gửi, vì batch xử lý lần lượt từng request.
- **E.** Vẫn nên đặt breakpoint sau bảng hướng dẫn, dù không chắc request nào cũng trúng cache.

<details><summary>Đáp án</summary>

**C và E.** Chạm mốc nào trước thì chia ở mốc đó. Bảng hướng dẫn nằm trong **mọi** request, nên ở đây 256 MB sẽ tới trước. Giảm giá của batch và cache cộng dồn được. Request chạy song song nên cache trúng ở mức cố gắng, không phải lần nào cũng trúng.

Bẫy: Fast mode không dùng được với batch. Kết quả không theo thứ tự, nên phải ghép bằng `custom_id`.

**Ví dụ:**

```python
SYSTEM = [{
    "type": "text", "text": BANG_HUONG_DAN,
    "cache_control": {"type": "ephemeral", "ttl": "1h"},    # batch có thể chạy quá 5 phút
}]

def chia_batch(cac_request, max_so=100_000, max_byte=250_000_000):    # chừa chút dưới 256 MB
    nhom, byte = [], 0
    for req in cac_request:                      # mỗi req chứa cả SYSTEM ở trên
        n = len(json.dumps(req).encode())
        if nhom and (len(nhom) == max_so or byte + n > max_byte):
            yield nhom
            nhom, byte = [], 0
        nhom.append(req)
        byte += n
    if nhom:
        yield nhom

for nhom in chia_batch(cac_request):
    client.messages.batches.create(requests=nhom)
```

Chủ đề: Batch
</details>

### Câu 44

Một dev viết code gửi tài liệu dài tới Opus 5.6 và muốn xử lý đúng khi gần đầy cửa sổ. Hai phát biểu nào đúng? **(Chọn hai)**

- **A.** Khi input quá dài, API tự bỏ bớt các tin nhắn cũ nhất rồi trả lời tiếp như bình thường.
- **B.** HTTP 200 nghĩa là câu trả lời đã viết xong, nên không cần xem `stop_reason`.
- **C.** Riêng input đã lớn hơn cửa sổ thì API trả 400, và hạ `max_tokens` không cứu được.
- **D.** Input cộng `max_tokens` lớn hơn cửa sổ thì request vẫn được nhận, nhưng câu trả lời có thể bị dừng giữa chừng.
- **E.** Phần input đọc từ cache không tính vào cửa sổ, nên tài liệu đã cache thì gửi dài bao nhiêu cũng được.

<details><summary>Đáp án</summary>

**C và D.** Đây là hai mốc khác nhau. Quá mốc input thì bị từ chối ngay. Vượt mốc trong lúc viết thì dừng với `model_context_window_exceeded`.

Bẫy: API không tự cắt bớt giúp bạn, và cache chỉ đổi giá. HTTP 200 vẫn đi kèm được với câu trả lời dở dang.

**Ví dụ:**

```python
try:
    r = client.messages.create(model=MODEL, max_tokens=8000, messages=messages)
except anthropic.BadRequestError:                # input quá dài (hoặc request sai): 400
    raise                                        # gửi lại y nguyên cũng hỏng

if r.stop_reason in ("max_tokens", "model_context_window_exceeded"):
    danh_dau_chua_xong(r)                        # HTTP 200 nhưng chữ còn dở
else:
    luu(lay_chu(r))
```

Chủ đề: Ngân sách token
</details>

### Câu 45

Agent dọn code cũ chạy hàng chục lượt trong một hội thoại có cache. Hai thay đổi nào giữa hội thoại làm mất cache của phần lịch sử? **(Chọn hai)**

- **A.** Đổi `output_config.effort` của request từ `low` sang `high` khi chuyển từ bước đọc sang bước sửa.
- **B.** Gửi lượt tiếp theo sau 2 phút, thay vì 10 giây.
- **C.** Sửa câu mô tả của một tool trong danh sách `tools`.
- **D.** Thêm một tin nhắn mới vào cuối hội thoại.
- **E.** Đổi `max_tokens` từ 2.000 lên 8.000.

<details><summary>Đáp án</summary>

**A và C.** Effort được viết vào prompt, còn tool đứng đầu prefix. Đổi một trong hai thì phần phía sau không còn khớp.

Bẫy: Thêm vào **cuối** thì phần trước vẫn y nguyên. TTL mặc định là 5 phút, nên chờ 2 phút vẫn còn cache.

**Ví dụ:**

```python
CO_DINH = {                                      # đặt một lần cho cả hội thoại
    "model": MODEL,
    "tools": TOOLS,
    "system": SYSTEM,
    "output_config": {"effort": "high"},         # chọn theo bước cần nghĩ nhiều nhất
    "cache_control": {"type": "ephemeral"},
}
r = client.messages.create(**CO_DINH, max_tokens=8000, messages=lich_su)
print(r.usage.cache_read_input_tokens)           # tụt về 0 giữa chừng là prefix vừa đổi
```

Chủ đề: Prompt caching
</details>

### Câu 46

App trò chuyện học lịch sử sắp sang model có tokenizer khác. Mỗi buổi học có khoảng 25 lượt, mỗi lượt gửi lại cả hội thoại. Giá mỗi token không đổi. Cách nào dự báo hoá đơn mới đáng tin nhất?

- **A.** Gửi thử một câu hỏi trên model mới, rồi nhân mọi số liệu tháng trước theo mức chênh vừa thấy.
- **B.** Lấy mẫu vài buổi học thật, đếm trọn request của từng lượt bằng ID model mới.
- **C.** Đếm system prompt và tool bằng ID model mới, rồi nhân hoá đơn cũ theo tỷ lệ đó.
- **D.** Giữ dự báo cũ, vì giá mỗi token không đổi thì hoá đơn cũng không đổi.

<details><summary>Đáp án</summary>

**B.** Phần lớn token nằm ở hội thoại được gửi đi gửi lại. Mẫu đếm phải chứa đúng phần đó, ở đủ các lượt. `count_tokens` chỉ đếm input, nên phần output thì chạy thử vài buổi rồi đọc `usage`.

Bẫy: Phần cố định dễ đếm nhưng không đại diện cho phần còn lại. Một request thử thì quá ít để suy ra cả tháng.

**Ví dụ:**

```python
def token_ca_buoi(buoi_hoc, model):
    tong = 0
    for i, tin in enumerate(buoi_hoc):
        if tin["role"] == "user":                # mỗi lượt user là một request
            tong += client.messages.count_tokens(
                model=model, system=SYSTEM,
                messages=buoi_hoc[: i + 1],      # gửi lại cả phần trước đó
            ).input_tokens
    return tong

print(sum(token_ca_buoi(b, MODEL_MOI) for b in cac_buoi_mau))
```

Chủ đề: Ngân sách token
</details>

### Câu 47

Dịch vụ tính phí cầu đường chuyển từ Haiku 4.5 sang Sonnet 5.5. Code cũ gửi `thinking` kiểu `enabled` với `budget_tokens` 8.000, và luôn coi khối đầu tiên của response là thinking. Hai thay đổi nào cần làm? **(Chọn hai)**

- **A.** Đổi sang `adaptive`, bỏ `budget_tokens`, và chỉnh độ sâu bằng effort.
- **B.** Đặt effort `max`, để model nghĩ đúng 8.000 token ở mọi request như trước.
- **C.** Đọc từng khối theo `type`, vì câu dễ có thể không có khối thinking.
- **D.** Giảm `budget_tokens` xuống 4.000, cho vừa giới hạn của Sonnet 5.5.
- **E.** Thêm header beta về interleaved thinking, vì Sonnet 5.5 đòi khai báo nó.

<details><summary>Đáp án</summary>

**A và C.** Một thay đổi chữa lỗi 400, một thay đổi chữa phần đọc response. Với `adaptive`, model tự quyết định có nghĩ hay không.

Bẫy: Lỗi 400 đến từ kiểu `enabled`, không phải từ con số. Không mức effort nào tạo lại được một ngân sách cố định.

**Ví dụ:**

```python
# SAI trên Sonnet 5.5: thinking={"type": "enabled", "budget_tokens": 8000}  -> 400
response = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=16000,
    thinking={"type": "adaptive"},
    output_config={"effort": "medium"},
    messages=messages,
)

# SAI:  tra_loi = response.content[1].text     (câu dễ chỉ có một khối)
tra_loi = lay_chu(response)
```

Chủ đề: Chuyển model
</details>

### Câu 48

Cổng hỗ trợ bán vé chạy Opus để gán nhãn cho từng yêu cầu. Chương trình cần **trọn** nhãn rồi mới chuyển cho nhân viên đang chờ, và nhãn về quá chậm. Hai cách nào có thể làm nhãn về sớm hơn? **(Chọn hai)**

- **A.** Gửi các yêu cầu qua Message Batches, để chúng được xử lý song song.
- **B.** Chuyển sang Haiku, nếu tập có nhãn cho thấy độ chính xác vẫn đạt.
- **C.** Đặt `display` là `omitted`, để model bỏ qua bước suy luận.
- **D.** Bật streaming, để chương trình nhận được nhãn từ những chữ đầu tiên.
- **E.** Hạ effort, rồi kiểm tra lại độ chính xác trên tập có nhãn.

<details><summary>Đáp án</summary>

**B và E.** Muốn xong sớm thì phải sinh nhanh hơn hoặc sinh ít token hơn. Model nhỏ làm việc đầu, effort thấp làm việc sau.

Bẫy: Streaming giúp người đọc thấy chữ sớm, nhưng chương trình vẫn phải chờ đủ nhãn. `display` chỉ ẩn phần thinking, model vẫn nghĩ.

**Ví dụ:**

```python
def do(model, effort):
    bat_dau, dung = time.perf_counter(), 0
    for ca in tap_co_nhan:
        r = client.messages.create(
            model=model, max_tokens=4000, output_config={"effort": effort},
            messages=[{"role": "user", "content": ca["yeu_cau"]}],
        )
        dung += lay_chu(r).strip() == ca["nhan"]
    n = len(tap_co_nhan)
    return dung / n, (time.perf_counter() - bat_dau) / n     # (độ đúng, giây mỗi nhãn)

print(do("claude-opus-5-6", "low"), do("claude-haiku-5-5", "low"))
```

Chủ đề: Chọn tier
</details>

### Câu 49

Phòng khám thú y tra liều thuốc. System prompt có hai khối: ba câu dặn dò, rồi bảng liều 12.000 token. Breakpoint đặt ở khối đầu. Mọi request đều có `cache_creation_input_tokens` và `cache_read_input_tokens` bằng 0. Cách sửa nào giảm chi phí nhiều nhất mà model vẫn đọc y như cũ?

- **A.** Dời breakpoint xuống cuối bảng liều.
- **B.** Dời breakpoint xuống cuối câu hỏi, để cả request nằm trong cache.
- **C.** Rút bảng liều xuống còn một nửa.
- **D.** Giữ breakpoint ở khối đầu, và kéo TTL lên 1 giờ để cache kịp được đọc lại.

<details><summary>Đáp án</summary>

**A.** Ghi và đọc cùng bằng 0 nghĩa là chưa có gì được cache. Ba câu dặn dò ngắn hơn ngưỡng tối thiểu nên API bỏ qua, không báo lỗi.

Bẫy: Câu hỏi mỗi lần một khác, nên breakpoint ở đó chỉ có ghi. Rút gọn bảng liều thì đổi nội dung model đọc.

**Ví dụ:**

```python
system = [
    {"type": "text", "text": BA_CAU_DAN_DO},     # SAI nếu đặt breakpoint ở đây: quá ngắn
    {
        "type": "text",
        "text": BANG_LIEU,
        "cache_control": {"type": "ephemeral"},  # ĐÚNG: khối cuối cùng còn giống nhau
    },
]
messages = [{"role": "user", "content": cau_hoi}]   # mỗi lần một khác, để sau breakpoint
```

Chủ đề: Prompt caching
</details>

### Câu 50

Agent lập lịch trình du lịch đang ghim một model. Bản mới cùng tier viết lịch trình được khen hơn, nhưng chạy thử thấy nó gọi API giá vé nhiều gấp đôi, mà số lượt gọi mỗi ngày có hạn. Hai việc nào nên làm? **(Chọn hai)**

- **A.** Chạy các yêu cầu cũ trên cả hai bản, so độ đúng của giá vé, số lượt gọi API và thời gian mỗi phiên.
- **B.** Chuyển sang bản mới ngay và hạ effort một bậc, để số lượt gọi API giảm xuống.
- **C.** Chuyển sang bản mới ngay và đặt cảnh báo khi gần hết lượt gọi trong ngày.
- **D.** Cho khách chấm mù từng cặp lịch trình, rồi chọn bản được điểm cao hơn.
- **E.** Giữ bản đang ghim cho tới khi có kết quả so sánh.

<details><summary>Đáp án</summary>

**A và E.** Hệ thống có nhiều yêu cầu, nên phải đo đủ từng yêu cầu trước khi đổi. Trong lúc đo thì production giữ nguyên.

Bẫy: Chấm mù chỉ đo văn phong. Hai lựa chọn chuyển ngay đều để khách chịu rủi ro trước khi có số liệu.

**Ví dụ:**

```python
for model in (BAN_DANG_GHIM, BAN_MOI):
    phien = [chay_agent(model, yeu_cau) for yeu_cau in yeu_cau_cu]
    n = len(phien)
    print(
        model,
        "giá vé đúng:", sum(p.gia_ve_dung for p in phien) / n,
        "lượt gọi API:", sum(p.so_luot_goi for p in phien) / n,
        "giây:", sum(p.giay for p in phien) / n,
    )
```

Chủ đề: Chuyển model
</details>

### Câu 51

App chăm sóc khách phục vụ 300 tiệm spa. Mỗi request gồm hướng dẫn chung, hồ sơ của khách, rồi bảng dịch vụ dài của tiệm. Breakpoint duy nhất nằm sau hướng dẫn. Bảng dịch vụ tốn token nhất. Dữ liệu các tiệm phải tách riêng. Thay đổi nào giảm chi phí nhiều nhất?

- **A.** Gộp bảng dịch vụ của cả 300 tiệm thành một khối chung ở đầu, và thêm breakpoint sau khối đó.
- **B.** Đưa bảng dịch vụ lên trước hồ sơ khách, và thêm breakpoint ngay sau bảng đó.
- **C.** Giữ thứ tự cũ, và thêm một breakpoint ở cuối request.
- **D.** Giữ thứ tự cũ, và kéo TTL của breakpoint lên 1 giờ.

<details><summary>Đáp án</summary>

**B.** Xếp theo mức dùng chung: mọi tiệm → một tiệm → một khách. Khách sau của cùng tiệm sẽ đọc được bảng dịch vụ từ cache.

Bẫy: Gộp cả 300 tiệm thì cache trúng luôn luôn, nhưng lộ dữ liệu chéo, và mỗi request phải trả tiền đọc một khối khổng lồ.

**Ví dụ:**

```python
CACHE = {"type": "ephemeral"}
system = [
    {"type": "text", "text": HUONG_DAN_CHUNG, "cache_control": CACHE},        # mọi tiệm
    {"type": "text", "text": bang_dich_vu[ma_tiem], "cache_control": CACHE},  # riêng một tiệm
]
messages = [{"role": "user", "content": ho_so_khach + "\n\n" + yeu_cau}]      # riêng một khách
```

Chủ đề: Prompt caching
</details>

### Câu 52

Hãng sửa máy giặt thử model mới để viết phiếu chẩn đoán. Chẩn đoán đúng hơn 9%, nhưng 5% phiếu sai cấu trúc bắt buộc, còn model cũ thì không sai. Đội muốn chẩn đoán tốt hơn mà không mất cấu trúc. Nên làm gì?

- **A.** Chuyển luôn, vì mức tăng 9% lớn hơn mức lỗi 5%.
- **B.** Chuyển luôn, rồi thêm bộ kiểm tra để loại bỏ 5% phiếu sai cấu trúc trước khi chúng tới thợ sửa.
- **C.** Sửa prompt cho model mới, chạy lại cả phần chấm chẩn đoán lẫn phần chấm cấu trúc, và chỉ chuyển khi cả hai đều đạt.
- **D.** Tăng `max_tokens` cho model mới, và coi mọi response không bị cắt là đúng cấu trúc.

<details><summary>Đáp án</summary>

**C.** Hai con số đo hai thứ khác nhau nên không bù trừ được. Prompt viết cho model cũ thường phải chỉnh lại cho model mới.

Bẫy: Loại bỏ phiếu sai là chấp nhận 5% ca sửa không có chẩn đoán. Đó là che lỗi, chưa phải sửa.

**Ví dụ:**

```python
def duoc_chuyen(moi, cu):
    """Phải đạt CẢ HAI. Không lấy điểm bên này bù cho bên kia."""
    return moi["chan_doan"] >= cu["chan_doan"] and moi["dung_cau_truc"] >= cu["dung_cau_truc"]

cu = {"chan_doan": 0.80, "dung_cau_truc": 1.00}
print(duoc_chuyen({"chan_doan": 0.89, "dung_cau_truc": 0.95}, cu))   # False: chưa chuyển
print(duoc_chuyen({"chan_doan": 0.88, "dung_cau_truc": 1.00}, cu))   # True: sau khi sửa prompt
```

Chủ đề: Chuyển model
</details>

### Câu 53

Script Python dùng SDK để báo cáo mọi batch đã tạo, nhưng luôn chỉ thấy 20 batch đầu. Ngoài ra, khi gọi thẳng Messages API, nó gửi lại mọi request lỗi, kể cả request sai định dạng. Hai cách sửa nào đúng? **(Chọn hai)**

- **A.** Gọi lại `list()` với đúng tham số cũ, cho tới khi `has_more` là `False`.
- **B.** Tìm chữ "rate limit" trong thông báo lỗi để biết request nào nên gửi lại.
- **C.** Bắt từng lớp lỗi: gửi lại khi gặp `RateLimitError`, không gửi lại khi gặp `BadRequestError`.
- **D.** Lặp thẳng trên kết quả của `list()`, để SDK tự lấy các trang sau.
- **E.** Đọc trường `content` của response để biết request hỏng vì lý do gì.

<details><summary>Đáp án</summary>

**C và D.** Hai lỗi, hai cách chữa: một cái về phân trang, một cái về phân loại lỗi. SDK có sẵn cả hai.

Bẫy: Gọi lại với tham số cũ thì mãi chỉ nhận trang đầu. Chữ trong thông báo lỗi có thể đổi, còn lớp lỗi thì ổn định.

**Ví dụ:**

```python
# SAI:  client.messages.batches.list(limit=20).data      (chỉ là một trang)
for batch in client.messages.batches.list(limit=20):     # tự lật hết các trang
    print(batch.id, batch.processing_status)

try:
    response = client.messages.create(model=MODEL, max_tokens=1000, messages=messages)
except anthropic.RateLimitError:                 # 429: gửi lại sau
    dua_lai_hang_cho(messages)
except anthropic.BadRequestError as loi:         # 400: gửi lại cũng hỏng
    ghi_log_va_bo(messages, loi)
```

Chủ đề: SDK và HTTP
</details>

### Câu 54

Tổng đài đặt xe yêu cầu chữ đầu tiên hiện trong 1,2 giây. Một dev chạy lại hội thoại cũ trên Sonnet và Haiku, tắt streaming, đo tổng thời gian. Haiku xong sớm hơn, nhưng câu trả lời cũng ngắn hơn. Phép đo nào cho biết Haiku có đạt yêu cầu không?

- **A.** Bật streaming trên cả hai model, đo thời gian tới chữ cuối ở từng lượt.
- **B.** Cho 10% khách dùng thử Haiku trong hai tuần, rồi so điểm hài lòng.
- **C.** Đo số token mỗi giây của hai model, rồi chọn model có tốc độ sinh cao hơn.
- **D.** Bật streaming trên cả hai model, đo thời gian tới chữ đầu ở từng lượt.

<details><summary>Đáp án</summary>

**D.** Yêu cầu nói về chữ **đầu tiên**, nên phải đo đúng con số đó, trong đúng điều kiện chạy thật là có streaming.

Bẫy: Tổng thời gian và tốc độ sinh đều là số đo thật, nhưng trả lời câu hỏi khác. Haiku xong sớm có thể chỉ vì viết ngắn.

**Ví dụ:**

```python
def giay_toi_chu_dau(model, messages):
    bat_dau = time.perf_counter()
    with client.messages.stream(model=model, max_tokens=1000, messages=messages) as luong:
        for _ in luong.text_stream:              # dừng đồng hồ ngay ở mẩu chữ đầu tiên
            return time.perf_counter() - bat_dau

for model in ("claude-sonnet-5-6", "claude-haiku-5-5"):
    so_do = [giay_toi_chu_dau(model, luot) for luot in cac_luot_that]
    print(model, "đạt" if max(so_do) <= 1.2 else "chưa đạt")
```

Chủ đề: Chọn tier
</details>

### Câu 55

Viện khảo cổ chạy một batch mô tả hiện vật sau mỗi đợt khai quật, và chỉ tải kết quả khi viết báo cáo, có khi hai tháng sau. Batch vẫn hiện trong danh sách, nhưng kết quả không tải được nữa. Nên thay đổi gì?

- **A.** Gửi lại đúng batch đó khi cần, vì API trả lại kết quả cũ cho request giống hệt.
- **B.** Tải bằng Console thay cho API, vì Console giữ kết quả lâu bằng danh sách batch.
- **C.** Đặt thời hạn lưu dài hơn lúc tạo batch.
- **D.** Tải kết quả về kho của mình ngay khi batch xong.

<details><summary>Đáp án</summary>

**D.** Kết quả chỉ tải được trong 29 ngày kể từ lúc tạo batch. Cần lâu hơn thì phải tự lưu.

Bẫy: Gửi lại là chạy mới và trả tiền lần nữa, chữ có thể khác bản cũ. Hai lựa chọn còn lại dựa vào tính năng không có.

**Ví dụ:**

```python
while client.messages.batches.retrieve(batch_id).processing_status != "ended":
    time.sleep(60)

with open(f"ket_qua_{batch_id}.jsonl", "w", encoding="utf-8") as f:
    for dong in client.messages.batches.results(batch_id):
        f.write(dong.to_json(indent=None) + "\n")      # lưu trước mốc 29 ngày
```

Chủ đề: Batch
</details>

### Câu 56

Agent soạn niên giám thể thao đọc hàng trăm trang mỗi phiên, và mỗi kỷ lục phải kèm tên tài liệu gốc. Đã bật cache. Phiên dài vẫn lỗi 400 vì prompt quá dài. Cách nào giúp phiên chạy hết mà vẫn giữ được nguồn?

- **A.** Lưu từng kỷ lục kèm tên tài liệu vào file ghi chú, rồi xoá kết quả tool cũ khỏi context.
- **B.** Hạ `max_tokens`, để dành thêm chỗ cho lịch sử.
- **C.** Thay các kết quả tool cũ bằng một đoạn ngắn tóm tắt nhận định chung về mùa giải.
- **D.** Kéo TTL của cache lên 1 giờ, để kết quả tool cũ không bị tính lại là input mới.

<details><summary>Đáp án</summary>

**A.** Phải bớt input, nhưng phần cần giữ là cặp kỷ lục và tên tài liệu. Ghi cặp đó ra ngoài trước, rồi mới xoá.

Bẫy: Tóm tắt nhận định cũng làm context ngắn lại, nhưng mất tên tài liệu, đúng thứ đề bắt giữ.

**Ví dụ:**

```python
def ghi_ky_luc(ky_luc, ten_tai_lieu, trang):        # một tool cho agent gọi
    with open("ghi_chu.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"ky_luc": ky_luc, "nguon": ten_tai_lieu, "trang": trang},
                           ensure_ascii=False) + "\n")

def xoa_ket_qua_cu(messages, giu=5):
    """Giữ khối tool_result để không hỏng cặp với tool_use, chỉ thay phần nội dung dài."""
    ket_qua = [k for m in messages if isinstance(m["content"], list)
               for k in m["content"] if k["type"] == "tool_result"]
    for khoi in ket_qua[:-giu]:
        khoi["content"] = "[đã xoá, xem ghi_chu.jsonl]"
```

Chủ đề: Ngân sách token
</details>

### Câu 57

Công ty cấp nước dùng Haiku đọc chỉ số từ phiếu công tơ. Trên tập có nhãn, Haiku không đạt ngưỡng ở mọi mức effort, còn Sonnet và Opus đều đạt. Lỗi thường gặp là đọc nhầm số, nhưng JSON vẫn đúng schema. Nên chọn cách nào?

- **A.** Chuyển bước đọc chỉ số sang Sonnet.
- **B.** Giữ Haiku, chạy mỗi phiếu ba lần rồi lấy số xuất hiện nhiều nhất.
- **C.** Giữ Haiku, và chỉ chuyển phiếu sang Opus khi JSON sai schema.
- **D.** Chuyển bước đọc chỉ số sang Opus, để có khoảng cách an toàn lớn nhất.

<details><summary>Đáp án</summary>

**A.** Chọn tier rẻ nhất vượt qua eval. Haiku đã thử hết mức effort mà vẫn trượt, nên bậc kế tiếp là Sonnet.

Bẫy: Số đọc nhầm vẫn nằm trong JSON hợp lệ, nên kiểm tra schema không phát hiện ra. Opus cũng đạt, nhưng trả thêm tiền mà không cần.

**Ví dụ:**

```python
phieu = {"ma": "CT-17", "chi_so": 4812}          # số thật trên phiếu là 4872

print(isinstance(phieu["chi_so"], int))          # True: đúng schema, mà số vẫn sai
print(phieu["chi_so"] == 4872)                   # False: chỉ tập có nhãn mới bắt được

TIER_DOC_CHI_SO = "claude-sonnet-5-6"            # tier rẻ nhất vượt qua tập có nhãn
```

Chủ đề: Chọn tier
</details>

### Câu 58

Công ty thẩm định nhà cũ gửi 7 request lần lượt cho mỗi hồ sơ. Mỗi request gồm hướng dẫn ngắn, trọn hồ sơ 80 trang, rồi một câu hỏi về một hạng mục như mái hay điện. Chưa dùng cache. Hồ sơ chiếm gần hết token. Hai cách nào, mỗi cách dùng riêng, giảm chi phí trực tiếp nhất? **(Chọn hai)**

- **A.** Hạ `max_tokens` của mỗi request, để bảy câu trả lời ngắn lại.
- **B.** Đặt breakpoint ngay sau phần hướng dẫn, vì phần đó giống nhau ở mọi request.
- **C.** Đặt breakpoint ngay sau hồ sơ, để sáu request sau đọc lại từ cache.
- **D.** Tải hồ sơ lên Files API và dùng `file_id`, để hồ sơ chỉ bị tính tiền một lần.
- **E.** Hỏi cả bảy hạng mục trong một request, rồi kiểm tra lại chất lượng.

<details><summary>Đáp án</summary>

**C và E.** Cùng một hồ sơ đang bị trả giá đầy đủ bảy lần. Cách chữa phải làm cho nó được đọc rẻ hơn, hoặc được gửi ít lần hơn.

Bẫy: `file_id` giúp khỏi tải lại file, nhưng nội dung vẫn tính là input ở mỗi request. Cache sau phần hướng dẫn thì đúng kỹ thuật mà chữa nhầm phần nhỏ.

**Ví dụ:**

```python
ho_so_co_cache = {
    "type": "text", "text": ho_so,
    "cache_control": {"type": "ephemeral"},      # ĐÚNG: breakpoint sau khối dài dùng chung
}
for cau_hoi in BAY_HANG_MUC:                     # request 1 ghi cache, request 2-7 đọc lại
    client.messages.create(
        model=MODEL, max_tokens=2000, system=HUONG_DAN,
        messages=[{"role": "user", "content": [ho_so_co_cache, {"type": "text", "text": cau_hoi}]}],
    )

# Tiền cho phần hồ sơ, tính theo số lần giá input thường (mức giá phổ biến):
#   không cache: 7        có cache: 1,25 + 6 × 0,1 = 1,85        hỏi gộp một lần: 1
```

Chủ đề: Chi phí và hoá đơn
</details>

### Câu 59

Ban quản lý chung cư dùng Sonnet ở effort `low` để tóm tắt quy chế dài. Bản tóm tắt hay sót các ngoại lệ nằm tận phụ lục. Input chiếm phần lớn chi phí và ngân sách gần cạn. Bước tiếp theo nào hợp lý nhất?

- **A.** Chạy lại các quy chế bị sót trên Opus ở effort `low`, so số lỗi và chi phí mỗi bản.
- **B.** Thêm vào prompt câu "hãy đọc thật kỹ phần phụ lục", giữ nguyên effort `low`.
- **C.** Chạy lại các quy chế bị sót ở effort cao hơn, so số lỗi và chi phí mỗi bản.
- **D.** Tách quy chế thành từng chương, tóm tắt riêng từng chương, rồi ghép lại.

<details><summary>Đáp án</summary>

**C.** Thử đổi effort trước khi đổi tier. Tăng effort chủ yếu thêm output, còn lên Opus thì cả phần input khổng lồ cũng đắt hơn.

Bẫy: Tách chương làm mất đúng mối nối giữa điều khoản và ngoại lệ ở phụ lục, tức là làm lỗi nặng thêm.

**Ví dụ:**

```python
for muc in ("low", "medium", "high"):            # cùng model, chỉ đổi một thứ
    r = client.messages.create(
        model="claude-sonnet-5-6",
        max_tokens=16000,                        # effort cao cần thêm chỗ cho thinking
        output_config={"effort": muc},
        messages=messages,
    )
    print(muc, dem_ngoai_le_bi_sot(lay_chu(r)), tinh_tien(r.usage))
# Mọi mức đều sót thì mới thử lên tier.
```

Chủ đề: Chọn tier
</details>

### Câu 60

Công cụ soát hợp đồng bảo hiểm đúng ở ca thường, nhưng sai ở ca phải nối nhiều điều khoản. `stop_reason` luôn là `end_turn`. Prompt đã rõ và có ví dụ. Đội có tập ca khó đã gắn nhãn. Bước tiếp theo nào hợp lý nhất?

- **A.** Tăng gấp đôi `max_tokens`, để model có thêm chỗ mà suy luận sâu hơn.
- **B.** Gửi kèm toàn bộ kho hợp đồng, để model có đủ dữ kiện mà đối chiếu.
- **C.** Chạy mỗi ca khó ba lần với cấu hình cũ, rồi lấy câu trả lời dài nhất.
- **D.** Tăng effort riêng cho nhóm ca khó, rồi chạy lại tập có nhãn.

<details><summary>Đáp án</summary>

**D.** Phần còn thiếu là suy luận nhiều bước, và effort là núm điều khiển việc đó. Chỉ tăng ở nhóm cần thì ca thường vẫn rẻ và nhanh.

Bẫy: `end_turn` nghĩa là câu trả lời không bị cắt, nên trần cao hơn không đổi gì. Dài hơn không có nghĩa là đúng hơn.

**Ví dụ:**

```python
def soat(hop_dong):
    muc = "high" if la_ca_kho(hop_dong) else "low"     # chỉ tốn thêm ở nơi cần
    return client.messages.create(
        model=MODEL,
        max_tokens=16000,
        output_config={"effort": muc},
        messages=[{"role": "user", "content": hop_dong}],
    )

dung = sum(lay_chu(soat(ca["hop_dong"])) == ca["dap_an"] for ca in tap_ca_kho)
```

Chủ đề: Thinking và effort
</details>

---

## Bảng đáp án

| Câu | +1 | +2 | +3 | +4 | +5 | +6 | +7 | +8 | +9 | +10 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1–10 | B | D | B | C | D | BC | D | A | A | B |
| 11–20 | A | AD | BC | C | AC | BC | A | A | BD | B |
| 21–30 | AC | C | C | A | AD | D | A | A | B | B |
| 31–40 | C | B | BC | C | CD | D | D | C | D | B |
| 41–50 | B | C | CE | CD | AC | B | AC | BE | A | AE |
| 51–60 | B | C | CD | D | D | A | A | CE | C | D |

Hàng "11–20", cột "+3" là câu 13.

## Chấm theo chủ đề

Sai từ một phần ba số câu của một chủ đề trở lên thì đọc lại bài tương ứng trước khi làm đề khác.

| Chủ đề | Câu | Ôn lại |
|---|---|---|
| Ngân sách token | 12, 24, 29, 40, 44, 46, 56 | [05_model_selection_optimization](05_model_selection_optimization.md), mục 1, "Token và đếm token" và "Ngân sách context" |
| Sampling và độ ổn định | 4, 14, 16, 26 | [05_model_selection_optimization](05_model_selection_optimization.md), mục 1, "Sampling" |
| Thinking và effort | 11, 15, 18, 20, 22, 33, 60 | [05_model_selection_optimization](05_model_selection_optimization.md), mục 1, từ "Thinking và effort" đến "Ba thứ dễ nhầm" |
| Chọn tier | 2, 5, 7, 28, 32, 36, 48, 54, 57, 59 | [05_model_selection_optimization](05_model_selection_optimization.md), mục 2 |
| Chuyển model | 6, 8, 17, 35, 39, 47, 50, 52 | [05_model_selection_optimization](05_model_selection_optimization.md), mục 2, từ "Phát hành phiên bản mới" |
| Chi phí và hoá đơn | 3, 10, 13, 25, 30, 42, 58 | [05_model_selection_optimization](05_model_selection_optimization.md), mục 3 |
| Prompt caching | 19, 27, 31, 34, 37, 45, 49, 51 | [05_model_selection_optimization](05_model_selection_optimization.md), mục 4 |
| Batch | 21, 23, 41, 43, 55 | [02_applications_integration](02_applications_integration.md), phần A, "Batch" |
| SDK và HTTP | 1, 9, 38, 53 | [02_applications_integration](02_applications_integration.md), phần A "Dùng SDK hay gọi HTTP thẳng" và phần D "Files API" |

Hay sai câu **chọn hai**? Đọc lại [dạng D](dang_de.md#dạng-d-select-two): chấm từng lựa chọn một, đừng chọn cho đủ hai.

Luyện tiếp: [Đề mảng 1](de_mang_1.md) · [Đề mảng 2](de_mang_2.md) · [Đề mảng 3](de_mang_3.md) · [Đề mảng 4](de_mang_4.md) · [Đề mảng 6](de_mang_6.md) · [Đề mảng 7](de_mang_7.md) · [Đề mảng 8](de_mang_8.md) · [Đề trộn 60 câu](de_thi_thu.md) · [Dạng đề và mẹo chọn](dang_de.md) · [Từ điển](tu_dien.md)
