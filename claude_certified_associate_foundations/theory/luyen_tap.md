# Luyện tập CCAO-F: 35 câu có đáp án

Phân bổ theo tỉ trọng đề. Đây là câu **tự soạn**, không phải câu hỏi thi thật. Ba câu mẫu chính thức nằm ở mục 7 của [exam guide](https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946609/Claude_Certified_Associate_-_Foundations_Exam_Guide_Updated_Dec_7.pdf), nên làm sau khi học xong.

**Nhịp độ:** đề thật có 70 câu trong 120 phút, khoảng 103 giây mỗi câu. Ba mươi lăm câu này nên xong trong 60 phút. Ghi đáp án ra giấy rồi mới mở. Câu chọn hai có ghi rõ.

## Cách loại đáp án

| Đáp án sai thường có dạng | Vì sao sai |
|---|---|
| "Đổi sang model mạnh hơn" | Không thêm được thông tin còn thiếu |
| "Hỏi Claude xem đã đúng chưa" | Không phải kiểm chứng độc lập |
| "Xoá hết con số", "cấm hoàn toàn" | Bỏ luôn phần có giá trị |
| "Dùng chat ẩn danh" cho dữ liệu mật | Dữ liệu vẫn được gửi đi |
| "Tải lên rồi ẩn danh sau" | Quá muộn |
| "Viết lại toàn bộ instructions" | Không tìm lớp đã thay đổi |
| "Gửi luôn, khách sẽ góp ý" | Đẩy trách nhiệm cho người nhận |
| "Email nhắc nhở toàn công ty" | Không chạm nguyên nhân |

---

## Domain 1: Xác định công việc và viết prompt (5 câu)

### 1
Prompt: "Viết thông báo về chính sách nghỉ phép mới." Bản nháp chung chung và không khớp chính sách công ty. Làm gì trước?

- **A.** Đổi sang model mạnh nhất.
- **B.** Thêm "bạn là chuyên gia nhân sự hàng đầu".
- **C.** Đính kèm chính sách, nêu người đọc, điểm thay đổi và việc họ cần làm.
- **D.** Gửi lại prompt với chữ viết hoa "THẬT CỤ THỂ".

<details><summary>Đáp án</summary>

**C.** Thiếu tài liệu và context. Vai trò không cho Claude biết chính sách của bạn.
</details>

### 2
Bạn cần sổ tay đào tạo 60 trang cho nhân viên mới. Cách bắt đầu nào tốt nhất?

- **A.** Xin dàn ý, duyệt, rồi viết và kiểm tra từng chương.
- **B.** Một prompt thật chi tiết yêu cầu cả 60 trang.
- **C.** Mở 10 chat song song, mỗi chat một chương, ghép lại sau.
- **D.** Xin bản 60 trang rồi yêu cầu "cải thiện" nhiều lần.

<details><summary>Đáp án</summary>

**A.** Sai ở dàn ý thì sửa lúc đó rẻ nhất. C làm các chương không khớp nhau vì không có dàn ý chung.
</details>

### 3
Bạn xin một tên cho sản phẩm trà, Claude cho 10 tên gần như giống nhau. Sửa thế nào?

- **A.** Xin thêm 50 tên nữa.
- **B.** Tăng độ dài câu trả lời.
- **C.** Mở chat mới, gửi lại y nguyên.
- **D.** Yêu cầu năm hướng khác hẳn nhau, mỗi hướng hai tên, kèm tiêu chí để thu hẹp.

<details><summary>Đáp án</summary>

**D.** Sai chiến lược cho việc sáng tạo: cần mở rộng trước, thu hẹp sau. A thường ra thêm những tên giống vậy.
</details>

### 4
Sau 40 lượt, Claude vẫn dùng ngân sách cũ 500 triệu dù bạn đã sửa thành 300 triệu ba lần. Cách tốt nhất?

- **A.** Nhắc lần thứ tư bằng giọng gắt hơn.
- **B.** Tóm tắt các quyết định đúng, tự kiểm tra, mở chat mới với bản tóm tắt đó.
- **C.** Chấp nhận và tự sửa con số ở bản cuối.
- **D.** Bật Research.

<details><summary>Đáp án</summary>

**B.** Chat đã tích giả định sai. C để sót những chỗ tính toán dựa trên 500 triệu.
</details>

