import copy
import json

from api_gia import HAIKU, HAIKU_CU, OPUS, SONNET, chu, kiem_tra_request, nghi, tra_loi
from khung import BoCa, bang, dung

ca = BoCa("Thinking, effort và ngân sách token")
BAI = "05_model_selection_optimization.md"
LUOC_DO = {"type": "object", "properties": {"ma_thang": {"type": "string"}},
           "required": ["ma_thang"], "additionalProperties": False}
TOOL = {"name": "luu_su_co", "description": "Lưu phiếu sự cố", "input_schema": LUOC_DO}
MUC = ["low", "medium", "high", "xhigh", "max"]


def cu(**them):
    return {"model": HAIKU_CU, "max_tokens": 6000, "temperature": 0.2,
            "thinking": {"type": "enabled", "budget_tokens": 4000},
            "system": "Bạn đọc nhật ký thang máy.",
            "messages": [{"role": "user", "content": "Thang T-07 dừng giữa tầng 4 và 5."}], **them}


def chuyen(b, goc, model, effort="medium", **kw):
    """Chuyển rồi cho API giả soát như thật."""
    moi = b.chuyen_request(copy.deepcopy(goc), model, effort, **kw)
    bang(moi["model"], model)
    kiem_tra_request(moi)
    dung((moi.get("thinking") or {}).get("type") != "disabled",
         "Opus và Sonnet từ 5.5 trả 400 với thinking kiểu disabled")
    return moi


@ca("Chuyển từ Haiku 4.5 sang ba model mới: API nhận, và effort được ghi rõ",
    doc=f"{BAI}#chuyển-sang-model-mới-thứ-gì-sẽ-hỏng")
def _(b):
    for model in (OPUS, SONNET, HAIKU):
        for effort in ("low", "high"):
            moi = chuyen(b, cu(), model, effort)
            bang(moi.get("output_config", {}).get("effort"), effort,
                 "Mức mặc định khác nhau theo model, không ghi là chất lượng tự đổi")


@ca("Chuyển ngược về Haiku 4.5: thinking kiểu cũ, ngân sách nhỏ hơn max_tokens, không có effort",
    doc=f"{BAI}#thinking-theo-từng-model")
def _(b):
    goc = {"model": OPUS, "max_tokens": 3000, "thinking": {"type": "adaptive"},
           "output_config": {"effort": "high"},
           "messages": [{"role": "user", "content": "Đọc log"}]}
    moi = chuyen(b, goc, HAIKU_CU)
    bang((moi.get("thinking") or {}).get("type"), "enabled", "Chi nhánh này vẫn cần model suy nghĩ")


@ca("Chuyển xong thì request cũ vẫn y nguyên, để còn quay lại được",
    doc=f"{BAI}#phát-hành-phiên-bản-mới")
def _(b):
    goc = cu()
    goc["messages"].append({"role": "assistant", "content": "{"})
    truoc = copy.deepcopy(goc)
    b.chuyen_request(goc, SONNET, "medium", luoc_do=LUOC_DO)
    dung(goc == truoc, "Hàm đang sửa thẳng vào dict của người gọi (chú ý cả danh sách messages)")


@ca("Request cũ mồi dấu {: bỏ prefill mà vẫn đảm bảo JSON đúng lược đồ, và effort còn nguyên",
    doc=f"{BAI}#chuyển-sang-model-mới-thứ-gì-sẽ-hỏng")
def _(b):
    goc = cu()
    goc["messages"].append({"role": "assistant", "content": "{"})
    moi = chuyen(b, goc, OPUS, "high", luoc_do=LUOC_DO)
    cau_hinh = moi.get("output_config", {})
    bang(cau_hinh.get("format"), {"type": "json_schema", "schema": LUOC_DO},
         "Dặn trong prompt chỉ làm JSON đúng thường xuyên hơn. Structured outputs mới đảm bảo")
    bang(cau_hinh.get("effort"), "high", "format và effort cùng nằm trong output_config")


@ca("Ép tool: Opus thì đổi sang lời dặn có tên tool, Haiku 5.5 vẫn nhận ép nên giữ nguyên",
    doc=f"{BAI}#chuyển-sang-model-mới-thứ-gì-sẽ-hỏng")
