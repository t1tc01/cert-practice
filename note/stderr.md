**stderr** (standard error) là luồng đầu ra mà chương trình dùng để ghi thông báo lỗi, cảnh báo và thông tin chẩn đoán, tách riêng khỏi kết quả chính.

Mỗi chương trình khi chạy thường có sẵn 3 luồng:

| Luồng | Số hiệu | Dùng để |
|---|---|---|
| stdin | 0 | Nhận dữ liệu vào |
| stdout | 1 | Xuất kết quả bình thường |
| stderr | 2 | Xuất lỗi, cảnh báo, log |

Mặc định cả stdout và stderr đều hiện trên màn hình terminal nên trông giống nhau. Nhờ tách riêng, bạn có thể lưu kết quả vào file mà không bị lẫn thông báo lỗi, hoặc ngược lại.

**Chuyển hướng trong terminal (bash):**

```bash
lenh > ketqua.txt            # chỉ lưu stdout, lỗi vẫn hiện trên màn hình
lenh 2> loi.txt              # chỉ lưu stderr
lenh > ketqua.txt 2> loi.txt # lưu riêng từng loại
lenh > tatca.txt 2>&1        # gộp cả hai vào một file
lenh 2> /dev/null            # bỏ qua thông báo lỗi
```

**Ghi ra stderr trong code:**

```python
import sys
print("Có lỗi xảy ra", file=sys.stderr)   # Python
```

```javascript
console.error("Có lỗi xảy ra");           // Node.js
```

Có nội dung trong stderr không có nghĩa là chương trình thất bại. Nhiều công cụ như `git`, `curl`, `ffmpeg` ghi cả tiến trình và cảnh báo vào đây. Để biết lệnh có thành công không, hãy xem mã thoát (exit code) bằng `echo $?` ngay sau khi chạy: 0 thường là thành công, khác 0 thường là có lỗi.