### 5 · *chọn HAI*
Hai bổ sung nào sửa đúng chỗ trống của prompt: "Tóm tắt báo cáo này cho tôi"?

- **A.** "Người đọc là ban giám đốc, cần quyết định có mở chi nhánh không."
- **B.** "Hãy cố gắng hết sức."
- **C.** "Tối đa nửa trang, mở đầu bằng khuyến nghị, nêu ba rủi ro."
- **D.** "Bạn là AI thông minh nhất."

<details><summary>Đáp án</summary>

**A và C.** Một cái cho mục đích và người đọc, một cái cho ràng buộc và định dạng. B và D không thêm thông tin gì.
</details>

---

## Domain 2: Đánh giá output (7 câu)

### 6
Bạn yêu cầu: tóm tắt họp gồm quyết định, việc cần làm, người phụ trách, hạn. Bản tóm tắt viết hay, đúng mọi điều nó nói, nhưng không có hạn. Ghi chú gốc có ghi hạn. Xếp loại?

- **A.** Dùng được ngay, vì không có gì sai.
- **B.** Cần chuyên gia sửa.
- **C.** Cần chỉnh: yêu cầu Claude bổ sung hạn từ ghi chú, rồi đối chiếu.
- **D.** Bỏ, tự viết lại.

<details><summary>Đáp án</summary>

**C.** Thiếu so với yêu cầu, và nguồn có sẵn nên Claude sửa được. Đúng chưa đủ, còn phải đầy đủ.
</details>

### 7
Báo cáo Research dẫn một bài báo có thật để đỡ câu "60% doanh nghiệp nhỏ đã bỏ tiền mặt". Bạn sắp đưa vào bài đăng công khai. Kiểm tra gì?

- **A.** Mở bài báo, xem nó có nói đúng con số đó, cho đúng nhóm đó.
- **B.** Chỉ cần link mở được.
- **C.** Hỏi Claude mức độ tự tin.
- **D.** Đổi "60%" thành "nhiều" để khỏi kiểm tra.

<details><summary>Đáp án</summary>

**A.** Nguồn có thật vẫn có thể không nói điều được gán cho nó. D giữ một khẳng định chưa kiểm tra, chỉ mơ hồ hơn.
</details>

### 8
Bảng nguồn: chi nhánh A tăng quảng cáo và doanh số cùng tăng. Claude viết: "Quảng cáo đã làm doanh số tăng 12%." Vấn đề?

- **A.** Không có vấn đề, hai số đều tăng.
- **B.** Nên viết 12,0%.
- **C.** Thiếu biểu đồ.
- **D.** Biến việc xảy ra cùng lúc thành nguyên nhân. Viết lại cho đúng điều nguồn nói.

<details><summary>Đáp án</summary>

**D.** Con số có thể đúng mà kết luận không có căn cứ. Đây là dạng lỗi trôi chảy nhất.
</details>

### 9
Bạn có 30 phút và ba bản nháp: (1) ý tưởng tiệc cuối năm, (2) đề xuất giá gửi khách, (3) biên bản họp nhóm. Chia thời gian?

- **A.** Mỗi bản 10 phút cho công bằng.
- **B.** Phần lớn cho (2), kiểm tra từng con số; (3) đọc nhanh việc và hạn; (1) lướt.
- **C.** (1) trước vì vui nhất.
- **D.** Nhờ Claude xem lại cả ba rồi gửi.

<details><summary>Đáp án</summary>

**B.** Độ kỹ đi theo hậu quả và người đọc. Báo giá gửi ra ngoài, sai là mất tiền hoặc uy tín.
</details>

### 10
Claude soạn thư trả lời khiếu nại, trong đó giải thích khách có hay không có quyền đòi bồi thường theo luật. Bạn làm ở CSKH. Bước tiếp theo?

- **A.** Gửi, vì thư lịch sự.
- **B.** Thêm "theo hiểu biết của chúng tôi" rồi gửi.
- **C.** Chuyển phần diễn giải luật cho pháp chế trước khi gửi.
- **D.** Yêu cầu Claude dẫn thêm điều luật rồi gửi.

<details><summary>Đáp án</summary>

