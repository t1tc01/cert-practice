# Mảng 4: Eval, Testing, and Debugging

> Xây eval đo đúng mục tiêu đã nêu, và chẩn đoán lỗi bằng cách tìm ra lớp gây lỗi.

Thực hành: [lab bám đề 4.1–4.4](../lab_de_thi/huong_dan/mang_4.md), [lab_offline bài 3, 4](../lab_offline/README.md)

## 1. Vì sao cần eval?

Hàm thường có đáp án đúng duy nhất nên unit test là đủ. Output của LLM thay đổi giữa các lần chạy và thường có nhiều đáp án chấp nhận được. **Eval** là bài kiểm tra có hệ thống: một tập input, một cách chấm, ra một con số so sánh được giữa hai phiên bản.

Không có eval thì "prompt mới tốt hơn" chỉ là cảm giác từ vài ví dụ.

## 2. Định nghĩa gốc

| Khái niệm | Định nghĩa |
|---|---|
| **Quality target** | Phát biểu đo được về "tốt", ví dụ "bắt được ít nhất 95% email lừa đảo" |
| **Metric** | Con số đại diện cho mục tiêu đó |
| **Golden set** | Tập ví dụ có đáp án chuẩn do người xác nhận |
| **Regression set** | Các ca từng hỏng và đã sửa, giữ lại để không hỏng lại |
| **Held-out** | Dữ liệu để riêng, không dùng khi viết prompt |
| **Rò rỉ dữ liệu (leakage)** | Ví dụ trong prompt trùng với ví dụ trong bộ test, làm điểm cao giả |
| **Grader** | Thứ chấm điểm: code, model hoặc người |
| **LLM-as-judge** | Dùng một model chấm output của model khác theo rubric |
| **Rubric** | Tiêu chí chấm viết ra rõ ràng |
| **Nhiễu (noise)** | Sai lệch ngẫu nhiên, lần này cao lần khác thấp |
| **Bias (thiên lệch)** | Sai lệch **có hệ thống**, luôn về một phía |
| **Task / trial** | Một bài kiểm tra / một lần chạy bài đó. Chạy nhiều trial vì output thay đổi |
| **Transcript (trace)** | Toàn bộ những gì xảy ra trong một trial: lượt nói, lệnh gọi tool, kết quả |
| **Outcome** | Trạng thái cuối **ngoài đời**: đơn hàng có thật trong database, không phải câu "đã đặt xong" |
| **Capability eval** | Bài khó, đo xem agent **làm thêm được gì**. Bắt đầu với điểm thấp |
| **Regression eval** | Bài đã làm được, đo xem có **hỏng lại** không. Điểm phải gần 100% |

## 3. Precision, recall và bẫy accuracy

Bốn ô kết quả khi phân loại "có gian lận hay không":

| | Thực tế: gian lận | Thực tế: bình thường |
|---|---|---|
| **Báo gian lận** | TP (bắt đúng) | FP (báo oan) |
| **Báo bình thường** | FN (bỏ sót) | TN (đúng) |

- **Accuracy** = (TP + TN) / tất cả. Tỷ lệ đúng chung.
- **Precision** = TP / (TP + FP). Trong những cái **đã báo**, bao nhiêu đúng?
- **Recall** = TP / (TP + FN). Trong những cái **có thật**, bắt được bao nhiêu?
- **F1** = 2 × P × R / (P + R). Gộp hai số trên.

**Ví dụ:** 1.000 giao dịch, 10 gian lận. Một hệ thống luôn nói "bình thường" đạt accuracy **99%** nhưng recall **0%**: vô dụng. Vì vậy khi mẫu dương hiếm, dùng precision và recall.

| Sai lầm nào đắt hơn? | Ưu tiên |
|---|---|
| Bỏ sót (bệnh nặng, gian lận) | Recall |
| Báo oan (khoá nhầm tài khoản khách) | Precision |

### Số đo phải đúng điều bạn sợ

Lỗi hay gặp nhất của một bộ eval: nó đo **một thứ khác** với mục tiêu. Điểm vẫn đẹp, khách vẫn than.

