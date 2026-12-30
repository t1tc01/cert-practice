# Mảng 5: Model Selection and Optimization

> Dự đoán hành vi từ token, sampling và thinking; chọn tier theo ràng buộc quyết định; xử lý nguồn chi phí lớn nhất trước.

Thực hành: [lab bám đề 5.1–5.3](../lab_de_thi/huong_dan/mang_5.md), [lab_offline bài 5](../lab_offline/README.md)

## 1. Cơ chế sinh

### Token và đếm token
Tokenizer có thể đổi giữa các thế hệ, nên cùng văn bản có thể tốn nhiều token hơn trên model mới. Trước khi chia chunk hoặc dự báo chi phí, **đếm lại cho đúng model đích**:

```python
n = client.messages.count_tokens(
    model="claude-opus-5-5", system=SYSTEM, messages=messages, tools=tools,
).input_tokens
```

Đừng dùng tokenizer của hãng khác (như `tiktoken`) hay công thức "1 token = 4 ký tự", nhất là với tiếng Việt.

- "4 ký tự" chỉ là mức **trung bình của tiếng Anh**, hợp để hiểu khái niệm chứ không hợp để tính ngân sách.
- Từ thế hệ Claude 4.7, tokenizer mới cho ra nhiều hơn **khoảng 30%** token với cùng văn bản. Giá mỗi token không đổi thì hoá đơn vẫn tăng.
- `count_tokens` **miễn phí** và cho con số ước lượng rất sát. Muốn biết chính xác đã tốn bao nhiêu thì đọc `usage` của response.

### Ngân sách context: đếm cả request

Context window chứa **cả input lẫn output**. Vì vậy phải đếm trọn request, gồm system prompt, định nghĩa tool, ảnh và lịch sử, rồi cộng thêm chỗ cho câu trả lời:

```python
MAX_TOKENS = 8_000
CUA_SO = 1_000_000                       # context window của model đích

dem = client.messages.count_tokens(
    model=MODEL, system=SYSTEM, tools=TOOLS, messages=messages,
).input_tokens

if dem + MAX_TOKENS > CUA_SO:
    messages = chia_nho(messages)        # hàm bạn tự viết: chia tài liệu, gộp kết quả sau
```

| Dấu hiệu | Nghĩa | Sửa |
|---|---|---|
| 400 "prompt is too long" | Riêng **input** đã quá cửa sổ | Chia nhỏ, tóm tắt, xoá output tool cũ. Hạ `max_tokens` vô ích |
| `stop_reason: model_context_window_exceeded` | Input vừa, nhưng output viết tới lúc **đầy cửa sổ** | Chia nhỏ input. Tăng `max_tokens` vô ích |
| `stop_reason: max_tokens` | Chạm trần output bạn đặt | Tăng `max_tokens`, hoặc hạ effort |

**Input + `max_tokens` lớn hơn cửa sổ thì sao?** Từ thế hệ 4.5, API **vẫn nhận** request, rồi dừng giữa chừng nếu viết tới lúc đầy. API không tự cắt bớt phần cũ giúp bạn. Vì vậy code phải coi cả `max_tokens` lẫn `model_context_window_exceeded` là **chưa xong**, đừng lưu như bản hoàn chỉnh.

**Bốn lưu ý khi đếm:**

- **Đừng thay bằng hệ số khác.** "Số từ × 1,3" hay "hệ số cũ × 1,3" vẫn là đoán. Mỗi tài liệu lệch một kiểu, nên phải đếm từng request bằng model đích.
- **Đếm đúng phần chiếm nhiều token.** Chat gửi lại cả lịch sử ở mỗi lượt, nên dự báo phải đếm **trọn vài hội thoại thật, từng lượt một**. Chỉ đếm system prompt và tool rồi nhân tỷ lệ lên là đo nhầm chỗ.
- **Cache không giải phóng chỗ.** Token đọc từ cache rẻ hơn nhưng vẫn nằm trong context window.
- `count_tokens` không nhận ảnh hay PDF gửi bằng URL hoặc `file_id` (hãy gửi base64), và không nhận request có server tool như web search.

Thêm tool là thêm input, kể cả khi model chưa gọi tool nào: tên, mô tả và schema đều tính token, và API chèn thêm một đoạn system prompt hướng dẫn dùng tool.

### Sampling
Ở mỗi bước, model có một **phân phối xác suất** trên các token kế tiếp rồi **lấy mẫu** một token.

- **Temperature**: làm phân phối nhọn (thấp, ít bất ngờ) hay phẳng (cao, đa dạng).
- **top_p**: chỉ lấy trong nhóm token có tổng xác suất đạt p.
- **top_k**: chỉ lấy trong k token cao nhất.

Ba điều phải nhớ:
1. Kể cả temperature 0 cũng **không** đảm bảo output giống hệt nhau.
2. Model mới **từ chối** giá trị khác mặc định của cả ba (400). Đáp án "giảm temperature" vì thế thường sai.
3. Từ phiên bản API `2026-10-21` (SDK Python 2.x trở lên dùng sẵn), gửi `temperature`, `top_p` hay `top_k` là 400 trên **mọi** model, kể cả khi đặt đúng giá trị mặc định.

Hệ quả cho test: assert trên **cấu trúc hoặc tiêu chí**, chạy nhiều lần, không so chuỗi y hệt.

**Cùng một request mà lúc ra nhãn này, lúc ra nhãn khác?** Đó là do lấy mẫu, không phải SDK sửa request. Những thứ sau **không** làm output giống hệt nhau:

