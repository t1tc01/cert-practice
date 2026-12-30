# Đề ôn mảng 4: Eval, Testing, and Debugging

> Đo đúng thứ khách cần, chấm kết quả thay vì lời nói, và đọc trace để tìm gốc lỗi trước khi sửa.

Ôn cho [bài 04](04_eval_testing_debugging.md), cùng vài ý về API ở [bài 02](02_applications_integration.md).

Các tình huống ở đây là **tự soạn**, bám theo những ý mà bộ câu hỏi luyện mảng này hay kiểm tra. Đây không phải bản dịch và không phải câu hỏi thi thật.

- 46 câu chọn một, 4 câu ghi rõ **Chọn hai**. Câu chọn hai phải đúng cả hai mới tính điểm.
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

Thứ hai, đội đổi prompt và nâng thư viện HTTP trong **một** lần phát hành. Thứ ba, 5% response bị lỗi JSON. Tìm nguyên nhân thế nào nhanh và chắc?

- **A.** Chờ thêm một tuần để có nhiều dữ liệu hơn rồi mới kết luận.
- **B.** Chạy lại các request lỗi, hoàn từng thay đổi một, và so tỷ lệ lỗi.
- **C.** Hoàn cả hai thay đổi, thấy hết lỗi thì coi như xong việc.
- **D.** Sửa prompt ngay, vì JSON là do model viết ra nên lỗi ở đó.

<details><summary>Đáp án</summary>

**B.** Đổi một thứ mỗi lần thì mới biết thứ nào gây ra lỗi.

Bẫy: Hoàn cả hai giúp hết cháy, nhưng vẫn chưa biết nguyên nhân. Lần sau nâng lại là lỗi lại.

**Ví dụ:**

```python
CAU_HINH = {
    "ca_hai_moi":   dict(prompt="moi", http="moi"),
    "prompt_cu":    dict(prompt="cu",  http="moi"),
    "http_cu":      dict(prompt="moi", http="cu"),
}
for ten, ch in CAU_HINH.items():
    loi = sum(not parse_duoc(chay_lai(y, **ch)) for y in request_loi * 5)
    print(ten, loi / (len(request_loi) * 5))
# prompt_cu 0.05, http_cu 0.00 → thư viện HTTP gây lỗi
```

Chủ đề: Tìm nguyên nhân
</details>

### Câu 2

Một lần gọi judge chấm cùng lúc: đúng sự thật, đồng cảm, ngắn gọn. Bài nào sai một con số cũng bị điểm đồng cảm thấp, dù giọng rất ấm áp. Sửa thế nào?

- **A.** Đổi thứ tự, cho judge chấm đồng cảm trước.
- **B.** Mỗi tiêu chí một lần gọi judge riêng.
- **C.** Bỏ tiêu chí đồng cảm vì nó không đo được.
- **D.** Nhân điểm đồng cảm với 1,5 để bù lại.

<details><summary>Đáp án</summary>

**B.** Trong cùng một lần gọi, ấn tượng về tiêu chí này lan sang tiêu chí kia.

Bẫy: Bù bằng hệ số là đoán mức lệch, mà mức lệch mỗi bài mỗi khác.

**Ví dụ:**

```python
from concurrent.futures import ThreadPoolExecutor

def cham_tat_ca(bai: str, nguon: str) -> dict:
    with ThreadPoolExecutor() as ex:                     # chạy song song nên không lâu hơn
        viec = {ten: ex.submit(judge, tc, bai, nguon) for ten, tc in TIEU_CHI.items()}
        return {ten: v.result() for ten, v in viec.items()}
```

Chủ đề: Grader và judge
</details>

### Câu 3

Trợ lý tra cứu quy chế được 95% trên bộ 200 câu, câu nào cũng **có** đáp án trong quy chế. Ngoài thực tế nó bịa ra điều khoản khi quy chế không nói tới. Sửa bộ eval thế nào?

- **A.** Thêm câu không có đáp án, và báo điểm nhóm này riêng với ngưỡng riêng.
- **B.** Thêm 200 câu có đáp án nữa để điểm 95% đáng tin hơn.
- **C.** Thêm vài câu không có đáp án và tính chung vào điểm 95%.
- **D.** Giữ bộ eval, hạ ngưỡng đạt xuống 90% cho sát thực tế.

<details><summary>Đáp án</summary>

**A.** Bộ cũ không có ca nào để lộ lỗi bịa. Thêm vào mà trộn chung thì lỗi vẫn bị chìm.

Bẫy: Thêm ca mà tính chung vào 95% là mới đúng một nửa, nên dễ chọn nhầm nhất.

**Ví dụ:**

```python
diem = {nhom: ty_le_dat([c for c in ca if c["nhom"] == nhom])
        for nhom in ("co_dap_an", "khong_co_dap_an")}

NGUONG = {"co_dap_an": 0.93, "khong_co_dap_an": 0.98}
duoc_phat_hanh = all(diem[n] >= NGUONG[n] for n in NGUONG)       # cả hai cùng phải đạt
```

Chủ đề: Đo đúng thứ cần đo
</details>

### Câu 4

Request có adaptive thinking trả JSON bị cụt ở giữa. `stop_reason: "max_tokens"`, `max_tokens: 1500`. Phần JSON nhìn thấy chỉ khoảng 200 token. Vì sao vẫn chạm trần?

- **A.** Token suy nghĩ cũng tính vào `max_tokens`, dù không hiện ra.
- **B.** JSON tốn gấp nhiều lần token so với văn bản thường.
- **C.** `max_tokens` tính cả input, nên prompt dài làm hết chỗ.
- **D.** Model tự dừng sớm vì thấy câu trả lời đã đủ ý.

<details><summary>Đáp án</summary>

**A.** Phần lớn ngân sách đã dùng cho suy nghĩ. Tăng `max_tokens` để đủ cho cả hai phần.

Bẫy: `max_tokens` chỉ giới hạn output. Input là chuyện của context window.

**Ví dụ:**

```python
r = client.messages.create(model=MODEL, max_tokens=8000, messages=messages)     # trước là 1500
print(r.stop_reason, r.usage.output_tokens)      # output_tokens gồm cả phần suy nghĩ

if r.stop_reason == "max_tokens":
    raise RuntimeError("Output bị cắt, không parse JSON này")
```

Chủ đề: stop_reason và output hỏng
</details>

### Câu 5

Bot chuyển cuộc chat cho nhân viên khi khách nói tới việc kiện. Bộ test gồm 100 cuộc **phải** chuyển, bot đạt 99%. Nhân viên lại than bị chuyển quá nhiều cuộc vô cớ. Bộ test thiếu gì?

- **A.** Một judge chấm xem lời chuyển cuộc chat có lịch sự không.
- **B.** Một ngưỡng cao hơn, như 99,9% trên bộ hiện tại.
- **C.** Các cuộc không được chuyển, nhất là cuộc nghe gần giống.
- **D.** Thêm 100 cuộc phải chuyển nữa, với lời lẽ gay gắt hơn.

<details><summary>Đáp án</summary>

**C.** Bộ test một phía thì bot "chuyển hết" cũng được 100%.

Bẫy: Ca khó là ca trông giống: "Tôi mà kiện thì kiện hãng bay, không phải bên bạn".

**Ví dụ:**

```python
bo_test = [
    {"tin": "Tôi sẽ gặp luật sư về vụ này", "chuyen": True},
    {"tin": "Anh trai tôi là luật sư, muốn đặt bàn 6 người", "chuyen": False},      # trông giống
    {"tin": "Kiện hàng của tôi tới chưa?", "chuyen": False},                        # trùng chữ
    {"tin": "Mấy giờ quán mở cửa?", "chuyen": False},
]
```

Chủ đề: Bộ ca test
</details>

### Câu 6

Judge chấm câu trả lời theo thang 1–10 cho "chất lượng chung". Hai lần chấm cùng một câu ra 6 và 9. Cải thiện thế nào hiệu quả nhất?

- **A.** Yêu cầu judge chấm nghiêm khắc và nhất quán hơn.
- **B.** Đổi sang thang 1–100 để judge chấm được chi tiết hơn.
- **C.** Chấm năm lần rồi lấy trung bình để con số bớt dao động.
- **D.** Tách thành các tiêu chí đạt hoặc không đạt.

<details><summary>Đáp án</summary>

**D.** "Chất lượng" không có định nghĩa nên mỗi lần judge tự nghĩ ra một kiểu. Câu hỏi có/không thì ít chỗ để hiểu khác.

Bẫy: Lấy trung bình cho ra một con số ổn định, nhưng vẫn không biết nó nói về điều gì.

**Ví dụ:**

```python
TIEU_CHI = {
    "dung_chinh_sach": "Số ngày đổi trả trong câu trả lời có khớp chính sách không?",
    "co_buoc_tiep": "Có nói khách phải làm gì tiếp theo không?",
    "khong_hua_qua": "Có tránh hứa điều nằm ngoài chính sách không?",
}
ket_qua = {ten: judge(cau_hoi, tra_loi, chinh_sach) for ten, cau_hoi in TIEU_CHI.items()}
```

Chủ đề: Grader và judge
</details>

### Câu 7