| Mục tiêu | Đang đo | Đo lại thế nào |
|---|---|---|
| Gần như không bỏ sót tin báo cháy (rất hiếm) | Accuracy chung: 99,5% | **Recall** trên tin báo cháy, kèm precision |
| Bắt gian lận, nhưng đội duyệt chỉ xem nổi 50 ca mỗi ngày | Accuracy | Recall **tại một mức precision** mà đội kham nổi |
| Không gỡ oan bài đăng | Tỷ lệ khớp nhãn chung | Tỷ lệ bài **bị gỡ** mà người chấm "được giữ" hoặc "cần xem lại" |
| Trả lời đúng chính sách **và** lịch sự | Một điểm chất lượng 1–5 | Hai điểm riêng. Gộp lại thì lịch sự hơn che mất sai hơn |
| Lời từ chối phải nêu đúng lý do | Chỉ so quyết định duyệt/từ chối | Giữ phép so đó, **thêm** grader đọc lời nhắn cùng dữ liệu gốc |
| Không bịa khi tài liệu không nói tới | Bộ câu hỏi mà câu nào cũng có đáp án | Thêm câu **không có đáp án**, tính điểm riêng làm điều kiện phát hành |

Dòng cuối có hai bước, thiếu bước nào cũng hỏng. Thêm câu mới rồi **trộn vào điểm chung** thì 20 câu trượt chìm trong 300 câu đạt.

```python
diem = {"co_dap_an": ty_le_dat(ca_co_dap_an), "khong_co_dap_an": ty_le_dat(ca_khong_co)}
duoc_phat_hanh = diem["co_dap_an"] >= 0.95 and diem["khong_co_dap_an"] >= 0.98   # hai điều kiện riêng
```