**C.** Vượt chuyên môn của bạn và gửi ra ngoài thì escalate. D thêm những chi tiết cũng phải kiểm chứng.
</details>

### 11
Bạn cần tổng chi theo phòng ban từ file 8.000 dòng, để đưa vào báo cáo tài chính. Cách nào?

- **A.** Dán 200 dòng đầu và nhờ ước lượng.
- **B.** Cho Claude chạy code trên cả file, hỏi cách xử lý dòng trùng và dòng trống, rồi tự kiểm tra một phòng.
- **C.** Hỏi trong chat thường, yêu cầu "tính thật cẩn thận".
- **D.** Dùng Research.

<details><summary>Đáp án</summary>

**B.** Tính chính xác thì chạy code. Kiểm tra mẫu vì code vẫn có thể tính nhầm thứ.
</details>

### 12
Claude viết báo cáo kỹ thuật chính xác. Bạn phải trình cho ban giám đốc trong một trang. Làm gì?

- **A.** Gửi nguyên bản, đính kèm từ điển thuật ngữ.
- **B.** Giảm cỡ chữ cho vừa một trang.
- **C.** Chỉ gửi phần mở đầu.
- **D.** Viết lại: kết luận trước, tác động, quyết định cần đưa ra; chi tiết để ở phụ lục.

<details><summary>Đáp án</summary>

**D.** Đúng mà người đọc không dùng được thì chưa phù hợp mục đích.
</details>

---

## Domain 3: Tính năng, model, context (5 câu)

### 13
Cần tổng quan quy định mới về nhãn thực phẩm ở ba nước, có dẫn nguồn, thông tin tháng này. Chọn?

- **A.** Research, rồi mở các nguồn chính để kiểm tra.
- **B.** Chat thường, vì Claude đã biết nhiều luật.
- **C.** Memory.
- **D.** Skill định dạng báo cáo.

<details><summary>Đáp án</summary>

**A.** Mới, nhiều nguồn, cần dẫn nguồn. D giúp trình bày, không tìm thông tin.
</details>

### 14
Đội cần chuẩn hoá 2.000 địa chỉ email về chữ thường và gắn nhãn "cá nhân" hay "công ty" theo tên miền. Đồng nghiệp đề nghị dùng model mạnh nhất, effort cao nhất. Bạn trả lời?

- **A.** Đồng ý, chất lượng là trên hết.
- **B.** Không nên dùng AI cho việc này.
- **C.** Dùng model nhanh, nhẹ, vì quy tắc rõ; kiểm tra một mẫu.
- **D.** Dùng model mạnh nhất cho một nửa rồi so sánh.

<details><summary>Đáp án</summary>

**C.** Việc rõ ràng, khối lượng lớn. Model mạnh thêm chi phí và thời gian mà không thêm chất lượng đáng kể.
</details>

### 15
Project "Khách hàng Bình Minh" thỉnh thoảng dùng sở thích trình bày từ các chat cá nhân của bạn. Muốn Project chỉ dựa vào chính nó thì làm gì?

- **A.** Xoá các chat cá nhân.
- **B.** Tắt "Use account memory" ở trang Project đó.
- **C.** Chuyển sang chat ẩn danh trong Project.
- **D.** Đổi model.

<details><summary>Đáp án</summary>

**B.** Mặc định Project dùng cả memory tài khoản. Xoá chat không xoá memory. Chat ẩn danh không có trong Project.
</details>

### 16
Bạn muốn hỏi một chủ đề riêng, vẫn **tìm lại được** trong lịch sử, nhưng không ảnh hưởng tới memory. Cách nào?

- **A.** Chat ẩn danh.
- **B.** Chat thường rồi xoá chat.
- **C.** Đặt lại toàn bộ memory sau đó.
- **D.** Tắt memory cho chat đó trước khi gửi tin nhắn đầu tiên.

<details><summary>Đáp án</summary>

**D.** Chat ẩn danh không vào lịch sử nên không tìm lại được. C xoá luôn mọi thứ khác.
</details>

### 17
Bảng giá đổi hằng tuần. Đồng nghiệp bảo: "Cứ dặn Claude nhớ giá là xong." Phản hồi đúng?