| Đáp án nghe hợp lý | Sự thật |
|---|---|
| Đặt `seed` cố định | Messages API không có tham số này |
| Bật prompt caching | Cache chỉ lưu phần đọc prompt, không đụng tới việc sinh chữ |
| Đổi API key giữa các lần gọi | API không nhớ gì giữa các request |
| Ghim ID model | Giữ cho model không đổi, nhưng mỗi lần vẫn lấy mẫu lại |

Việc nên làm: đo tỷ lệ nhất quán trên tập có nhãn, rồi thêm ví dụ cho các ca nằm giữa hai nhãn. So hai bản prompt thì chạy **mỗi ca nhiều lần**, so tỷ lệ đạt và tỷ lệ lỗi nặng.

### Thinking và effort
- **Thinking**: model viết ra phần suy luận trước khi trả lời. Token thinking tính tiền như output và **tính vào `max_tokens`**. `max_tokens` nhỏ có thể bị dùng hết trước khi có chữ nào hiển thị.
- **Adaptive thinking**: model tự quyết định có nghĩ không và nghĩ bao nhiêu, `thinking={"type": "adaptive"}`.
- **Effort**: núm vặn mức công sức tổng thể, `output_config={"effort": "low"}`, từ `low` tới `max`.
- **`budget_tokens`** (cách cũ): deprecated, model mới trả 400.

| Công việc | Effort |
|---|---|
| Phân loại, trích xuất đơn giản, nhạy độ trễ | `low` |
| Việc thường ngày | `medium` / `high` |
| Suy luận khó, code phức tạp | `high` trở lên, khi đo thấy có lợi |

Đổi thinking hoặc effort giữa chừng có thể làm mất cache. Hãy cố định theo từng loại tác vụ.

Năm điều hay bị hỏi về effort:

- **Effort chỉnh cả số lần gọi tool**, không riêng thinking. Agent nghiên cứu bị đặt `low` sẽ tìm ít hơn, bỏ bước kiểm tra chéo, mà câu trả lời vẫn trôi chảy. Đặt effort riêng cho từng tính năng, đừng dùng chung một cấu hình.
- **Effort là gợi ý, `max_tokens` mới là trần cứng.** Ở `low`, model vẫn có thể nghĩ khi gặp câu khó.
- **Hạ effort không làm câu trả lời ngắn lại bao nhiêu.** Phần chữ dài thì sửa prompt: "chỉ trả nhãn và một câu lý do".
- **Mức mặc định khác nhau theo model** (bảng dưới). Đổi model mà không ghi effort thì chất lượng có thể tụt, dù code không đổi. Luôn ghi rõ effort.
- **`adaptive` không phải một mức effort.** `adaptive` là giá trị của `thinking`. Effort chỉ có `low`, `medium`, `high`, `xhigh`, `max`, và có tác dụng kể cả khi không bật thinking.

**Muốn model suy luận sâu hơn thì chỉnh gì?** Tăng effort cho đúng nhóm ca khó, rồi chạy lại tập có nhãn. Những cách sau không làm model nghĩ sâu hơn:

| Đáp án nghe hợp lý | Sự thật |
|---|---|
| Tăng `max_tokens` khi câu trả lời không hề bị cắt | Trần cao hơn, cách nghĩ vẫn vậy |
| Chạy model yếu ba lần rồi lấy đa số | Giảm sai ngẫu nhiên, không thêm năng lực, mà tốn gấp ba |
| Chọn câu trả lời dài nhất | Dài không có nghĩa là đúng |
| Nhét thêm cả database vào prompt | Thêm nhiễu. Lỗi là nối dữ kiện, không phải thiếu dữ kiện |

### Thinking theo từng model

| Model | Cấu hình thinking | Effort mặc định |
|---|---|---|
| Haiku 4.5 | **Chỉ** nhận `{"type": "enabled", "budget_tokens": N}`. Gửi `adaptive` là 400 | Không hỗ trợ effort |
| Opus 4.6, Sonnet 4.6 | `adaptive`. `budget_tokens` còn chạy nhưng đã deprecated | `high` |
| Opus 4.7 tới Opus 5, Sonnet 5 | `adaptive`. `budget_tokens` bị 400 | `high` |
| Sonnet 5.5 | `adaptive`. `budget_tokens` và `disabled` bị 400 | `high` |
| Opus 5.5, Opus 5.6, Sonnet 5.6 | Như trên, thinking luôn bật | **`medium`** |
| Haiku 5.5 | `adaptive`. `budget_tokens` bị 400 | **`medium`** |

Với kiểu cũ, `budget_tokens` phải từ 1.024 và **nhỏ hơn `max_tokens`**. Đó là mức nhắm tới: model thường dùng ít hơn, và như vậy không phải là lỗi.

### Đọc response có thinking

- **Không phải lúc nào cũng có khối thinking.** Với câu dễ, adaptive thinking bỏ qua luôn. Code đọc `content[1]` sẽ hỏng ở đúng những câu ngắn. Chọn khối theo `type`:

```python
tra_loi = "".join(k.text for k in response.content if k.type == "text")
```

- **Phần thinking bạn thấy không phải phần bạn trả tiền.** Trên model mới, khối thinking mặc định để **trống**; đặt `display: "summarized"` thì có bản tóm tắt. Cả hai trường hợp đều tính tiền **toàn bộ** thinking gốc, nên `display` không giúp tiết kiệm.
- Vì thế đừng ước lượng output bằng cách đếm chữ hiển thị. Đọc `usage.output_tokens`; phần thinking nằm ở `usage.output_tokens_details.thinking_tokens`. Khi streaming, lấy ở `message_delta`.
- Muốn hiện phần tóm tắt cho người dùng khi streaming: hiển thị `thinking_delta`, và **giữ nguyên khối thinking kèm chữ ký** khi lưu lượt đó để gửi lại.