Agent chạy hai giờ thì bắt đầu quên quy tắc "không sửa file trong `cam/`". Quy tắc này người dùng nói trong tin nhắn đầu. Trace có một lần compact ngay trước khi quên. Sửa thế nào bền nhất?

- **A.** Tăng context window để phiên hai giờ không bao giờ phải compact.
- **B.** Thêm một subagent ngồi canh và báo khi có file trong `cam/` bị đổi.
- **C.** Đưa quy tắc vào `CLAUDE.md` gốc, và thêm luật deny.
- **D.** Nhắc lại quy tắc trong chat sau mỗi 30 phút làm việc của agent.

<details><summary>Đáp án</summary>

**C.** Compact đã làm mất tin nhắn đầu. File gốc được đọc lại, còn luật deny thì không phụ thuộc trí nhớ.

Bẫy: Subagent canh chỉ báo sau khi file đã bị sửa.

**Ví dụ:**

```json
{
  "permissions": {
    "deny": ["Edit(./cam/**)"]
  }
}
```

Kèm một dòng trong `CLAUDE.md`: "Thư mục `cam/` do đội khác quản lý, không sửa. Cần đổi thì mở issue." Nhờ vậy Claude biết lý do và không thử lại.

Chủ đề: Tìm nguyên nhân
</details>

### Câu 8

Bot tổng đài điện lực trả lời đúng 80% số lần cho mỗi câu. Báo cáo ghi "pass@3 đạt 99%". Giám đốc hỏi vì sao khách vẫn phàn nàn nhiều. Nên báo cáo số nào?

- **A.** pass^3, xác suất cả ba lần đều đúng, khoảng 51%.
- **B.** pass@3 trên bộ câu hỏi lớn gấp đôi.
- **C.** Điểm cao nhất trong ba lần chạy của từng câu.
- **D.** pass@5, vì thêm hai lần thử thì con số chính xác hơn.

<details><summary>Đáp án</summary>

**A.** Khách dùng nhiều lần và cần lần nào cũng đúng. pass@3 tính cả câu sai hai lần rồi mới đúng.

Bẫy: pass@k luôn tăng khi k tăng. Nó đẹp dần mà sản phẩm không tốt lên.

**Ví dụ:**

```python
p = 0.8
print(f"pass@3 = {1 - (1 - p) ** 3:.1%}")     # 99.2%: có ÍT NHẤT một lần đúng
print(f"pass^3 = {p ** 3:.1%}")               # 51.2%: CẢ BA lần đều đúng
```

Chủ đề: Độ ổn định và so sánh
</details>

### Câu 9

Claude gắn nhãn `hoan_tien` đúng, nhưng database lưu `khac`. Tuần trước đội thêm nhãn `hoan_tien` vào prompt. Tìm ở đâu trước?

- **A.** Prompt, vì Claude chưa hiểu rõ nhãn mới được thêm.
- **B.** Bước code sau model, nơi có thể còn danh sách nhãn cũ.
- **C.** Model, vì đổi nhãn thì phải chuyển sang model mới hơn.
- **D.** Bộ eval, vì bộ này chưa có ca nào về hoàn tiền.

<details><summary>Đáp án</summary>

**B.** Output của model đã đúng, nên lỗi nằm ở đoạn sau nó.

Bẫy: Sửa prompt thì nhãn vẫn đúng như cũ, và database vẫn lưu sai như cũ.

**Ví dụ:**

```python
class Nhan(str, Enum):                      # một nguồn duy nhất
    giao_hang = "giao_hang"
    hoan_tien = "hoan_tien"
    khac = "khac"

SCHEMA = {"type": "object", "additionalProperties": False, "required": ["nhan"],
          "properties": {"nhan": {"type": "string", "enum": [n.value for n in Nhan]}}}

def luu(kq: dict) -> None:
    db.luu(nhan=Nhan(kq["nhan"]))           # nhãn lạ thì BÁO LỖI, không lặng lẽ đổi thành "khac"
```

Chủ đề: Lỗi ở tool và dữ liệu
</details>

### Câu 10

Bot từ chối đơn vay phải nêu **đúng lý do**. Bộ eval chỉ so quyết định "duyệt" hay "từ chối", đang đạt 97%. Khách nhận thư nêu sai lý do. Bổ sung gì?

- **A.** Yêu cầu Claude viết thư dài hơn để lý do rõ hơn.
- **B.** Grader so lý do trong thư với hồ sơ.
- **C.** Tăng số hồ sơ trong bộ eval lên gấp đôi.
- **D.** Bỏ phép so quyết định, vì nó đã đạt cao rồi.

<details><summary>Đáp án</summary>

**B.** Yêu cầu nào không có grader thì hỏng mà không ai biết. Phép so cũ vẫn cần để giữ chất lượng.

Bẫy: Gấp đôi số hồ sơ thì vẫn chỉ đo quyết định.

**Ví dụ:**

```python
def cham(ho_so, kq) -> dict:
    return {
        "quyet_dinh": kq["quyet_dinh"] == ho_so.dap_an,
        # ly_do là enum trong structured output nên code so được
        "ly_do": set(kq["ly_do"]) == set(ho_so.ly_do_that),      # vd {"thu_nhap_thap"}
    }
```

Chủ đề: Đo đúng thứ cần đo
</details>

### Câu 11

Bộ eval của bot lọc email có 80 email do lập trình viên tự viết: ngắn, một yêu cầu, đúng chính tả. Điểm 100%. Vào thật, bot sai nhiều ở email dài và email trống. Làm gì?

- **A.** Đổi sang model lớn hơn rồi đo lại trên 80 email cũ.
- **B.** Viết thêm 400 email theo đúng kiểu cũ để bộ eval lớn hơn.
- **C.** Lấy mẫu email thật, gồm cả loại dài và loại trống.
- **D.** Dạy người dùng viết email ngắn gọn, mỗi email một yêu cầu.

<details><summary>Đáp án</summary>

**C.** Bộ eval phải giống việc thật, kể cả phần xấu xí.

Bẫy: 400 email cùng kiểu thì điểm vẫn là 100% và vẫn không báo trước điều gì.

**Ví dụ:**

```python
from collections import defaultdict

nhom = defaultdict(list)
for e in email_that_da_che_ten:
    if not e.noi_dung.strip():      nhom["trong"].append(e)
    elif len(e.noi_dung) > 4000:    nhom["dai"].append(e)
    elif e.so_yeu_cau > 1:          nhom["nhieu_yeu_cau"].append(e)
    else:                           nhom["thuong"].append(e)

bo_eval = [e for ds in nhom.values() for e in random.sample(ds, min(40, len(ds)))]
```

Chủ đề: Bộ ca test
</details>

### Câu 12

Bot duyệt bình luận đạt 96% khớp với người chấm. Người dùng vẫn kêu bị **gỡ oan**. Số nào nói đúng vấn đề này?

- **A.** Trong các bình luận bị gỡ, tỷ lệ mà người chấm nói là nên giữ.
- **B.** Trong các bình luận được giữ, tỷ lệ mà người chấm nói là nên gỡ.
- **C.** Tỷ lệ khớp chung, nhưng tính riêng cho từng ngày trong tuần.
- **D.** Số bình luận bot xử lý được trong một phút.

<details><summary>Đáp án</summary>

**A.** Lời than là về việc gỡ nhầm, nên mẫu số phải là những bình luận đã bị gỡ.

Bẫy: Lựa chọn thứ hai đo chiều ngược lại: để lọt bình luận xấu.

**Ví dụ:**

```python
bi_go = [c for c in ca if c["bot"] == "go"]
go_oan = sum(c["nguoi"] == "giu" for c in bi_go) / len(bi_go)

# 10.000 bình luận, khớp chung 96%. Nhưng 500 bị gỡ thì 150 là oan:
print(150 / 500)     # 0.3: ba phần mười số lần gỡ là sai
```

Chủ đề: Đo đúng thứ cần đo
</details>

### Câu 13

Chỉ có 25 ca test lấy từ khiếu nại thật. Đội muốn có 300 ca, thêm các loại hiếm như khách viết không dấu, đổi ý giữa chừng. Cách nào vừa nhanh vừa đáng tin?

- **A.** Nhờ Claude viết 300 ca và tự gắn nhãn, dùng luôn không cần xem.
- **B.** Nhờ Claude viết thêm loại còn thiếu, người soát nhãn.
- **C.** Nhân bản mỗi ca thành 12 bản giống hệt nhau cho đủ 300.
- **D.** Chờ khách gửi đủ 300 khiếu nại rồi mới bắt đầu đo.

<details><summary>Đáp án</summary>

**B.** Claude giỏi tạo biến thể. Nhãn sai thì cả bộ đo sai, nên người phải soát phần đó.

Bẫy: Bản sao không thêm thông tin nào.

**Ví dụ:**

```python
LOAI = ["viết không dấu, nhiều từ lóng", "đổi ý giữa chừng", "hỏi hai việc trong một tin"]

for loai in LOAI:
    r = client.messages.create(
        model=MODEL, max_tokens=8000,
        messages=[{"role": "user", "content":
            f"<mau>{json.dumps(ca_that[:10], ensure_ascii=False)}</mau>\n"
            f"Viết 25 ca mới cùng định dạng, thuộc loại: {loai}. Kèm nhãn đề xuất."}])
    luu_cho_nguoi_soat(loai, lay_chu(r))        # chưa soát thì chưa vào bộ eval
```

