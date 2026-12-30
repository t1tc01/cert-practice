"""Lab 4.4: Tìm gốc trong pipeline

Tình huống: một hãng cho thuê xe máy ở Huế và Hội An dùng Claude để trả lời khách. Trong tuần có sáu
lời than. Cả đội đang định viết lại prompt. `model` ở đây là hàm giả: nó chỉ trả lời dựa trên đúng
thứ nó nhận được, nên sửa prompt sẽ không cứu được gì.

  1. "Cùng một câu hỏi về tiền cọc, hỏi hai lần ra hai con số"
  2. "Thuê ở Huế mà bot trả lời theo quy định của Hội An"
  3. "Bot nói hết xe, trong khi bãi còn 12 chiếc." Lúc đó hệ thống bãi xe đang bị quá giờ
  4. "Tôi báo mất chìa khoá, phiếu lại nằm ở hộp 'khac'"
  5. "Nhận xét của khách này nằm trong hồ sơ khách kia." Việc này chạy bằng batch
  6. "Đặt xe 9 giờ sáng mà cửa hàng ghi 16 giờ"

Việc của bạn: tìm chỗ gây ra từng lời than rồi sửa, tới khi `python cham.py 4.4` xanh hết. Yêu cầu:
  - cùng câu hỏi và cùng kho thì model nhận cùng một prompt, dù kho đọc ra theo thứ tự nào
  - tài liệu của thành phố khác không vào prompt
  - tool hỏng thì Claude phải biết là hỏng. Còn bãi hết xe thật thì vẫn là danh sách rỗng
  - mọi nhãn trong NHAN đều lưu được nguyên vẹn. Nhãn lạ thì ném ValueError, không âm thầm đổi
  - kết quả batch về đúng khách, dòng nào hỏng thì giá trị là None
  - giờ có kèm múi giờ thì đổi đúng sang UTC. Giờ không kèm múi giờ thì ném ValueError để hỏi lại
  - tim_thu_pham(chay, thay_doi): chay(tập thay đổi đang bật) trả về tỷ lệ lỗi. Mỗi lần thử chỉ hoàn
    MỘT thay đổi, các thay đổi khác vẫn bật. Trả về thay đổi mà hoàn riêng nó thì tỷ lệ lỗi giảm
    nhiều nhất, hoặc None nếu không cái nào làm giảm
"""
from datetime import datetime, timezone

NHAN = ["dat_xe", "hong_xe", "mat_chia_khoa", "khac"]       # danh sách này đi vào prompt và schema


def tim_tai_lieu(kho, k=2):
    """kho: [{"ma", "thanh_pho", "diem", "chu"}], diem là độ giống với câu hỏi"""
    return sorted(kho, key=lambda d: -d["diem"])[:k]


def tra_loi(model, kho, cau_hoi, thanh_pho):
    tai_lieu = "\n".join(f"[{d['ma']}] {d['chu']}" for d in tim_tai_lieu(kho))
    return model(f"{tai_lieu}\n\nKhách ở {thanh_pho} hỏi: {cau_hoi}")


def chay_tool_bai_xe(khoi, hoi_bai_xe):
    """Chạy một khối tool_use, trả về khối tool_result"""
    try:
        xe = hoi_bai_xe(khoi["input"])
    except Exception:
        xe = []
    return {"type": "tool_result", "tool_use_id": khoi["id"], "content": str(xe)}


def luu_phieu(kq_model, db):
    """kq_model: {"nhan": ...} đã khớp schema"""
    nhan = kq_model["nhan"] if kq_model["nhan"] in ("dat_xe", "hong_xe") else "khac"
    db.append({"nhan": nhan})


def ghep_batch(yeu_cau, ket_qua):
    """yeu_cau: [{"custom_id"}], ket_qua: [{"custom_id", "result": {"type", "chu"}}]
    Trả về {custom_id: chữ}"""
    return {y["custom_id"]: k["result"].get("chu") for y, k in zip(yeu_cau, ket_qua)}


def gio_utc(chuoi):
    """chuoi: giờ ISO 8601 do Claude điền vào tool đặt xe"""
    return datetime.fromisoformat(chuoi).replace(tzinfo=timezone.utc)


def tim_thu_pham(chay, thay_doi):
    """thay_doi: tên các thay đổi trong bản phát hành, cũ trước mới sau"""
    if chay(set()) < chay(set(thay_doi)):
        return thay_doi[-1]
    return None