### Bị cắt vì thinking: tăng trần hay hạ effort?

Cùng triệu chứng: `stop_reason: max_tokens`, gần hết output là thinking. Đọc ràng buộc trong đề để chọn:

| Đề nói | Chọn |
|---|---|
| Việc đơn giản, cần chữ đầu tiên ra nhanh | **Hạ effort** |
| Eval cho thấy việc này cần suy luận sâu | **Tăng `max_tokens`**, chừa chỗ cho cả thinking lẫn câu trả lời |

### Ba thứ dễ nhầm khi nói về giới hạn token

| | Phạm vi | Có cưỡng chế không |
|---|---|---|
| `max_tokens` | Một request | **Có**, cắt ngang |
| `task_budget` (beta) | Cả vòng lặp agent, nhiều request | Không. Model thấy số còn lại và tự liệu sức |
| Context awareness | Cả context window | Không. Haiku 4.5 và Sonnet 4.5 **tự được API báo** số token còn lại sau mỗi lần gọi tool, bạn không cần tự chèn |

`task_budget` quá nhỏ làm agent **từ chối hoặc bỏ dở việc**. Đo mức dùng thật rồi đặt lại cho vừa, và vẫn giữ `max_tokens` làm trần cứng.

## 2. Chọn tier model

**Tier** là hạng model trong cùng một họ, đánh đổi giữa năng lực, tốc độ và giá: Haiku (nhanh, rẻ), Sonnet (cân bằng), Opus và Fable (mạnh, đắt hơn).

**Ràng buộc quyết định (binding constraint)** là yêu cầu mà nếu trượt thì mọi thứ khác vô nghĩa.

| Ràng buộc quyết định | Chọn |
|---|---|
| Khối lượng lớn, việc đơn giản | Tier **nhỏ nhất vượt qua eval** |
| Chất lượng của bước đó | Tier **mạnh nhất** |
| Độ trễ tương tác là giới hạn cứng | Tier **nhanh nhất** đạt chất lượng tối thiểu |

Chọn **theo từng bước**, không theo sản phẩm. Ví dụ hệ thống ticket: phân loại (nhỏ) → trích dữ liệu (nhỏ/vừa) → soạn trả lời khiếu nại pháp lý (mạnh).

### Khi đề không nói ràng buộc nào quan trọng nhất

- **Đề chưa có mục tiêu** ("chọn model tốt nhất giúp tôi"): việc đầu tiên là hỏi cho rõ ngưỡng chất lượng, độ trễ và ngân sách.
- **Cả ba đều quan trọng:** đo cả ba cùng lúc trên dữ liệu của mình rồi mới chọn. Đừng chốt hai cái rồi mới xem cái thứ ba.
- **Điểm benchmark công khai** không trả lời được câu hỏi nào về tác vụ của bạn.

### Bắt đầu thử từ đâu

| Cách | Hợp với | Làm thế nào |
|---|---|---|
| **Từ rẻ lên** | Khối lượng lớn, việc đơn giản, cần nhanh, làm prototype | Thử Haiku với eval của mình, chỉ lên tier khi đo thấy thiếu |
| **Từ mạnh xuống** | Suy luận khó, sai là đắt | Thử Opus trước, đạt rồi mới hạ effort hoặc hạ tier |

Trước khi đổi tier, thử **đổi effort trên model đang dùng**: ít thay đổi hơn mà thường đủ. Nếu mọi mức effort đều không đạt, lúc đó mới lên tier **rẻ nhất vượt qua eval**.

**Vì sao thử effort trước?** Lên tier thì **mọi** token đều đắt hơn, kể cả input. Tăng effort chủ yếu thêm token output. Hồ sơ dài mà câu trả lời ngắn thì tăng effort rẻ hơn hẳn.

**Hai tier chỉ chênh nhau một điểm phần trăm** trên tập có nhãn, việc lại đơn giản và nhiều: chọn tier rẻ.

**Đừng dùng "JSON sai schema" làm tín hiệu để đẩy ca khó lên model mạnh.** Model trích nhầm ngày vẫn trả JSON đúng schema, nên lỗi lọt qua.

### Rẻ mỗi request chưa chắc rẻ mỗi việc

Tier nhỏ có giá token thấp hơn, nhưng nếu nó cần nhiều lượt hơn hoặc hay phải chạy lại thì tổng tiền có thể tăng. Hãy so:

```
chi phí mỗi việc thành công = tổng tiền API / số việc hoàn thành đạt yêu cầu
```

| | Tiền mỗi lần chạy | Tỷ lệ xong việc | Tiền mỗi việc xong |
|---|---|---|---|
| Tier nhỏ | 0,03 USD | 50% | **0,06 USD** |
| Tier vừa | 0,05 USD | 95% | **0,053 USD** |

### Kết hợp nhiều model

| Cách | Chạy thế nào | Chọn khi |
|---|---|---|
| **Chia theo bước** | Tier nhỏ đọc và gán nhãn, tier mạnh viết báo cáo | Bước tốn token nhất lại là bước dễ |
| **Routing** | Phân loại request, việc dễ và việc khó đi hai đường | Đầu vào có hai nhóm khác hẳn nhau. Eval **riêng** từng đường |
| **Advisor tool** (beta) | Model rẻ làm việc, tự hỏi model mạnh khi gặp chỗ khó | Phần lớn bước đơn giản, thỉnh thoảng mới khó, và khó biết trước là lúc nào |