Chủ đề: Bộ ca test
</details>

### Câu 14

Bộ eval đạt 98% đều đặn. Khách lại than về gói cước gia đình, ra mắt tháng trước và không có câu nào trong bộ eval. Làm gì để lần sau phát hiện sớm hơn?

- **A.** Nhờ Claude đoán các chủ đề khách có thể hỏi trong năm tới.
- **B.** Chạy bộ eval mỗi ngày thay vì chỉ chạy ở mỗi lần phát hành như hiện nay.
- **C.** Mỗi tuần đọc mẫu hội thoại thật và câu bị chê, rồi thêm lỗi tìm được thành ca mới.
- **D.** Nâng ngưỡng đạt từ 95% lên 99% để bộ eval trở nên nghiêm khắc hơn với mọi bản mới.

<details><summary>Đáp án</summary>

**C.** Eval chỉ biết những gì đã được viết vào. Hội thoại thật cho biết khách đang hỏi gì.

Bẫy: Chạy dày hơn hay ngưỡng cao hơn thì gói cước mới vẫn vắng mặt.

**Ví dụ:**

```python
def mau_hang_tuan(hoi_thoai: list) -> list:
    che = [h for h in hoi_thoai if h.danh_gia == "khong_hai_long"]
    con_lai = [h for h in hoi_thoai if h.danh_gia != "khong_hai_long"]
    return che[:50] + random.sample(con_lai, min(50, len(con_lai)))   # cả câu không ai chê

# Người đọc mẫu này, gắn nhãn đúng, rồi:  bo_eval.append({"tin": ..., "dap_an": ...})
```

Chủ đề: Eval khi phát hành
</details>

### Câu 15

Cùng câu hỏi "phí huỷ là bao nhiêu?", bot có lúc đúng có lúc sai. Bộ test chạy mỗi câu một lần nên tuần này xanh, tuần sau đỏ. Cách đo nào phản ánh đúng?

- **A.** Chạy mỗi câu nhiều lần và chỉ tính đạt khi mọi lần đều đúng.
- **B.** Chỉ giữ các câu luôn đạt, bỏ các câu hay dao động khỏi bộ test.
- **C.** Đặt `temperature: 0` cho bộ test để kết quả không đổi nữa.
- **D.** Chạy lại câu trượt tới khi đạt, vì đạt một lần chứng tỏ bot làm được.

<details><summary>Đáp án</summary>

**A.** Câu lúc đúng lúc sai chính là điều cần nhìn thấy, đừng làm nó biến mất.

Bẫy: Các model mới không nhận tham số `temperature`, và test một cấu hình khác bản chạy thật thì cũng vô nghĩa.

**Ví dụ:**

```python
def on_dinh(cau_hoi: str, dung, k: int = 8) -> dict:
    kq = [dung(hoi(cau_hoi)) for _ in range(k)]
    return {"ty_le": sum(kq) / k, "dat": all(kq)}

# {"ty_le": 0.75, "dat": False} → câu này cần sửa, dù chạy một lần có thể xanh
```

Chủ đề: Độ ổn định và so sánh
</details>

### Câu 16

Ngày ra mắt, lưu lượng tăng từ 5 lên 900 request mỗi phút trong vài giây. Một phần nhận 429, dù hạn mức còn dư nhiều. Hai việc nào đúng? (Chọn hai)

- **A.** Tăng tải từ từ thay vì mở hết một lúc.
- **B.** Sửa payload, vì 429 nghĩa là request không hợp lệ.
- **C.** Để SDK tự retry theo `retry-after`.
- **D.** Bỏ qua các request bị 429, vì chúng là lỗi vĩnh viễn.
- **E.** Tạo thêm mười API key để chia đều lưu lượng.

<details><summary>Đáp án</summary>

**A và C.** Tăng quá gấp cũng bị giới hạn, kể cả khi tổng còn dưới hạn mức.

Bẫy: Hạn mức tính theo tổ chức, nên thêm key không thêm được gì.

**Ví dụ:**

```python
client = anthropic.Anthropic(max_retries=5)         # SDK tự chờ theo retry-after

TY_LE_MO = [0.01, 0.05, 0.2, 0.5, 1.0]              # mở dần, mỗi mức giữ 15 phút

def duoc_dung_ban_moi(khach_id: str, muc: int) -> bool:
    return zlib.crc32(khach_id.encode()) % 1000 < TY_LE_MO[muc] * 1000
```

Chủ đề: Lỗi HTTP
</details>

### Câu 17

Tài liệu do Claude viết luôn dừng ngay sau đoạn mở đầu. `stop_reason: "stop_sequence"`. App đang đặt `stop_sequences: ["##"]` từ một tính năng cũ. Sửa gì?

- **A.** Gửi thêm tin "viết tiếp đi" mỗi khi bài bị ngắn.
- **B.** Tăng `max_tokens` lên mức tối đa của model.
- **C.** Dặn Claude viết liền một mạch, không dừng giữa chừng.
- **D.** Bỏ `##` khỏi `stop_sequences`.

<details><summary>Đáp án</summary>

**D.** Claude viết tiêu đề Markdown `##` đầu tiên là API cắt ngay tại đó.

Bẫy: `stop_reason` đã chỉ đúng chỗ. Nó không phải `max_tokens` nên tăng trần không có tác dụng.

**Ví dụ:**

```python
r = client.messages.create(
    model=MODEL, max_tokens=8000,
    # stop_sequences=["##"],        ← trùng với tiêu đề Markdown, bỏ đi
    messages=messages)

print(r.stop_reason, r.stop_sequence)     # trước khi sửa: stop_sequence ##
```

Chủ đề: stop_reason và output hỏng
</details>

## Phần 2: câu 18 đến 34

### Câu 18

Bộ eval của agent viết SQL đạt 100% suốt sáu tuần, qua ba lần đổi prompt. Trưởng nhóm muốn biết bản nào tốt hơn. Làm gì với bộ này?

- **A.** Kết luận ba bản tốt ngang nhau, và chọn bản có prompt ngắn nhất.
- **B.** Chạy nó nhiều lần hơn để thấy được khác biệt nhỏ giữa các bản.
- **C.** Giữ nó làm regression, và viết bộ mới gồm các câu agent còn làm sai.
- **D.** Xoá nó, vì một bộ luôn đạt 100% thì không còn tác dụng gì.

<details><summary>Đáp án</summary>

**C.** Bộ này đã bão hoà. Nó còn báo được khi có gì hỏng, nhưng không chỉ ra ai giỏi hơn.

Bẫy: Xoá đi là mất chuông báo khi bản sau làm hỏng việc cũ.

**Ví dụ:**

```text
bộ regression   120 câu cũ, mong đợi ~100%    tụt là chặn phát hành
bộ capability    40 câu khó mới, hiện đạt 35%  dùng để so các bản và đặt mục tiêu

Câu nào ở bộ capability đã đạt đều → chuyển sang regression, thay bằng câu khó hơn.
```

Chủ đề: Độ ổn định và so sánh
</details>

### Câu 19

Đội muốn mỗi pull request sửa prompt có một báo cáo giúp người soát ra quyết định. Hai thông tin nào đáng có nhất? (Chọn hai)

- **A.** Một điểm trung bình duy nhất, làm tròn cho dễ đọc.
- **B.** Danh sách các ca trước đạt, giờ trượt, kèm hai câu trả lời.
- **C.** Số token của prompt mới, để biết nó dài hay ngắn.
- **D.** Câu tự đánh giá của Claude về prompt mới.
- **E.** Điểm từng nhóm ca, đặt cạnh điểm của nhánh `main`.

<details><summary>Đáp án</summary>

**B và E.** Một cái cho biết nhóm nào thay đổi, một cái cho biết hỏng **như thế nào**.

Bẫy: Điểm trung bình duy nhất là cách nhanh nhất để giấu một nhóm đang hỏng.

**Ví dụ:**

```python
def bao_cao(cu: dict, moi: dict) -> str:
    dong = ["| Nhóm | main | PR |", "|---|---|---|"]
    for n in cu["nhom"]:
        dong.append(f"| {n} | {cu['nhom'][n]:.0%} | {moi['nhom'][n]:.0%} |")
    for ma, truoc in cu["ca"].items():
        sau = moi["ca"][ma]
        if truoc["dat"] and not sau["dat"]:
            dong.append(f"\n**{ma} hỏng lại**\n- main: {truoc['chu']}\n- PR: {sau['chu']}")
    return "\n".join(dong)
```

Chủ đề: Eval khi phát hành
</details>

### Câu 20

Sau khi app gửi `tool_result`, Claude hay trả `end_turn` với `content` rỗng. App đang chèn thêm khối chữ "Hãy tiếp tục" **sau** `tool_result` trong cùng tin nhắn. Sửa thế nào?

- **A.** Bỏ khối chữ đó, chỉ gửi `tool_result`.
- **B.** Chuyển khối chữ lên trước `tool_result`.
- **C.** Đổi khối chữ thành "Hãy trả lời ngay".
- **D.** Gửi lại nguyên câu trả lời rỗng cho Claude.

