"""Lab 6.2: Ráp prompt

Tình huống: công ty cho thuê thiết bị sân khấu dùng Claude trả lời kỹ thuật viên dựa trên nhiều sổ
tay dài. Bot gán nhầm thông số của loa này cho loa kia, bỏ sót sổ tay cuối, yêu cầu nào cũng gắn
"gấp", và có lần làm theo câu lệnh mà khách gõ trong phần ghi chú. Đội đã thêm chữ HOA mà không đỡ.

Việc của bạn: sửa các hàm tới khi `python cham.py 6.2` xanh hết. Yêu cầu:
  - mau_thuan: tìm các cặp luật nói ngược nhau về cùng một chuyện (`ve`), `lam` khác nhau, trong
    cùng hoàn cảnh. Luật có `khi` là "luon" áp dụng cho mọi hoàn cảnh. Mỗi cặp là (id trước, id sau)
  - viet_luat: câu luật nói điều CẦN làm, lý do, và hoàn cảnh áp dụng nếu `khi` khác "luon". Có lý
    do thì model tự suy ra được trường hợp chưa liệt kê
  - chon_vi_du: `moi_nhan` ví dụ cho mỗi nhãn. Không dùng dữ liệu của khách thật (`that`), không
    dùng nhãn đã bỏ. Các ví dụ cùng nhãn phải khác `loai_hang` và không đứng cạnh nhau. Nhãn nào
    không đủ ví dụ như vậy thì ném ValueError
  - rap: trả về {"system": chuỗi, "messages": [một lượt user, content là chuỗi]}
      + tài liệu dài đứng trước, câu hỏi đứng cuối cùng
      + mỗi tài liệu một thẻ <document> riêng, trong đó có tên file và nội dung
      + luật và ví dụ ở system. Chữ của khách và tài liệu ở user, câu hỏi nằm trong thẻ <cau_hoi>.
        Mỗi ví dụ một thẻ <example>
      + chữ của khách hay của tài liệu không tự đóng, tự mở thẻ được
      + system giống nhau từng ký tự giữa các request để dùng được cache. Ngày hôm nay vẫn phải tới
        tay model
      + còn luật mâu thuẫn thì ném ValueError, chưa ráp
"""


def mau_thuan(luat):
    """luat: [{"id", "ve", "khi", "lam", "vi_sao", "cam"}], xem ví dụ trong kiem_tra"""
    return [(a["id"], b["id"]) for i, a in enumerate(luat) for b in luat[i + 1:]
            if a["ve"] == b["ve"] and a["lam"] == b["lam"]]


def viet_luat(l):
    return f"QUAN TRỌNG: TUYỆT ĐỐI KHÔNG {l['cam'].upper()}!!!"


def chon_vi_du(kho, cac_nhan, moi_nhan=2):
    """kho: [{"chu", "nhan", "loai_hang", "that": True/False}]"""
    return kho[:len(cac_nhan) * moi_nhan]


def rap(luat, vi_du, tai_lieu, cau_hoi, hom_nay):
    """tai_lieu: [{"ten": "loa-A7.pdf", "chu": "..."}]"""
    cac_luat = "\n".join(viet_luat(l) for l in luat)
    mau = "\n".join(f"Ví dụ: {v['chu']} → {v['nhan']}" for v in vi_du)
    so_tay = "\n".join(t["chu"] for t in tai_lieu)
    return {
        "system": f"Bạn là trợ lý kỹ thuật sân khấu. Hôm nay là {hom_nay}.",
        "messages": [{"role": "user", "content":
                      f"{cau_hoi}\n\n{cac_luat}\n{mau}\n\nSổ tay:\n{so_tay}"}],
    }