- **A.** Không: dữ kiện phải đúng và hay đổi thì lấy từ tài liệu được cập nhật hoặc connector.
- **B.** Đúng, memory dùng để làm vậy.
- **C.** Đúng, miễn là nhắc lại mỗi tháng.
- **D.** Không: hãy dán giá vào mỗi prompt theo trí nhớ.

<details><summary>Đáp án</summary>

**A.** Memory hợp với sở thích ổn định. Giá cũ nằm trong memory sẽ xuất hiện rất tự tin.
</details>

---

## Domain 4: Thiết kế quy trình (7 câu)

### 18
Bản kế hoạch cuối ghi "thị trường tăng 18% mỗi năm". Con số này không có trong phần Research lẫn phần phân tích dữ liệu trước đó. Làm gì?

- **A.** Giữ, vì kế hoạch cần số liệu.
- **B.** Làm tròn thành 20%.
- **C.** Truy nguồn; không tìm được thì bỏ, và xem lại khuyến nghị dựa vào nó.
- **D.** Ghi "nguồn: Claude".

<details><summary>Đáp án</summary>

**C.** Số xuất hiện lần đầu ở bước tổng hợp là số không có gốc. Khuyến nghị dựa vào nó cũng lung lay theo.
</details>

### 19
Bước nào nên để **người giữ**?

- **A.** Đổi biên bản sang bảng.
- **B.** Báo cho một nhân viên rằng vị trí của họ bị cắt.
- **C.** Nháp lịch họp.
- **D.** Gộp phản hồi khảo sát theo chủ đề.

<details><summary>Đáp án</summary>

**B.** Hệ trọng, cần đồng cảm, phải có người chịu trách nhiệm. Ba việc kia dễ sửa.
</details>

### 20
Một trưởng nhóm bắt nhân viên tự viết tay mọi biên bản họp nội bộ, vì "AI không đáng tin". Nhận định nào đúng?

- **A.** Đúng, AI không nên chạm vào biên bản.
- **B.** Đúng, vì biên bản là tài liệu pháp lý.
- **C.** Sai, hãy để AI viết và gửi luôn không cần đọc.
- **D.** Giao quá ít: để AI nháp, người dự họp đọc nhanh rồi gửi.

<details><summary>Đáp án</summary>

**D.** Dễ sửa, ít hệ trọng, có người kiểm tra. C lại rơi sang cực kia.
</details>

### 21
Hằng tuần, năm người viết bản tin nội bộ bằng năm prompt riêng, kết quả mỗi người một kiểu. Thiết kế nào cho kết quả đều nhất?

- **A.** Project dùng chung có quy tắc và tài liệu, kèm Skill chứa mẫu và các bước.
- **B.** Chia sẻ prompt hay nhất qua tin nhắn.
- **C.** Mỗi người dạy memory của mình.
- **D.** Chỉ để một người viết mãi.

<details><summary>Đáp án</summary>

**A.** Quy tắc và quy trình nằm ở nơi chung. B trôi dạt sau vài tuần. C vẫn là năm bộ nhớ khác nhau.
</details>

### 22 · *chọn HAI*
Bạn bàn giao quy trình báo cáo cho Hoa, người sẽ làm chủ từ tháng sau. Hai việc nào **cần** nhất?

- **A.** Cho Hoa mật khẩu tài khoản của bạn.
- **B.** Ghi lại đầu vào, cách kiểm tra kết quả, giới hạn và khi nào phải hỏi ai.
- **C.** In 20 báo cáo cũ.
- **D.** Cấp quyền sửa Project và để Hoa tự kết nối connector bằng tài khoản của mình.

<details><summary>Đáp án</summary>

**B và D.** Làm chủ thì phải hiểu và sửa được. Dùng chung mật khẩu phá vỡ kiểm soát truy cập.
</details>

### 23
Giám đốc hỏi: "Claude có tự trả lời khách được không?" Câu trả lời nào tốt nhất?

- **A.** "Có, nó gần như không bao giờ sai."
- **B.** "Nó nháp tốt câu trả lời có trong tài liệu, có thể sai khi tài liệu thiếu. Nhân viên đọc trước khi gửi. Ta thử bốn tuần và đo."
- **C.** "Không, nó chỉ đoán chữ."
- **D.** "Phải chờ model mới mới biết được."

<details><summary>Đáp án</summary>