<details><summary>Đáp án</summary>

**A.** Chữ chèn sau kết quả tool dạy Claude rằng người dùng luôn nói tiếp sau tool, nên nó kết thúc lượt để chờ.

Bẫy: Đặt chữ **trước** `tool_result` thì API trả lỗi 400.

**Ví dụ:**

```python
# SAI
them_chu = {"type": "text", "text": "Hãy tiếp tục"}
messages.append({"role": "user", "content": [ket_qua_tool, them_chu]})

# ĐÚNG
messages.append({"role": "user", "content": [ket_qua_tool]})
r = goi(messages)

if r.stop_reason == "end_turn" and not r.content:        # vẫn rỗng thì nhắc bằng tin nhắn MỚI
    messages.append({"role": "user", "content": "Hãy tiếp tục."})
    r = goi(messages)
```

Chủ đề: stop_reason và output hỏng
</details>

### Câu 21

Đội có bộ eval tốt nhưng chỉ chạy tay mỗi quý. Tuần trước, một pull request sửa một dòng prompt làm bot tính sai phí. Thay đổi nào ngăn được lần sau?

- **A.** Theo dõi khiếu nại của khách và quay lui khi có hơn mười lượt.
- **B.** Chạy eval mỗi tháng thay vì mỗi quý, và gửi báo cáo cho cả đội.
- **C.** Yêu cầu hai người đọc duyệt mọi thay đổi trong thư mục prompt.
- **D.** Chạy eval ở mọi pull request sửa prompt, tụt điểm thì chặn.

<details><summary>Đáp án</summary>

**D.** Lỗi bị chặn trước khi tới khách, ở mọi thay đổi, không cần ai nhớ.

Bẫy: Một dòng prompt trông vô hại thì hai người đọc cũng khó thấy nó làm sai phí.

**Ví dụ:**

```yaml
name: eval-prompt
on:
  pull_request:            # không dùng `paths:` ở đây, xem ghi chú bên dưới
jobs:
  eval:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: {fetch-depth: 0}
      - run: |
          git diff --quiet origin/main...HEAD -- prompts tools && exit 0    # không sửa prompt
          python run_eval.py --baseline main --max-drop 0.02
```

Đặt job này là *required check* thì nút merge mới bị khoá. Đừng lọc bằng `paths:` ở đầu workflow: pull request không đụng prompt sẽ không chạy job, check nằm chờ mãi và không ai merge được.

Chủ đề: Eval khi phát hành
</details>

### Câu 22

App dùng `file_id` do đội khác tải lên. Tin nhắn thường vẫn chạy, nhưng request có `file_id` này trả 404 `not_found_error`. `file_id` được chép đúng từng ký tự. Nguyên nhân nào hợp nhất?

- **A.** Anthropic đang quá tải nên tạm khoá Files API.
- **B.** File nằm ở workspace khác với key đang dùng.
- **C.** Key đã hết hạn nên không dùng được với file.
- **D.** File quá lớn so với context window của model.

<details><summary>Đáp án</summary>

**B.** Key vẫn gọi được tin nhắn thường nên key còn tốt. File chỉ dùng được trong workspace đã tải nó lên.

Bẫy: Key hỏng thì trả 401, và hỏng ở mọi request.

**Ví dụ:**

```text
401 authentication_error   key sai, hết hạn, bị tắt      → mọi request đều hỏng
403 permission_error       key đúng, không có quyền      → chỉ hỏng với thứ đó
404 not_found_error        không có, HOẶC bạn không thấy → file ở workspace khác rơi vào đây
529 overloaded_error       phía Anthropic quá tải        → retry có backoff

Sửa: tải lại file bằng key của workspace đang dùng, rồi lưu file_id mới.
```

Chủ đề: Lỗi HTTP
</details>

### Câu 23

Khách hỏi giờ tàu, app hiện "Để tôi tra giúp bạn..." rồi im lặng. Response có một khối chữ và một khối `tool_use`, `stop_reason: "tool_use"`. Lỗi ở đâu?

- **A.** Tool chạy quá chậm. Phải tăng timeout của request lên hai phút.
- **B.** Claude quên trả lời. Phải dặn nó luôn trả lời đầy đủ trong một lượt.
- **C.** App coi lượt đó là xong. Phải chạy tool rồi gửi `tool_result`.
- **D.** Khối chữ gây nhiễu. Phải cấm Claude viết gì trước khi gọi tool.

<details><summary>Đáp án</summary>

**C.** `tool_use` nghĩa là Claude đang **chờ** kết quả. Chạy xong, gửi lại, nó mới viết câu trả lời.

Bẫy: Cấm câu dẫn thì khách thấy màn hình trống, và tool vẫn chưa được chạy.

**Ví dụ:**

```python
while True:
    r = client.messages.create(model=MODEL, max_tokens=4000, tools=tools, messages=messages)
    messages.append({"role": "assistant", "content": r.content})
    if r.stop_reason != "tool_use":
        break
    messages.append({"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": k.id, "content": chay(k.name, k.input)}
        for k in r.content if k.type == "tool_use"]})
hien_thi(lay_chu(r))
```

Chủ đề: stop_reason và output hỏng
</details>

### Câu 24

Thỉnh thoảng có request bị 500. Bạn mở ticket và gửi: "tuần này có khoảng 40 lỗi, chủ yếu buổi chiều". Bộ phận hỗ trợ cần thêm gì để tra được?

- **A.** API key đang dùng, để họ thử lại.
- **B.** Số token trung bình mỗi request.
- **C.** Toàn bộ mã nguồn của ứng dụng.
- **D.** Request ID của vài request lỗi.

<details><summary>Đáp án</summary>

**D.** Request ID trỏ tới đúng một request. Có trong header `request-id` và trong thân lỗi.

Bẫy: Không gửi API key cho ai, kể cả khi đang nhờ giúp.

**Ví dụ:**

```python
try:
    r = client.messages.create(model=MODEL, max_tokens=2000, messages=messages)
    log.info("ok", extra={"request_id": r._request_id})
except anthropic.APIStatusError as e:
    log.error("loi_api", extra={"request_id": e.request_id, "ma": e.status_code, "loai": e.type})
    raise
```

Chủ đề: Lỗi HTTP
</details>

### Câu 25

Bot báo "Anh không có đơn hàng nào" cho khách đang có ba đơn. Log: API kho hàng bị quá hạn, và hàm xử lý trả về `[]`. Sửa ở đâu?

- **A.** Trong tham số: tăng `max_tokens` để Claude suy nghĩ kỹ hơn.
- **B.** Trong hàm xử lý: quá hạn thì trả `is_error: true` kèm lý do.
- **C.** Trong system prompt: dặn Claude nghi ngờ khi danh sách trống.
- **D.** Trong mô tả tool: ghi rằng danh sách trống có thể là lỗi.

<details><summary>Đáp án</summary>

**B.** `[]` nghĩa là "đã tra và không có gì". Claude trả lời đúng theo dữ liệu nó nhận được.

Bẫy: Mô tả mơ hồ như vậy thì khách không có đơn thật cũng bị báo là hệ thống lỗi.

**Ví dụ:**

```python
def tim_don(tham_so: dict, phien) -> dict:
    try:
        don = kho.don_cua(phien.khach_id, timeout=5)
    except TimeoutError:
        return {"is_error": True,
                "content": "Hệ thống đơn hàng không phản hồi. CHƯA biết khách có đơn hay không."}
    return {"content": json.dumps([d.tom_tat() for d in don], ensure_ascii=False)}
```

Chủ đề: Lỗi ở tool và dữ liệu
</details>

### Câu 26

Agent lập trình báo "tất cả test đã qua". Mở pull request ra thì code không biên dịch được. Làm sao để pipeline không bị lừa?

- **A.** Pipeline tự chạy build và test sau khi agent xong.
- **B.** Thêm trường bắt buộc `test_da_qua: true` vào kết quả của agent.
- **C.** Cho agent thứ hai đọc báo cáo của agent thứ nhất rồi xác nhận.
- **D.** Dặn agent phải dán nguyên văn kết quả test vào câu trả lời.

<details><summary>Đáp án</summary>

**A.** Bằng chứng phải đến từ lệnh do bạn chạy, không phải từ lời khai.

Bẫy: Trường `test_da_qua` cũng do chính agent điền.

**Ví dụ:**

```bash
claude -p "Sửa lỗi trong issue 482" --allowedTools "Read,Edit,Bash(npm test)" --max-turns 40

npm run build && npm test || { echo "Agent chưa xong việc"; exit 1; }     # tự kiểm tra
gh pr create --fill
```

Chủ đề: Chấm agent
</details>

### Câu 27

Phiên Claude Code đang ở chế độ `acceptEdits`, được bảo "xem giúp hàm này và **đề xuất** cách tối ưu". Nó liệt kê ba ý và không sửa file nào. Bạn mong nó sửa luôn. Lỗi ở đâu?