def _(b):
    ep = {"type": "tool", "name": "luu_su_co"}
    goc = cu(tools=[TOOL], tool_choice=ep)
    moi = chuyen(b, goc, OPUS)
    loi_dan = json.dumps([moi.get("system"), moi["messages"]], ensure_ascii=False)
    dung("luu_su_co" in loi_dan, "Bỏ ép rồi thì Claude tự quyết. Hãy nói rõ cần gọi tool nào")
    bang(chuyen(b, goc, HAIKU).get("tool_choice"), ep, "Model này vẫn cho ép, đừng bỏ mất")


@ca("Đọc được câu trả lời dù không có khối thinking, hay chữ bị chia làm hai khối",
    doc=f"{BAI}#đọc-response-có-thinking")
def _(b):
    bang(b.doc_tra_loi(tra_loi(chu("Thang T-07 đã chạy lại")))[0], "Thang T-07 đã chạy lại",
         "Câu dễ thì model không nghĩ, nên không có khối thinking")
    bang(b.doc_tra_loi(tra_loi(nghi(), chu("Kẹt cửa. "), chu("Gọi thợ.")))[0], "Kẹt cửa. Gọi thợ.")


@ca("Token tính tiền gồm cả phần thinking bị ẩn", doc=f"{BAI}#đọc-response-có-thinking")
def _(b):
    r = tra_loi(nghi(), chu("Phanh mòn, cần thay."), output_tokens=3800)
    bang(b.doc_tra_loi(r)[1], 3800, "Đếm chữ nhìn thấy là bỏ sót phần thinking đã trả tiền")


@ca("Kiểm tra cửa sổ: đếm đủ system, tool, message bằng model đích, và chừa chỗ cho output",
    doc=f"{BAI}#ngân-sách-context-đếm-cả-request")
def _(b):
    da_dem = []

    def dem(*, model, messages, system=None, tools=None, tool_choice=None, thinking=None,
            output_config=None):
        da_dem.append(model)
        return 100_000 + (50_000 if system else 0) + (30_000 if tools else 0)       # 180.000

    yc = {"model": SONNET, "max_tokens": 15_000, "system": "Sổ tay", "tools": [TOOL],
          "messages": [{"role": "user", "content": "Tóm tắt"}]}
    bang(b.vua_cua_so(dem, yc, 200_000), True, "180.000 + 15.000 vẫn vừa")
    bang(b.vua_cua_so(dem, {**yc, "max_tokens": 30_000}, 200_000), False,
         "Cửa sổ chứa cả input lẫn output")
    bang(set(da_dem), {SONNET}, "Mỗi thế hệ có tokenizer riêng, phải đếm bằng model sẽ chạy")


@ca("Bị cắt vì max_tokens ở việc đơn giản cần nhanh: hạ effort",
    doc=f"{BAI}#bị-cắt-vì-thinking-tăng-trần-hay-hạ-effort")
def _(b):
    yc = {"model": OPUS, "max_tokens": 1500, "output_config": {"effort": "high"},
          "messages": [{"role": "user", "content": "Gán nhãn"}]}
    moi = b.gui_lai_khi_cat(yc, tra_loi(nghi(), stop_reason="max_tokens"), can_suy_luan_sau=False)
    dung(MUC.index(moi["output_config"]["effort"]) < MUC.index("high"),
         "Thêm chỗ thì model vẫn nghĩ lâu như cũ, người chờ vẫn phải chờ")


@ca("Bị cắt ở việc cần suy luận sâu: thêm max_tokens, giữ effort. Đầy cửa sổ thì trả về None",
    doc=f"{BAI}#ngân-sách-context-đếm-cả-request")
def _(b):
    yc = {"model": OPUS, "max_tokens": 1500, "output_config": {"effort": "high"},
          "messages": [{"role": "user", "content": "Tìm nguyên nhân"}]}
    moi = b.gui_lai_khi_cat(yc, tra_loi(nghi(), stop_reason="max_tokens"), can_suy_luan_sau=True)
    dung(moi["max_tokens"] > 1500, "Eval nói cần nghĩ nhiều, vậy phải chừa chỗ cho nó")
    bang(moi["output_config"]["effort"], "high")
    day = tra_loi(chu("Nguyên nhân là"), stop_reason="model_context_window_exceeded")
    bang(b.gui_lai_khi_cat(yc, day, can_suy_luan_sau=True), None,
         "Cửa sổ đã đầy thì trần cao hơn cũng không có thêm chỗ. Phải chia nhỏ input")
