# Lab 3.3: Skill, plugin và Claude Code trong CI

**Tình huống:** chuỗi rạp Sông Hương gói các skill của mình thành một plugin để 12 rạp dùng chung, và cho Claude soát mỗi pull request. Cài plugin xong không thấy skill nào. Trong CI thì Claude không bao giờ chạy, còn script đọc kết quả cứ báo "đạt" cả khi lần chạy bị lỗi.

## File

| Ở đây | Ngoài đời |
|---|---|
| `goi_plugin/` | Thư mục gốc của plugin |
| `workflow.yml` | `.github/workflows/soat-pr.yml` |
| `lenh_ci.txt` | Một lệnh `claude -p` chạy trong script CI khác |
| `doc_ket_qua.py` | Script CI đọc JSON mà lệnh trên in ra |

## Việc của bạn

Sửa và **di chuyển** file tới khi `python cham.py 3.3` xanh hết. Yêu cầu:

**Plugin**
- Cài vào là có đủ ba skill, tên plugin hợp lệ (viết thường, nối bằng dấu gạch ngang)
- Hook ghi nhật ký chạy được trên máy của rạp khác, nơi chỉ có plugin này, không có repo của bạn

**Skill**
- `tra-suat`: Claude tự dùng khi khách hỏi "tối nay còn suất nào không" hoặc "phim này chiếu mấy giờ"
- `dang-lich`: đẩy lịch lên trang web thật, nên **chỉ người** mới được khởi động
- `dang-lich`: gõ `/bo-cong-cu-rap:dang-lich 2026-12-31` thì lệnh trong skill phải nhận đúng ngày đó
- `dang-lich`: chỉ duyệt sẵn `python cong_cu/dang_lich.py`, và không được dùng Edit hay Write trong lúc chạy

**CI**
- `workflow.yml`: Claude tự soát mỗi pull request, không cần ai nhắc `@claude`. Không có key trong file. Job chỉ được đọc code
- `lenh_ci.txt`: chỉ duyệt sẵn việc đọc file và `git diff`. Việc nào đáng lẽ phải hỏi thì từ chối, ghi rõ bằng một cờ. Có trần số lượt
- `lenh_ci.txt`: kết quả là JSON theo schema, có `dat` (đúng/sai) và `ly_do` (chữ), cả hai bắt buộc
- `doc_ket_qua.py`: hàm `dat(stdout, ma_thoat)` chỉ trả `True` khi Claude chạy xong **và** kết luận là đạt. Mọi trường hợp khác trả `False`, không ném lỗi