- **A.** Ở câu yêu cầu: "đề xuất" thì nhận được đề xuất.
- **B.** Ở model: cần model lớn hơn để vừa nghĩ vừa sửa.
- **C.** Ở quyền: Claude không được phép sửa file nên phải chuyển sang nói.
- **D.** Ở context: phiên quá dài nên Claude quên mất tool Edit.

<details><summary>Đáp án</summary>

**A.** Claude làm đúng theo câu chữ. Muốn sửa thì nói "hãy sửa".

Bẫy: Phiên này được phép sửa file, nên không phải do quyền.

**Ví dụ:**

```text
NHẬN ĐỀ XUẤT:  Xem hàm tinh_phi và đề xuất cách tối ưu.

NHẬN CODE:     Tối ưu hàm tinh_phi trong src/phi.py: bỏ truy vấn lặp trong vòng for.
               Sửa trực tiếp vào file, giữ nguyên chữ ký hàm, rồi chạy pytest tests/test_phi.py.
```

Chủ đề: Tìm nguyên nhân
</details>

### Câu 28

Judge cho qua 94% bản tóm tắt bệnh án. Đội định dùng con số này để báo cáo. Bước nào còn thiếu?

- **A.** Cho chuyên gia xem điểm của judge rồi hỏi họ có đồng ý không.
- **B.** Nhờ chính judge giải thích vì sao nó tin vào điểm số của mình.
- **C.** So judge với nhãn của chuyên gia, chấm mà không nhìn thấy điểm của judge.
- **D.** Chạy judge lần nữa trên cùng các bài để xem có ra 94% không.

<details><summary>Đáp án</summary>

**C.** Judge cũng là model, cần biết nó khớp với người tới mức nào. Người chấm phải độc lập.

Bẫy: Cho xem điểm trước thì chuyên gia dễ gật theo.

**Ví dụ:**

```python
mau = random.sample(bai, 80)
nguoi = {b.id: chuyen_gia_cham(b.noi_dung) for b in mau}       # KHÔNG hiện điểm judge
may = {b.id: judge(TIEU_CHI, b.noi_dung) for b in mau}

lot = [i for i in nguoi if nguoi[i] == "khong_dat" and may[i] == "dat"]
sai_that = sum(v == "khong_dat" for v in nguoi.values())
print("judge bỏ lọt", len(lot), "trên", sai_that, "bài sai thật")
```

Chủ đề: Grader và judge
</details>

### Câu 29

Bộ eval gộp 60 bài khó mới và 40 bài cũ. Bản mới tăng từ 62 lên 71 điểm, đội phát hành. Hôm sau một tính năng cũ hỏng. Vì sao bộ eval không báo?

- **A.** Bài khó quá nhiều. Chỉ nên giữ các bài agent đã làm được.
- **B.** 71 điểm là thấp. Chỉ nên phát hành khi đạt 90 điểm.
- **C.** Bộ eval quá nhỏ. Cần ít nhất 1.000 bài mới đáng tin.
- **D.** Điểm gộp đã che việc các bài cũ bị tụt. Phải tách hai nhóm.

<details><summary>Đáp án</summary>

**D.** Đạt thêm 15 bài khó, hỏng 6 bài cũ, tổng vẫn tăng 9.

Bẫy: Con số tổng tăng rất dễ làm người ta yên tâm, dù bộ có bao nhiêu bài.

**Ví dụ:**

```python
cu = {"kho": 24, "cu": 38}      # tổng 62
moi = {"kho": 39, "cu": 32}     # tổng 71, nhưng nhóm cũ mất 6 bài

if moi["cu"] < cu["cu"]:
    raise SystemExit(f"Chặn: bài cũ tụt từ {cu['cu']} xuống {moi['cu']} trên 40")
```

Chủ đề: Eval khi phát hành
</details>

### Câu 30

Hàm gọi API retry mọi lỗi tới 8 lần. Một request thiếu `max_tokens` bị thử 8 lần rồi mới báo lỗi. Sửa quy tắc retry thế nào?

- **A.** Chỉ retry lỗi tạm thời như 429 và 5xx. Lỗi 400 thì báo ngay.
- **B.** Chỉ retry lỗi 400, vì lỗi này do request và có thể tự hết.
- **C.** Retry mọi lỗi nhưng giảm từ 8 lần xuống còn 3 lần cho nhanh.
- **D.** Bỏ hẳn retry, vì lỗi nào cũng nên để người dùng tự bấm lại.

<details><summary>Đáp án</summary>

**A.** 400 thì gửi lại bao nhiêu lần cũng sai như vậy. Lỗi tạm thời mới đáng thử lại.

Bẫy: Giảm số lần thì vẫn retry thứ không bao giờ thành công.

**Ví dụ:**

```python
def nen_thu_lai(e: anthropic.APIStatusError) -> bool:
    return e.status_code in (408, 409, 429) or e.status_code >= 500      # gồm cả 529

# SDK đã làm sẵn việc này. Thường chỉ cần:
client = anthropic.Anthropic(max_retries=4)
```

Ngoại lệ: 429 do chạm trần chi tiêu của bậc tài khoản thì retry mãi vẫn hỏng. Loại này không có header `retry-after`.

Chủ đề: Lỗi HTTP
</details>

### Câu 31

Grader yêu cầu agent gọi đúng chuỗi `tim_khach → xem_don → hoan_tien`. Bản mới gọi `xem_don → hoan_tien`, hoàn đúng tiền cho đúng khách, và bị chấm trượt. Nên sửa grader thế nào?

- **A.** Chấm trạng thái cuối, và chỉ xét thứ tự ở chỗ nó là yêu cầu bắt buộc.
- **B.** Dặn agent luôn gọi đủ ba tool theo thứ tự ban đầu.
- **C.** Chấm theo tỷ lệ số tool trùng với chuỗi mẫu.
- **D.** Thêm chuỗi mới vào danh sách các chuỗi được chấp nhận.

<details><summary>Đáp án</summary>

**A.** Có nhiều đường đúng. Danh sách chuỗi chấp nhận thì không bao giờ đủ.

Bẫy: Bắt agent gọi thừa một tool chỉ để grader vui là làm nó tệ đi.

**Ví dụ:**

```python
def cham(db, calls, ca) -> bool:
    dung_ket_qua = db.don(ca.ma_don).trang_thai == "da_hoan" and db.tong_hoan(ca.khach) == ca.tien

    # Thứ tự DUY NHẤT phải giữ: xem đơn trước khi hoàn tiền
    ten = [c.name for c in calls]
    dung_thu_tu = {"xem_don", "hoan_tien"} <= set(ten) and (
        ten.index("xem_don") < ten.index("hoan_tien"))
    return dung_ket_qua and dung_thu_tu
```

Chủ đề: Chấm agent
</details>

### Câu 32

Bạn đọc 30 ca sai trong bộ test, sửa prompt, chạy lại, và lặp như vậy mười vòng. Điểm từ 71% lên 96%. Không ca nào được chép vào prompt. Con số 96% có dùng để công bố được không?

- **A.** Được, nếu chạy thêm ba lần nữa và lấy điểm trung bình của cả ba lần.
- **B.** Được, vì không ca nào nằm trong prompt nên không có rò rỉ dữ liệu.
- **C.** Không, vì 96% là quá cao. Cần thêm ca khó vào bộ này rồi công bố điểm mới.
- **D.** Không. Cần đo trên một bộ mới mà chưa ai xem.

<details><summary>Đáp án</summary>

**D.** Rò rỉ không chỉ đi qua việc chép. Mỗi vòng sửa theo ca sai là thêm một chút thông tin từ bộ test vào prompt.

Bẫy: Chạy ba lần chỉ làm con số ổn định hơn, không làm nó khách quan hơn.

**Ví dụ:**

```python
random.Random(7).shuffle(tat_ca_ca)
bo_sua   = tat_ca_ca[:300]      # đọc ca sai, sửa prompt thoải mái
bo_chot  = tat_ca_ca[300:]      # khoá lại, chỉ chạy MỘT lần trước khi phát hành

# Đã xem bo_chot rồi sửa tiếp thì bộ này thành bo_sua. Phải lấy ca mới.
```

Chủ đề: Bộ ca test
</details>

### Câu 33

Agent đặt tour thỉnh thoảng chọn sai ngày. Log hiện chỉ có câu trả lời cuối. Đội đang tranh luận nên sửa prompt hay đổi model. Việc đầu tiên?

- **A.** Hỏi Claude vì sao nó chọn sai ngày, rồi sửa theo lời giải thích đó.
- **B.** Thêm câu "hãy chọn đúng ngày" vào prompt trước, vì đây là cách ít tốn công nhất.
- **C.** Thử cả hai cách cùng lúc rồi xem số ca sai có giảm không, vì làm vậy tiết kiệm thời gian nhất.
- **D.** Ghi lại trọn từng lượt, gồm cả lệnh gọi tool, rồi so ca đúng với ca sai.

<details><summary>Đáp án</summary>

**D.** Chưa thấy bước nào sai thì mọi cách sửa đều là đoán.

Bẫy: Claude giải thích lại sau sự việc cũng chỉ là đoán, nó không nhớ lượt trước nghĩ gì.

**Ví dụ:**

