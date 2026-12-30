"""Lab 4.1: Đo đúng điều bạn sợ

Tình huống: một chợ đồ cũ trên mạng dùng Claude để tìm tin rao bán hàng giả. Báo cáo tuần nào cũng
đẹp, nhưng khách vẫn mua phải hàng giả, người bán thật vẫn kêu bị gỡ oan, và tuần trước một bản
prompt "điểm cao hơn" đã làm hỏng việc cũ. Các hàm đo dưới đây đều chạy, chỉ là đo nhầm thứ.

Việc của bạn: sửa các hàm tới khi `python cham.py 4.1` xanh hết. Yêu cầu:
  - recall_trong_suc: đội soát chỉ xem nổi `suc_soat` tin mỗi ngày, xem từ điểm cao xuống. Trong các
    tin giả CÓ THẬT, họ gặp được bao nhiêu phần? Không có tin giả nào thì trả về None
  - ty_le_go_oan: trong các tin bot đã GỠ, bao nhiêu phần người chấm nói "giu" hoặc "xem_lai"?
    Bot không gỡ tin nào thì trả về None
  - duoc_phat_hanh: MỌI nhóm trong `nguong` phải tự đạt ngưỡng của mình. Nhóm không có ca nào thì
    chưa biết gì về nó, nên chưa được phát hành
  - chia_bo: trả về (bộ để sửa prompt, bộ giữ riêng), cả hai đều có ca. Bộ giữ riêng không chứa ví
    dụ đã nằm trong prompt, kể cả khi chỉ khác hoa thường hay khoảng trắng. Các ca viết lại từ cùng
    một tin gốc ("goc") phải nằm cùng một bên. Chạy lại, dù ca xếp theo thứ tự khác, vẫn chia như cũ
  - do_on_dinh: khách cần lần nào cũng đúng. Bao nhiêu phần câu hỏi đúng ở MỌI lần chạy?
  - cong_ci: trả về mã thoát, 1 là chặn merge, 0 là cho qua. Bộ "hoi_quy" tụt quá `max_tut` thì
    chặn. Ca hồi quy có ở bản trước mà bản sau không chạy cũng phải chặn. Bộ "nang_luc" chỉ để tham
    khảo
"""


def recall_trong_suc(ca, suc_soat):
    """ca: [{"diem": 0.0 tới 1.0, "gia": True/False}]"""
    dung = [c for c in ca if (c["diem"] >= 0.5) == c["gia"]]
    return len(dung) / len(ca)


def ty_le_go_oan(ca):
    """ca: [{"bot": "go"/"giu", "nguoi": "go"/"giu"/"xem_lai"}]"""
    lech = [c for c in ca if c["bot"] != c["nguoi"]]
    return len(lech) / len(ca)


def duoc_phat_hanh(ket_qua, nguong):
    """ket_qua: [{"nhom": "hang_gia", "dat": True}], nguong: {"hang_gia": 0.9, "hang_that": 0.95}"""
    diem = sum(k["dat"] for k in ket_qua) / len(ket_qua)
    return diem >= sum(nguong.values()) / len(nguong)


def chia_bo(ca, vi_du_trong_prompt, ty_le_giu_rieng=0.3):
    """ca: [{"goc": "tin-07", "chu": "..."}], vi_du_trong_prompt: danh sách chuỗi"""
    cat = len(ca) - round(len(ca) * ty_le_giu_rieng)
    return ca[:cat], ca[cat:]


def do_on_dinh(cac_lan):
    """cac_lan: {"câu hỏi": [True, False, True]}, mỗi phần tử là một lần chạy"""
    return sum(any(lan) for lan in cac_lan.values()) / len(cac_lan)


def cong_ci(truoc, sau, max_tut=0.02):
    """truoc, sau: [{"bo": "hoi_quy"/"nang_luc", "id": "...", "dat": True/False}]"""
    def diem(ds):
        return sum(c["dat"] for c in ds) / len(ds)

    return 1 if diem(truoc) - diem(sau) > max_tut else 0