### Khi cần nhanh hơn

**TTFT** (time to first token) là thời gian tới chữ đầu tiên. **Tốc độ sinh** là số token mỗi giây sau đó. Hai thứ khác nhau, nên phải đo đúng cái đề đòi.

Ví dụ yêu cầu là "chữ đầu tiên trong 1 giây". Hãy phát lại hội thoại cũ trên cả hai model, **bật streaming**, ghi thời gian tới chữ đầu ở **từng lượt**. Đo tổng thời gian thì dễ bị lừa: model nhỏ xong sớm có khi chỉ vì nó viết ngắn hơn.

| Vấn đề | Cách xử lý |
|---|---|
| Người dùng nhìn màn hình trống | **Streaming**, và đo TTFT khi đang bật streaming |
| Chữ đầu ra chậm vì model nghĩ lâu | Hạ effort |
| Chữ đầu ra chậm vì prompt dài lặp lại | Prompt caching |
| Đoạn trả lời dài chạy ra quá chậm | **Fast mode**, hoặc tier nhanh hơn |
| **Chương trình** cần trọn câu trả lời, như một nhãn | Tier nhanh hơn hoặc hạ effort. Streaming không giúp, vì vẫn phải chờ đủ chữ |

**Fast mode** (`speed: "fast"`): **cùng một model**, không giảm chất lượng, sinh token nhanh hơn tới 2,5 lần với **giá cao hơn**. Nó cải thiện tốc độ sinh chứ không cải thiện TTFT, chỉ có ở một số model, không dùng được với Batch, và đổi qua lại giữa hai tốc độ làm mất cache.

### Phát hành phiên bản mới
1. Pin phiên bản hiện tại.
2. Chạy regression eval trên bản ứng viên với **prompt giống hệt**, để biết khác biệt đến từ model.
3. So theo **từng category**.
4. Triển khai theo giai đoạn: 5% → 25% → 100%, có đường quay lại.

"Mới hơn" hay "lớn hơn" không tự động là "tốt hơn cho prompt của tôi". Alias trôi lấy mất quyền quyết định thời điểm hành vi thay đổi.

**So hai phiên bản bằng những con số nào?** Mọi thứ mà hệ thống có yêu cầu, không chỉ chất lượng câu chữ:

| Loại việc | Đo thêm |
|---|---|
| Trích xuất, phân loại | Độ đúng từng trường, độ trễ, chi phí |
| Output đi vào hệ thống khác | Cấu trúc có đúng không |
| Agent | Chọn đúng tool, đúng tham số, **số lần gọi tool**, thời gian mỗi phiên |

- **Được chỗ này, hỏng chỗ kia thì chưa đổi.** Bản mới suy luận tốt hơn nhưng 5% sai định dạng: sửa prompt cho bản mới, chạy lại cả hai bộ, đạt hết mới chuyển.
- **Đừng chuyển trước rồi trông vào cảnh báo.** Cảnh báo chỉ kêu khi khách đã gặp lỗi.
- **Mỗi lần đổi một thứ.** Đổi model cùng lúc với schema thì không biết lỗi từ đâu.

**Hai loại phiên bản, đừng lẫn:**

- **ID model** quyết định model nào trả lời. Từ thế hệ 4.6, ID **không có ngày** (`claude-opus-5-6`) đã là một bản cố định, không tự trôi. Thế hệ 4.5 trở về trước thì bản cố định có ngày, còn tên ngắn như `claude-haiku-4-5` là alias.
- **`anthropic-version`** là phiên bản của **API**, không gắn với model. Đổi model không cần đổi header này.

**Bộ regression phải giống traffic thật.** Hai kiểu lọt lưới hay gặp trong đề:

- Bộ test do lập trình viên tự viết lúc ra mắt, thiếu các kiểu input đang phổ biến → lấy mẫu từ **traffic gần đây**, có đáp án đã xác nhận.
- Bộ test toàn ca ngắn, nhưng lỗi chỉ hiện ở phiên dài → thêm **phiên dài trọn vẹn**.

**Models API** (`client.models.retrieve(id)`, `client.models.list()`) cho biết giới hạn token và khả năng của từng model lúc chạy. Dùng nó để **đọc thông số**, đừng dùng nó để tự chọn "bản mới nhất" lúc khởi động.

### Model bị khai tử

**Deprecated** là vẫn chạy nhưng đã có ngày ngừng. **Retired** là gọi vào sẽ lỗi 404. Với model đã phát hành rộng rãi, Anthropic báo trước **ít nhất 60 ngày**.

"Vẫn đang chạy tốt" không phải lý do để chờ. Nhận thông báo là chạy eval với bản thay thế ngay, để còn thời gian sửa prompt trước ngày ngừng.

### Chuyển sang model mới: thứ gì sẽ hỏng