```python
def ghi_luot(phien_id: str, yeu_cau: dict, r) -> None:
    dong = {"phien": phien_id, "request_id": r._request_id, "model": r.model,
            "stop_reason": r.stop_reason, "system": yeu_cau["system"],
            "messages": yeu_cau["messages"],
            "content": [k.model_dump() for k in r.content], "usage": r.usage.model_dump()}
    with open(f"trace/{phien_id}.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(che_du_lieu_nhay_cam(dong), ensure_ascii=False, default=str) + "\n")
```

Chủ đề: Tìm nguyên nhân
</details>

### Câu 34

Đổi sang model mới, điểm môn toán tụt từ 90% xuống 58%. Đọc vài câu trượt thì thấy model viết "0,75" còn đáp án là "75%". Bước tiếp theo?

- **A.** Dặn model mới luôn viết kết quả theo kiểu phần trăm.
- **B.** Cộng thêm 32 điểm cho model mới để bù phần lệch.
- **C.** Sửa grader để so giá trị số, rồi chấm lại cả hai model.
- **D.** Quay về model cũ, vì điểm số đã nói rõ kết quả.

<details><summary>Đáp án</summary>

**C.** Điểm tụt do cách chấm, chưa phải do khả năng. Sửa thước đo rồi mới kết luận.

Bẫy: Dặn định dạng làm điểm tăng nhưng grader vẫn mong manh, lần sau lại vỡ vì kiểu viết khác.

**Ví dụ:**

```python
def ra_so(s: str) -> float | None:
    s = s.strip().replace(" ", "")
    phan_tram = s.endswith("%")
    s = s.rstrip("%")
    if "," in s or re.fullmatch(r"\d{1,3}(\.\d{3})+", s):       # kiểu Việt: 1.234,5 hoặc 1.234
        s = s.replace(".", "").replace(",", ".")
    try:
        x = float(s)                                            # còn lại: 0.75
    except ValueError:
        return None
    return x / 100 if phan_tram else x

def dung(tra_loi: str, dap_an: str) -> bool:
    a, b = ra_so(tra_loi), ra_so(dap_an)
    return a is not None and b is not None and abs(a - b) < 1e-6
```

Chủ đề: Độ ổn định và so sánh
</details>

## Phần 3: câu 35 đến 50

### Câu 35

Bộ eval chạy 20 trial trong **một** container dùng chung. Từ trial thứ 12 trở đi đều trượt vì đĩa đầy. Có trial đạt nhanh bất thường vì đọc được file kết quả của trial trước. Sửa thế nào?

- **A.** Tăng dung lượng đĩa của container lên gấp mười.
- **B.** Bỏ các trial từ thứ 12 và tính trung bình phần còn lại.
- **C.** Dặn agent không đọc các file do lần chạy trước để lại.
- **D.** Mỗi trial một môi trường mới, dựng từ cùng một bản sạch.

<details><summary>Đáp án</summary>

**D.** Trial phải độc lập. Dùng chung thì lỗi lây nhau và đáp án rò sang nhau.

Bẫy: Đĩa to hơn chỉ chữa được một nửa: file kết quả cũ vẫn nằm đó.

**Ví dụ:**

```python
def chay_trial(task, i: int):
    with tempfile.TemporaryDirectory() as thu_muc:
        shutil.copytree(task.ban_sach, thu_muc, dirs_exist_ok=True)
        shutil.rmtree(Path(thu_muc) / ".git", ignore_errors=True)    # lịch sử có thể lộ đáp án
        return cham(chay_agent(task.de_bai, cwd=thu_muc), thu_muc)

ket_qua = [chay_trial(task, i) for i in range(20)]
```

Chủ đề: Chấm agent
</details>

### Câu 36

App tóm tắt báo cáo hoá chất thỉnh thoảng hiện ô trống. Log: HTTP 200, `stop_reason: "refusal"`. Thử lại ba lần vẫn vậy. App nên xử lý thế nào?

- **A.** Coi như lỗi mạng: tải lại trang và gửi lại nguyên nội dung cũ.
- **B.** Retry với backoff dài hơn, tới 10 lần, rồi mới bỏ cuộc.
- **C.** Rẽ nhánh riêng cho `refusal`, chuyển sang model dự phòng.
- **D.** Tăng `max_tokens` để Claude có đủ chỗ viết hết bản tóm tắt.

<details><summary>Đáp án</summary>

**C.** Lời từ chối đến từ bộ phân loại an toàn. Cùng model, cùng nội dung thì thường ra cùng kết quả.

Bẫy: HTTP 200 nên dễ tưởng là thành công. Phải đọc `stop_reason` trước khi đọc nội dung.

**Ví dụ:**

```python
def tom_tat(messages: list) -> str:
    for model in (MODEL, MODEL_DU_PHONG):                # mỗi model một lần, không lặp lại
        r = client.messages.create(model=model, max_tokens=4000, messages=messages)
        if r.stop_reason != "refusal":
            return lay_chu(r)
        log.info("refusal", extra={"chi_tiet": str(r.stop_details), "request_id": r._request_id})
    return "Không tóm tắt được báo cáo này. Đã chuyển cho nhân viên."
```

Chủ đề: stop_reason và output hỏng
</details>

### Câu 37

Một task trong bộ eval bị trượt cả 60 lần chạy, với cả ba model khác nhau. Nên làm gì trước?

- **A.** Xoá task khỏi bộ eval cho điểm trung bình khỏi bị kéo xuống.
- **B.** Kiểm tra đề và grader, và viết một lời giải mẫu xem có qua được không.
- **C.** Xếp task vào nhóm "quá khó" và chờ model đời sau.
- **D.** Tăng `max_tokens` và effort rồi chạy thêm 60 lần nữa.

<details><summary>Đáp án</summary>

**B.** 0% ở mọi model thường là đề hỏng: grader đòi thứ mà đề không nói, hoặc thiếu file.

Bẫy: Xoá luôn thì mất cơ hội phát hiện grader hỏng, và nó có thể đang hỏng ở task khác.

**Ví dụ:**

```python
def kiem_tra_task(task) -> None:
    mt = task.moi_truong_sach()
    task.loi_giai_mau(mt)                       # người viết tay, chắc chắn đúng
    for g in task.grader:
        assert g(mt), f"{task.ten}: lời giải mẫu mà trượt {g.__name__} → grader hoặc đề sai"
```

Ví dụ hay gặp: grader mở `ket_qua.csv`, nhưng đề chỉ viết "lưu kết quả ra file".

Chủ đề: Bộ ca test
</details>

### Câu 38

Agent đặt bàn nhà hàng được chấm bằng cách đọc câu cuối: có chữ "đã đặt" là đạt. Điểm 98%, nhưng nhiều khách tới nơi không có bàn. Chấm lại thế nào?

- **A.** Dùng judge đọc câu cuối và đánh giá mức độ chắc chắn của agent.
- **B.** Đếm số lần agent gọi tool, từ ba lần trở lên thì tính là đạt.
- **C.** Yêu cầu agent viết rõ hơn: "Tôi xác nhận đã đặt bàn thành công".
- **D.** Tra database xem có đúng một đặt bàn như khách yêu cầu.

<details><summary>Đáp án</summary>

**D.** Kết quả là trạng thái của hệ thống, không phải lời agent nói về nó.

Bẫy: Câu xác nhận rõ ràng hơn vẫn có thể sai như cũ.

**Ví dụ:**

```python
def cham(db, ca) -> bool:
    ds = db.dat_ban(khach=ca.khach_id)
    return (len(ds) == 1
            and ds[0].gio == ca.gio_mong_doi
            and ds[0].so_nguoi == ca.so_nguoi)
```

Chủ đề: Chấm agent
</details>

### Câu 39

Cùng một câu hỏi về bảo hành, lúc trả lời đúng lúc sai. Log cho thấy năm đoạn tài liệu lấy ra **khác nhau** giữa các lần, vì nhiều đoạn bằng điểm. Sửa gì?

- **A.** Thêm khoá phụ cố định khi xếp hạng, như mã tài liệu.
- **B.** Chạy ba lần rồi lấy câu trả lời xuất hiện nhiều nhất.
- **C.** Đổi sang model lớn hơn để nó bù phần tài liệu thiếu.
- **D.** Đặt `temperature: 0` để Claude trả lời giống nhau.

<details><summary>Đáp án</summary>

**A.** Model nhận input khác nhau thì trả lời khác nhau là phải. Dao động nằm ở bước trước model.

Bẫy: Bỏ phiếu ba lần thì tốn gấp ba, và gốc lỗi vẫn còn.

**Ví dụ:**

```python
# SAI: bằng điểm thì thứ tự tuỳ lúc chạy
top = sorted(doan, key=lambda d: -d.diem)[:5]

# ĐÚNG: bằng điểm thì xếp theo mã
top = sorted(doan, key=lambda d: (-d.diem, d.ma))[:5]
```

`doan` phải là danh sách ứng viên dài hơn 5, lấy trước khi cắt. Nếu đoạn đúng vẫn hay rớt khỏi top 5 thì xem lại cách cắt đoạn, đó là lỗi khác.

Chủ đề: Tìm nguyên nhân
</details>

### Câu 40