Nguồn: [Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests#define-your-success-criteria). Các ví dụ trong bảng là tự soạn.

## 4. Quy trình eval

1. **Nêu mục tiêu** trước khi chọn metric.
2. **Xây golden set** tách khỏi ví dụ trong prompt, gồm ca thường, edge case, ca phải từ chối.
3. **Chạy bản hiện tại** để có baseline.
4. **Đổi một thứ**, chạy lại **toàn bộ**.
5. **So sánh theo từng category**, không chỉ tổng.
6. Ca mới hỏng đưa vào regression set.

**Vì sao phải xem theo category?**

| Category | Trước | Sau |
|---|---|---|
| Hoá đơn (80 ca) | 80% | 90% |
| Khiếu nại (20 ca) | 90% | 60% |
| **Tổng** | **82%** | **84%** |

Tổng tăng nhưng khiếu nại hỏng nặng.

### Cải thiện một nhóm mà không làm hỏng nhóm khác
Prompt viết chín tháng trước, nay câu hỏi về hỗ trợ người khuyết tật nhiều hẳn lên và bị trả lời yếu. Các nhóm khác vẫn tốt.

1. **Cập nhật bộ eval** cho khớp với câu hỏi thật hiện nay: thêm ca của nhóm yếu, giữ nguyên ca của nhóm đang tốt.
2. **Tinh chỉnh** prompt cho nhóm yếu, không viết lại từ đầu.
3. **Chạy lại mọi nhóm**, không chỉ nhóm vừa sửa.
4. Chưa đạt thì lặp lại. Đạt rồi thì chạy trên bộ held-out trước khi phát hành.

| Lựa chọn sai hay gặp | Vì sao sai |
|---|---|
| Thêm một câu nhắc tới nhóm đó rồi phát hành | Có nhắc tới không chứng minh là đã làm tốt |
| Viết lại prompt riêng cho nhóm yếu | Hy sinh nhóm đang tốt |
| Chỉ xem phản hồi của nhóm vừa sửa | Nhóm khác hỏng mà không ai biết |

Nguồn: [Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests): sơ đồ đầu trang (test → tinh chỉnh → held-out → phát hành) và mục "Eval design principles" (bộ eval phản ánh phân bố công việc thật). Bước chạy lại **mọi nhóm** là suy ra từ đó, trang này không viết thành quy tắc riêng.

### Bộ câu hỏi: giống việc thật, đủ hai phía

| Bộ eval có vấn đề | Dấu hiệu | Sửa |
|---|---|---|
| Chỉ gồm câu ngắn, sạch do đội tự viết | Điểm 100%, vào thật thì sai ở email trống, email hai yêu cầu, chuỗi chuyển tiếp dài | Lấy mẫu tin thật, thêm edge case |
| Chỉ có **một phía** (toàn ca phải chuyển người) | 98% trên bộ test, nhưng ngoài đời báo nhầm liên tục | Thêm ca **không được** chuyển, nhất là ca trông giống |
| Không có tình huống gây lỗi | Lỗi xảy ra ở tuần hai, bộ test chỉ có hội thoại một phiên | Dựng ca từ hội thoại thật kéo dài nhiều phiên |
| Không có tính năng vừa ra mắt | Bộ test vẫn 97%, khách than ở gói cước mới | Đọc hội thoại thật mỗi tuần, biến lỗi thành ca mới |

- **Bắt đầu nhỏ cũng được:** 20 tới 50 ca lấy từ lỗi có thật là khởi đầu tốt.
- **Muốn nhiều ca nhanh:** nhờ Claude sinh thêm từ các ca có sẵn, chỉ rõ loại còn thiếu, rồi **người soát lại nhãn**.
- **Nhiều ca chấm tự động** (kém tinh hơn một chút) tốt hơn vài ca chấm tay rất kỹ.

Nguồn: [Eval design principles](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests#eval-design-principles) · [Demystifying evals for AI agents, bước 0 đến 3](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

### Rò rỉ dữ liệu có hai đường

1. **Chép ca test vào prompt làm ví dụ.** Điểm gần tuyệt đối, ngoài đời không đổi.
2. **Đọc các ca sai rồi sửa prompt, lặp mười lần.** Không chép chữ nào, nhưng prompt đã được nắn theo đúng bộ đó.

Vì đường thứ hai, bỏ riêng những ca đã dùng làm ví dụ là **chưa đủ**. Cần một bộ mới, chưa ai nhìn tới, để ra con số phát hành.

### Capability và regression: hai bộ, hai việc

| | Capability | Regression |
|---|---|---|
| Hỏi gì | Làm thêm được gì? | Còn làm được việc cũ không? |
| Điểm mong đợi | Bắt đầu **thấp**, rồi leo | **Gần 100%** |
| Dùng để | Định hướng cải tiến | **Chặn phát hành** khi tụt |

- **Trộn hai bộ thành một điểm:** 15 bài khó mới đạt, 9 bài cũ hỏng, tổng vẫn tăng. Tách ra mới thấy.
- **Điểm 100% nhiều lần liền** nghĩa là bộ đó đã *bão hoà*: nó không còn cho thấy tiến bộ. Chuyển nó sang làm regression, rồi viết thêm bài khó mà agent còn trượt.

### Một ca chạy mấy lần?

Cùng một câu hỏi, chạy mười lần thì bảy lần đúng. Chạy một lần rồi thấy đạt là may.

| Phép đo | Nghĩa | Khi chạy thêm | Dùng khi |
|---|---|---|---|
| **pass@k** | Có **ít nhất một** lần đúng trong k lần | Tăng dần | Chỉ cần một lần được, như sinh nhiều phương án rồi chọn |
| **pass^k** | **Cả k** lần đều đúng | Giảm dần | Khách hàng cần lần nào cũng đúng |

```python
p = 0.85                       # mỗi lần chạy đúng 85%
print(1 - (1 - p) ** 3)        # pass@3 = 0.997: trông rất đẹp
print(p ** 3)                  # pass^3 = 0.614: cứ 10 khách thì 4 khách gặp lỗi trong 3 lần dùng
```

Agent phục vụ khách mà báo cáo pass@3 là che mất đúng thứ khách đang than. Đặt `temperature` về 0 cho bộ test cũng không cứu được: các model mới từ chối tham số này, và bạn sẽ đo một cấu hình khác với cấu hình đang chạy thật.

Nguồn: [Demystifying evals for AI agents, mục về non-determinism và capability/regression](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

### Môi trường test cũng làm hỏng điểm

- **Mỗi trial một môi trường mới** dựng từ cùng một bản sạch. Dùng chung container thì đĩa đầy làm mười trial cùng trượt, và agent còn đọc được đáp án trong file và lịch sử git của lần chạy trước.
- **Một task 0% sau 50 lần chạy:** nghi ngờ **đề** trước khi nghi ngờ agent. Có thể grader tìm file `ket_qua.csv` mà đề không hề nhắc tới tên đó.
- **Hai kiểm tra nhanh cho mỗi task:** viết một **lời giải mẫu** qua được mọi grader, và hỏi hai chuyên gia xem họ có chấm giống nhau không.

### So sánh hai phiên bản cho công bằng

| Tình huống | Vì sao không kết luận được | Làm thế nào |
|---|---|---|
| Vừa đổi prompt vừa đổi rubric và model chấm | Điểm tăng có thể do giám khảo dễ hơn | Chấm **cả hai** phiên bản bằng cùng rubric, cùng judge |
| Vừa đổi prompt vừa đổi thư viện HTTP, 6% response hỏng | Không biết tại cái nào | Chạy lại các request hỏng, **hoàn từng thay đổi một**, so tỷ lệ |
| Đổi model, điểm tụt từ 88% xuống 61% | Có thể grader chê "4,2 triệu" vì mong "4.200.000" | Đọc vài transcript trượt trước, sửa grader, rồi chấm lại cả hai |

### Đưa eval vào CI, rồi vẫn đọc hội thoại thật

Có bộ eval mà ba tháng mới chạy tay một lần thì lỗi vẫn tới tay khách. Chạy nó ở **mỗi pull request có sửa prompt**, và chặn merge khi điểm tụt quá ngưỡng so với nhánh chính:

```yaml
on:
  pull_request:
    paths: ["prompts/**"]
jobs:
  eval:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: python run_eval.py --baseline main --max-drop 0.02   # tụt quá 2 điểm phần trăm thì exit 1
```

Muốn đặt job này làm *required check* thì bỏ `paths:` và tự bỏ qua ở trong job. Nếu không, pull request không sửa prompt sẽ chờ check này mãi.

Eval chỉ biết các lỗi bạn đã nghĩ tới. Vì vậy vẫn cần **người đọc mẫu hội thoại thật** và các câu bị khách bấm "không hài lòng" mỗi tuần, rồi thêm từng lỗi tìm được vào bộ eval.

## 5. Chọn cách chấm

Từ rẻ và chắc nhất trở đi:

1. **Code**: khớp chính xác, đúng schema, số nằm trong khoảng, có trích nguồn. Dùng bất cứ khi nào được.
2. **LLM-as-judge**: chất lượng khó viết thành code (giọng điệu, đầy đủ).
3. **Con người**: chuẩn gốc, đắt. Dùng để tạo nhãn và để kiểm tra judge.

### Chọn grader theo từng yêu cầu, không theo cả bài

Một bản tóm tắt phải *có bốn trường*, *dưới 120 từ*, *trung thành với hồ sơ* và *giọng trung tính*. Hai yêu cầu đầu chấm bằng code, hai yêu cầu sau chấm bằng judge. Bắt judge đếm từ là vừa tốn vừa sai.

| Yêu cầu | Grader | Đừng dùng |
|---|---|---|
| Có đủ trường, đúng nhãn, tối đa N từ | Code | Judge |
| Thuốc trong bản tóm tắt phải có tên trong ghi chú gốc | Code: tìm từng tên trong nguồn | ROUGE-L, điểm trung bình |
| Cùng sự thật với đáp án mẫu, viết khác lời | Judge, dùng **đáp án mẫu làm rubric**, trả đúng/sai | So khớp chữ |
| Con số | Code: đổi về **giá trị số** rồi so | So chuỗi (`12,5%` với `12,50%`) |
| Đồng cảm, giọng điệu | Judge, một tiêu chí một lần gọi | Đếm từ khoá như "xin lỗi" |

**ROUGE-L** đo hai văn bản có bao nhiêu từ trùng nhau theo thứ tự. Bản tóm tắt chép gần hết mẫu nhưng thêm một loại thuốc bịa ra vẫn được điểm cao. Nó không đo tính đúng.

```python
def thuoc_bia(tom_tat: dict, ghi_chu: str) -> list[str]:
    """Trả về các thuốc có trong bản tóm tắt mà không có trong ghi chú gốc."""
    return [t for t in tom_tat["thuoc"] if t.lower() not in ghi_chu.lower()]

dat = not thuoc_bia(tom_tat, ghi_chu)      # một thuốc lạ là trượt cả bài
```

Phép tìm tên này có giới hạn: "cân nhắc warfarin nhưng không kê" vẫn chứa chữ warfarin. Muốn tránh lỗi đó thì bắt model **trích câu kê đơn** trước, rồi mới liệt kê thuốc.

### Đừng hỏi lại ngay trong hội thoại đã viết ra nó
Model vừa viết quyết định, rồi được hỏi "đúng chưa?", thì dễ đồng ý với chính nó: context toàn lý lẽ ủng hộ quyết định đó. Muốn bắt lỗi thì gọi **một request riêng**, chỉ đưa chính sách, bản nháp và **danh sách ngoại lệ cần soát**, rồi yêu cầu chỉ ra kết luận không có căn cứ.

### Judge cũng là model cần được xác thực
1. Cho người gán nhãn một mẫu.
2. Cho judge chấm cùng mẫu, đo **mức đồng thuận**.
3. Đọc các ca bất đồng, **sửa rubric** ở đó. Lặp lại.

Tỷ lệ đồng ý thô có thể đánh lừa khi một nhãn áp đảo. **Cohen's kappa** trừ đi phần đồng ý do may rủi: 1 là hoàn toàn đồng ý, 0 là ngang đoán mò.

**Trung bình nhiều lần chấm chỉ giảm nhiễu, không giảm bias.** Cái cân lệch 2 kg, cân 100 lần lấy trung bình vẫn lệch 2 kg. Judge thích câu dài thì chạy 10 lần vẫn thích câu dài.

Rubric tốt có tiêu chí tách bạch, trả lời được có/không: "Có nêu đúng thời hạn hoàn tiền không?" thay vì "Câu trả lời tốt không, 1–10?".

| Dấu hiệu | Nguyên nhân | Sửa |
|---|---|---|
| Hai judge chấm lệch nhau vài điểm | "Chất lượng" mỗi bên hiểu một kiểu | Đổi thành đạt/không đạt cho **từng yêu cầu** |
| Bài có lỗi sự thật luôn bị điểm đồng cảm thấp | Một lần gọi chấm năm tiêu chí, tiêu chí này kéo tiêu chí kia | **Mỗi tiêu chí một judge**, gọi riêng |
| Judge chấm "đúng" cho câu mới đúng một nửa | Rubric không nói tới trường hợp đó | Thêm tiêu chí cho câu đúng một phần, cho judge suy nghĩ trước, và cho phép trả "Không rõ". Rồi **đo lại** mức đồng thuận |
| Judge cho qua gần hết | Chưa biết judge có đáng tin không | Người chấm một mẫu mà **không nhìn thấy** kết quả của judge, rồi so |

Chạy judge nhiều lần thấy ổn định chỉ chứng tỏ nó nhất quán, không chứng tỏ nó đúng.

```python
def cham(tieu_chi: str, bai: str, nguon: str) -> str:
    r = client.messages.create(
        model=MODEL, max_tokens=2000,
        messages=[{"role": "user", "content":
            f"<nguon>{nguon}</nguon>\n<bai>{bai}</bai>\nTiêu chí: {tieu_chi}\n"
            "Trả lời đúng một từ: dat, khong_dat, hoặc khong_ro nếu thiếu thông tin."}])
    return lay_chu(r).strip()

ket_qua = {ten: cham(tc, bai, nguon) for ten, tc in TIEU_CHI.items()}   # mỗi tiêu chí một lần gọi
```

Nguồn: [Tips for LLM-based grading](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests#tips-for-llm-based-grading) · [Demystifying evals for AI agents, bước 5](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

## 6. Kiểm thử agent bằng trace

Với agent, câu trả lời cuối có thể nghe hay trong khi hành động sai. Vì vậy assert trên **trace**:

```python
calls = [step.tool for step in trace]
assert "lookup_policy" in calls                                   # đã tra chính sách
assert calls.index("lookup_policy") < calls.index("send_refund")  # đúng thứ tự
assert "delete_customer" not in calls                             # không làm điều cấm
```

So độ giống văn bản với một câu mẫu là sai hai chiều: câu đúng nhưng viết khác bị trượt, câu giống nhưng chưa gọi tool lại đỗ.

### Chấm kết quả cuối, đừng chấm con đường

Chỉ kiểm tra **thứ tự** khi thứ tự chính là yêu cầu, như phải tra chính sách trước khi hoàn tiền. Còn bắt cả chuỗi lệnh gọi phải giống hệt bản mẫu thì agent tìm ra đường ngắn hơn cũng bị chấm trượt.

| Kiểu chấm | Vấn đề |
|---|---|
| Chuỗi lệnh gọi phải khớp bản ghi mẫu | Trượt oan khi agent tra thêm một bước hoặc bớt một bước |
| Thêm dần các chuỗi được chấp nhận | Danh sách không bao giờ đủ |
| Câu cuối của agent nói "đã xong" | Agent có thể nói sai |
| **Trạng thái cuối của hệ thống** | Đo đúng thứ khách nhận được |

```python
def cham_dat_phong(db, ca) -> bool:
    dat = db.tim_dat_phong(ca.khach_id)                         # hỏi database, không hỏi agent
    return (len(dat) == 1 and dat[0].phong == ca.phong_mong_doi
            and db.dem_email_xac_nhan(ca.khach_id) == 1)        # gửi đúng một email
```

**Agent báo "test đều qua" mà code không biên dịch được:** đừng bắt nó điền trường `tests_passed`, vì trường đó cũng do nó tự khai. Harness **tự chạy test** sau khi agent xong, và chỉ mở pull request khi lệnh trả exit code 0.

Nguồn: [Demystifying evals for AI agents, bước 5](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

## 7. Chẩn đoán failure mode

**Bước 1 luôn là: model thực sự đã nhận được gì?** Mở request log và kết quả tool.

```
Input model nhận có đúng như dự định không?
├─ KHÔNG → lỗi TÍCH HỢP: sửa pipeline. Không prompt nào cứu được.
│          (tool result bị cắt, thiếu system prompt, sai tham số, tài liệu rỗng)
└─ CÓ    → lỗi OUTPUT CỦA MODEL: phân loại tiếp
```

| Failure mode | Dấu hiệu | Nguyên nhân thường gặp | Cách sửa đúng |
|---|---|---|---|
| **Hallucination** | Khẳng định không có trong nguồn | Thiếu grounding, chưa truy xuất | Đưa nguồn, buộc trích dẫn, cho phép "không tìm thấy" |
| **Refusal** | Từ chối việc hợp lệ | Yêu cầu thiếu bối cảnh, giống việc bị cấm | Làm rõ bối cảnh, xử lý `refusal` riêng |
| **Hành động không đủ** | Chỉ mô tả mà không làm | Chỉ dẫn mơ hồ giữa "gợi ý" và "thực hiện" | Nói rõ phải thực hiện, mô tả khi nào dùng tool |
| **Mất context** | Quên quyết định trước, mâu thuẫn | Context phình | Compact, memory, subagent |
| **Lệch định dạng** | Lúc JSON lúc văn xuôi | Chỉ dẫn mơ hồ hoặc mâu thuẫn | Structured outputs, ví dụ |

**Không phải cách sửa gốc:** retry, model lớn hơn, "hãy cẩn thận hơn".

### Bảng tra: triệu chứng → chỗ hỏng

Request trả HTTP 200 không có nghĩa là xong việc. Đọc `stop_reason` trước, rồi mới đọc nội dung.

| Trace cho thấy | Gốc lỗi | Sửa | Cách hay chọn nhầm |
|---|---|---|---|
| `refusal`, gần như không có chữ, thử lại vẫn thế | Classifier an toàn từ chối. Gửi lại y nguyên thì kết quả như cũ | Rẽ nhánh theo `refusal`, chuyển sang **model dự phòng**, ghi lại sự việc | Coi như lỗi tạm thời rồi backoff |
| `refusal`, category `reasoning_extraction` | Prompt bắt model **chép suy luận ra** thẻ hoặc trường JSON | Bỏ yêu cầu đó, đọc bản tóm tắt suy luận qua `display: "summarized"` | Chuyển từ thẻ sang trường `reasoning` |
| `max_tokens`, JSON cụt, khối thinking rỗng | Thinking **cũng tính** vào `max_tokens`, dù bạn không thấy chữ | Tăng `max_tokens` | Thêm ví dụ JSON |
| `max_tokens`, `tool_use` thiếu trường | Lệnh gọi bị cắt ngang | Gửi lại với `max_tokens` cao hơn | Bật `strict` |
| `stop_sequence`, chỉ có phần mở đầu | Chuỗi dừng `###` trùng với tiêu đề Markdown | Bỏ hoặc đổi chuỗi dừng | Tăng `max_tokens` |
| `model_context_window_exceeded` | Kết quả tool cũ chiếm hết chỗ | Xoá hoặc tóm tắt kết quả tool cũ | Tăng `max_tokens` |
| `tool_use`, khách chỉ thấy "Để tôi kiểm tra..." | Code coi khối chữ đầu tiên là câu trả lời | Chạy tool, gửi `tool_result` | Cấm model viết câu dẫn |
| `end_turn`, `content` rỗng ngay sau kết quả tool | App chèn thêm chữ "tiếp tục đi" sau `tool_result` | Chỉ gửi `tool_result`. Vẫn rỗng thì thêm lời nhắc trong một tin nhắn user **mới** | Gửi lại nguyên câu trả lời rỗng |
| `end_turn`, model nói "đã cập nhật" mà không gọi tool ghi | Model khai việc chưa làm | Lấy lời xác nhận từ **kết quả tool**, và dặn chỉ báo việc tool đã xác nhận | Tìm lỗi mạng ở API |
| `end_turn`, model chỉ liệt kê gợi ý, không sửa file | Prompt viết "hãy **đề xuất**" | Viết "hãy **sửa** bằng `write_file`" | Ép `tool_choice` ở mọi lượt |
| Parser ghi "gỡ bài" vì thấy chữ "gỡ" trong câu giải thích | Tìm từ khoá trong văn xuôi | Structured outputs, nhãn là `enum` | Cấm model dùng từ đó |
| Nhãn của model đúng, dữ liệu lưu lại sai | Danh sách nhãn chép cứng ở bước sau đã cũ | Một nguồn danh sách dùng chung cho prompt và code | Thêm ví dụ vào prompt |

### Bốn thói quen khi điều tra

1. **Ghi lại trọn request và response** (chỉ dẫn, tin nhắn, tham số, kết quả), rồi so một lần đúng với một lần sai. Chưa có bản ghi thì việc đầu tiên là bật ghi, chưa đổi gì cả.
2. **Cùng câu hỏi, khác kết quả?** So **prompt thật sự gửi đi** trước khi đổ cho model. Retrieval có nhiều tài liệu bằng điểm thì mỗi lần lấy ra một bộ khác nhau. Thêm khoá phụ cố định để phá hoà.
3. **Hỏi lỗi đến từ đâu trước khi hỏi sửa bằng gì:** dữ liệu vào, lệnh gọi tool, model, hay bước sau model.
4. **Mở ticket hỗ trợ thì đưa request ID** (header `request-id`; trong SDK là `r._request_id` khi thành công, `e.request_id` khi lỗi) và loại lỗi. Giờ xảy ra và số lượng lỗi không đủ để tra.

Ví dụ phá hoà khi xếp hạng:

```python
# SAI: năm tài liệu cùng 0.82 điểm, mỗi lần chạy ra một thứ tự
top = sorted(ket_qua, key=lambda d: -d.diem)[:5]

# ĐÚNG: bằng điểm thì xếp theo mã, lần nào cũng như nhau
top = sorted(ket_qua, key=lambda d: (-d.diem, d.ma))[:5]
```

### Mã lỗi hay đánh lừa

| Thấy | Tưởng là | Thật ra |
|---|---|---|
| 400 `invalid_request_error`, câu lỗi mở đầu "You have reached your specified workspace API usage limits" | Request sai định dạng | Chạm **trần chi tiêu do bạn đặt**. Nâng trần trong Console |
| 404 `not_found_error` khi dùng một `file_id` có thật, request thường vẫn chạy | Gõ sai ID, hoặc key hỏng | Key hợp lệ nhưng thuộc **workspace khác** với file, nên không nhìn thấy file. Đề có thể ghi là 403 `permission_error`: cách nghĩ vẫn như vậy |
| 429 ngay lúc ra mắt, gửi lại sau thì được | Hết hạn mức | Lưu lượng **tăng quá gấp**. Để SDK tự retry và tăng tải từ từ |
| 529 `overloaded_error` | Lỗi của mình | Anthropic đang quá tải. Retry có backoff |

**Đừng gọi người dậy vì mọi lỗi.** Phân loại theo *ảnh hưởng* và *có tự hồi phục không*: SDK đã retry thành công thì ghi log, khách không làm việc được thì mới báo người trực. Không báo động không có nghĩa là không ghi lại.

Nguồn: [Handling stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons) · [Refusal categories](https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback/reference/categories#reasoning-extraction) · [API errors](https://platform.claude.com/docs/en/api/errors) · [Rate limits](https://platform.claude.com/docs/en/api/rate-limits)

## 8. Ví dụ giải đề

> *Trợ lý tài liệu bịa số liệu ở các báo cáo dài. Log cho thấy tool `read_report` trả về chuỗi kết thúc bằng `...[truncated]`. Đội muốn thêm "không được bịa" vào prompt.*

<details><summary>Lời giải</summary>

Model chưa từng nhận được phần có số liệu: đây là **lỗi tích hợp**. Sửa tool: phân trang, hoặc trả đúng mục được hỏi, và báo rõ còn bao nhiêu trang. Sau đó thêm lối thoát "không tìm thấy" làm lớp thứ hai.
</details>

## Tự kiểm tra
1. Hệ thống lọc hồ sơ bệnh hiếm đạt accuracy 99,5%. Bạn hỏi gì tiếp?
2. Judge cho điểm trung bình 4,8/5, chạy 5 lần đều vậy. Đã đủ để phát hành chưa?
3. Vì sao không được để ví dụ few-shot trong golden set?
4. Agent đúng 90% mỗi lần chạy. pass^3 là bao nhiêu, và khi nào nên dùng con số đó?
5. Bộ eval đạt 100% năm lần liên tiếp. Prompt đã hoàn hảo chưa?

<details><summary>Đáp án</summary>

1. Recall và precision trên ca dương là bao nhiêu, và tỷ lệ ca dương là mấy phần trăm.
2. Chưa. Ổn định chỉ cho thấy ít nhiễu, có thể vẫn bias. Phải đối chiếu với nhãn của người.
3. Model đã thấy đáp án, nên điểm đo khả năng chép lại chứ không đo khả năng tổng quát.
4. 0,9³ ≈ 73%. Dùng khi khách cần lần nào cũng đúng.
5. Chưa biết. Bộ đó đã bão hoà, không còn phân biệt được bản tốt và bản tốt hơn. Giữ làm regression và thêm bài khó.
</details>

Luyện: [Đề mảng 4](de_mang_4.md) · [Mẹo riêng mảng 4](dang_de.md#riêng-bộ-8-eval-và-gỡ-lỗi)

Tiếp theo: [Mảng 5: Model Selection and Optimization](05_model_selection_optimization.md)