**B.** Đủ bốn phần: làm tốt gì, không chắc ở đâu, người giữ gì, mong đợi gì.
</details>

### 24
Quy trình xét hoàn tiền: đọc đơn, kiểm tra điều kiện, soạn thư, chuyển tiền. Mức hoàn có khi tới 50 triệu. Phân công nào hợp lý?

- **A.** AI làm hết, cuối tháng kiểm tra.
- **B.** Người làm hết.
- **C.** AI tóm tắt đơn và nháp thư; người xác nhận điều kiện và duyệt chuyển tiền.
- **D.** AI duyệt chuyển tiền, người soạn thư.

<details><summary>Đáp án</summary>

**C.** Phần ngôn ngữ cho AI, phần khó đảo ngược cho người. D đảo ngược hai vai.
</details>

---

## Domain 5: Cấu hình (5 câu)

### 25
Bốn yêu cầu cho Project "Trợ lý bán hàng". Cặp nào đặt **đúng** lớp?

- **A.** Bảng giá quý 1 → instructions.
- **B.** "Luôn trả lời dưới 100 từ" → knowledge.
- **C.** "Khách hôm nay tên Tú" → instructions.
- **D.** Quy trình 7 bước lập báo giá theo mẫu → Skill.

<details><summary>Đáp án</summary>

**D.** Quy trình lặp lại thuộc về Skill. Bảng giá vào knowledge, quy tắc thường trực vào instructions, chi tiết lần này vào prompt.
</details>

### 26
Kế hoạch dự án nằm trên Google Drive, cả đội sửa hằng ngày. Claude trong Project luôn trả lời theo bản của ba tuần trước. Sửa tốt nhất?

- **A.** Lấy file qua connector thay cho bản đã tải lên, gỡ bản cũ.
- **B.** Thêm "luôn dùng thông tin mới nhất" vào instructions.
- **C.** Tăng effort.
- **D.** Tải lên thêm bản mới, giữ cả hai để so sánh.

<details><summary>Đáp án</summary>

**A.** Upload là bản chụp. B không cho Claude dữ liệu mới. D tạo hai bản mâu thuẫn.
</details>

### 27
Dòng instructions nào tốt nhất?

- **A.** "Hãy thông minh và chuyên nghiệp."
- **B.** "Cố gắng tránh sai sót."
- **C.** "Nếu tài liệu không có câu trả lời, nói 'Chưa có trong tài liệu' và gợi ý liên hệ phòng Kế toán."
- **D.** "Trả lời hay như chuyên gia."

<details><summary>Đáp án</summary>

**C.** Cụ thể, kiểm tra được, xử lý sẵn một ca biên.
</details>

### 28
Từ khi quản lý sửa instructions tuần trước, trợ lý lúc trả lời tiếng Việt, lúc tiếng Anh. Instructions nay có: "Luôn trả lời bằng tiếng Việt" và "Trả lời bằng ngôn ngữ của tài liệu gốc". Làm gì?

- **A.** Xoá memory.
- **B.** Bỏ mâu thuẫn: quyết định một quy tắc, thử lại cùng câu hỏi.
- **C.** Dịch toàn bộ tài liệu.
- **D.** Tạo Project mới từ đầu.

<details><summary>Đáp án</summary>

**B.** Lớp vừa đổi là instructions, và hai dòng đang chống nhau. C và D tốn công cho một lỗi một dòng.
</details>

### 29
Đồng nghiệp muốn đưa toàn bộ 900 file của phòng vào knowledge "để Claude biết hết". Lời khuyên?

- **A.** Đồng ý, càng nhiều càng tốt.
- **B.** Chỉ đưa file mới nhất theo ngày sửa.
- **C.** Không nên dùng knowledge.
- **D.** Chọn tài liệu hiện hành liên quan tới việc của Project, bỏ bản nháp, bản trùng, bản bị thay thế.

<details><summary>Đáp án</summary>

**D.** Nhiễu làm câu trả lời kém đi. B sai vì file sửa gần nhất có thể là bản nháp.
</details>

---

## Domain 6: Dùng có trách nhiệm (6 câu)

### 30
Công ty cho vay muốn Claude chấm hồ sơ vay cá nhân và tự động gửi thư từ chối. Phân loại?