Prompt mới được 4,4 điểm, prompt cũ 3,9. Cùng tuần đó đội cũng đổi rubric và model làm judge. Có kết luận được prompt mới tốt hơn không?

- **A.** Được, vì mức tăng 0,5 điểm lớn hơn dao động bình thường.
- **B.** Được, nếu chạy prompt mới thêm mười lần và vẫn ra 4,4.
- **C.** Chưa. Bỏ judge và hỏi khách hàng xem họ thích bản nào hơn.
- **D.** Chưa. Chấm lại cả hai bản bằng cùng rubric và judge.

<details><summary>Đáp án</summary>

**D.** Đổi cả thí sinh lẫn giám khảo thì không biết điểm tăng nhờ ai.

Bẫy: Chạy lại mười lần chỉ cho biết 4,4 là ổn định dưới giám khảo mới.

**Ví dụ:**

```python
CHAM = dict(rubric=doc("rubric_v2.md"), judge_model="claude-sonnet-5-6")    # khoá cho cả hai

diem = {ten: trung_binh(cham(chay(p, ca), **CHAM) for ca in bo_eval)
        for ten, p in {"cu": PROMPT_CU, "moi": PROMPT_MOI}.items()}
```

Chủ đề: Độ ổn định và so sánh
</details>

### Câu 41

Đội chống gian lận chỉ soát được 60 giao dịch mỗi ngày. Hai phiên bản prompt cùng accuracy 98%. Phép so nào giúp chọn phiên bản tốt hơn cho họ?

- **A.** Accuracy trung bình trong một tháng thay vì một ngày.
- **B.** Recall khi chỉ lấy 60 ca đáng ngờ nhất.
- **C.** Thời gian phản hồi trung bình của mỗi phiên bản.
- **D.** Số giao dịch bị gắn cờ, càng nhiều thì càng ít bỏ sót.

<details><summary>Đáp án</summary>

**B.** Số lượt soát là ràng buộc cứng. Trong giới hạn đó, bản nào bắt được nhiều gian lận thật hơn thì thắng.

Bẫy: Gắn cờ 5.000 giao dịch thì recall đẹp, nhưng 4.940 giao dịch không ai xem.

**Ví dụ:**

```python
def recall_trong_suc_soat(ca: list[dict], suc: int = 60) -> float:
    """Xếp theo điểm nghi ngờ, chỉ lấy đúng số ca đội soát nổi trong ngày."""
    top = sorted(ca, key=lambda c: (-c["diem"], c["ma"]))[:suc]
    return sum(c["gian_lan"] for c in top) / sum(c["gian_lan"] for c in ca)
```

Chủ đề: Đo đúng thứ cần đo
</details>

### Câu 42

SDK tự retry và phần lớn lỗi 529 tự hết. Nhóm trực vẫn bị gọi dậy vì **mỗi** lỗi API, và bắt đầu lờ chuông. Đặt cảnh báo thế nào?

- **A.** Chỉ gọi người khi khách bị ảnh hưởng, còn lại thì ghi log.
- **B.** Giữ như cũ, nhưng chia nhóm trực thành ba ca để mỗi người ít bị gọi.
- **C.** Chuyển mọi cảnh báo sang email để nhóm trực đọc vào sáng hôm sau.
- **D.** Tắt hết cảnh báo về API, vì SDK đã lo phần retry cho mọi lỗi rồi.

<details><summary>Đáp án</summary>

**A.** Mức độ báo động theo ảnh hưởng. Chuông nào cũng kêu thì không ai nghe nữa.

Bẫy: Tắt hết thì lúc dịch vụ chết thật cũng không ai biết.

**Ví dụ:**

```python
def ghi_nhan(loi, da_hoi_phuc: bool, khach_bi_anh_huong: int) -> None:
    log.warning("loi_api", extra={"loai": type(loi).__name__, "da_hoi_phuc": da_hoi_phuc,
                                  "request_id": getattr(loi, "request_id", None)})
    if khach_bi_anh_huong >= 20:
        goi_nguoi_truc(loi)                 # gọi dậy
    elif not da_hoi_phuc:
        tao_ticket(loi)                     # xem trong giờ làm việc
```

Chủ đề: Eval khi phát hành
</details>

### Câu 43

Bot nhân sự ở Hà Nội trả lời theo quy định nghỉ phép của Singapore. Retrieval trả về tài liệu của cả hai nước, cái nào giống câu hỏi hơn thì đứng đầu. Sửa thế nào chắc nhất?

- **A.** Lấy 20 tài liệu thay vì 5 để chắc chắn có tài liệu Việt Nam.
- **B.** Lọc trước theo quốc gia trong hồ sơ nhân viên.
- **C.** Yêu cầu nhân viên ghi tên nước vào mỗi câu hỏi.
- **D.** Dặn Claude tự chọn tài liệu phù hợp với quốc gia của người hỏi.

<details><summary>Đáp án</summary>

**B.** Quốc gia là dữ kiện hệ thống đã biết. Lọc bằng code thì tài liệu sai không bao giờ vào prompt.

Bẫy: Lấy nhiều hơn thì tài liệu Singapore cũng vào nhiều hơn.

**Ví dụ:**

```python
def tim_quy_dinh(cau_hoi: str, phien) -> list:
    nv = db.nhan_vien(phien.nhan_vien_id)
    return kho_tai_lieu.tim(cau_hoi, bo_loc={"quoc_gia": nv.quoc_gia}, so_luong=5)
```

Chủ đề: Lỗi ở tool và dữ liệu
</details>

### Câu 44

Tổng đài cứu hộ dùng Claude tìm cuộc gọi khẩn. Cứ 1.000 cuộc thì có 8 cuộc khẩn. Bộ phân loại đạt accuracy 99,2% bằng cách gắn "không khẩn" cho **mọi** cuộc. Nên nhìn số nào?

- **A.** Precision của nhóm không khẩn.
- **B.** Recall của nhóm khẩn, xem cùng precision.
- **C.** Accuracy, nhưng đo trên 10.000 cuộc cho chắc.
- **D.** Mức tự tin trung bình model ghi trong câu trả lời.

<details><summary>Đáp án</summary>

**B.** Recall hỏi: trong các cuộc khẩn thật, tìm ra được bao nhiêu? Ở đây là 0 trên 8.

Bẫy: Nhóm cần tìm quá hiếm thì đoán "không" hết vẫn được điểm cao, đo bao nhiêu cuộc cũng vậy.

**Ví dụ:**

```python
def do(nhan: list[bool], doan: list[bool]) -> dict:
    tp = sum(n and d for n, d in zip(nhan, doan))
    return {"accuracy": sum(n == d for n, d in zip(nhan, doan)) / len(nhan),
            "recall": tp / sum(nhan),
            "precision": tp / sum(doan) if any(doan) else None}

nhan = [True] * 8 + [False] * 992
print(do(nhan, [False] * 1000))     # accuracy 0.992, recall 0.0
```

Chủ đề: Đo đúng thứ cần đo
</details>

### Câu 45

Mọi request bỗng trả 400 với câu "You have reached your specified workspace API usage limits". Payload không đổi từ hôm qua. Làm gì?

- **A.** Tạo API key mới trong cùng workspace đó.
- **B.** Retry với backoff tới khi request được chấp nhận.
- **C.** Rà lại payload, vì 400 luôn nghĩa là request sai định dạng.
- **D.** Xem và nâng trần chi tiêu của workspace trong Console.

<details><summary>Đáp án</summary>

**D.** Trần do chính tổ chức đặt cho workspace. Chạm trần thì API trả 400 kèm câu này.

Bẫy: Key mới trong cùng workspace vẫn chịu đúng cái trần đó.

**Ví dụ:**

```python
try:
    r = client.messages.create(model=MODEL, max_tokens=2000, messages=messages)
except anthropic.BadRequestError as e:
    if "usage limits" in str(e):
        bao_quan_tri("Workspace chạm trần chi tiêu, cần người nâng trong Console")
    raise                      # 400 thì không retry
```

Chủ đề: Lỗi HTTP
</details>

### Câu 46

Bản tin thời tiết do Claude viết phải: đủ bốn trường, dưới 80 từ, và giọng thân thiện. Chấm thế nào?

- **A.** Một judge chấm cả ba yêu cầu trong một lần gọi cho tiết kiệm.
- **B.** Người chấm cả ba, vì giọng văn là chuyện cảm nhận.
- **C.** Code kiểm tra bốn trường và số từ. Judge chỉ chấm giọng văn.
- **D.** Đo độ giống với một bản tin mẫu bằng ROUGE-L.

<details><summary>Đáp án</summary>

**C.** Việc đếm được thì code làm nhanh và chắc. Judge dành cho phần cần phán đoán.

Bẫy: Judge đếm từ hay sai, mà lỗi này lại tránh được miễn phí.

**Ví dụ:**

```python
def cham(bai: dict) -> dict:
    return {
        "du_truong": {"nhiet_do", "mua", "gio", "loi_khuyen"} <= bai.keys(),
        "duoi_80_tu": len(" ".join(map(str, bai.values())).split()) < 80,
        "giong": judge("Giọng thân thiện, như nói với hàng xóm?", bai["loi_khuyen"]) == "dat",
    }
```

