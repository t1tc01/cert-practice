"""Lab 6.3: Tìm tài liệu và trích nguồn

Tình huống: trợ lý cho thợ bảo trì trụ sạc xe điện, tra 12.000 đoạn sổ tay. Thợ hỏi trụ Kiri thì
nhận hướng dẫn của trụ Volta, hỏi đúng mã lỗi thì ra đoạn nói chung chung, trích dẫn trỏ vào cả
chương, và thợ thuê ngoài đôi khi nhận về danh sách trống. Đội đang bàn chuyện đổi model.

Việc của bạn: sửa tới khi `python cham.py 6.3` xanh hết. Hàm bm25 đã đúng, không cần sửa. Yêu cầu:
  - tìm được đoạn "giữ nút 10 giây" của đúng loại máy, dù chữ trong đoạn không nhắc tên máy
  - tìm được đoạn có đúng mã như TS-4107, không nhầm sang TS-4170
  - tim: `rerank` chấm rất sát nhưng chậm, nên chỉ chấm tối đa `ung_vien` đoạn mà bm25 xếp đầu, rồi
    trả về `k` đoạn tốt nhất theo điểm rerank
      + đoạn người hỏi không có quyền xem thì không được chiếm chỗ, cũng không được đưa cho rerank
      + bằng điểm thì lần nào cũng ra cùng một kết quả, dù kho đọc ra theo thứ tự nào
      + đoạn không khớp từ nào với câu hỏi thì coi như không tìm thấy
  - khoi_gui_model: content của lượt user, gồm các khối search_result rồi tới câu hỏi ở cuối. Mỗi
    bước trong sổ tay phải trích riêng được, và đoạn nào cũng trích được. Không có đoạn nào thì phải
    viết ra chữ "không tìm thấy", đừng để model tự điền vào chỗ trống
  - y_can_nguoi_xem: trả về các ý chưa có căn cứ. Một ý có căn cứ khi câu trích có thật trong đúng
    đoạn `ma` (bỏ qua hoa thường và khoảng trắng), và mọi con số trong ý đều có trong câu trích
  - gia_dien: giá đổi mỗi giờ, chỉ mục dựng lại mỗi đêm. Hệ thống giá hỏng thì để lỗi hiện ra
"""
import math
import re


def tach_tu(s):
    return re.findall(r"[^\W\d_]+", s.lower())


def chu_lap_chi_muc(doan):
    """doan: {"ma", "may", "muc", "buoc": [câu, câu], "quyen"}. Trả về chữ dùng để tìm kiếm"""
    return " ".join(doan["buoc"])


def bm25(cau_hoi, cac_chu, k1=1.5, b=0.75):
    """Điểm khớp từ của câu hỏi với từng đoạn chữ. 0 là không trùng từ nào"""
    tach = [tach_tu(c) for c in cac_chu]
    dai_tb = sum(map(len, tach)) / len(tach) or 1
    diem = [0.0] * len(tach)
    for tu in dict.fromkeys(tach_tu(cau_hoi)):
        co = sum(tu in t for t in tach)
        idf = math.log(1 + (len(tach) - co + 0.5) / (co + 0.5))     # từ càng hiếm càng nặng điểm
        for i, t in enumerate(tach):
            n = t.count(tu)
            diem[i] += idf * n * (k1 + 1) / (n + k1 * (1 - b + b * len(t) / dai_tb))
    return diem


def tim(cau_hoi, kho, quyen, rerank, k=2, ung_vien=50):
    """quyen: tập các mức được xem, như {"cong_khai"}. rerank(câu hỏi, đoạn) → điểm"""
    diem = bm25(cau_hoi, [chu_lap_chi_muc(d) for d in kho])
    xep = sorted(zip(diem, kho), key=lambda x: -x[0])
    dau = sorted((d for _, d in xep[:k]), key=lambda d: -rerank(cau_hoi, d))
    return [d for d in dau if d["quyen"] in quyen]


def khoi_gui_model(cau_hoi, cac_doan):
    khoi = [{"type": "search_result", "source": d["ma"], "title": f"{d['may']}: {d['muc']}",
             "content": [{"type": "text", "text": "\n".join(d["buoc"])}],
             "citations": {"enabled": i == 0}} for i, d in enumerate(cac_doan)]
    return khoi + [{"type": "text", "text": cau_hoi}]


def y_can_nguoi_xem(cac_y, cac_doan):
    """cac_y: [{"y": "...", "ma": "D1", "trich": "..."}] do model trả về"""
    co_ma = {d["ma"] for d in cac_doan}
    return [y for y in cac_y if y["ma"] not in co_ma]


def gia_dien(ma_tram, chi_muc_dem_qua, hoi_he_thong):
    """chi_muc_dem_qua: {mã trạm: giá}. hoi_he_thong(mã trạm) → giá đang áp dụng"""
    return chi_muc_dem_qua.get(ma_tram) or hoi_he_thong(ma_tram)