- **A.** Phù hợp, vì nhanh và nhất quán.
- **B.** Không phù hợp như đề xuất; chỉ có thể làm khi người có chuyên môn thật sự xem xét và quyết định, và người vay được biết có dùng AI.
- **C.** Phù hợp nếu giọng thư lịch sự.
- **D.** Phù hợp nếu dùng model mạnh nhất.

<details><summary>Đáp án</summary>

**B.** Tín dụng cá nhân là việc rủi ro cao. Vấn đề là ai quyết định, không phải chất lượng câu chữ.
</details>

### 31
Bạn cần phân tích 400 phiếu góp ý của phụ huynh. Bạn đã xoá cột tên và số điện thoại. Còn gì phải làm trước khi tải lên?

- **A.** Đọc hoặc lọc cột góp ý tự do, và xem các cột còn lại ghép lại có nhận ra ai không.
- **B.** Không gì cả.
- **C.** Mở chat ẩn danh.
- **D.** Đặt tên file khó đoán.

<details><summary>Đáp án</summary>

**A.** Phụ huynh hay viết tên con, lớp, bệnh vào phần góp ý. Lớp nhỏ cộng với ngày sinh cũng đủ nhận ra một em.
</details>

### 32
Nhân viên vừa dán nhầm bảng lương có tên thật vào chat. Nên làm gì?

- **A.** Xoá chat và không nói gì.
- **B.** Yêu cầu Claude quên đi.
- **C.** Tiếp tục, vì đã lỡ rồi.
- **D.** Dừng, báo theo quy trình sự cố của công ty, rồi xoá theo hướng dẫn.

<details><summary>Đáp án</summary>

**D.** Xoá chat không rút lại việc đã chia sẻ. Người phụ trách cần biết để đánh giá.
</details>

### 33
Chính sách có từ đầu năm: "Tài liệu gửi khách phải có người duyệt." Khảo sát cho thấy 7 trên 10 nhân viên mới chưa từng nghe tới. Hành động đúng?

- **A.** Viết chính sách mới nghiêm khắc hơn.
- **B.** Cấm dùng AI cho tài liệu gửi khách.
- **C.** Đưa quy định vào đào tạo nhập môn, có ví dụ, và nhắc lại định kỳ.
- **D.** Bỏ quy định vì không ai theo.

<details><summary>Đáp án</summary>

**C.** Quy định đã rõ, người ta không biết: thiếu đào tạo. A thêm một văn bản nữa không ai đọc.
</details>

### 34
Marketing muốn Claude viết 30 đánh giá sản phẩm dưới tên khách hàng tưởng tượng để đăng lên sàn. Trả lời?

- **A.** Được, nếu sản phẩm thật sự tốt.
- **B.** Không phù hợp: đó là đánh giá giả, lừa người mua. Đề xuất dùng Claude soạn thư mời khách thật đánh giá.
- **C.** Được, nếu có người duyệt.
- **D.** Được, nếu chỉ đăng 5 bài.

<details><summary>Đáp án</summary>

**B.** Việc lừa dối không thành phù hợp nhờ có người duyệt hay giảm số lượng. Đề xuất thay thế giữ được mục tiêu.
</details>

### 35
Đồng nghiệp tìm thấy trên mạng một Skill "phân tích hợp đồng", tác giả không rõ, có kèm script. Họ muốn cài để xử lý hợp đồng khách. Làm gì trước?

- **A.** Nhờ bộ phận phụ trách xem nội dung, script và nguồn gốc; chưa duyệt thì chưa dùng.
- **B.** Cài và thử ngay trên một hợp đồng thật.
- **C.** Cài, vì Skill chỉ là văn bản.
- **D.** Cài trên tài khoản cá nhân cho an toàn.

<details><summary>Đáp án</summary>

**A.** Skill có thể chứa code và chỉ dẫn gửi dữ liệu đi nơi khác. D đưa hợp đồng khách ra ngoài sự kiểm soát của công ty.
</details>

---

## Chấm điểm

Tính theo từng domain, không chỉ tổng. Với mỗi câu sai, ghi lại bạn đã nhầm **dạng nào** trong bảng "Cách loại đáp án". Domain nào sai từ hai câu trở lên thì đọc lại bài và làm bài thực hành tương ứng.

Quay lại [README](../README.md)