Chủ đề: Grader và judge
</details>

### Câu 47

Bot tuyển dụng gộp kết quả batch với hồ sơ ứng viên theo **thứ tự dòng**. Nhận xét của người này nằm trong hồ sơ người kia. Sửa thế nào?

- **A.** Gửi từng request một, bỏ hẳn batch.
- **B.** Dặn Claude ghi tên ứng viên vào đầu nhận xét.
- **C.** Ghép theo `custom_id` của từng request.
- **D.** Sắp xếp kết quả theo thời gian hoàn thành.

<details><summary>Đáp án</summary>

**C.** Batch không hứa trả về đúng thứ tự gửi. `custom_id` sinh ra để ghép.

Bẫy: Tên trùng nhau thì vẫn lẫn, và Claude có thể viết sai tên.

**Ví dụ:**

```python
batch = client.messages.batches.create(requests=[
    {"custom_id": f"uv-{u.id}", "params": {"model": MODEL, "max_tokens": 2000,
     "messages": [{"role": "user", "content": u.ho_so}]}} for u in ung_vien])

# Khi batch xong:
for kq in client.messages.batches.results(batch.id):
    if kq.result.type == "succeeded":
        db.luu_nhan_xet(kq.custom_id.removeprefix("uv-"), lay_chu(kq.result.message))
```

Chủ đề: Lỗi ở tool và dữ liệu
</details>

### Câu 48

Trợ lý ngân hàng trả lời "Tôi đã khoá thẻ cho anh" nhưng log không có lệnh gọi `khoa_the` nào. Hai cách nào ngăn khách nhận tin sai? (Chọn hai)

- **A.** Dặn Claude chỉ nói việc đã xong khi tool vừa trả về thành công.
- **B.** Tăng `max_tokens` để Claude có chỗ gọi tool sau câu trả lời.
- **C.** Retry request mỗi khi câu trả lời có chữ "đã".
- **D.** App chỉ hiện "đã khoá thẻ" khi có kết quả thành công từ tool.
- **E.** Bật streaming để khách thấy câu trả lời sớm hơn.

<details><summary>Đáp án</summary>

**A và D.** Một lớp bằng code nắm chắc phần quan trọng, một chỉ dẫn làm lỗi ít xảy ra hơn.

Bẫy: Mạng không có lỗi gì ở đây. Request nào cũng chạy tốt.

**Ví dụ:**

```python
def thong_bao(ket_qua_tool: list[dict]) -> str | None:
    """Dòng trạng thái lấy từ KẾT QUẢ TOOL, không lấy từ lời của Claude."""
    for kq in ket_qua_tool:
        if kq["ten"] == "khoa_the" and not kq["is_error"]:
            return "✔ Thẻ đã được khoá lúc " + kq["gio"]
    return None
```

Chủ đề: Chấm agent
</details>

### Câu 49

Trợ lý lịch họp đặt cuộc họp lệch bảy tiếng. Khách nói "9 giờ sáng mai", tool nhận `2027-01-05T09:00:00`, và server hiểu đó là giờ UTC. Sửa thế nào?

- **A.** Đổi server sang chạy ở máy chủ đặt tại Việt Nam.
- **B.** Bắt buộc tham số có múi giờ, như `+07:00`, và báo lỗi khi thiếu.
- **C.** Dặn khách luôn nói rõ giờ Việt Nam trong tin nhắn.
- **D.** Cho Claude trừ sẵn bảy tiếng trước khi gọi tool đặt lịch.

<details><summary>Đáp án</summary>

**B.** Thời gian không kèm múi giờ thì mỗi bên hiểu một kiểu. Bắt buộc ghi rõ thì hết chỗ để đoán.

Bẫy: Để Claude làm phép trừ là thêm một chỗ sai, và hỏng ngay khi có khách ở nước khác.

**Ví dụ:**

```python
from datetime import datetime

def dat_lich(tham_so: dict) -> dict:
    t = datetime.fromisoformat(tham_so["bat_dau"])
    if t.tzinfo is None:
        return {"is_error": True,
                "content": "Thiếu múi giờ. Gửi lại dạng 2027-01-05T09:00:00+07:00."}
    return {"content": lich.tao(t)}
```

Chủ đề: Lỗi ở tool và dữ liệu
</details>

### Câu 50

Judge chấm xem câu trả lời về lãi suất có đúng không, nhưng chỉ được đưa **câu hỏi và câu trả lời**. Nó chấm đạt cho cả câu có lãi suất bịa. Hai cách sửa nào đúng? (Chọn hai)

- **A.** Hạ ngưỡng đạt để bù cho những lần judge chấm nhầm.
- **B.** Cho judge trả "không rõ" khi không đủ thông tin để kết luận.
- **C.** Đưa thêm bảng lãi suất mà tool đã trả về vào prompt của judge.
- **D.** Dặn judge dựa vào hiểu biết của nó về lãi suất hiện nay.
- **E.** Dùng một judge thứ hai cũng chỉ thấy câu hỏi và câu trả lời.

<details><summary>Đáp án</summary>

**B và C.** Không có nguồn thì judge chỉ chấm được câu văn nghe có hợp lý không.

Bẫy: Hai judge cùng thiếu nguồn thì cùng nhầm một kiểu.

**Ví dụ:**

```python
prompt = f"""<du_lieu_tool>{json.dumps(ket_qua_tool, ensure_ascii=False)}</du_lieu_tool>
<cau_tra_loi>{tra_loi}</cau_tra_loi>

Mọi con số trong câu trả lời có khớp với du_lieu_tool không?
Trả lời đúng một từ: dat, khong_dat, hoặc khong_ro nếu du_lieu_tool không nói tới."""
```

Chủ đề: Grader và judge
</details>

---

## Bảng đáp án

| Câu | +1 | +2 | +3 | +4 | +5 | +6 | +7 | +8 | +9 | +10 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1–10 | B | B | A | A | C | D | C | A | B | B |
| 11–20 | C | A | B | C | A | AC | D | C | BE | A |
| 21–30 | D | B | C | D | B | A | A | C | D | A |
| 31–40 | A | D | D | C | D | C | B | D | A | D |
| 41–50 | B | A | B | B | D | C | C | AD | B | BC |

Hàng "11–20", cột "+3" là câu 13.

## Chấm theo chủ đề

Sai từ một phần ba số câu của một chủ đề trở lên thì đọc lại bài tương ứng trước khi làm đề khác.

| Chủ đề | Câu | Ôn lại |
|---|---|---|
| Đo đúng thứ cần đo | 3, 10, 12, 41, 44 | [04_eval_testing_debugging](04_eval_testing_debugging.md), mục 3 |
| Bộ ca test | 5, 11, 13, 32, 37 | [04_eval_testing_debugging](04_eval_testing_debugging.md), mục 4, từ "Bộ câu hỏi" đến "Môi trường test" |
| Grader và judge | 2, 6, 28, 46, 50 | [04_eval_testing_debugging](04_eval_testing_debugging.md), mục 5 |
| Chấm agent | 26, 31, 35, 38, 48 | [04_eval_testing_debugging](04_eval_testing_debugging.md), mục 6 |
| Độ ổn định và so sánh | 8, 15, 18, 34, 40 | [04_eval_testing_debugging](04_eval_testing_debugging.md), mục 4, "Một ca chạy mấy lần?" và "So sánh hai phiên bản" |
| Eval khi phát hành | 14, 19, 21, 29, 42 | [04_eval_testing_debugging](04_eval_testing_debugging.md), mục 4, "Đưa eval vào CI" |
| stop_reason và output hỏng | 4, 17, 20, 23, 36 | [04_eval_testing_debugging](04_eval_testing_debugging.md), mục 7, "Bảng tra", [02_applications_integration](02_applications_integration.md), phần A, bảng `stop_reason` |
| Lỗi ở tool và dữ liệu | 9, 25, 43, 47, 49 | [04_eval_testing_debugging](04_eval_testing_debugging.md), mục 7, [08_tools_mcp](08_tools_mcp.md), mục 2 |
| Lỗi HTTP | 16, 22, 24, 30, 45 | [04_eval_testing_debugging](04_eval_testing_debugging.md), mục 7, "Mã lỗi hay đánh lừa", [02_applications_integration](02_applications_integration.md), phần D |
| Tìm nguyên nhân | 1, 7, 27, 33, 39 | [04_eval_testing_debugging](04_eval_testing_debugging.md), mục 7, "Bốn thói quen khi điều tra" |

Hay chọn "chạy lại nhiều lần" hoặc "thêm ca test"? Đọc lại [mẹo riêng của mảng](dang_de.md#riêng-bộ-8-eval-và-gỡ-lỗi).

Luyện tiếp: [Đề mảng 1](de_mang_1.md) · [Đề mảng 2](de_mang_2.md) · [Đề mảng 3](de_mang_3.md) · [Đề mảng 5](de_mang_5.md) · [Đề mảng 6](de_mang_6.md) · [Đề mảng 7](de_mang_7.md) · [Đề mảng 8](de_mang_8.md) · [Đề trộn 60 câu](de_thi_thu.md) · [Dạng đề và mẹo chọn](dang_de.md) · [Từ điển](tu_dien.md)