| Trong request cũ | Trên model mới | Sửa |
|---|---|---|
| Prefill lượt assistant | 400 (từ 4.6) | Structured outputs |
| `temperature`, `top_p`, `top_k` khác mặc định | 400 (từ 4.7) | Bỏ đi, viết yêu cầu vào prompt |
| `thinking: enabled` + `budget_tokens` | 400 (từ 4.7) | `adaptive` + `effort` |
| `thinking: disabled` | 400 trên Opus và Sonnet từ 5.5. Haiku 5.5 vẫn nhận ở effort `high` trở xuống | Bỏ đi, hạ effort |
| `tool_choice` ép `any` hoặc `tool` | 400 trên Opus và Sonnet từ 5.5 | `auto` + `strict`, dặn trong prompt |
| Không ghi effort | Chạy được, nhưng mặc định có thể **thấp hơn** | Ghi rõ, chọn mức bằng eval |
| Số token đo trên model cũ | Lệch khoảng 30% nếu tokenizer khác | Đếm lại, sửa `max_tokens` và dự báo chi phí |

Chuyển sang model **cũ hơn hoặc nhỏ hơn** cũng có thể hỏng: Haiku 4.5 không nhận `adaptive`.

**Hết lỗi 400 chưa phải là xong.** Với `budget_tokens`, model nghĩ ở mọi request. Với `adaptive`, câu dễ có thể không có khối thinking nào, và không mức effort nào trả lại "ngân sách cố định" như cũ. Phải chạy lại eval và sửa phần code đọc response.

## 3. Tối ưu chi phí

**Đọc `usage` trước, tối ưu sau.**

| Trường | Nghĩa |
|---|---|
| `input_tokens` | Input **không** qua cache, giá đầy đủ |
| `cache_creation_input_tokens` | Ghi vào cache, đắt hơn |
| `cache_read_input_tokens` | Đọc từ cache, rẻ hơn nhiều |
| `output_tokens` | Output, gồm cả thinking |

Tổng input = cộng cả ba trường đầu. Mọi phép kiểm tra "sắp đầy context chưa" cũng phải dùng **tổng** này:

```python
u = response.usage
tong_input = u.input_tokens + (u.cache_read_input_tokens or 0) + (u.cache_creation_input_tokens or 0)
```

Bật cache xong mà chỉ nhìn `input_tokens`, bạn sẽ thấy số rất nhỏ trong khi context đã gần đầy.

| Nguồn chi phí lớn nhất | Cách xử lý |
|---|---|
| Input có prefix lặp lại | **Prompt caching** |
| Input dài và thừa | Chiếu trường, prune kết quả tool |
| Output dài | Giới hạn độ dài trong prompt, hạ effort |
| Không ai chờ | **Batch** (−50%) |
| Việc dễ chạy trên model to | Đổi tier cho bước đó |

### Chọn đòn bẩy nào

Hỏi theo thứ tự, trước khi đọc các lựa chọn:

1. **Loại token nào chiếm nhiều tiền nhất?** Cách chữa phải đụng đúng loại đó. Output lớn thì cache không giúp gì.
2. **Có ai đang chờ kết quả không?** Có thì loại batch ngay, dù nó rẻ một nửa.
3. **Phần nào lặp lại y hệt giữa các request?** Đó là phần đáng cache.
4. **Phần nào sinh ra mà không ai dùng?** Bỏ trong prompt.

| Phát hiện | Cách chữa | Đừng chọn |
|---|---|---|
| Câu hỏi có/không chạy trên model đắt nhất | Hạ tier | Cache |
| Viết 600 chữ, màn hình hiện 80 chữ | Yêu cầu output ngắn lại | Hạ `max_tokens` |
| Viết ba bản nháp, chỉ lưu một | Yêu cầu một bản | Cache, batch |
| Cùng sổ tay dài đi kèm mọi câu hỏi | Cache | Batch, nếu có người chờ |
| Việc 2 giờ sáng gọi từng request thường | Batch | Hạ tier |
| Một hồ sơ dài, hỏi sáu câu bằng sáu request | Cache đặt **sau hồ sơ**, hoặc hỏi cả sáu câu trong một request | Cache chỉ sau phần hướng dẫn ngắn |
| Mỗi tài liệu chỉ gửi đúng một lần, không ai chờ | Batch | Cache: chỉ có ghi, không có đọc, nên còn đắt thêm |
| Tool trả cả bản ghi, chỉ dùng vài trường | Trả đúng các trường cần. Kết quả tool bị gửi lại ở **mọi lượt sau** | Hạ `max_tokens` |

**Hạ `max_tokens` không phải cách tiết kiệm.** Nó không làm model viết ngắn hơn, chỉ cắt ngang câu trả lời. Bạn trả tiền cho token đã sinh, không phải cho trần đã đặt.

**Batch chỉ đổi giá và thời gian chờ.** Nó không bỏ giới hạn kích thước request và không dùng tokenizer khác.

**Streaming không rẻ hơn.** Nó chỉ đưa chữ ra sớm hơn, số token vẫn vậy.

**`file_id` không giảm token.** Files API giúp khỏi tải lại file, nhưng nội dung file vẫn tính là input ở **mỗi** request dùng nó. Muốn rẻ hơn thì thêm cache.

**Đề có điều kiện "mà không..." thì loại trước khi so giá:**

| Đề nói | Loại ngay |
|---|---|
| Không đổi nội dung model đọc | Tóm tắt, rút gọn prompt, chỉ gửi vài lượt gần nhất |
| Không đổi cách model viết, hoặc giữ con số đã đo | Hạ effort, đổi model, sửa prompt, gộp nhiều việc vào một request |
| Vẫn trả lời ngay cho người đang chờ | Batch |
| Giữ riêng dữ liệu từng khách hàng | Gộp dữ liệu mọi khách vào một khối cache chung |

### Vài điểm về giá

- **Token output đắt hơn token input**, thường gấp 5 lần. Dự báo mà áp giá input cho tất cả thì luôn thấp hơn hoá đơn.
- **Batch và caching cộng dồn được.** Việc qua đêm có chung một khối dài thì dùng cả hai. Batch có thể chạy quá 5 phút, nên cân nhắc TTL 1 giờ. Request trong batch chạy song song, không theo thứ tự, nên cache **không chắc lần nào cũng trúng** (thường 30% tới 98%).
- **Haiku 5.5 có hai mức giá:** prompt trên 100.000 token bị tính giá cao hơn cho **cả request**, và token đọc từ cache vẫn được đếm vào mốc đó. Các model 1M khác giữ một mức giá.
- **Cần cùng một câu chữ mỗi lần xem?** Sinh một lần, lưu lại rồi phục vụ bản đã lưu. Vừa rẻ vừa không đổi chữ.

### Dự báo và điều tra hoá đơn

**Dự báo:** lấy mẫu request thật, đếm token bằng model đích, chia theo loại (input thường, cache, output), nhân với số request và đơn giá.

**Hoá đơn lệch dự báo:** tìm đúng chỗ lệch trước khi chỉnh bất cứ thứ gì.

| Câu hỏi | Xem ở đâu |
|---|---|
| Workspace, model hay loại token nào tăng? | **Usage and Cost API**, nhóm theo từng chiều. Cần Admin API key |
| Tính năng nào trong app tăng? | Log `usage` **theo từng tính năng**, hoặc tách key/workspace |
| Token như cũ mà tiền tăng? | Có ai bật fast mode không: nhóm theo `speed`, xem `usage.speed` |
| Bật fallback khi bị từ chối, tiền không khớp? | Cộng từng mục trong `usage.iterations` theo giá của **model ở mục đó**. `usage` ngoài cùng chỉ là lượt được trả về. Lượt bị từ chối giữa chừng vẫn bị tính tiền; từ chối trước khi viết chữ nào thì tuỳ loại |

## 4. Prompt caching từ gốc

**Vấn đề:** mỗi lượt đều gửi lại cùng một system prompt dài. **Giải pháp:** máy chủ giữ lại phần đã xử lý, lần sau trùng thì đọc lại.

**Quy tắc duy nhất sinh ra mọi quy tắc khác: cache khớp theo PREFIX chính xác.** Một byte khác là mọi thứ sau nó mất cache.

```
tools ──► system ──► messages            (thứ tự cố định)
[ổn định nhất .................. hay đổi nhất]
              ▲                ▲
         breakpoint 1     breakpoint cuối (cuốn theo hội thoại)
```

| Khái niệm | Nghĩa |
|---|---|
| **Breakpoint** | Dấu `cache_control` nói "lưu tới đây". Tối đa **4** |
| **TTL** | Thời gian sống: **5 phút** mặc định, tuỳ chọn 1 giờ. Mỗi lần đọc làm mới |
| **Cold / warm** | Chưa có cache / đã có |
| **Độ dài tối thiểu** | Prefix ngắn hơn ngưỡng của model thì **âm thầm** không cache (512 tới 4.096 token tuỳ model) |
| **Lookback 20 khối** | Từ breakpoint, hệ thống chỉ dò ngược khoảng 20 khối để tìm cache cũ |

**Giá so với input thường:** ghi 5 phút ≈ 1,25×, ghi 1 giờ ≈ 2×, đọc ≈ 0,1× (một số model mới còn thấp hơn). Với TTL 5 phút, dùng lại **một lần** là đã có lời: 1,25 + 0,1 = 1,35 so với 2.

### Đặt breakpoint
```python
system=[
    {"type": "text", "text": QUY_TAC_VA_TAI_LIEU, "cache_control": {"type": "ephemeral"}},
],
messages=[{"role": "user", "content": f"Hôm nay {today}. {cau_hoi}"}],   # phần hay đổi ở SAU
```

- **Xếp lớp theo nhịp thay đổi:** tools (hiếm khi đổi) → tài liệu (đổi theo ngày) → hội thoại (đổi mỗi lượt).
- **Rolling breakpoint:** hội thoại dài ra thì đặt breakpoint ở khối cuối, dời theo mỗi lượt.
- **Đặt breakpoint ở khối cuối cùng còn giống nhau** giữa các request. Đặt trên câu hỏi thay đổi mỗi lần thì lần nào cũng ghi, không lần nào đọc.
- **Breakpoint không cache từng đoạn riêng.** Mỗi breakpoint lưu toàn bộ từ đầu tới vị trí đó. Thêm breakpoint thứ hai sau dòng thời gian không cứu được gì.
- **Đã cache vẫn phải gửi đủ.** Bỏ định nghĩa tool ở request sau thì Claude không còn tool để gọi, và prefix cũng khác đi.
- **Phần dùng chung đứng trước phần riêng.** Ví dụ email cho nhiều công ty: hướng dẫn chung → catalog của công ty → hồ sơ từng khách. Đừng gộp catalog của mọi công ty vào một khối: lộ dữ liệu chéo, và khối khổng lồ đó vẫn bị tính tiền đọc ở mọi request.

**Automatic caching:** đặt một `cache_control` ở **ngoài cùng** request, API tự đặt breakpoint vào khối cuối và dời theo hội thoại. Hợp với chat nhiều lượt. Không hợp khi khối cuối mỗi lần một khác, như phân loại từng tin: khi đó tự đặt breakpoint sau phần cố định.

```python
response = client.messages.create(
    model=MODEL, max_tokens=1000, system=SYSTEM, messages=messages,
    cache_control={"type": "ephemeral", "ttl": "1h"},     # bỏ ttl thì là 5 phút
)
```

### Chọn TTL theo khoảng cách giữa hai request

| Request cách nhau | Chọn | Vì sao |
|---|---|---|
| Dưới 5 phút | 5 phút (mặc định) | Mỗi lần đọc lại làm mới thời gian |
| 5 phút tới 1 giờ | **1 giờ** | Ghi đắt hơn (2×) nhưng lần sau đọc được. Có lời từ **lần đọc thứ hai** |
| Trên 1 giờ | Thường không nên cache | Cache hết hạn trước khi dùng lại |

"Người dùng quay lại sau 10–20 phút, lần nào cũng ghi cache" là tín hiệu của TTL 1 giờ.

### Làm nóng cache trước khi khách tới

Quầy vé mở lúc 8 giờ và khách đầu tiên luôn phải chờ lâu, vì cache còn trống. Lúc 7:59, gửi một request có `max_tokens=0`: API đọc prompt, ghi cache rồi trả về ngay, không sinh chữ nào.

```python
client.messages.create(
    model=MODEL, max_tokens=0, tools=TOOLS,
    system=[{"type": "text", "text": HUONG_DAN, "cache_control": {"type": "ephemeral"}}],
    messages=[{"role": "user", "content": "."}],            # câu giữ chỗ, đứng sau breakpoint
)
```

- Breakpoint phải đặt **rõ ràng ở phần dùng chung**. Automatic caching đặt nó vào câu giữ chỗ, nên request thật không khớp.
- Giữ nguyên thinking và effort như request thật.
- `max_tokens=0` bị từ chối (400) khi đi cùng streaming, `thinking` kiểu `enabled`, `output_config.format`, `tool_choice` ép gọi tool, hoặc nằm trong batch.
- Vẫn trả tiền ghi cache, và cache vẫn hết hạn theo TTL. Mở lúc 7:00 cho khách 8:00 với TTL 5 phút là vô ích.

### Kẻ phá cache thầm lặng
| Lỗi | Sửa |
|---|---|
| `datetime.now()` trong system prompt | Đưa ngày vào user message, sau breakpoint |
| Request id hoặc tên user ở đầu prompt | Đưa xuống cuối |
| `json.dumps` không `sort_keys`, thứ tự tool thay đổi | Cố định thứ tự |
| Thêm bớt tool giữa hội thoại | Giữ nguyên bộ tool (tools đứng đầu prefix) |
| Đổi model giữa hội thoại | Cache riêng theo từng model |
| Đổi `tool_choice` giữa hội thoại | Mất cache phần hội thoại. Giữ nguyên, điều hướng bằng lời trong message |
| Đổi `effort` hoặc thinking theo từng lượt | Giữ một mức cho cả hội thoại |
| Đổi qua lại `speed` thường và nhanh | Chọn một tốc độ cho cả hội thoại |
| Bắn 50 request cold cùng lúc | Gửi **một** request trước để ghi cache, bắt đầu nhận response rồi gửi phần còn lại |
| Một lượt thêm hơn 20 khối | Thêm breakpoint ở khối cuối của lượt trước. TTL 1 giờ hay automatic caching không chữa được, vì cache còn đó nhưng ngoài tầm dò |

**Kiểm chứng:** `cache_read_input_tokens` phải lớn hơn 0 từ lần thứ hai.

### Đọc bệnh từ `usage`

| Ghi cache | Đọc cache | `input_tokens` | Bệnh | Sửa |
|---|---|---|---|---|
| Mỗi request | 0 | Nhỏ | Prefix đổi mỗi lần, hoặc request cách nhau quá TTL | Dời phần hay đổi xuống sau breakpoint; hoặc TTL 1 giờ |
| 0 | 0 | Lớn | Prefix ngắn hơn ngưỡng, hoặc breakpoint đặt quá sớm | Dời breakpoint xuống **cuối** khối dài |
| 0 | Không đổi | **Tăng dần** | Chỉ cache system prompt, lịch sử vẫn trả giá đầy đủ | Thêm breakpoint ở khối mới nhất |
| Tăng vọt ở vài lượt | Tụt về 0 ở lượt đó | Nhỏ | Một lượt thêm quá 20 khối | Thêm breakpoint ở cuối lượt trước |
| Nhỏ | Rất lớn | Nhỏ | Cache tốt, nhưng context sắp đầy | Xoá output tool cũ, tóm tắt |

Nhiều `tool_use` liền nhau chỉ tính là một vị trí, nhiều `tool_result` liền nhau cũng vậy. Vì thế lượt gọi tool song song ít khi vượt 20. Lượt xen kẽ chữ, gọi tool, kết quả mới hay vượt.

## 5. Ví dụ giải đề

> *Chatbot có system prompt 8.000 token, mở đầu bằng "Thời gian hiện tại: 14:03:22". Đã đặt `cache_control` nhưng `cache_read_input_tokens` luôn bằng 0.*

<details><summary>Lời giải</summary>

Dòng thời gian đổi theo giây và nằm đầu prefix, nên không lần nào khớp. Còn tệ hơn không cache vì lần nào cũng trả giá ghi 1,25×. Chuyển thời gian vào user message. Các đáp án "tăng TTL lên 1 giờ" hay "thêm breakpoint" không sửa được prefix khác nhau.
</details>

## Tự kiểm tra
1. `max_tokens=300`, effort cao, câu trả lời trống, `stop_reason: max_tokens`. Vì sao?
2. Agent chạy cả giờ mà `input_tokens` chỉ 4.000. Có phải chi phí input rất thấp?
3. Chi phí: 90% là output. Bật prompt caching có đúng hướng không?
4. Chuyển việc từ Sonnet 4.6 xuống Haiku 4.5, giữ `thinking: adaptive`, mọi request đều 400. Sửa gì?
5. Đổi agent sang tier rẻ hơn mà hoá đơn cuối tháng lại tăng. So sánh con số nào?
6. Nhân viên hỏi mỗi 20 phút trên cùng một sổ tay dài. Lần nào cũng ghi cache. Bỏ cache hay đổi TTL?
7. Câu trả lời khoảng 600 token mà `output_tokens` là 3.800, khối thinking thì trống. Có bị tính nhầm không?
8. Code đọc `content[1]` chạy đúng với câu khó, hỏng với câu ngắn. Vì sao?
9. Trực tổng đài hỏi trên cùng một sổ tay, 25 phút một câu, và ngồi chờ trả lời. Chuyển sang batch để giảm nửa giá được không?
10. Prompt sắp đầy cửa sổ. Đặt cache cho tài liệu dài có tạo thêm chỗ không?
11. Việc chạy đêm viết ba bản nháp nhưng chỉ lưu bản đầu, một nửa output là thinking. Giảm tiền bằng cách nào?
12. Mỗi đêm chấm 5.000 bài luận, mỗi bài một lần, sáng mai mới xem. Đặt cache lên bài luận có rẻ hơn không?
13. Tải sổ tay lên Files API rồi dùng `file_id`. Hoá đơn input có giảm không?
14. Model nhỏ trả lời xong sớm hơn 40%. Đã đủ để nói nó đạt yêu cầu "chữ đầu trong 1 giây" chưa?

<details><summary>Đáp án</summary>

1. Thinking dùng hết ngân sách. Tăng `max_tokens` hoặc hạ effort.
2. Chưa chắc. Đó chỉ là phần không qua cache, phải cộng thêm hai trường cache.
3. Không. Caching chỉ giảm input. Giới hạn độ dài output và effort trước.
4. Haiku 4.5 chỉ nhận `enabled` kèm `budget_tokens`, và số này phải nhỏ hơn `max_tokens`.
5. Tổng tiền trên mỗi việc hoàn thành. Tier rẻ có thể cần nhiều lượt hơn và phải chạy lại nhiều hơn.
6. Đổi TTL sang 1 giờ. Bỏ cache thì hết phí ghi, nhưng vẫn trả giá đầy đủ cho cả sổ tay ở mọi câu hỏi.
7. Không. Phần còn lại là thinking bị ẩn, vẫn tính như output. Muốn giảm thì hạ effort và kiểm tra lại bằng eval.
8. Câu ngắn không có khối thinking nên chữ nằm ở `content[0]`. Chọn khối theo `type`.
9. Không. Có người chờ nên không dùng batch. Request cách nhau 25 phút thì đổi TTL sang 1 giờ.
10. Không. Cache giảm giá chứ không giảm số token trong cửa sổ. Phải chia nhỏ hoặc bớt nội dung.
11. Bỏ hai bản nháp thừa trong prompt, và hạ effort nếu eval vẫn đạt. Hạ `max_tokens` sẽ cắt ngang bản nháp.
12. Không, còn đắt thêm. Không request nào đọc lại bài luận đó nên chỉ tốn phí ghi. Dùng batch.
13. Không. File vẫn tính là input mỗi lần dùng. Thêm breakpoint sau file thì mới giảm.
14. Chưa. Phải đo thời gian tới chữ đầu, có bật streaming. Xong sớm có thể chỉ vì viết ngắn hơn.
</details>

## Khác biệt với đề luyện
- **Đổi effort mà vẫn giữ cache:** đề luyện chọn "giữ một mức effort". Các model mới có thêm cách đổi effort theo từng message (beta) mà không mất cache. Đề không nhắc tới tính năng này thì chọn theo đề.
- **`budget_tokens`:** đề gọi là trần trên. Tài liệu hiện tại gọi là mức nhắm tới, còn trần cứng là `max_tokens`. Ý chung vẫn đúng: dùng ít hơn là bình thường.

## Nguồn
Đối chiếu với tài liệu chính thức ngày 28/12/2026. Giá và tên model đổi nhanh, hãy xem lại trước khi thi.

- [Chọn model](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model) · [Giá](https://platform.claude.com/docs/en/about-claude/pricing) · [Model bị khai tử](https://platform.claude.com/docs/en/about-claude/model-deprecations)
- [Effort](https://platform.claude.com/docs/en/build-with-claude/effort) · [Adaptive thinking](https://platform.claude.com/docs/en/build-with-claude/adaptive-thinking) · [Task budget](https://platform.claude.com/docs/en/build-with-claude/task-budgets) · [Fast mode](https://platform.claude.com/docs/en/build-with-claude/fast-mode)
- [Đếm token](https://platform.claude.com/docs/en/build-with-claude/token-counting) · [Context window](https://platform.claude.com/docs/en/build-with-claude/context-windows) · [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) · [Usage and Cost API](https://platform.claude.com/docs/en/manage-claude/usage-cost-api)

Luyện: [Đề ôn mảng 5](de_mang_5.md) (60 câu có ví dụ code). Tiếp theo: [Mảng 6: Prompt and Context Engineering](06_prompt_context_engineering.md)
